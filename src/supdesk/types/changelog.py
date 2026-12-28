"""Public changelog entries."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

from .common import ChangelogLocale, Model, NotRequired, PaginationParams, TypedDict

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
    body: str | None = ""
    #: Free-form labels such as ``New``, ``Improved``, ``Fixed``.
    labels: list[str] = field(default_factory=list)
    #: ISO 8601 timestamp, or ``None`` while the entry is a draft.
    published_at: str | None = None
    locale: str = ""
    #: Semver string.
    version: str = ""


class ChangelogListParams(PaginationParams, total=False):
    locale: ChangelogLocale


class ChangelogGetParams(TypedDict, total=False):
    locale: ChangelogLocale


class ChangelogCreateParams(TypedDict):
    title: str
    #: Markdown.
    body: NotRequired[str]
    labels: NotRequired[list[str]]
    #: Semver. Defaults to one patch above your highest version.
    version: NotRequired[str]
    #: Defaults to ``draft``. Publishing emails your changelog subscribers.
    status: NotRequired[ChangelogStatus]
    #: Defaults to ``en``.
    locale: NotRequired[ChangelogLocale]


class ChangelogUpdateParams(TypedDict, total=False):
    title: str
    body: str
    labels: list[str]
    version: str
    status: ChangelogStatus
    locale: ChangelogLocale
