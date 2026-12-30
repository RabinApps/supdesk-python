"""Shared plumbing for resource classes.

Every SupDesk read wraps its payload in ``{"data": ...}`` and every list adds
``{"pagination": ...}``, so unwrapping, model construction and paging live here
rather than being repeated across every resource.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from .._http import UNSET, AsyncHttpClient, HttpClient
from .._query import QueryParams, prune
from ..pagination import AsyncPage, Page
from ..types.common import Model, NotRequired, TypedDict

__all__ = ["APIResource", "AsyncAPIResource", "RequestOptions"]

M = TypeVar("M", bound=Model)


class RequestOptions(TypedDict, total=False):
    """Per-call overrides, accepted by every resource method.

    ::

        client.articles.get("art_1", request_options={"timeout": 5.0})
    """

    #: Overrides the client-level timeout, in seconds. ``0`` or ``None`` disables it.
    timeout: NotRequired[float | None]
    #: Extra headers for this request only. ``authorization`` cannot be overridden.
    headers: NotRequired[Mapping[str, str]]
    #: Sent as ``Idempotency-Key`` (1-255 printable ASCII characters, no spaces).
    #: Only ``POST`` requests use it: for 24 hours a repeat with the same key
    #: returns the original response instead of writing again, so the client also
    #: retries the call on network errors and 5xx responses.
    idempotency_key: NotRequired[str]


def _unwrap(payload: Any) -> Any:
    """Pull the ``data`` member out of a SupDesk response envelope."""
    return payload.get("data") if isinstance(payload, dict) else None


def _call_kwargs(options: RequestOptions | None) -> dict[str, Any]:
    opts = options or {}
    return {
        "headers": opts.get("headers"),
        # An explicit `{"timeout": None}` means "no deadline for this call",
        # which `.get(..., UNSET)` preserves: only a missing key falls back to
        # the client default.
        "timeout": opts.get("timeout", UNSET),
        "idempotency_key": opts.get("idempotency_key"),
    }


class _Shared:
    """Parameter assembly common to both transports."""

    @staticmethod
    def _query(params: Mapping[str, Any]) -> QueryParams:
        return prune(params)

    @staticmethod
    def _body(params: Mapping[str, Any]) -> dict[str, Any]:
        return prune(params)


class APIResource(_Shared):
    """Base for the synchronous resources."""

    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def _get_model(
        self,
        model: type[M],
        method: str,
        path: str,
        *,
        query: QueryParams | None = None,
        body: Any = None,
        options: RequestOptions | None = None,
    ) -> M:
        payload = self._http.request(method, path, query=query, body=body, **_call_kwargs(options))
        return model.from_dict(_unwrap(payload))

    def _get_models(
        self,
        model: type[M],
        method: str,
        path: str,
        *,
        query: QueryParams | None = None,
        options: RequestOptions | None = None,
    ) -> list[M]:
        payload = self._http.request(method, path, query=query, **_call_kwargs(options))
        data = _unwrap(payload)
        return [model.from_dict(item) for item in (data if isinstance(data, list) else [])]

    def _get_envelope(
        self,
        model: type[M],
        method: str,
        path: str,
        *,
        query: QueryParams | None = None,
        options: RequestOptions | None = None,
    ) -> M:
        """Like :meth:`_get_model`, for lists whose cursor sits outside ``data``."""
        payload = self._http.request(method, path, query=query, **_call_kwargs(options))
        return model.from_dict(payload)

    def _no_content(
        self,
        method: str,
        path: str,
        *,
        body: Any = None,
        options: RequestOptions | None = None,
    ) -> None:
        self._http.request(method, path, body=body, **_call_kwargs(options))

    def _list_page(
        self,
        model: type[M],
        path: str,
        params: QueryParams | None = None,
        options: RequestOptions | None = None,
    ) -> Page[M]:
        call = _call_kwargs(options)

        def fetch(query: dict[str, Any]) -> Any:
            return self._http.request("GET", path, query=query, **call)

        start = dict(params or {})
        return Page(fetch(start), fetch, start, model.from_dict)


class AsyncAPIResource(_Shared):
    """Base for the asynchronous resources."""

    def __init__(self, http: AsyncHttpClient) -> None:
        self._http = http

    async def _get_model(
        self,
        model: type[M],
        method: str,
        path: str,
        *,
        query: QueryParams | None = None,
        body: Any = None,
        options: RequestOptions | None = None,
    ) -> M:
        payload = await self._http.request(
            method, path, query=query, body=body, **_call_kwargs(options)
        )
        return model.from_dict(_unwrap(payload))

    async def _get_models(
        self,
        model: type[M],
        method: str,
        path: str,
        *,
        query: QueryParams | None = None,
        options: RequestOptions | None = None,
    ) -> list[M]:
        payload = await self._http.request(method, path, query=query, **_call_kwargs(options))
        data = _unwrap(payload)
        return [model.from_dict(item) for item in (data if isinstance(data, list) else [])]

    async def _get_envelope(
        self,
        model: type[M],
        method: str,
        path: str,
        *,
        query: QueryParams | None = None,
        options: RequestOptions | None = None,
    ) -> M:
        """Like :meth:`_get_model`, for lists whose cursor sits outside ``data``."""
        payload = await self._http.request(method, path, query=query, **_call_kwargs(options))
        return model.from_dict(payload)

    async def _no_content(
        self,
        method: str,
        path: str,
        *,
        body: Any = None,
        options: RequestOptions | None = None,
    ) -> None:
        await self._http.request(method, path, body=body, **_call_kwargs(options))

    async def _list_page(
        self,
        model: type[M],
        path: str,
        params: QueryParams | None = None,
        options: RequestOptions | None = None,
    ) -> AsyncPage[M]:
        call = _call_kwargs(options)

        async def fetch(query: dict[str, Any]) -> Any:
            return await self._http.request("GET", path, query=query, **call)

        start = dict(params or {})
        return AsyncPage(await fetch(start), fetch, start, model.from_dict)
