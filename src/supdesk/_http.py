"""The only module that talks to the network.

Everything that is not I/O — header assembly, body serialization, turning a
response into a value or a typed error — lives in module-level functions shared
by both transports, so the sync and async clients cannot drift apart. Only the
retry loop itself is written twice, because ``time.sleep`` and
``asyncio.sleep`` are not interchangeable.
"""

from __future__ import annotations

import asyncio
import json
import time
from typing import Any, Callable, Dict, Mapping, Optional

import httpx

from ._query import QueryParams, build_query, join_url
from ._retry import (
    DEFAULT_MAX_RETRIES,
    backoff_delay,
    parse_retry_after,
    should_retry,
)
from ._version import __version__
from .errors import (
    RequestTooLargeError,
    SupDeskAPIError,
    SupDeskConnectionError,
    SupDeskTimeoutError,
    create_api_error,
    header_value,
)

__all__ = [
    "DEFAULT_BASE_URL",
    "DEFAULT_TIMEOUT",
    "MAX_REQUEST_BYTES",
    "AsyncHttpClient",
    "HttpClient",
    "build_headers",
    "parse_response",
    "serialize_body",
]

DEFAULT_BASE_URL = "https://api.supdesk.app/v1"
DEFAULT_TIMEOUT = 30.0
#: SupDesk documents a 1 MB maximum request size.
MAX_REQUEST_BYTES = 1_048_576

USER_AGENT = f"supdesk-python/{__version__}"


class _Unset:
    """Sentinel so ``timeout=None`` can mean "no timeout" rather than "unset"."""


UNSET: Any = _Unset()


def build_headers(
    *,
    api_key: str,
    default_headers: Mapping[str, str],
    per_call_headers: Optional[Mapping[str, str]] = None,
    has_body: bool = False,
) -> Dict[str, str]:
    """Assemble request headers.

    ``authorization`` is applied last and so cannot be shadowed by
    ``default_headers`` or a per-call header — an accidental override there
    would silently send requests as the wrong project, or as nobody.
    """
    headers: Dict[str, str] = {
        "accept": "application/json",
        "user-agent": USER_AGENT,
    }

    headers.update({key.lower(): value for key, value in default_headers.items()})

    if per_call_headers:
        headers.update({key.lower(): value for key, value in per_call_headers.items()})

    if has_body:
        headers["content-type"] = "application/json"

    headers["authorization"] = f"Bearer {api_key}"
    return headers


def serialize_body(body: Any) -> bytes:
    """Serialize a request body, refusing anything over the documented cap.

    Checked before the bytes go over the wire so the failure names the real
    problem instead of arriving as an opaque proxy error.
    """
    encoded = json.dumps(body).encode("utf-8")

    if len(encoded) > MAX_REQUEST_BYTES:
        raise RequestTooLargeError(len(encoded), MAX_REQUEST_BYTES)

    return encoded


def parse_response(status: int, headers: Mapping[str, str], text: str) -> Any:
    """Turn a response into a parsed body or a typed error.

    A non-JSON body must never surface as a :class:`json.JSONDecodeError`: an
    HTML error page from a proxy should arrive as a :class:`SupDeskAPIError`
    carrying the raw text, not as a parse failure that hides the actual status.
    """
    parsed = _safe_json(text) if text else None

    if 200 <= status < 300:
        if text and parsed is None:
            raise create_api_error(
                status=status,
                code="internal_error",
                message="Expected a JSON response body but could not parse one.",
                headers=headers,
                body=text,
            )
        return parsed

    envelope = _error_envelope(parsed)
    code = envelope[0] if envelope else ""
    # `or`, not a default: an envelope present but with an empty message should
    # still fall back to something a human can act on.
    message = (envelope[1] if envelope else "") or (
        f"SupDesk API request failed with status {status}."
    )

    raise create_api_error(
        status=status,
        code=code,
        message=message,
        headers=headers,
        body=parsed if parsed is not None else text,
    )


def _safe_json(text: str) -> Any:
    try:
        return json.loads(text)
    except ValueError:
        return None


def _error_envelope(body: Any) -> Optional[tuple]:
    if not isinstance(body, dict):
        return None

    error = body.get("error")
    if not isinstance(error, dict):
        return None

    code = error.get("code")
    message = error.get("message")

    return (
        code if isinstance(code, str) else "",
        message if isinstance(message, str) else "",
    )


def _httpx_timeout(timeout: Optional[float]) -> httpx.Timeout:
    """Map this library's timeout convention onto httpx's.

    ``0`` and ``None`` both disable the timeout, matching the JavaScript client
    where ``0`` means "no deadline".
    """
    if timeout is None or timeout == 0:
        return httpx.Timeout(None)
    return httpx.Timeout(timeout)


def _translate(error: Exception, url: str, timeout: Optional[float]) -> Exception:
    """Map an httpx transport failure onto this library's exceptions.

    ``TimeoutException`` is checked first because httpx makes it a subclass of
    ``TransportError``, so the general branch would otherwise swallow it.
    """
    if isinstance(error, httpx.TimeoutException):
        return SupDeskTimeoutError(timeout if timeout is not None else 0)
    if isinstance(error, httpx.HTTPError):
        return SupDeskConnectionError(f"Request to {url} failed: {error}")
    return error


class _BaseHttpClient:
    """Configuration and URL assembly shared by both transports."""

    def __init__(
        self,
        *,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
        timeout: Optional[float] = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        retry_unsafe_methods: bool = False,
        default_headers: Optional[Mapping[str, str]] = None,
        rand: Optional[Callable[[], float]] = None,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url
        self.timeout = timeout
        self.max_retries = max_retries
        self.retry_unsafe_methods = retry_unsafe_methods
        self.default_headers: Dict[str, str] = dict(default_headers or {})
        self.rand = rand

    def _prepare(
        self,
        method: str,
        path: str,
        query: Optional[QueryParams],
        body: Any,
        headers: Optional[Mapping[str, str]],
    ) -> tuple:
        url = join_url(self.base_url, path) + build_query(query)
        content = None if body is None else serialize_body(body)
        request_headers = build_headers(
            api_key=self.api_key,
            default_headers=self.default_headers,
            per_call_headers=headers,
            has_body=content is not None,
        )
        return url, content, request_headers

    def _retry_after(self, error: BaseException) -> Optional[float]:
        if isinstance(error, SupDeskAPIError) and error.headers is not None:
            return parse_retry_after(header_value(error.headers, "retry-after"))
        return None


class HttpClient(_BaseHttpClient):
    """Synchronous transport, backed by :class:`httpx.Client`."""

    def __init__(
        self,
        *,
        http_client: Optional[httpx.Client] = None,
        sleep: Optional[Callable[[float], None]] = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self._owns_client = http_client is None
        self._client = http_client or httpx.Client(timeout=_httpx_timeout(self.timeout))
        self._sleep = sleep or time.sleep

    def request(
        self,
        method: str,
        path: str,
        *,
        query: Optional[QueryParams] = None,
        body: Any = None,
        headers: Optional[Mapping[str, str]] = None,
        timeout: Any = UNSET,
    ) -> Any:
        url, content, request_headers = self._prepare(method, path, query, body, headers)
        effective_timeout = self.timeout if isinstance(timeout, _Unset) else timeout
        attempt = 0

        while True:
            try:
                return self._attempt(method, url, content, request_headers, effective_timeout)
            except Exception as error:  # noqa: BLE001 — re-raised below unless retryable
                if not should_retry(
                    error=error,
                    method=method,
                    attempt=attempt,
                    max_retries=self.max_retries,
                    retry_unsafe_methods=self.retry_unsafe_methods,
                ):
                    raise

                self._sleep(
                    backoff_delay(
                        attempt=attempt,
                        retry_after=self._retry_after(error),
                        rand=self.rand,
                    )
                )
                attempt += 1

    def _attempt(
        self,
        method: str,
        url: str,
        content: Optional[bytes],
        headers: Mapping[str, str],
        timeout: Optional[float],
    ) -> Any:
        try:
            response = self._client.request(
                method,
                url,
                content=content,
                headers=dict(headers),
                timeout=_httpx_timeout(timeout),
            )
        except httpx.HTTPError as error:
            raise _translate(error, url, timeout) from error

        return parse_response(response.status_code, response.headers, response.text)

    def close(self) -> None:
        """Close the underlying connection pool, unless the caller supplied it."""
        if self._owns_client:
            self._client.close()

    def __enter__(self) -> HttpClient:
        return self

    def __exit__(self, *exc_info: Any) -> None:
        self.close()


class AsyncHttpClient(_BaseHttpClient):
    """Asynchronous transport, backed by :class:`httpx.AsyncClient`."""

    def __init__(
        self,
        *,
        http_client: Optional[httpx.AsyncClient] = None,
        sleep: Optional[Callable[[float], Any]] = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self._owns_client = http_client is None
        self._client = http_client or httpx.AsyncClient(timeout=_httpx_timeout(self.timeout))
        self._sleep = sleep or asyncio.sleep

    async def request(
        self,
        method: str,
        path: str,
        *,
        query: Optional[QueryParams] = None,
        body: Any = None,
        headers: Optional[Mapping[str, str]] = None,
        timeout: Any = UNSET,
    ) -> Any:
        url, content, request_headers = self._prepare(method, path, query, body, headers)
        effective_timeout = self.timeout if isinstance(timeout, _Unset) else timeout
        attempt = 0

        while True:
            try:
                return await self._attempt(
                    method, url, content, request_headers, effective_timeout
                )
            except Exception as error:  # noqa: BLE001 — re-raised below unless retryable
                if not should_retry(
                    error=error,
                    method=method,
                    attempt=attempt,
                    max_retries=self.max_retries,
                    retry_unsafe_methods=self.retry_unsafe_methods,
                ):
                    raise

                await self._sleep(
                    backoff_delay(
                        attempt=attempt,
                        retry_after=self._retry_after(error),
                        rand=self.rand,
                    )
                )
                attempt += 1

    async def _attempt(
        self,
        method: str,
        url: str,
        content: Optional[bytes],
        headers: Mapping[str, str],
        timeout: Optional[float],
    ) -> Any:
        try:
            response = await self._client.request(
                method,
                url,
                content=content,
                headers=dict(headers),
                timeout=_httpx_timeout(timeout),
            )
        except httpx.HTTPError as error:
            raise _translate(error, url, timeout) from error

        return parse_response(response.status_code, response.headers, response.text)

    async def aclose(self) -> None:
        """Close the underlying connection pool, unless the caller supplied it."""
        if self._owns_client:
            await self._client.aclose()

    async def __aenter__(self) -> AsyncHttpClient:
        return self

    async def __aexit__(self, *exc_info: Any) -> None:
        await self.aclose()
