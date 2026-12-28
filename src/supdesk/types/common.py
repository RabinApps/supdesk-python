"""Shared literals, the response-model base, and the pagination params."""

from __future__ import annotations

import dataclasses
import sys
from typing import Any, ClassVar, Literal, TypeVar

if sys.version_info >= (3, 11):
    from typing import NotRequired, TypedDict
else:  # pragma: no cover - exercised on 3.9/3.10 in CI
    from typing_extensions import NotRequired, TypedDict

__all__ = [
    "ChangelogLocale",
    "DeviceContext",
    "DeviceParams",
    "Locale",
    "Model",
    "ModerationStatus",
    "NotRequired",
    "PaginationParams",
    "PostStatus",
    "PostUpdateParams",
    "TypedDict",
]

#: Locales SupDesk accepts for end-user notification emails and content.
Locale = Literal["en", "ar", "de", "es", "fr", "he", "hi", "it", "ja", "ru", "zh"]

#: Languages a changelog entry can be written in. Wider than :data:`Locale`, which
#: covers the languages SupDesk sends notification emails in.
ChangelogLocale = Literal[
    "en",
    "ar",
    "cs",
    "da",
    "de",
    "es",
    "fi",
    "fr",
    "he",
    "hi",
    "id",
    "it",
    "ja",
    "ko",
    "nl",
    "no",
    "pl",
    "pt",
    "ru",
    "sv",
    "th",
    "tr",
    "uk",
    "vi",
    "zh",
    "zh-TW",
]

#: Shared workflow status across submissions and feedback.
PostStatus = Literal["backlog", "open", "planned", "in_progress", "done"]

#: Where a post sits in spam moderation.
#:
#: Every post created through the API runs the same spam assessment as a portal
#: submission. A held post triggers no notifications and waits in Spam &
#: moderation in the console for a team member to review.
ModerationStatus = Literal["published", "pending", "spam"]

M = TypeVar("M", bound="Model")


class Model:
    """Base for response models: builds one from a payload, tolerating drift.

    Unknown keys are ignored rather than raising, and missing keys fall back to
    the field's declared default. That is the Python answer to the JavaScript
    client's ``Open<T>`` pattern: a status or field added server-side is a
    runtime detail, not a crash in a pinned SDK version.

    The untouched payload is always available as :attr:`raw`, so nothing the API
    sends is ever lost — reach for it when you need a field this version of the
    SDK does not model yet.
    """

    #: The untouched response payload. Class-level fallback for hand-built
    #: instances; :meth:`from_dict` gives each instance its own.
    raw: ClassVar[dict[str, Any]] = {}

    @classmethod
    def from_dict(cls: type[M], payload: Any) -> M:
        data = payload if isinstance(payload, dict) else {}
        names = {field.name for field in dataclasses.fields(cls)}  # type: ignore[arg-type]

        instance = cls(**{key: value for key, value in data.items() if key in names})
        object.__setattr__(instance, "raw", dict(data))
        return instance


class DeviceParams(TypedDict, total=False):
    """Device details of the end user a post is about. Up to 64 characters each."""

    os: str
    osVersion: str
    model: str
    browser: str
    appVersion: str


class DeviceContext(TypedDict, total=False):
    """Device details stored with a post, in the API's own spelling."""

    #: ``web`` or ``api``.
    source: str
    os: str | None
    osVersion: str | None
    model: str | None
    browser: str | None
    appVersion: str | None


class PostUpdateParams(TypedDict, total=False):
    """Fields a submission or feedback post can change. Send at least one."""

    status: PostStatus
    #: Max 200 characters.
    title: str
    #: ``""`` clears it.
    body: str
    #: Hides the post from your public portal.
    is_private: bool


class PaginationParams(TypedDict, total=False):
    """The ``limit``/``offset`` parameters shared by every list endpoint."""

    limit: int
    offset: int
