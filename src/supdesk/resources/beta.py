"""Beta programs and the testers enrolled in them."""

from __future__ import annotations

from typing import Optional

from .._http import AsyncHttpClient, HttpClient
from .._query import encode_path_segment
from ..pagination import AsyncPage, Page
from ..types.beta import BetaProgram, BetaTester
from ._base import APIResource, AsyncAPIResource, RequestOptions

__all__ = [
    "AsyncBeta",
    "AsyncBetaPrograms",
    "AsyncBetaTesters",
    "Beta",
    "BetaPrograms",
    "BetaTesters",
]

_PROGRAMS = "/beta/programs"


def _program_path(program_id: str) -> str:
    return f"{_PROGRAMS}/{encode_path_segment(program_id)}"


def _testers_path(program_id: str) -> str:
    return f"{_program_path(program_id)}/testers"


class BetaPrograms(APIResource):
    """``/beta/programs``"""

    def list(
        self,
        *,
        status: Optional[str] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
        request_options: Optional[RequestOptions] = None,
    ) -> Page[BetaProgram]:
        """``GET /beta/programs`` — iterating the result walks every page."""
        params = self._query({"status": status, "limit": limit, "offset": offset})
        return self._list_page(BetaProgram, _PROGRAMS, params, request_options)

    def get(
        self, program_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> BetaProgram:
        """``GET /beta/programs/{id}``"""
        return self._get_model(
            BetaProgram, "GET", _program_path(program_id), options=request_options
        )

    def create(
        self,
        *,
        name: str,
        version: Optional[str] = None,
        summary: Optional[str] = None,
        access_url: Optional[str] = None,
        access_instructions: Optional[str] = None,
        status: Optional[str] = None,
        allow_public_signup: Optional[bool] = None,
        feedback_deadline: Optional[str] = None,
        request_options: Optional[RequestOptions] = None,
    ) -> BetaProgram:
        """``POST /beta/programs`` — requires a paid plan."""
        payload = self._body(
            {
                "name": name,
                "version": version,
                "summary": summary,
                "access_url": access_url,
                "access_instructions": access_instructions,
                "status": status,
                "allow_public_signup": allow_public_signup,
                "feedback_deadline": feedback_deadline,
            }
        )
        return self._get_model(
            BetaProgram, "POST", _PROGRAMS, body=payload, options=request_options
        )

    def update(
        self,
        program_id: str,
        *,
        name: Optional[str] = None,
        version: Optional[str] = None,
        summary: Optional[str] = None,
        access_url: Optional[str] = None,
        access_instructions: Optional[str] = None,
        status: Optional[str] = None,
        allow_public_signup: Optional[bool] = None,
        feedback_deadline: Optional[str] = None,
        request_options: Optional[RequestOptions] = None,
    ) -> BetaProgram:
        """``PATCH /beta/programs/{id}`` — requires a paid plan."""
        payload = self._body(
            {
                "name": name,
                "version": version,
                "summary": summary,
                "access_url": access_url,
                "access_instructions": access_instructions,
                "status": status,
                "allow_public_signup": allow_public_signup,
                "feedback_deadline": feedback_deadline,
            }
        )
        return self._get_model(
            BetaProgram,
            "PATCH",
            _program_path(program_id),
            body=payload,
            options=request_options,
        )

    def delete(self, program_id: str, *, request_options: Optional[RequestOptions] = None) -> None:
        """``DELETE /beta/programs/{id}`` — requires a paid plan."""
        self._no_content("DELETE", _program_path(program_id), options=request_options)


class BetaTesters(APIResource):
    """``/beta/programs/{program_id}/testers``

    Testers are nested under a program, so every method takes the program id
    first. There is no documented update endpoint for testers.
    """

    def list(
        self,
        program_id: str,
        *,
        status: Optional[str] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
        request_options: Optional[RequestOptions] = None,
    ) -> Page[BetaTester]:
        """``GET /beta/programs/{program_id}/testers``"""
        params = self._query({"status": status, "limit": limit, "offset": offset})
        return self._list_page(BetaTester, _testers_path(program_id), params, request_options)

    def get(
        self, program_id: str, tester_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> BetaTester:
        """``GET /beta/programs/{program_id}/testers/{id}``"""
        return self._get_model(
            BetaTester,
            "GET",
            f"{_testers_path(program_id)}/{encode_path_segment(tester_id)}",
            options=request_options,
        )

    def create(
        self,
        program_id: str,
        *,
        email: str,
        request_options: Optional[RequestOptions] = None,
    ) -> BetaTester:
        """``POST /beta/programs/{program_id}/testers`` — requires a paid plan."""
        return self._get_model(
            BetaTester,
            "POST",
            _testers_path(program_id),
            body={"email": email},
            options=request_options,
        )

    def delete(
        self, program_id: str, tester_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> None:
        """``DELETE /beta/programs/{program_id}/testers/{id}`` — requires a paid plan."""
        self._no_content(
            "DELETE",
            f"{_testers_path(program_id)}/{encode_path_segment(tester_id)}",
            options=request_options,
        )


class Beta:
    """Groups the beta programs and testers resources."""

    def __init__(self, http: HttpClient) -> None:
        self.programs = BetaPrograms(http)
        self.testers = BetaTesters(http)


class AsyncBetaPrograms(AsyncAPIResource):
    """``/beta/programs``"""

    async def list(
        self,
        *,
        status: Optional[str] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
        request_options: Optional[RequestOptions] = None,
    ) -> AsyncPage[BetaProgram]:
        """``GET /beta/programs``"""
        params = self._query({"status": status, "limit": limit, "offset": offset})
        return await self._list_page(BetaProgram, _PROGRAMS, params, request_options)

    async def get(
        self, program_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> BetaProgram:
        """``GET /beta/programs/{id}``"""
        return await self._get_model(
            BetaProgram, "GET", _program_path(program_id), options=request_options
        )

    async def create(
        self,
        *,
        name: str,
        version: Optional[str] = None,
        summary: Optional[str] = None,
        access_url: Optional[str] = None,
        access_instructions: Optional[str] = None,
        status: Optional[str] = None,
        allow_public_signup: Optional[bool] = None,
        feedback_deadline: Optional[str] = None,
        request_options: Optional[RequestOptions] = None,
    ) -> BetaProgram:
        """``POST /beta/programs`` — requires a paid plan."""
        payload = self._body(
            {
                "name": name,
                "version": version,
                "summary": summary,
                "access_url": access_url,
                "access_instructions": access_instructions,
                "status": status,
                "allow_public_signup": allow_public_signup,
                "feedback_deadline": feedback_deadline,
            }
        )
        return await self._get_model(
            BetaProgram, "POST", _PROGRAMS, body=payload, options=request_options
        )

    async def update(
        self,
        program_id: str,
        *,
        name: Optional[str] = None,
        version: Optional[str] = None,
        summary: Optional[str] = None,
        access_url: Optional[str] = None,
        access_instructions: Optional[str] = None,
        status: Optional[str] = None,
        allow_public_signup: Optional[bool] = None,
        feedback_deadline: Optional[str] = None,
        request_options: Optional[RequestOptions] = None,
    ) -> BetaProgram:
        """``PATCH /beta/programs/{id}`` — requires a paid plan."""
        payload = self._body(
            {
                "name": name,
                "version": version,
                "summary": summary,
                "access_url": access_url,
                "access_instructions": access_instructions,
                "status": status,
                "allow_public_signup": allow_public_signup,
                "feedback_deadline": feedback_deadline,
            }
        )
        return await self._get_model(
            BetaProgram,
            "PATCH",
            _program_path(program_id),
            body=payload,
            options=request_options,
        )

    async def delete(
        self, program_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> None:
        """``DELETE /beta/programs/{id}`` — requires a paid plan."""
        await self._no_content("DELETE", _program_path(program_id), options=request_options)


class AsyncBetaTesters(AsyncAPIResource):
    """``/beta/programs/{program_id}/testers``"""

    async def list(
        self,
        program_id: str,
        *,
        status: Optional[str] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
        request_options: Optional[RequestOptions] = None,
    ) -> AsyncPage[BetaTester]:
        """``GET /beta/programs/{program_id}/testers``"""
        params = self._query({"status": status, "limit": limit, "offset": offset})
        return await self._list_page(
            BetaTester, _testers_path(program_id), params, request_options
        )

    async def get(
        self, program_id: str, tester_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> BetaTester:
        """``GET /beta/programs/{program_id}/testers/{id}``"""
        return await self._get_model(
            BetaTester,
            "GET",
            f"{_testers_path(program_id)}/{encode_path_segment(tester_id)}",
            options=request_options,
        )

    async def create(
        self,
        program_id: str,
        *,
        email: str,
        request_options: Optional[RequestOptions] = None,
    ) -> BetaTester:
        """``POST /beta/programs/{program_id}/testers`` — requires a paid plan."""
        return await self._get_model(
            BetaTester,
            "POST",
            _testers_path(program_id),
            body={"email": email},
            options=request_options,
        )

    async def delete(
        self, program_id: str, tester_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> None:
        """``DELETE /beta/programs/{program_id}/testers/{id}`` — requires a paid plan."""
        await self._no_content(
            "DELETE",
            f"{_testers_path(program_id)}/{encode_path_segment(tester_id)}",
            options=request_options,
        )


class AsyncBeta:
    """Groups the beta programs and testers resources."""

    def __init__(self, http: AsyncHttpClient) -> None:
        self.programs = AsyncBetaPrograms(http)
        self.testers = AsyncBetaTesters(http)
