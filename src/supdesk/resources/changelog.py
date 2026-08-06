"""Public changelog entries."""

from __future__ import annotations

from typing import List, Optional

from .._query import encode_path_segment
from ..pagination import AsyncPage, Page
from ..types.changelog import ChangelogEntry, ChangelogStatus
from ..types.common import Locale
from ._base import APIResource, AsyncAPIResource, RequestOptions

__all__ = ["AsyncChangelog", "Changelog"]


class Changelog(APIResource):
    """``/changelog``"""

    def list(
        self,
        *,
        locale: Optional[Locale] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
        request_options: Optional[RequestOptions] = None,
    ) -> Page[ChangelogEntry]:
        """``GET /changelog`` — iterating the result walks every page."""
        params = self._query({"locale": locale, "limit": limit, "offset": offset})
        return self._list_page(ChangelogEntry, "/changelog", params, request_options)

    def get(
        self,
        entry_id: str,
        *,
        locale: Optional[Locale] = None,
        request_options: Optional[RequestOptions] = None,
    ) -> ChangelogEntry:
        """``GET /changelog/{id}``"""
        return self._get_model(
            ChangelogEntry,
            "GET",
            f"/changelog/{encode_path_segment(entry_id)}",
            query=self._query({"locale": locale}),
            options=request_options,
        )

    def create(
        self,
        *,
        title: str,
        body: Optional[str] = None,
        labels: Optional[List[str]] = None,
        version: Optional[str] = None,
        status: Optional[ChangelogStatus] = None,
        locale: Optional[Locale] = None,
        request_options: Optional[RequestOptions] = None,
    ) -> ChangelogEntry:
        """``POST /changelog`` — requires a paid plan."""
        payload = self._body(
            {
                "title": title,
                "body": body,
                "labels": labels,
                "version": version,
                "status": status,
                "locale": locale,
            }
        )
        return self._get_model(
            ChangelogEntry, "POST", "/changelog", body=payload, options=request_options
        )

    def update(
        self,
        entry_id: str,
        *,
        title: Optional[str] = None,
        body: Optional[str] = None,
        labels: Optional[List[str]] = None,
        version: Optional[str] = None,
        status: Optional[ChangelogStatus] = None,
        locale: Optional[Locale] = None,
        request_options: Optional[RequestOptions] = None,
    ) -> ChangelogEntry:
        """``PATCH /changelog/{id}`` — requires a paid plan."""
        payload = self._body(
            {
                "title": title,
                "body": body,
                "labels": labels,
                "version": version,
                "status": status,
                "locale": locale,
            }
        )
        return self._get_model(
            ChangelogEntry,
            "PATCH",
            f"/changelog/{encode_path_segment(entry_id)}",
            body=payload,
            options=request_options,
        )

    def delete(self, entry_id: str, *, request_options: Optional[RequestOptions] = None) -> None:
        """``DELETE /changelog/{id}`` — requires a paid plan."""
        self._no_content(
            "DELETE",
            f"/changelog/{encode_path_segment(entry_id)}",
            options=request_options,
        )


class AsyncChangelog(AsyncAPIResource):
    """``/changelog``"""

    async def list(
        self,
        *,
        locale: Optional[Locale] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
        request_options: Optional[RequestOptions] = None,
    ) -> AsyncPage[ChangelogEntry]:
        """``GET /changelog`` — ``async for`` over the result walks every page."""
        params = self._query({"locale": locale, "limit": limit, "offset": offset})
        return await self._list_page(ChangelogEntry, "/changelog", params, request_options)

    async def get(
        self,
        entry_id: str,
        *,
        locale: Optional[Locale] = None,
        request_options: Optional[RequestOptions] = None,
    ) -> ChangelogEntry:
        """``GET /changelog/{id}``"""
        return await self._get_model(
            ChangelogEntry,
            "GET",
            f"/changelog/{encode_path_segment(entry_id)}",
            query=self._query({"locale": locale}),
            options=request_options,
        )

    async def create(
        self,
        *,
        title: str,
        body: Optional[str] = None,
        labels: Optional[List[str]] = None,
        version: Optional[str] = None,
        status: Optional[ChangelogStatus] = None,
        locale: Optional[Locale] = None,
        request_options: Optional[RequestOptions] = None,
    ) -> ChangelogEntry:
        """``POST /changelog`` — requires a paid plan."""
        payload = self._body(
            {
                "title": title,
                "body": body,
                "labels": labels,
                "version": version,
                "status": status,
                "locale": locale,
            }
        )
        return await self._get_model(
            ChangelogEntry, "POST", "/changelog", body=payload, options=request_options
        )

    async def update(
        self,
        entry_id: str,
        *,
        title: Optional[str] = None,
        body: Optional[str] = None,
        labels: Optional[List[str]] = None,
        version: Optional[str] = None,
        status: Optional[ChangelogStatus] = None,
        locale: Optional[Locale] = None,
        request_options: Optional[RequestOptions] = None,
    ) -> ChangelogEntry:
        """``PATCH /changelog/{id}`` — requires a paid plan."""
        payload = self._body(
            {
                "title": title,
                "body": body,
                "labels": labels,
                "version": version,
                "status": status,
                "locale": locale,
            }
        )
        return await self._get_model(
            ChangelogEntry,
            "PATCH",
            f"/changelog/{encode_path_segment(entry_id)}",
            body=payload,
            options=request_options,
        )

    async def delete(
        self, entry_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> None:
        """``DELETE /changelog/{id}`` — requires a paid plan."""
        await self._no_content(
            "DELETE",
            f"/changelog/{encode_path_segment(entry_id)}",
            options=request_options,
        )
