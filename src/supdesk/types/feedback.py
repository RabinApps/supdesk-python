"""General product feedback, separate from bug/feature submissions."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .common import Locale, Model, NotRequired, PaginationParams, PostStatus, TypedDict

__all__ = ["Feedback", "FeedbackCreateParams", "FeedbackListParams"]


@dataclass(frozen=True)
class Feedback(Model):
    id: str = ""
    type: str = ""
    title: str = ""
    body: str = ""
    #: One of :data:`~supdesk.types.common.PostStatus`.
    status: str = ""
    #: ISO 8601 timestamp.
    created_at: Optional[str] = None


class FeedbackListParams(PaginationParams, total=False):
    status: PostStatus


class FeedbackCreateParams(TypedDict):
    title: str
    #: End-user email address.
    email: str
    body: NotRequired[str]
    name: NotRequired[str]
    locale: NotRequired[Locale]
