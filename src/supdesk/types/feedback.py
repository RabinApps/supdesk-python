"""General product feedback, separate from bug/feature submissions."""

from __future__ import annotations

from dataclasses import dataclass

from .common import (
    DeviceContext,
    DeviceParams,
    Locale,
    Model,
    NotRequired,
    PaginationParams,
    PostStatus,
    TypedDict,
)

__all__ = ["Feedback", "FeedbackCreateParams", "FeedbackListParams"]


@dataclass(frozen=True)
class Feedback(Model):
    id: str = ""
    type: str = ""
    title: str = ""
    body: str | None = ""
    #: One of :data:`~supdesk.types.common.PostStatus`.
    status: str = ""
    #: Private posts are visible in the console but not on the public board.
    is_private: bool = False
    #: One of :data:`~supdesk.types.common.ModerationStatus`.
    moderation_status: str = ""
    #: ISO 8601 timestamp.
    created_at: str | None = None
    #: What you sent as ``device``, then what the User-Agent revealed.
    device_context: DeviceContext | None = None


class FeedbackListParams(PaginationParams, total=False):
    status: PostStatus


class FeedbackCreateParams(TypedDict):
    title: str
    #: End-user email address.
    email: str
    body: NotRequired[str]
    name: NotRequired[str]
    locale: NotRequired[Locale]
    device: NotRequired[DeviceParams]
