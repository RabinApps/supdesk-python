"""Help center articles."""

from __future__ import annotations

import builtins

from .._query import encode_path_segment
from ..pagination import AsyncPage, Page
from ..types.help_center import (
    Article,
    ArticleSearchResult,
    ArticleStatus,
)
from ._base import APIResource, AsyncAPIResource, RequestOptions

__all__ = ["Articles", "AsyncArticles"]


def _article_path(article_id: str) -> str:
    return f"/articles/{encode_path_segment(article_id)}"


class Articles(APIResource):
    """``/articles``"""

    def list(
        self,
        *,
        status: ArticleStatus | None = None,
        category_id: str | None = None,
        limit: int | None = None,
        offset: int | None = None,
        request_options: RequestOptions | None = None,
    ) -> Page[Article]:
        """``GET /articles`` — iterating the result walks every page."""
        params = self._query(
            {"status": status, "category_id": category_id, "limit": limit, "offset": offset}
        )
        return self._list_page(Article, "/articles", params, request_options)

    def search(
        self,
        *,
        q: str,
        limit: int | None = None,
        request_options: RequestOptions | None = None,
    ) -> builtins.list[ArticleSearchResult]:
        """``GET /articles/search`` — a plain ranked list, not a page.

        Unlike every other read, the search endpoint returns its results
        without a pagination envelope, so it returns ``list[...]`` directly.
        """
        params = self._query({"q": q, "limit": limit})
        return self._get_models(
            ArticleSearchResult, "GET", "/articles/search", query=params, options=request_options
        )

    def get(self, article_id: str, *, request_options: RequestOptions | None = None) -> Article:
        """``GET /articles/{id}``"""
        return self._get_model(Article, "GET", _article_path(article_id), options=request_options)

    def create(
        self,
        *,
        title: str,
        body: str | None = None,
        excerpt: str | None = None,
        slug: str | None = None,
        category_id: str | None = None,
        request_options: RequestOptions | None = None,
    ) -> Article:
        """``POST /articles`` — requires a paid plan."""
        payload = self._body(
            {
                "title": title,
                "body": body,
                "excerpt": excerpt,
                "slug": slug,
                "category_id": category_id,
            }
        )
        return self._get_model(Article, "POST", "/articles", body=payload, options=request_options)

    def update(
        self,
        article_id: str,
        *,
        title: str | None = None,
        body: str | None = None,
        excerpt: str | None = None,
        slug: str | None = None,
        category_id: str | None = None,
        status: ArticleStatus | None = None,
        request_options: RequestOptions | None = None,
    ) -> Article:
        """``PATCH /articles/{id}`` — requires a paid plan."""
        payload = self._body(
            {
                "title": title,
                "body": body,
                "excerpt": excerpt,
                "slug": slug,
                "category_id": category_id,
                "status": status,
            }
        )
        return self._get_model(
            Article,
            "PATCH",
            _article_path(article_id),
            body=payload,
            options=request_options,
        )

    def delete(self, article_id: str, *, request_options: RequestOptions | None = None) -> None:
        """``DELETE /articles/{id}`` — requires a paid plan."""
        self._no_content("DELETE", _article_path(article_id), options=request_options)


class AsyncArticles(AsyncAPIResource):
    """``/articles``"""

    async def list(
        self,
        *,
        status: ArticleStatus | None = None,
        category_id: str | None = None,
        limit: int | None = None,
        offset: int | None = None,
        request_options: RequestOptions | None = None,
    ) -> AsyncPage[Article]:
        """``GET /articles`` — ``async for`` over the result walks every page."""
        params = self._query(
            {"status": status, "category_id": category_id, "limit": limit, "offset": offset}
        )
        return await self._list_page(Article, "/articles", params, request_options)

    async def search(
        self,
        *,
        q: str,
        limit: int | None = None,
        request_options: RequestOptions | None = None,
    ) -> builtins.list[ArticleSearchResult]:
        """``GET /articles/search`` — a plain ranked list, not a page."""
        params = self._query({"q": q, "limit": limit})
        return await self._get_models(
            ArticleSearchResult, "GET", "/articles/search", query=params, options=request_options
        )

    async def get(
        self, article_id: str, *, request_options: RequestOptions | None = None
    ) -> Article:
        """``GET /articles/{id}``"""
        return await self._get_model(
            Article, "GET", _article_path(article_id), options=request_options
        )

    async def create(
        self,
        *,
        title: str,
        body: str | None = None,
        excerpt: str | None = None,
        slug: str | None = None,
        category_id: str | None = None,
        request_options: RequestOptions | None = None,
    ) -> Article:
        """``POST /articles`` — requires a paid plan."""
        payload = self._body(
            {
                "title": title,
                "body": body,
                "excerpt": excerpt,
                "slug": slug,
                "category_id": category_id,
            }
        )
        return await self._get_model(
            Article, "POST", "/articles", body=payload, options=request_options
        )

    async def update(
        self,
        article_id: str,
        *,
        title: str | None = None,
        body: str | None = None,
        excerpt: str | None = None,
        slug: str | None = None,
        category_id: str | None = None,
        status: ArticleStatus | None = None,
        request_options: RequestOptions | None = None,
    ) -> Article:
        """``PATCH /articles/{id}`` — requires a paid plan."""
        payload = self._body(
            {
                "title": title,
                "body": body,
                "excerpt": excerpt,
                "slug": slug,
                "category_id": category_id,
                "status": status,
            }
        )
        return await self._get_model(
            Article,
            "PATCH",
            _article_path(article_id),
            body=payload,
            options=request_options,
        )

    async def delete(
        self, article_id: str, *, request_options: RequestOptions | None = None
    ) -> None:
        """``DELETE /articles/{id}`` — requires a paid plan."""
        await self._no_content("DELETE", _article_path(article_id), options=request_options)
