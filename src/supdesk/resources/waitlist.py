"""Waitlist signups. Signups are the only sub-resource, so the methods sit flat."""

from __future__ import annotations

from typing import Optional

from .._query import encode_path_segment
from ..pagination import AsyncPage, Page
from ..types.waitlist import WaitlistSignup, WaitlistStatus
from ._base import APIResource, AsyncAPIResource, RequestOptions

__all__ = ["AsyncWaitlist", "Waitlist"]

_PATH = "/waitlist/signups"


def _signup_path(signup_id: str) -> str:
    return f"{_PATH}/{encode_path_segment(signup_id)}"


class Waitlist(APIResource):
    """``/waitlist/signups``"""

    def list(
        self,
        *,
        search: Optional[str] = None,
        status: Optional[WaitlistStatus] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
        request_options: Optional[RequestOptions] = None,
    ) -> Page[WaitlistSignup]:
        """``GET /waitlist/signups`` — note the API's default page size is 25 here, not 20."""
        params = self._query(
            {"search": search, "status": status, "limit": limit, "offset": offset}
        )
        return self._list_page(WaitlistSignup, _PATH, params, request_options)

    def get(
        self, signup_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> WaitlistSignup:
        """``GET /waitlist/signups/{id}``"""
        return self._get_model(
            WaitlistSignup, "GET", _signup_path(signup_id), options=request_options
        )

    def create(
        self,
        *,
        email: str,
        referral_code: Optional[str] = None,
        request_options: Optional[RequestOptions] = None,
    ) -> WaitlistSignup:
        """``POST /waitlist/signups`` — requires a paid plan."""
        payload = self._body({"email": email, "referral_code": referral_code})
        return self._get_model(
            WaitlistSignup, "POST", _PATH, body=payload, options=request_options
        )

    def update(
        self,
        signup_id: str,
        *,
        status: WaitlistStatus,
        request_options: Optional[RequestOptions] = None,
    ) -> WaitlistSignup:
        """``PATCH /waitlist/signups/{id}`` — moves a signup between waiting/invited/joined."""
        return self._get_model(
            WaitlistSignup,
            "PATCH",
            _signup_path(signup_id),
            body={"status": status},
            options=request_options,
        )

    def delete(self, signup_id: str, *, request_options: Optional[RequestOptions] = None) -> None:
        """``DELETE /waitlist/signups/{id}`` — requires a paid plan."""
        self._no_content("DELETE", _signup_path(signup_id), options=request_options)


class AsyncWaitlist(AsyncAPIResource):
    """``/waitlist/signups``"""

    async def list(
        self,
        *,
        search: Optional[str] = None,
        status: Optional[WaitlistStatus] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
        request_options: Optional[RequestOptions] = None,
    ) -> AsyncPage[WaitlistSignup]:
        """``GET /waitlist/signups`` — note the API's default page size is 25 here, not 20."""
        params = self._query(
            {"search": search, "status": status, "limit": limit, "offset": offset}
        )
        return await self._list_page(WaitlistSignup, _PATH, params, request_options)

    async def get(
        self, signup_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> WaitlistSignup:
        """``GET /waitlist/signups/{id}``"""
        return await self._get_model(
            WaitlistSignup, "GET", _signup_path(signup_id), options=request_options
        )

    async def create(
        self,
        *,
        email: str,
        referral_code: Optional[str] = None,
        request_options: Optional[RequestOptions] = None,
    ) -> WaitlistSignup:
        """``POST /waitlist/signups`` — requires a paid plan."""
        payload = self._body({"email": email, "referral_code": referral_code})
        return await self._get_model(
            WaitlistSignup, "POST", _PATH, body=payload, options=request_options
        )

    async def update(
        self,
        signup_id: str,
        *,
        status: WaitlistStatus,
        request_options: Optional[RequestOptions] = None,
    ) -> WaitlistSignup:
        """``PATCH /waitlist/signups/{id}`` — moves a signup between waiting/invited/joined."""
        return await self._get_model(
            WaitlistSignup,
            "PATCH",
            _signup_path(signup_id),
            body={"status": status},
            options=request_options,
        )

    async def delete(
        self, signup_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> None:
        """``DELETE /waitlist/signups/{id}`` — requires a paid plan."""
        await self._no_content("DELETE", _signup_path(signup_id), options=request_options)
