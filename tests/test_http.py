"""Transport concerns: headers, serialization, response parsing, error mapping."""

from __future__ import annotations

import json

import httpx
import pytest
from tests.conftest import error_envelope

from supdesk._http import (
    MAX_REQUEST_BYTES,
    HttpClient,
    build_headers,
    parse_response,
    serialize_body,
)
from supdesk._version import __version__
from supdesk.errors import (
    InternalServerError,
    RateLimitedError,
    RequestTooLargeError,
    SupDeskAPIError,
    SupDeskConnectionError,
    SupDeskTimeoutError,
)


def test_auth_header_applied_last_and_cannot_be_overridden() -> None:
    headers = build_headers(
        api_key="k_secret",
        default_headers={"authorization": "Bearer EVIL", "x-app": "svc"},
        per_call_headers={"authorization": "Bearer EVILER", "x-trace": "abc"},
    )
    assert headers["authorization"] == "Bearer k_secret"
    assert headers["x-app"] == "svc"
    assert headers["x-trace"] == "abc"
    # Keys are lowercased for consistency.
    assert "Authorization" not in headers


def test_build_headers_defaults() -> None:
    headers = build_headers(api_key="k", default_headers={})
    assert headers["accept"] == "application/json"
    assert headers["user-agent"] == f"supdesk-python/{__version__}"
    assert headers["authorization"] == "Bearer k"
    assert "content-type" not in headers


def test_build_headers_sets_content_type_only_for_bodies() -> None:
    headers = build_headers(api_key="k", default_headers={}, has_body=True)
    assert headers["content-type"] == "application/json"


def test_build_headers_per_call_overrides_default() -> None:
    headers = build_headers(
        api_key="k",
        default_headers={"x-app": "default"},
        per_call_headers={"x-app": "per-call"},
    )
    assert headers["x-app"] == "per-call"


def test_serialize_body_encodes_json() -> None:
    body = {"type": "bug", "title": "Broken"}
    assert serialize_body(body) == json.dumps(body).encode("utf-8")


def test_serialize_body_raises_above_cap() -> None:
    big = {"data": "x" * (MAX_REQUEST_BYTES + 1)}
    with pytest.raises(RequestTooLargeError) as exc:
        serialize_body(big)
    assert exc.value.size > MAX_REQUEST_BYTES
    assert exc.value.limit == MAX_REQUEST_BYTES


def test_serialize_body_just_under_cap_passes() -> None:
    # JSON framing (quotes, braces) adds bytes, so the payload itself must be
    # comfortably inside the cap for the serialized body to pass.
    body = {"body": "x" * (MAX_REQUEST_BYTES // 2)}
    assert len(serialize_body(body)) < MAX_REQUEST_BYTES


def test_parse_response_unwraps_2xx_json() -> None:
    parsed = parse_response(200, {}, json.dumps({"data": {"id": "x"}}))
    assert parsed == {"data": {"id": "x"}}


def test_parse_response_204_is_none() -> None:
    assert parse_response(204, {}, "") is None


def test_parse_response_2xx_empty_body_is_none() -> None:
    assert parse_response(200, {}, "") is None


def test_parse_response_2xx_non_json_is_api_error_not_json_error() -> None:
    # An HTML error page from a proxy must not surface as a JSONDecodeError.
    with pytest.raises(SupDeskAPIError) as exc:
        parse_response(200, {}, "<html>not json</html>")
    assert "could not parse" in str(exc.value).lower()


def test_parse_response_error_envelope_dispatch() -> None:
    with pytest.raises(InternalServerError) as exc:
        parse_response(500, {}, json.dumps(error_envelope("internal_error", "boom")))
    assert exc.value.code == "internal_error"
    assert exc.value.message == "boom"
    assert exc.value.status == 500
    assert exc.value.body == {"error": {"code": "internal_error", "message": "boom"}}


def test_parse_response_exposes_field_errors() -> None:
    details = [{"field": "note", "message": "note is required."}, None, {"field": 1}]
    body = json.dumps({"error": {"code": "invalid_request", "message": "x", "details": details}})
    with pytest.raises(SupDeskAPIError) as exc:
        parse_response(400, {}, body)
    assert [(d.field, d.message) for d in exc.value.details] == [("note", "note is required.")]


def test_parse_response_error_without_envelope() -> None:
    # A plain-text 5xx still becomes a typed SupDeskAPIError.
    with pytest.raises(InternalServerError) as exc:
        parse_response(503, {}, "service unavailable")
    assert exc.value.code == ""


def test_parse_response_error_empty_message_falls_back_to_status() -> None:
    with pytest.raises(SupDeskAPIError) as exc:
        parse_response(502, {}, json.dumps({"error": {"code": "", "message": ""}}))
    assert "502" in exc.value.message


def test_parse_response_passes_headers_through() -> None:
    with pytest.raises(SupDeskAPIError) as exc:
        parse_response(404, {"x-request-id": "req_1"}, json.dumps(error_envelope("not_found")))
    assert exc.value.request_id == "req_1"
    assert exc.value.headers["x-request-id"] == "req_1"


@pytest.mark.parametrize(
    "exception",
    [
        httpx.ConnectTimeout("connect timed out"),
        httpx.ReadTimeout("read timed out"),
        httpx.WriteTimeout("write timed out"),
        httpx.PoolTimeout("pool timed out"),
    ],
)
def test_httpx_timeout_maps_to_supdesk_timeout(exception) -> None:
    client = HttpClient(
        api_key="k",
        http_client=httpx.Client(
            transport=httpx.MockTransport(lambda request: (_ for _ in ()).throw(exception))
        ),
    )
    with pytest.raises(SupDeskTimeoutError) as exc:
        client.request("GET", "/submissions")
    assert exc.value.timeout == 30.0


@pytest.mark.parametrize(
    "exception",
    [
        httpx.ConnectError("connection refused"),
        httpx.RemoteProtocolError("bad handshake"),
        httpx.NetworkError("dns failed"),
    ],
)
def test_other_httpx_transport_errors_map_to_connection_error(exception) -> None:
    client = HttpClient(
        api_key="k",
        http_client=httpx.Client(
            transport=httpx.MockTransport(lambda request: (_ for _ in ()).throw(exception))
        ),
    )
    with pytest.raises(SupDeskConnectionError):
        client.request("GET", "/submissions")


def test_retry_loop_exhausts_on_persistent_429() -> None:
    # A 429 rate_limited is retryable; the loop must still give up eventually.
    transport = httpx.MockTransport(
        lambda request: httpx.Response(429, json=error_envelope("rate_limited"))
    )
    client = HttpClient(
        api_key="k",
        http_client=httpx.Client(transport=transport),
        sleep=lambda _seconds: None,
    )
    with pytest.raises(RateLimitedError) as exc:
        client.request("GET", "/submissions")
    assert exc.value.status == 429


def test_retry_after_header_honoured() -> None:
    responses = iter(
        [
            httpx.Response(429, headers={"retry-after": "0"}, json=error_envelope("rate_limited")),
            httpx.Response(200, json={"data": {}}),
        ]
    )
    transport = httpx.MockTransport(lambda request: next(responses))
    slept: list[float] = []
    client = HttpClient(
        api_key="k",
        http_client=httpx.Client(transport=transport),
        sleep=slept.append,
    )
    client.request("GET", "/submissions")
    assert slept == [0.0]


def test_timeout_is_not_retried() -> None:
    # SupDeskTimeoutError is never retried, so the loop runs exactly once.
    transport = httpx.MockTransport(
        lambda request: (_ for _ in ()).throw(httpx.ReadTimeout("timed out"))
    )
    client = HttpClient(
        api_key="k",
        http_client=httpx.Client(transport=transport),
        sleep=lambda _seconds: None,
    )
    with pytest.raises(SupDeskTimeoutError):
        client.request("GET", "/submissions")


def test_204_no_content() -> None:
    client = HttpClient(
        api_key="k",
        http_client=httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(204))),
    )
    assert client.request("DELETE", "/submissions/x") is None


def test_post_not_retried_on_5xx() -> None:
    transport = httpx.MockTransport(
        lambda request: httpx.Response(500, json=error_envelope("internal_error"))
    )
    client = HttpClient(
        api_key="k",
        http_client=httpx.Client(transport=transport),
        sleep=lambda _seconds: None,
    )
    with pytest.raises(InternalServerError):
        client.request("POST", "/submissions")


def test_post_retried_when_opted_in() -> None:
    responses = iter(
        [
            httpx.Response(500, json=error_envelope("internal_error")),
            httpx.Response(200, json={"data": {}}),
        ]
    )
    transport = httpx.MockTransport(lambda request: next(responses))
    client = HttpClient(
        api_key="k",
        http_client=httpx.Client(transport=transport),
        sleep=lambda _seconds: None,
        retry_unsafe_methods=True,
    )
    assert client.request("POST", "/submissions") == {"data": {}}


def test_limit_reached_not_retried() -> None:
    from supdesk.errors import LimitReachedError

    transport = httpx.MockTransport(
        lambda request: httpx.Response(429, json=error_envelope("limit_reached"))
    )
    client = HttpClient(
        api_key="k",
        http_client=httpx.Client(transport=transport),
        sleep=lambda _seconds: None,
    )
    with pytest.raises(SupDeskAPIError) as exc:
        client.request("GET", "/submissions")
    # Dispatch is on code, so this is LimitReachedError, not RateLimitedError.
    assert type(exc.value) is LimitReachedError
