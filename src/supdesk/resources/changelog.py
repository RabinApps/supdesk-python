"""Public changelog entries."""

from __future__ import annotations

import builtins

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
        locale: Locale | None = None,
        limit: int | None = None,
        offset: int | None = None,
        request_options: RequestOptions | None = None,
    ) -> Page[ChangelogEntry]:
        """``GET /changelog`` — iterating the result walks every page."""
        params = self._query({"locale": locale, "limit": limit, "offset": offset})
        return self._list_page(ChangelogEntry, "/changelog", params, request_options)

    def get(
        self,
        entry_id: str,
        *,
        locale: Locale | None = None,
        request_options: RequestOptions | None = None,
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
        body: str | None = None,
        labels: builtins.list[str] | None = None,
        version: str | None = None,
        status: ChangelogStatus | None = None,
        locale: Locale | None = None,
        request_options: RequestOptions | None = None,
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
        title: str | None = None,
        body: str | None = None,
        labels: builtins.list[str] | None = None,
        version: str | None = None,
        status: ChangelogStatus | None = None,
        locale: Locale | None = None,
        request_options: RequestOptions | None = None,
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

    def delete(self, entry_id: str, *, request_options: RequestOptions | None = None) -> None:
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
        locale: Locale | None = None,
        limit: int | None = None,
        offset: int | None = None,
        request_options: RequestOptions | None = None,
    ) -> AsyncPage[ChangelogEntry]:
        """``GET /changelog`` — ``async for`` over the result walks every page."""
        params = self._query({"locale": locale, "limit": limit, "offset": offset})
        return await self._list_page(ChangelogEntry, "/changelog", params, request_options)

    async def get(
        self,
        entry_id: str,
        *,
        locale: Locale | None = None,
        request_options: RequestOptions | None = None,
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
        body: str | None = None,
        labels: builtins.list[str] | None = None,
        version: str | None = None,
        status: ChangelogStatus | None = None,
        locale: Locale | None = None,
        request_options: RequestOptions | None = None,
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
        title: str | None = None,
        body: str | None = None,
        labels: builtins.list[str] | None = None,
        version: str | None = None,
        status: ChangelogStatus | None = None,
        locale: Locale | None = None,
        request_options: RequestOptions | None = None,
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

    async def delete(self, entry_id: str, *, request_options: RequestOptions | None = None) -> None:
        """``DELETE /changelog/{id}`` — requires a paid plan."""
        await self._no_content(
            "DELETE",
            f"/changelog/{encode_path_segment(entry_id)}",
            options=request_options,
        )
