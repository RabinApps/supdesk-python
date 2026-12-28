"""Beta programs and their testers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from .common import Model, NotRequired, PaginationParams, TypedDict

__all__ = [
    "BetaProgram",
    "BetaProgramCreateParams",
    "BetaProgramListParams",
    "BetaProgramStatus",
    "BetaProgramUpdateParams",
    "BetaTester",
    "BetaTesterCreateParams",
    "BetaTesterListParams",
    "BetaTesterStatus",
]

BetaProgramStatus = Literal["draft", "active", "closed"]
BetaTesterStatus = Literal["invited", "joined", "declined", "revoked"]


@dataclass(frozen=True)
class BetaProgram(Model):
    id: str = ""
    project_id: str = ""
    name: str = ""
    version: str | None = ""
    slug: str = ""
    summary: str | None = ""
    access_url: str | None = ""
    access_instructions: str | None = ""
    #: One of :data:`BetaProgramStatus`.
    status: str = ""
    allow_public_signup: bool = False
    #: ISO 8601 timestamp.
    feedback_deadline: str | None = None
    created_at: str | None = None


@dataclass(frozen=True)
class BetaTester(Model):
    id: str = ""
    beta_program_id: str = ""
    email: str = ""
    token: str = ""
    source: str = ""
    #: One of :data:`BetaTesterStatus`.
    status: str = ""
    end_user_id: str | None = None
    invited_at: str | None = None
    joined_at: str | None = None


class BetaProgramListParams(PaginationParams, total=False):
    status: BetaProgramStatus


class BetaProgramCreateParams(TypedDict):
    name: str
    version: NotRequired[str]
    summary: NotRequired[str]
    access_url: NotRequired[str]
    access_instructions: NotRequired[str]
    status: NotRequired[BetaProgramStatus]
    allow_public_signup: NotRequired[bool]
    #: ISO 8601 timestamp.
    feedback_deadline: NotRequired[str]


class BetaProgramUpdateParams(TypedDict, total=False):
    name: str
    version: str
    summary: str
    access_url: str
    access_instructions: str
    status: BetaProgramStatus
    allow_public_signup: bool
    feedback_deadline: str


class BetaTesterListParams(PaginationParams, total=False):
    status: BetaTesterStatus


class BetaTesterCreateParams(TypedDict):
    email: str
