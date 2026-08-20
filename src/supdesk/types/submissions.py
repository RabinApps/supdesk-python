"""Bug reports and feature requests."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from .common import Locale, Model, NotRequired, PaginationParams, PostStatus, TypedDict

__all__ = [
    "Submission",
    "SubmissionCreateParams",
    "SubmissionListParams",
    "SubmissionType",
]

SubmissionType = Literal["bug", "feature"]


@dataclass(frozen=True)
class Submission(Model):
    id: str = ""
    #: ``bug`` or ``feature``, but typed loosely — see :class:`Model`.
    type: str = ""
    title: str = ""
    body: str = ""
    #: One of :data:`~supdesk.types.common.PostStatus`.
    status: str = ""
    #: Private posts are visible in the console but not on the public board.
    is_private: bool = False
    #: One of :data:`~supdesk.types.common.ModerationStatus`.
    moderation_status: str = ""
    #: ISO 8601 timestamp.
    created_at: str | None = None


class SubmissionListParams(PaginationParams, total=False):
    status: PostStatus
    type: SubmissionType


class SubmissionCreateParams(TypedDict):
    type: SubmissionType
    title: str
    #: End-user email address.
    email: str
    body: NotRequired[str]
    #: Display name for the end user.
    name: NotRequired[str]
    #: Language for notification emails. Defaults to ``en``.
    locale: NotRequired[Locale]
