"""Every exception this library raises.

The hierarchy mirrors the SupDesk error taxonomy so that one ``except
SupDeskError`` covers the lot while ``except NotFoundError`` still narrows to a
single case.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

__all__ = [
    "SUPDESK_ERROR_CODES",
    "ConflictError",
    "ErrorDetail",
    "ForbiddenError",
    "InternalServerError",
    "InvalidRequestError",
    "LimitReachedError",
    "NotFoundError",
    "PreconditionFailedError",
    "RateLimitedError",
    "RequestTooLargeError",
    "SupDeskAPIError",
    "SupDeskConfigurationError",
    "SupDeskConnectionError",
    "SupDeskError",
    "SupDeskSignatureVerificationError",
    "SupDeskTimeoutError",
    "UnauthorizedError",
    "create_api_error",
]

#: Every error code the SupDesk API documents.
#:
#: Note that ``limit_reached`` and ``rate_limited`` share HTTP 429, which is why
#: dispatch happens on the code and only falls back to the status. ``forbidden``
#: means the API key lacks a scope, not that a plan does not include the feature.
SUPDESK_ERROR_CODES = (
    "invalid_request",
    "unauthorized",
    "forbidden",
    "not_found",
    "conflict",
    "precondition_failed",
    "limit_reached",
    "rate_limited",
    "internal_error",
)


class SupDeskError(Exception):
    """Base class for everything this library raises."""


class SupDeskConfigurationError(SupDeskError):
    """The client was constructed with unusable options."""


class SupDeskConnectionError(SupDeskError):
    """The request never produced a response (DNS failure, socket reset, ...)."""

    def __init__(self, message: str = "Could not reach the SupDesk API.") -> None:
        super().__init__(message)


class SupDeskTimeoutError(SupDeskError):
    """The request exceeded the configured timeout."""

    def __init__(self, timeout: float) -> None:
        super().__init__(f"Request timed out after {timeout}s.")
        self.timeout = timeout


class RequestTooLargeError(SupDeskError):
    """The serialized request body exceeds SupDesk's documented 1 MB cap.

    Caught client-side so the failure names the real problem instead of arriving
    as an opaque proxy error after the bytes have already gone over the wire.
    """

    def __init__(self, size: int, limit: int) -> None:
        super().__init__(f"Request body is {size} bytes, which exceeds the {limit} byte API limit.")
        self.size = size
        self.limit = limit


class SupDeskSignatureVerificationError(SupDeskError):
    """A webhook payload did not match its signature."""

    def __init__(self, message: str = "Webhook signature verification failed.") -> None:
        super().__init__(message)


def header_value(headers: Mapping[str, str] | None, name: str) -> str | None:
    """Case-insensitive header lookup that works with plain dicts too.

    ``httpx.Headers`` is already case-insensitive, but errors can be constructed
    by hand in tests and by callers, and a dict is the obvious thing to reach
    for there.
    """
    if headers is None:
        return None

    get = getattr(headers, "get", None)
    if get is not None:
        direct = get(name)
        if direct is not None:
            return str(direct)

    lowered = name.lower()
    for key, value in headers.items():
        if key.lower() == lowered:
            return str(value)

    return None


@dataclass(frozen=True)
class ErrorDetail:
    """One field-level validation problem."""

    #: Dotted path of the offending field, or ``""`` for the body as a whole.
    field: str
    message: str


class SupDeskAPIError(SupDeskError):
    """The API responded, but with a non-2xx status."""

    def __init__(
        self,
        *,
        status: int,
        code: str,
        message: str,
        headers: Mapping[str, str] | None = None,
        body: Any = None,
        details: Sequence[ErrorDetail] = (),
    ) -> None:
        super().__init__(message)
        #: Human-readable message. Mirrors the JavaScript client's ``message``;
        #: ``str(error)`` is equivalent.
        self.message = message
        #: HTTP status code.
        self.status = status
        #: Machine-readable code from the response envelope.
        self.code = code
        #: Response headers, when the transport surfaced them.
        self.headers = headers
        #: Parsed response body, or the raw text when it was not JSON.
        self.body = body
        #: Every invalid field on a validation failure; empty otherwise.
        self.details = list(details)
        #: Opportunistic — SupDesk does not document a request-id header.
        self.request_id = header_value(headers, "x-request-id") or header_value(
            headers, "x-supdesk-request-id"
        )


class InvalidRequestError(SupDeskAPIError):
    """400 — validation failed, bad JSON, or an invalid query parameter."""


class UnauthorizedError(SupDeskAPIError):
    """401 — missing, malformed, revoked, or unknown API key."""


class ForbiddenError(SupDeskAPIError):
    """403 ``forbidden`` — the key is valid but lacks the scope this request needs.

    Not worth retrying: use a key with the ``read``, ``write`` or ``admin`` scope
    the message names. A 403 without the ``forbidden`` code (a proxy, a WAF)
    arrives as the base :class:`SupDeskAPIError` instead.
    """


class NotFoundError(SupDeskAPIError):
    """404 — unknown route, or no such resource in this project."""


class ConflictError(SupDeskAPIError):
    """409 ``conflict`` — another API key holds the thread's claim.

    Also raised while a request with the same idempotency key is still running.
    """


class PreconditionFailedError(SupDeskAPIError):
    """412 ``precondition_failed`` — the record changed since you read it.

    The ``if_match`` update was not applied. Fetch the record again before
    deciding what to do.
    """


class RateLimitedError(SupDeskAPIError):
    """429 ``rate_limited`` — too many requests in the current window.

    Retryable: the window will pass.
    """


class LimitReachedError(SupDeskAPIError):
    """429 ``limit_reached`` — the monthly submission quota is exhausted.

    Deliberately *not* retryable: a monthly quota will not free up inside a
    backoff window, so retrying only burns more of the caller's rate budget.
    """


class InternalServerError(SupDeskAPIError):
    """5xx — something failed on SupDesk's side. Safe to retry."""


_BY_CODE = {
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

_BY_STATUS = {
    400: InvalidRequestError,
    401: UnauthorizedError,
    404: NotFoundError,
    # An undocumented 429 shape is treated as throttling rather than quota:
    # retrying a throttle is harmless, whereas treating a throttle as a hard
    # quota failure would surface a spurious permanent error.
    429: RateLimitedError,
}


def create_api_error(
    *,
    status: int,
    code: str,
    message: str,
    headers: Mapping[str, str] | None = None,
    body: Any = None,
    details: Sequence[ErrorDetail] = (),
) -> SupDeskAPIError:
    """Pick the most specific error class for a response.

    The documented code wins over the status because the two 429s mean very
    different things; the status is only a fallback for undocumented responses
    (a proxy 502, an HTML error page, ...).
    """
    cls = _BY_CODE.get(code)

    if cls is None:
        cls = InternalServerError if status >= 500 else _BY_STATUS.get(status, SupDeskAPIError)

    return cls(
        status=status,
        code=code,
        message=message,
        headers=headers,
        body=body,
        details=details,
    )
