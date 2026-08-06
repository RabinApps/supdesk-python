"""Waitlist signups."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from .common import Model, NotRequired, PaginationParams, TypedDict

__all__ = [
    "WaitlistCreateParams",
    "WaitlistListParams",
    "WaitlistSignup",
    "WaitlistStatus",
    "WaitlistUpdateParams",
]

WaitlistStatus = Literal["waiting", "invited", "joined"]


@dataclass(frozen=True)
class WaitlistSignup(Model):
    id: str = ""
    email: str = ""
    #: One of :data:`WaitlistStatus`.
    status: str = ""
    #: Queue position, or ``None`` once the signup leaves the queue.
    position: int | None = None
    referral_count: int = 0
    referral_code: str = ""
    token: str = ""
    source: str = ""
    #: ISO 8601 timestamp.
    created_at: str | None = None
    invited_at: str | None = None
    joined_at: str | None = None


class WaitlistListParams(PaginationParams, total=False):
    #: Filters by email substring.
    search: str
    status: WaitlistStatus


class WaitlistCreateParams(TypedDict):
    email: str
    #: Referral code taken from a share link.
    referral_code: NotRequired[str]


class WaitlistUpdateParams(TypedDict):
    status: WaitlistStatus
