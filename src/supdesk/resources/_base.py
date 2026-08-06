"""Shared plumbing for resource classes.

Every SupDesk read wraps its payload in ``{"data": ...}`` and every list adds
``{"pagination": ...}``, so unwrapping, model construction and paging live here
rather than being repeated across nine resources.
"""

from __future__ import annotations

from typing import Any, Dict, List, Mapping, Optional, Type, TypeVar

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
    timeout: NotRequired[Optional[float]]
    #: Extra headers for this request only. ``authorization`` cannot be overridden.
    headers: NotRequired[Mapping[str, str]]


def _unwrap(payload: Any) -> Any:
    """Pull the ``data`` member out of a SupDesk response envelope."""
    return payload.get("data") if isinstance(payload, dict) else None


def _call_kwargs(options: Optional[RequestOptions]) -> Dict[str, Any]:
    opts = options or {}
    return {
        "headers": opts.get("headers"),
        # `in` rather than `.get`, so an explicit `{"timeout": None}` can mean
        # "no deadline for this call" instead of "use the client default".
        "timeout": opts["timeout"] if "timeout" in opts else UNSET,
    }


class _Shared:
    """Parameter assembly common to both transports."""

    @staticmethod
    def _query(params: Mapping[str, Any]) -> QueryParams:
        return prune(params)

    @staticmethod
    def _body(params: Mapping[str, Any]) -> Dict[str, Any]:
        return prune(params)


class APIResource(_Shared):
    """Base for the synchronous resources."""

    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def _get_model(
        self,
        model: Type[M],
        method: str,
        path: str,
        *,
        query: Optional[QueryParams] = None,
        body: Any = None,
        options: Optional[RequestOptions] = None,
    ) -> M:
        payload = self._http.request(
            method, path, query=query, body=body, **_call_kwargs(options)
        )
        return model.from_dict(_unwrap(payload))

    def _get_models(
        self,
        model: Type[M],
        method: str,
        path: str,
        *,
        query: Optional[QueryParams] = None,
        options: Optional[RequestOptions] = None,
    ) -> List[M]:
        payload = self._http.request(method, path, query=query, **_call_kwargs(options))
        data = _unwrap(payload)
        return [model.from_dict(item) for item in (data if isinstance(data, list) else [])]

    def _no_content(
        self,
        method: str,
        path: str,
        *,
        body: Any = None,
        options: Optional[RequestOptions] = None,
    ) -> None:
        self._http.request(method, path, body=body, **_call_kwargs(options))

    def _list_page(
        self,
        model: Type[M],
        path: str,
        params: Optional[QueryParams] = None,
        options: Optional[RequestOptions] = None,
    ) -> Page[M]:
        call = _call_kwargs(options)

        def fetch(query: Dict[str, Any]) -> Any:
            return self._http.request("GET", path, query=query, **call)

        start = dict(params or {})
        return Page(fetch(start), fetch, start, model.from_dict)


class AsyncAPIResource(_Shared):
    """Base for the asynchronous resources."""

    def __init__(self, http: AsyncHttpClient) -> None:
        self._http = http

    async def _get_model(
        self,
        model: Type[M],
        method: str,
        path: str,
        *,
        query: Optional[QueryParams] = None,
        body: Any = None,
        options: Optional[RequestOptions] = None,
    ) -> M:
        payload = await self._http.request(
            method, path, query=query, body=body, **_call_kwargs(options)
        )
        return model.from_dict(_unwrap(payload))

    async def _get_models(
        self,
        model: Type[M],
        method: str,
        path: str,
        *,
        query: Optional[QueryParams] = None,
        options: Optional[RequestOptions] = None,
    ) -> List[M]:
        payload = await self._http.request(method, path, query=query, **_call_kwargs(options))
        data = _unwrap(payload)
        return [model.from_dict(item) for item in (data if isinstance(data, list) else [])]

    async def _no_content(
        self,
        method: str,
        path: str,
        *,
        body: Any = None,
        options: Optional[RequestOptions] = None,
    ) -> None:
        await self._http.request(method, path, body=body, **_call_kwargs(options))

    async def _list_page(
        self,
        model: Type[M],
        path: str,
        params: Optional[QueryParams] = None,
        options: Optional[RequestOptions] = None,
    ) -> AsyncPage[M]:
        call = _call_kwargs(options)

        async def fetch(query: Dict[str, Any]) -> Any:
            return await self._http.request("GET", path, query=query, **call)

        start = dict(params or {})
        return AsyncPage(await fetch(start), fetch, start, model.from_dict)
