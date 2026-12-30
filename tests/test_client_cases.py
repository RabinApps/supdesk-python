"""Replay ``client-cases.json``, the calls every SupDesk client must make the same way.

The file is recorded in the main SupDesk repository (``packages/mock-server``);
do not edit it here.
"""

from __future__ import annotations

import dataclasses
import json
from pathlib import Path
from typing import Any, get_args

import pytest

import supdesk.types
from supdesk.errors import SupDeskAPIError, SupDeskSignatureVerificationError
from supdesk.pagination import AsyncPage, Page
from supdesk.webhooks import construct_event_from_headers, construct_event_v2_from_headers

CASES = json.loads(Path(__file__).with_name("client-cases.json").read_text(encoding="utf-8"))


def plain(value: Any) -> Any:
    """Turn models back into the JSON they came from, keeping only what they expose."""
    if isinstance(value, (Page, AsyncPage)):
        return {"data": plain(value.data), "pagination": plain(value.pagination)}
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return dataclasses.asdict(value)
    if isinstance(value, list):
        return [plain(item) for item in value]
    return value


def call(client: Any, case: dict[str, Any]) -> Any:
    """Look up ``beta.testers.get`` and the like by name, and call it."""
    method = client
    for step in case["operation"].split("."):
        method = getattr(method, step)

    options = dict(case["options"])
    kwargs = dict(case["params"])
    if "if_match" in options:
        kwargs["if_match"] = options.pop("if_match")
    return method(*case["ids"], **kwargs, request_options=options)


@pytest.mark.parametrize("case", CASES["calls"], ids=lambda case: case["name"])
def test_call(case: dict[str, Any], make_harness) -> None:
    responses = [
        {"status": r["status"], "headers": r["headers"], "json": r.get("body")}
        for r in case["responses"]
    ]
    h = make_harness(entries=responses)

    result = error = None
    try:
        result = h.run(lambda: call(h.client, case))
    except SupDeskAPIError as raised:
        error = raised

    expected = case["request"]
    assert len(h.calls) == len(responses)
    for request in h.calls:
        assert request.method == expected["method"]
        assert request.url.path == expected["path"]
        assert dict(request.url.params) == expected["query"]
        assert (json.loads(request.content) if request.content else None) == expected.get("body")
        for name in ("idempotency-key", "if-match"):
            assert request.headers.get(name) == expected["headers"].get(name)

    if "error" in case:
        assert error is not None
        assert {
            "status": error.status,
            "code": error.code,
            "message": error.message,
            "details": [dataclasses.asdict(detail) for detail in error.details],
        } == {"details": [], **case["error"]}
        return

    assert error is None
    body = case["responses"][-1].get("body")
    actual = plain(result)
    # Pages and the two lists with their own kind of paging come back whole.
    whole = isinstance(actual, dict) and "data" in actual and "data" in body
    assert actual == (body if whole or body is None else body["data"])


@pytest.mark.parametrize("case", CASES["webhooks"], ids=lambda case: case["name"])
def test_webhook(case: dict[str, Any]) -> None:
    payload, headers, secret = case["payload"], case["headers"], case["secret"]

    def construct() -> Any:
        if case["version"] == 2:
            return construct_event_v2_from_headers(
                payload, headers, secret, tolerance=case["tolerance"]
            )
        return construct_event_from_headers(payload, headers, secret)

    if case["valid"]:
        assert dataclasses.asdict(construct()) == json.loads(payload)
    else:
        with pytest.raises(SupDeskSignatureVerificationError):
            construct()


@pytest.mark.parametrize("name", CASES["values"])
def test_values(name: str) -> None:
    """The ``Literal`` types list exactly the values the API does."""
    assert set(get_args(getattr(supdesk.types, name))) == set(CASES["values"][name])
