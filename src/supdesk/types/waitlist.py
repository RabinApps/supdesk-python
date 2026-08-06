"""Waitlist signups."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Optional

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
    position: Optional[int] = None
    referral_count: int = 0
    referral_code: str = ""
    token: str = ""
    source: str = ""
    #: ISO 8601 timestamp.
    created_at: Optional[str] = None
    invited_at: Optional[str] = None
    joined_at: Optional[str] = None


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
