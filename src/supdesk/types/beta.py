"""Beta programs and their testers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .common import Model, NotRequired, PaginationParams, TypedDict

__all__ = [
    "BetaProgram",
    "BetaProgramCreateParams",
    "BetaProgramListParams",
    "BetaProgramUpdateParams",
    "BetaTester",
    "BetaTesterCreateParams",
    "BetaTesterListParams",
]


@dataclass(frozen=True)
class BetaProgram(Model):
    id: str = ""
    project_id: str = ""
    name: str = ""
    version: str = ""
    slug: str = ""
    summary: str = ""
    access_url: str = ""
    access_instructions: str = ""
    status: str = ""
    allow_public_signup: bool = False
    #: ISO 8601 timestamp.
    feedback_deadline: Optional[str] = None
    created_at: Optional[str] = None


@dataclass(frozen=True)
class BetaTester(Model):
    id: str = ""
    beta_program_id: str = ""
    email: str = ""
    token: str = ""
    source: str = ""
    #: ``invited`` or ``joined``.
    status: str = ""
    end_user_id: Optional[str] = None
    invited_at: Optional[str] = None
    joined_at: Optional[str] = None


class BetaProgramListParams(PaginationParams, total=False):
    status: str


class BetaProgramCreateParams(TypedDict):
    name: str
    version: NotRequired[str]
    summary: NotRequired[str]
    access_url: NotRequired[str]
    access_instructions: NotRequired[str]
    status: NotRequired[str]
    allow_public_signup: NotRequired[bool]
    #: ISO 8601 timestamp.
    feedback_deadline: NotRequired[str]


class BetaProgramUpdateParams(TypedDict, total=False):
    name: str
    version: str
    summary: str
    access_url: str
    access_instructions: str
    status: str
    allow_public_signup: bool
    feedback_deadline: str


class BetaTesterListParams(PaginationParams, total=False):
    status: str


class BetaTesterCreateParams(TypedDict):
    email: str
