"""Help center articles and categories."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from .common import Model, NotRequired, PaginationParams, TypedDict

__all__ = [
    "Article",
    "ArticleCategory",
    "ArticleCategoryCreateParams",
    "ArticleCategoryListParams",
    "ArticleCategoryUpdateParams",
    "ArticleCreateParams",
    "ArticleListParams",
    "ArticleSearchParams",
    "ArticleSearchResult",
    "ArticleStatus",
    "ArticleUpdateParams",
]

ArticleStatus = Literal["draft", "published", "archived"]


@dataclass(frozen=True)
class Article(Model):
    id: str = ""
    title: str = ""
    slug: str = ""
    #: Markdown.
    body: str = ""
    excerpt: str | None = ""
    #: One of :data:`ArticleStatus`.
    status: str = ""
    category_id: str | None = None
    #: ISO 8601 timestamp, or ``None`` while unpublished.
    published_at: str | None = None
    helpful_count: int = 0
    not_helpful_count: int = 0
    created_at: str | None = None
    updated_at: str | None = None


@dataclass(frozen=True)
class ArticleSearchResult(Model):
    """Search hits are a projection, not full articles."""

    id: str = ""
    title: str = ""
    slug: str = ""
    category_slug: str | None = None
    category_name: str | None = None
    #: Matching excerpt with the query term in context.
    snippet: str | None = ""
    #: Relevance score.
    rank: float = 0.0


@dataclass(frozen=True)
class ArticleCategory(Model):
    id: str = ""
    name: str = ""
    slug: str = ""
    description: str | None = ""
    sort_order: int = 0
    created_at: str | None = None


class ArticleListParams(PaginationParams, total=False):
    status: ArticleStatus
    category_id: str


class ArticleSearchParams(TypedDict):
    #: Search query. Required.
    q: str
    #: Defaults to 25, capped at 100 by the API.
    limit: NotRequired[int]


class ArticleCreateParams(TypedDict):
    #: Max 200 characters.
    title: str
    #: Markdown, max 50,000 characters.
    body: NotRequired[str]
    #: Max 300 characters.
    excerpt: NotRequired[str]
    #: Max 80 characters.
    slug: NotRequired[str]
    category_id: NotRequired[str]


class ArticleUpdateParams(TypedDict, total=False):
    title: str
    body: str
    excerpt: str
    slug: str
    category_id: str
    status: ArticleStatus


class ArticleCategoryListParams(PaginationParams, total=False):
    pass


class ArticleCategoryCreateParams(TypedDict):
    #: Max 80 characters.
    name: str
    #: Max 300 characters.
    description: NotRequired[str]
    #: Defaults to 0.
    sort_order: NotRequired[int]


class ArticleCategoryUpdateParams(TypedDict, total=False):
    name: str
    description: str
    sort_order: int
