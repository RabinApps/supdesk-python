"""General product feedback, separate from bug/feature submissions."""

from __future__ import annotations

from .._query import encode_path_segment
from ..pagination import AsyncPage, Page
from ..types.common import DeviceParams, Locale, PostStatus
from ..types.feedback import Feedback
from ._base import APIResource, AsyncAPIResource, RequestOptions

__all__ = ["AsyncFeedbackResource", "FeedbackResource"]


class FeedbackResource(APIResource):
    """``/feedback``"""

    def list(
        self,
        *,
        status: PostStatus | None = None,
        limit: int | None = None,
        offset: int | None = None,
        request_options: RequestOptions | None = None,
    ) -> Page[Feedback]:
        """``GET /feedback`` — iterating the result walks every page."""
        params = self._query({"status": status, "limit": limit, "offset": offset})
        return self._list_page(Feedback, "/feedback", params, request_options)

    def get(self, feedback_id: str, *, request_options: RequestOptions | None = None) -> Feedback:
        """``GET /feedback/{id}``"""
        return self._get_model(
            Feedback,
            "GET",
            f"/feedback/{encode_path_segment(feedback_id)}",
            options=request_options,
        )

    def create(
        self,
        *,
        title: str,
        email: str,
        body: str | None = None,
        name: str | None = None,
        locale: Locale | None = None,
        device: DeviceParams | None = None,
        request_options: RequestOptions | None = None,
    ) -> Feedback:
        """``POST /feedback``

        Metered against the same monthly quota as ``submissions.create``.
        """
        payload = self._body(
            {
                "title": title,
                "email": email,
                "body": body,
                "name": name,
                "locale": locale,
                "device": device,
            }
        )
        return self._get_model(Feedback, "POST", "/feedback", body=payload, options=request_options)

    def update(
        self,
        feedback_id: str,
        *,
        status: PostStatus | None = None,
        title: str | None = None,
        body: str | None = None,
        is_private: bool | None = None,
        request_options: RequestOptions | None = None,
    ) -> Feedback:
        """``PATCH /feedback/{id}`` — send at least one field. ``body=""`` clears it."""
        payload = self._body(
            {"status": status, "title": title, "body": body, "is_private": is_private}
        )
        return self._get_model(
            Feedback,
            "PATCH",
            f"/feedback/{encode_path_segment(feedback_id)}",
            body=payload,
            options=request_options,
        )

    def delete(self, feedback_id: str, *, request_options: RequestOptions | None = None) -> None:
        """``DELETE /feedback/{id}`` — permanent, with its votes and comments.

        Needs a key with the ``admin`` scope.
        """
        self._no_content(
            "DELETE", f"/feedback/{encode_path_segment(feedback_id)}", options=request_options
        )


class AsyncFeedbackResource(AsyncAPIResource):
    """``/feedback``"""

    async def list(
        self,
        *,
        status: PostStatus | None = None,
        limit: int | None = None,
        offset: int | None = None,
        request_options: RequestOptions | None = None,
    ) -> AsyncPage[Feedback]:
        """``GET /feedback`` — ``async for`` over the result walks every page."""
        params = self._query({"status": status, "limit": limit, "offset": offset})
        return await self._list_page(Feedback, "/feedback", params, request_options)

    async def get(
        self, feedback_id: str, *, request_options: RequestOptions | None = None
    ) -> Feedback:
        """``GET /feedback/{id}``"""
        return await self._get_model(
            Feedback,
            "GET",
            f"/feedback/{encode_path_segment(feedback_id)}",
            options=request_options,
        )

    async def create(
        self,
        *,
        title: str,
        email: str,
        body: str | None = None,
        name: str | None = None,
        locale: Locale | None = None,
        device: DeviceParams | None = None,
        request_options: RequestOptions | None = None,
    ) -> Feedback:
        """``POST /feedback`` — counts against the monthly submission quota."""
        payload = self._body(
            {
                "title": title,
                "email": email,
                "body": body,
                "name": name,
                "locale": locale,
                "device": device,
            }
        )
        return await self._get_model(
            Feedback, "POST", "/feedback", body=payload, options=request_options
        )

    async def update(
        self,
        feedback_id: str,
        *,
        status: PostStatus | None = None,
        title: str | None = None,
        body: str | None = None,
        is_private: bool | None = None,
        request_options: RequestOptions | None = None,
    ) -> Feedback:
        """``PATCH /feedback/{id}`` — send at least one field. ``body=""`` clears it."""
        payload = self._body(
            {"status": status, "title": title, "body": body, "is_private": is_private}
        )
        return await self._get_model(
            Feedback,
            "PATCH",
            f"/feedback/{encode_path_segment(feedback_id)}",
            body=payload,
            options=request_options,
        )

    async def delete(
        self, feedback_id: str, *, request_options: RequestOptions | None = None
    ) -> None:
        """``DELETE /feedback/{id}`` — permanent, with its votes and comments.

        Needs a key with the ``admin`` scope.
        """
        await self._no_content(
            "DELETE", f"/feedback/{encode_path_segment(feedback_id)}", options=request_options
        )
