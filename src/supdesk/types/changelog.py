"""Public changelog entries."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Literal, Optional

from .common import Locale, Model, NotRequired, PaginationParams, TypedDict

__all__ = [
    "ChangelogCreateParams",
    "ChangelogEntry",
    "ChangelogGetParams",
    "ChangelogListParams",
    "ChangelogStatus",
    "ChangelogUpdateParams",
]

ChangelogStatus = Literal["draft", "scheduled", "published"]


@dataclass(frozen=True)
class ChangelogEntry(Model):
    id: str = ""
    title: str = ""
    body: str = ""
    #: Free-form labels such as ``New``, ``Improved``, ``Fixed``.
    labels: List[str] = field(default_factory=list)
    #: ISO 8601 timestamp, or ``None`` while the entry is a draft.
    published_at: Optional[str] = None
    locale: str = ""
    #: Semver string.
    version: str = ""


class ChangelogListParams(PaginationParams, total=False):
    locale: Locale


class ChangelogGetParams(TypedDict, total=False):
    locale: Locale


class ChangelogCreateParams(TypedDict):
    title: str
    #: Markdown.
    body: NotRequired[str]
    labels: NotRequired[List[str]]
    #: Semver. Defaults to ``1.0.0``.
    version: NotRequired[str]
    #: Defaults to ``draft``.
    status: NotRequired[ChangelogStatus]
    #: Defaults to ``en``.
    locale: NotRequired[Locale]


class ChangelogUpdateParams(TypedDict, total=False):
    title: str
    body: str
    labels: List[str]
    version: str
    status: ChangelogStatus
    locale: Locale
