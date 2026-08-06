"""Help center article categories."""

from __future__ import annotations

from .._query import encode_path_segment
from ..pagination import AsyncPage, Page
from ..types.help_center import ArticleCategory
from ._base import APIResource, AsyncAPIResource, RequestOptions

__all__ = ["ArticleCategories", "AsyncArticleCategories"]


def _category_path(category_id: str) -> str:
    return f"/article-categories/{encode_path_segment(category_id)}"


class ArticleCategories(APIResource):
    """``/article-categories``"""

    def list(
        self,
        *,
        limit: int | None = None,
        offset: int | None = None,
        request_options: RequestOptions | None = None,
    ) -> Page[ArticleCategory]:
        """``GET /article-categories`` — iterating the result walks every page."""
        params = self._query({"limit": limit, "offset": offset})
        return self._list_page(ArticleCategory, "/article-categories", params, request_options)

    def get(
        self, category_id: str, *, request_options: RequestOptions | None = None
    ) -> ArticleCategory:
        """``GET /article-categories/{id}``"""
        return self._get_model(
            ArticleCategory, "GET", _category_path(category_id), options=request_options
        )

    def create(
        self,
        *,
        name: str,
        description: str | None = None,
        sort_order: int | None = None,
        request_options: RequestOptions | None = None,
    ) -> ArticleCategory:
        """``POST /article-categories`` — requires a paid plan."""
        payload = self._body({"name": name, "description": description, "sort_order": sort_order})
        return self._get_model(
            ArticleCategory, "POST", "/article-categories", body=payload, options=request_options
        )

    def update(
        self,
        category_id: str,
        *,
        name: str | None = None,
        description: str | None = None,
        sort_order: int | None = None,
        request_options: RequestOptions | None = None,
    ) -> ArticleCategory:
        """``PATCH /article-categories/{id}`` — requires a paid plan."""
        payload = self._body({"name": name, "description": description, "sort_order": sort_order})
        return self._get_model(
            ArticleCategory,
            "PATCH",
            _category_path(category_id),
            body=payload,
            options=request_options,
        )

    def delete(self, category_id: str, *, request_options: RequestOptions | None = None) -> None:
        """``DELETE /article-categories/{id}`` — requires a paid plan."""
        self._no_content("DELETE", _category_path(category_id), options=request_options)


class AsyncArticleCategories(AsyncAPIResource):
    """``/article-categories``"""

    async def list(
        self,
        *,
        limit: int | None = None,
        offset: int | None = None,
        request_options: RequestOptions | None = None,
    ) -> AsyncPage[ArticleCategory]:
        """``GET /article-categories`` — ``async for`` over the result walks every page."""
        params = self._query({"limit": limit, "offset": offset})
        return await self._list_page(
            ArticleCategory, "/article-categories", params, request_options
        )

    async def get(
        self, category_id: str, *, request_options: RequestOptions | None = None
    ) -> ArticleCategory:
        """``GET /article-categories/{id}``"""
        return await self._get_model(
            ArticleCategory, "GET", _category_path(category_id), options=request_options
        )

    async def create(
        self,
        *,
        name: str,
        description: str | None = None,
        sort_order: int | None = None,
        request_options: RequestOptions | None = None,
    ) -> ArticleCategory:
        """``POST /article-categories`` — requires a paid plan."""
        payload = self._body({"name": name, "description": description, "sort_order": sort_order})
        return await self._get_model(
            ArticleCategory,
            "POST",
            "/article-categories",
            body=payload,
            options=request_options,
        )

    async def update(
        self,
        category_id: str,
        *,
        name: str | None = None,
        description: str | None = None,
        sort_order: int | None = None,
        request_options: RequestOptions | None = None,
    ) -> ArticleCategory:
        """``PATCH /article-categories/{id}`` — requires a paid plan."""
        payload = self._body({"name": name, "description": description, "sort_order": sort_order})
        return await self._get_model(
            ArticleCategory,
            "PATCH",
            _category_path(category_id),
            body=payload,
            options=request_options,
        )

    async def delete(
        self, category_id: str, *, request_options: RequestOptions | None = None
    ) -> None:
        """``DELETE /article-categories/{id}`` — requires a paid plan."""
        await self._no_content("DELETE", _category_path(category_id), options=request_options)
