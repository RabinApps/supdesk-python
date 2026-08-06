"""Retry policy: the two load-bearing rules and the backoff maths."""

from __future__ import annotations

import time
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime

import pytest

from supdesk._retry import (
    BASE_RETRY_DELAY,
    MAX_RETRY_DELAY,
    backoff_delay,
    parse_retry_after,
    should_retry,
)
from supdesk.errors import (
    SupDeskConnectionError,
    SupDeskTimeoutError,
    create_api_error,
)

RATE_LIMITED = lambda: create_api_error(  # noqa: E731
    status=429, code="rate_limited", message="slow down"
)
LIMIT_REACHED = lambda: create_api_error(  # noqa: E731
    status=429, code="limit_reached", message="quota gone"
)
INTERNAL = lambda: create_api_error(status=500, code="internal_error", message="boom")  # noqa: E731


@pytest.fixture
def attempt() -> int:
    return 0


def test_limit_reached_is_never_retried_on_any_method(attempt) -> None:
    for method in ("GET", "POST", "DELETE"):
        assert (
            should_retry(
                error=LIMIT_REACHED(),
                method=method,
                attempt=attempt,
                max_retries=2,
                retry_unsafe_methods=False,
            )
            is False
        )


def test_limit_reached_never_retried_even_when_opted_in(attempt) -> None:
    assert (
        should_retry(
            error=LIMIT_REACHED(),
            method="POST",
            attempt=attempt,
            max_retries=2,
            retry_unsafe_methods=True,
        )
        is False
    )


@pytest.mark.parametrize("method", ["GET", "DELETE", "PATCH", "PUT"])
def test_rate_limited_retried_on_safe_methods(method, attempt) -> None:
    assert (
        should_retry(
            error=RATE_LIMITED(),
            method=method,
            attempt=attempt,
            max_retries=2,
            retry_unsafe_methods=False,
        )
        is True
    )


@pytest.mark.parametrize("method", ["GET", "POST"])
def test_rate_limited_retried_on_unsafe_methods_too(method, attempt) -> None:
    # The server explicitly says it did not process the request, so replaying
    # a POST is safe.
    assert (
        should_retry(
            error=RATE_LIMITED(),
            method=method,
            attempt=attempt,
            max_retries=2,
            retry_unsafe_methods=False,
        )
        is True
    )


@pytest.mark.parametrize("method", ["GET", "HEAD", "DELETE", "PATCH", "PUT", "OPTIONS"])
def test_5xx_retried_on_safe_methods(method, attempt) -> None:
    assert (
        should_retry(
            error=INTERNAL(),
            method=method,
            attempt=attempt,
            max_retries=2,
            retry_unsafe_methods=False,
        )
        is True
    )


def test_post_not_replayed_on_5xx_by_default(attempt) -> None:
    assert (
        should_retry(
            error=INTERNAL(),
            method="POST",
            attempt=attempt,
            max_retries=2,
            retry_unsafe_methods=False,
        )
        is False
    )


def test_post_replayed_when_opted_in(attempt) -> None:
    assert (
        should_retry(
            error=INTERNAL(),
            method="POST",
            attempt=attempt,
            max_retries=2,
            retry_unsafe_methods=True,
        )
        is True
    )


def test_connection_error_follows_method_safety(attempt) -> None:
    assert (
        should_retry(
            error=SupDeskConnectionError(),
            method="GET",
            attempt=attempt,
            max_retries=2,
            retry_unsafe_methods=False,
        )
        is True
    )
    assert (
        should_retry(
            error=SupDeskConnectionError(),
            method="POST",
            attempt=attempt,
            max_retries=2,
            retry_unsafe_methods=False,
        )
        is False
    )
    assert (
        should_retry(
            error=SupDeskConnectionError(),
            method="POST",
            attempt=attempt,
            max_retries=2,
            retry_unsafe_methods=True,
        )
        is True
    )


def test_timeout_is_never_retried(attempt) -> None:
    # The caller chose the deadline; silently spending it several times over
    # defeats the point.
    assert (
        should_retry(
            error=SupDeskTimeoutError(30.0),
            method="GET",
            attempt=attempt,
            max_retries=2,
            retry_unsafe_methods=True,
        )
        is False
    )


def test_max_retries_respected(attempt) -> None:
    assert (
        should_retry(
            error=RATE_LIMITED(),
            method="GET",
            attempt=2,
            max_retries=2,
            retry_unsafe_methods=False,
        )
        is False
    )
    assert (
        should_retry(
            error=RATE_LIMITED(),
            method="GET",
            attempt=1,
            max_retries=2,
            retry_unsafe_methods=False,
        )
        is True
    )


def test_non_http_errors_are_not_retried(attempt) -> None:
    assert (
        should_retry(
            error=ValueError("bogus"),
            method="GET",
            attempt=attempt,
            max_retries=2,
            retry_unsafe_methods=False,
        )
        is False
    )


@pytest.mark.parametrize(
    ("header", "expected"),
    [
        ("2", 2.0),
        ("0", 0.0),
        (" 5 ", 5.0),
        ("-3", 0.0),  # negative clamps to zero
        ("", None),
        (None, None),
        ("garbage", None),
    ],
)
def test_parse_retry_after_seconds(header, expected) -> None:
    assert parse_retry_after(header) == expected


def test_parse_retry_after_http_date() -> None:
    future = datetime.now(timezone.utc) + timedelta(seconds=10)
    header = format_datetime(future, usegmt=True)

    delay = parse_retry_after(header, now=time.time())
    assert delay is not None
    assert 8.0 <= delay <= 10.0


def test_parse_retry_after_http_date_in_the_past() -> None:
    past = datetime.now(timezone.utc) - timedelta(seconds=10)
    header = format_datetime(past, usegmt=True)

    assert parse_retry_after(header, now=time.time()) == 0.0


def test_parse_retry_after_naive_http_date() -> None:
    # An HTTP-date without a zone is GMT by definition.
    future = datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(seconds=30)
    assert parse_retry_after(future.strftime("%a, %d %b %Y %H:%M:%S GMT"), now=time.time()) > 20.0


def test_backoff_delay_exponential_and_clamped() -> None:
    # Deterministic draw of 1.0 -> full multiple, draw of 0.0 -> half.
    assert backoff_delay(attempt=0, rand=lambda: 1.0) == BASE_RETRY_DELAY
    assert backoff_delay(attempt=1, rand=lambda: 1.0) == BASE_RETRY_DELAY * 2
    assert backoff_delay(attempt=2, rand=lambda: 1.0) == BASE_RETRY_DELAY * 4
    assert backoff_delay(attempt=10, rand=lambda: 1.0) == MAX_RETRY_DELAY


def test_backoff_delay_jitter_range() -> None:
    assert backoff_delay(attempt=0, rand=lambda: 0.0) == BASE_RETRY_DELAY * 0.5
    assert backoff_delay(attempt=1, rand=lambda: 0.0) == BASE_RETRY_DELAY


def test_backoff_delay_retry_after_wins() -> None:
    assert backoff_delay(attempt=0, retry_after=0.25, rand=lambda: 1.0) == 0.25


def test_backoff_delay_retry_after_clamped() -> None:
    assert backoff_delay(attempt=0, retry_after=999.0, rand=lambda: 1.0) == MAX_RETRY_DELAY
