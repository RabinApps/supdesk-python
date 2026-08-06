"""Retry policy: what is worth repeating, and how long to wait first."""

from __future__ import annotations

import random as _random
import time
from datetime import timezone
from email.utils import parsedate_to_datetime
from typing import Callable, Optional

from .errors import (
    LimitReachedError,
    SupDeskAPIError,
    SupDeskConnectionError,
)

__all__ = [
    "BASE_RETRY_DELAY",
    "DEFAULT_MAX_RETRIES",
    "MAX_RETRY_DELAY",
    "backoff_delay",
    "parse_retry_after",
    "should_retry",
]

DEFAULT_MAX_RETRIES = 2
#: Seconds. The JavaScript client uses the same values in milliseconds.
BASE_RETRY_DELAY = 0.5
MAX_RETRY_DELAY = 8.0

#: HTTP methods that are safe to replay without risking a duplicate write.
_SAFE_METHODS = frozenset({"GET", "HEAD", "DELETE", "PATCH", "PUT", "OPTIONS"})


def should_retry(
    *,
    error: BaseException,
    method: str,
    attempt: int,
    max_retries: int,
    retry_unsafe_methods: bool,
) -> bool:
    """Decide whether a failed attempt is worth repeating.

    Two rules carry most of the weight:

    1. A 429 ``limit_reached`` is never retried. It means the monthly submission
       quota is gone, which no amount of backoff will fix.
    2. A failed ``POST`` is not replayed on a network error or 5xx unless the
       caller opts in. SupDesk documents no idempotency key, and both
       ``POST /submissions`` and ``POST /feedback`` are metered against that
       monthly quota — a request that failed *after* the server accepted it
       would be double-charged and would file the end user's ticket twice. A 429
       ``rate_limited`` is different: the server is explicitly saying it did not
       process the request, so replaying it is safe for any method.
    """
    if attempt >= max_retries:
        return False

    method_is_safe = method.upper() in _SAFE_METHODS or retry_unsafe_methods

    if isinstance(error, LimitReachedError):
        return False

    if isinstance(error, SupDeskAPIError):
        # The server rejected the request outright — safe to replay regardless.
        if error.status == 429:
            return True
        if error.status == 408:
            return method_is_safe
        return method_is_safe if error.status >= 500 else False

    if isinstance(error, SupDeskConnectionError):
        return method_is_safe

    # Everything else — including SupDeskTimeoutError — is surfaced rather than
    # retried: the caller chose the deadline, and silently spending it several
    # times over defeats the point.
    return False


def parse_retry_after(header: Optional[str], now: Optional[float] = None) -> Optional[float]:
    """Parse a ``Retry-After`` header into seconds.

    The header may be either a delay in seconds or an HTTP-date. SupDesk does
    not document sending one, but honouring it costs nothing and behaves
    correctly behind a proxy or CDN that does.

    Returns ``None`` for anything unparseable or nonsensical.
    """
    if not header:
        return None

    trimmed = header.strip()
    if not trimmed:
        return None

    try:
        seconds = float(trimmed)
    except ValueError:
        pass
    else:
        return max(0.0, seconds)

    try:
        parsed = parsedate_to_datetime(trimmed)
    except (TypeError, ValueError):
        return None

    if parsed.tzinfo is None:
        # An HTTP-date without a zone is GMT by definition.
        parsed = parsed.replace(tzinfo=timezone.utc)

    reference = time.time() if now is None else now
    return max(0.0, parsed.timestamp() - reference)


def backoff_delay(
    *,
    attempt: int,
    retry_after: Optional[float] = None,
    rand: Optional[Callable[[], float]] = None,
) -> float:
    """Exponential backoff with jitter, in seconds, clamped to :data:`MAX_RETRY_DELAY`.

    Jitter spreads retries out so that a fleet of workers rate-limited at the
    same instant does not stampede the API in lockstep when the window opens. A
    server-supplied ``Retry-After`` wins over the computed delay.
    """
    if retry_after is not None:
        return min(retry_after, MAX_RETRY_DELAY)

    draw = _random.random if rand is None else rand
    exponential = min(BASE_RETRY_DELAY * (2**attempt), MAX_RETRY_DELAY)

    return exponential * (0.5 + draw() / 2)
