"""General product feedback, separate from bug/feature submissions."""

from __future__ import annotations

from typing import Optional

from .._query import encode_path_segment
from ..pagination import AsyncPage, Page
from ..types.common import Locale, PostStatus
from ..types.feedback import Feedback
from ._base import APIResource, AsyncAPIResource, RequestOptions

__all__ = ["AsyncFeedbackResource", "FeedbackResource"]


class FeedbackResource(APIResource):
    """``/feedback``"""

    def list(
        self,
        *,
        status: Optional[PostStatus] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
        request_options: Optional[RequestOptions] = None,
    ) -> Page[Feedback]:
        """``GET /feedback`` — iterating the result walks every page."""
        params = self._query({"status": status, "limit": limit, "offset": offset})
        return self._list_page(Feedback, "/feedback", params, request_options)

    def get(self, feedback_id: str, *, request_options: Optional[RequestOptions] = None) -> Feedback:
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
        body: Optional[str] = None,
        name: Optional[str] = None,
        locale: Optional[Locale] = None,
        request_options: Optional[RequestOptions] = None,
    ) -> Feedback:
        """``POST /feedback``

        Metered against the same monthly quota as ``submissions.create`` and
        requires a paid plan.
        """
        payload = self._body(
            {"title": title, "email": email, "body": body, "name": name, "locale": locale}
        )
        return self._get_model(
            Feedback, "POST", "/feedback", body=payload, options=request_options
        )


class AsyncFeedbackResource(AsyncAPIResource):
    """``/feedback``"""

    async def list(
        self,
        *,
        status: Optional[PostStatus] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
        request_options: Optional[RequestOptions] = None,
    ) -> AsyncPage[Feedback]:
        """``GET /feedback`` — ``async for`` over the result walks every page."""
        params = self._query({"status": status, "limit": limit, "offset": offset})
        return await self._list_page(Feedback, "/feedback", params, request_options)

    async def get(
        self, feedback_id: str, *, request_options: Optional[RequestOptions] = None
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
        body: Optional[str] = None,
        name: Optional[str] = None,
        locale: Optional[Locale] = None,
        request_options: Optional[RequestOptions] = None,
    ) -> Feedback:
        """``POST /feedback`` — metered, and requires a paid plan."""
        payload = self._body(
            {"title": title, "email": email, "body": body, "name": name, "locale": locale}
        )
        return await self._get_model(
            Feedback, "POST", "/feedback", body=payload, options=request_options
        )
