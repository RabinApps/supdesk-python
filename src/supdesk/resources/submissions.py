"""Bug reports and feature requests."""

from __future__ import annotations

from .._query import encode_path_segment
from ..pagination import AsyncPage, Page
from ..types.common import DeviceParams, Locale, PostStatus
from ..types.submissions import Submission, SubmissionType
from ._base import APIResource, AsyncAPIResource, RequestOptions

__all__ = ["AsyncSubmissions", "Submissions"]


class Submissions(APIResource):
    """``/submissions``"""

    def list(
        self,
        *,
        status: PostStatus | None = None,
        type: SubmissionType | None = None,
        limit: int | None = None,
        offset: int | None = None,
        request_options: RequestOptions | None = None,
    ) -> Page[Submission]:
        """``GET /submissions`` — iterating the result walks every page."""
        params = self._query({"status": status, "type": type, "limit": limit, "offset": offset})
        return self._list_page(Submission, "/submissions", params, request_options)

    def get(
        self, submission_id: str, *, request_options: RequestOptions | None = None
    ) -> Submission:
        """``GET /submissions/{id}``"""
        return self._get_model(
            Submission,
            "GET",
            f"/submissions/{encode_path_segment(submission_id)}",
            options=request_options,
        )

    def create(
        self,
        *,
        type: SubmissionType,
        title: str,
        email: str,
        body: str | None = None,
        name: str | None = None,
        locale: Locale | None = None,
        device: DeviceParams | None = None,
        request_options: RequestOptions | None = None,
    ) -> Submission:
        """``POST /submissions``

        Counts against the monthly submission quota.
        """
        payload = self._body(
            {
                "type": type,
                "title": title,
                "email": email,
                "body": body,
                "name": name,
                "locale": locale,
                "device": device,
            }
        )
        return self._get_model(
            Submission, "POST", "/submissions", body=payload, options=request_options
        )

    def update(
        self,
        submission_id: str,
        *,
        status: PostStatus | None = None,
        title: str | None = None,
        body: str | None = None,
        is_private: bool | None = None,
        request_options: RequestOptions | None = None,
    ) -> Submission:
        """``PATCH /submissions/{id}`` — send at least one field. ``body=""`` clears it."""
        payload = self._body(
            {"status": status, "title": title, "body": body, "is_private": is_private}
        )
        return self._get_model(
            Submission,
            "PATCH",
            f"/submissions/{encode_path_segment(submission_id)}",
            body=payload,
            options=request_options,
        )

    def delete(self, submission_id: str, *, request_options: RequestOptions | None = None) -> None:
        """``DELETE /submissions/{id}`` — permanent, with its votes and comments.

        Needs a key with the ``admin`` scope.
        """
        self._no_content(
            "DELETE", f"/submissions/{encode_path_segment(submission_id)}", options=request_options
        )


class AsyncSubmissions(AsyncAPIResource):
    """``/submissions``"""

    async def list(
        self,
        *,
        status: PostStatus | None = None,
        type: SubmissionType | None = None,
        limit: int | None = None,
        offset: int | None = None,
        request_options: RequestOptions | None = None,
    ) -> AsyncPage[Submission]:
        """``GET /submissions`` — ``async for`` over the result walks every page."""
        params = self._query({"status": status, "type": type, "limit": limit, "offset": offset})
        return await self._list_page(Submission, "/submissions", params, request_options)

    async def get(
        self, submission_id: str, *, request_options: RequestOptions | None = None
    ) -> Submission:
        """``GET /submissions/{id}``"""
        return await self._get_model(
            Submission,
            "GET",
            f"/submissions/{encode_path_segment(submission_id)}",
            options=request_options,
        )

    async def create(
        self,
        *,
        type: SubmissionType,
        title: str,
        email: str,
        body: str | None = None,
        name: str | None = None,
        locale: Locale | None = None,
        device: DeviceParams | None = None,
        request_options: RequestOptions | None = None,
    ) -> Submission:
        """``POST /submissions`` — counts against the monthly submission quota."""
        payload = self._body(
            {
                "type": type,
                "title": title,
                "email": email,
                "body": body,
                "name": name,
                "locale": locale,
                "device": device,
            }
        )
        return await self._get_model(
            Submission, "POST", "/submissions", body=payload, options=request_options
        )

    async def update(
        self,
        submission_id: str,
        *,
        status: PostStatus | None = None,
        title: str | None = None,
        body: str | None = None,
        is_private: bool | None = None,
        request_options: RequestOptions | None = None,
    ) -> Submission:
        """``PATCH /submissions/{id}`` — send at least one field. ``body=""`` clears it."""
        payload = self._body(
            {"status": status, "title": title, "body": body, "is_private": is_private}
        )
        return await self._get_model(
            Submission,
            "PATCH",
            f"/submissions/{encode_path_segment(submission_id)}",
            body=payload,
            options=request_options,
        )

    async def delete(
        self, submission_id: str, *, request_options: RequestOptions | None = None
    ) -> None:
        """``DELETE /submissions/{id}`` — permanent, with its votes and comments.

        Needs a key with the ``admin`` scope.
        """
        await self._no_content(
            "DELETE", f"/submissions/{encode_path_segment(submission_id)}", options=request_options
        )
