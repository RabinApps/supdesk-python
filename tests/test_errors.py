"""Code-to-class and status-to-class error dispatch."""

from __future__ import annotations

import pytest

from supdesk.errors import (
    SUPDESK_ERROR_CODES,
    ConflictError,
    ForbiddenError,
    InternalServerError,
    InvalidRequestError,
    LimitReachedError,
    NotFoundError,
    PreconditionFailedError,
    RateLimitedError,
    SupDeskAPIError,
    UnauthorizedError,
    create_api_error,
)

CODE_TO_CLASS = {
    "invalid_request": InvalidRequestError,
    "unauthorized": UnauthorizedError,
    "forbidden": ForbiddenError,
    "not_found": NotFoundError,
    "conflict": ConflictError,
    "precondition_failed": PreconditionFailedError,
    "rate_limited": RateLimitedError,
    "limit_reached": LimitReachedError,
    "internal_error": InternalServerError,
}


@pytest.mark.parametrize("code", SUPDESK_ERROR_CODES)
def test_code_maps_to_its_class(code) -> None:
    cls = CODE_TO_CLASS[code]
    status = 500 if code == "internal_error" else _status_for(code)
    error = create_api_error(status=status, code=code, message=f"{code} boom")
    assert type(error) is cls
    assert isinstance(error, SupDeskAPIError)
    assert error.code == code
    assert error.status == status
    assert error.message == f"{code} boom"


def _status_for(code: str) -> int:
    return {
        "invalid_request": 400,
        "unauthorized": 401,
        "forbidden": 403,
        "not_found": 404,
        "conflict": 409,
        "precondition_failed": 412,
        "rate_limited": 429,
        "limit_reached": 429,
        "internal_error": 500,
    }[code]


@pytest.mark.parametrize(
    ("status", "cls"),
    [
        (400, InvalidRequestError),
        (401, UnauthorizedError),
        (404, NotFoundError),
        (429, RateLimitedError),
        (500, InternalServerError),
        (502, InternalServerError),
        (503, InternalServerError),
    ],
)
def test_unknown_code_falls_back_to_status(status, cls) -> None:
    error = create_api_error(status=status, code="", message="proxy said no")
    assert type(error) is cls


def test_documented_429s_dispatch_on_code_not_status() -> None:
    # Both 429s share a status; the code must decide.
    assert (
        type(create_api_error(status=429, code="rate_limited", message="slow down"))
        is RateLimitedError
    )
    assert (
        type(create_api_error(status=429, code="limit_reached", message="quota gone"))
        is LimitReachedError
    )


def test_undocumented_429_maps_to_rate_limited() -> None:
    # Treat an unknown 429 as throttling: retrying a throttle is harmless,
    # while misreporting one as a permanent quota failure is not.
    error = create_api_error(status=429, code="", message="???")
    assert type(error) is RateLimitedError


def test_403_without_the_code_falls_back_to_base_error() -> None:
    # Only the `forbidden` code means a missing scope, so a 403 from a proxy or
    # a WAF must surface intact rather than claim the key is under-scoped.
    error = create_api_error(
        status=403,
        code="",
        message="blocked by edge",
        body={"detail": "waf"},
    )
    assert type(error) is SupDeskAPIError
    assert error.status == 403
    assert error.body == {"detail": "waf"}


def test_unmapped_status_falls_back_to_base() -> None:
    error = create_api_error(status=418, code="", message="teapot")
    assert type(error) is SupDeskAPIError


def test_request_id_extraction() -> None:
    error = create_api_error(
        status=500,
        code="internal_error",
        message="boom",
        headers={"X-Request-Id": "req_123"},
    )
    assert error.request_id == "req_123"


def test_request_id_case_insensitive() -> None:
    error = create_api_error(
        status=500,
        code="internal_error",
        message="boom",
        headers={"x-supdesk-request-id": "req_456"},
    )
    assert error.request_id == "req_456"


def test_request_id_missing() -> None:
    error = create_api_error(status=400, code="invalid_request", message="nope")
    assert error.request_id is None


def test_empty_message_preserved_by_create_api_error() -> None:
    # The human-readable fallback happens in parse_response, which sees the
    # whole envelope; create_api_error passes the message through untouched.
    error = create_api_error(status=502, code="", message="")
    assert error.message == ""


def test_header_value_non_string() -> None:
    error = create_api_error(
        status=500,
        code="internal_error",
        message="boom",
        headers={"X-Request-Id": "123"},
    )
    assert error.request_id == "123"


def test_all_classes_subclass_supdesk_error() -> None:
    from supdesk.errors import (
        RequestTooLargeError,
        SupDeskConfigurationError,
        SupDeskConnectionError,
        SupDeskError,
        SupDeskSignatureVerificationError,
        SupDeskTimeoutError,
    )

    for cls in (
        InvalidRequestError,
        UnauthorizedError,
        NotFoundError,
        RateLimitedError,
        LimitReachedError,
        InternalServerError,
        RequestTooLargeError,
        SupDeskConfigurationError,
        SupDeskConnectionError,
        SupDeskTimeoutError,
        SupDeskSignatureVerificationError,
    ):
        assert issubclass(cls, SupDeskError)
