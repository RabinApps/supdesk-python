"""Support conversations.

A thread is the conversation; :meth:`Messages.add_message` appends a reply to
one.
"""

from __future__ import annotations

from .._query import encode_path_segment
from ..pagination import AsyncPage, Page
from ..types.common import Locale
from ..types.messages import (
    Message,
    MessageSender,
    Thread,
    ThreadStatus,
    ThreadWithMessages,
)
from ._base import APIResource, AsyncAPIResource, RequestOptions

__all__ = ["AsyncMessages", "Messages"]


def _thread_path(thread_id: str) -> str:
    return f"/messages/{encode_path_segment(thread_id)}"


class Messages(APIResource):
    """``/messages``"""

    def list(
        self,
        *,
        status: ThreadStatus | None = None,
        limit: int | None = None,
        offset: int | None = None,
        request_options: RequestOptions | None = None,
    ) -> Page[Thread]:
        """``GET /messages`` — auto-paging over threads."""
        params = self._query({"status": status, "limit": limit, "offset": offset})
        return self._list_page(Thread, "/messages", params, request_options)

    def get(
        self, thread_id: str, *, request_options: RequestOptions | None = None
    ) -> ThreadWithMessages:
        """``GET /messages/{thread_id}`` — includes the thread's messages."""
        return self._get_model(
            ThreadWithMessages, "GET", _thread_path(thread_id), options=request_options
        )

    def create(
        self,
        *,
        email: str,
        name: str | None = None,
        subject: str | None = None,
        body: str | None = None,
        locale: Locale | None = None,
        request_options: RequestOptions | None = None,
    ) -> ThreadWithMessages:
        """``POST /messages`` — opens a thread with its initial message. Requires a paid plan."""
        payload = self._body(
            {
                "email": email,
                "name": name,
                "subject": subject,
                "body": body,
                "locale": locale,
            }
        )
        return self._get_model(
            ThreadWithMessages, "POST", "/messages", body=payload, options=request_options
        )

    def update(
        self,
        thread_id: str,
        *,
        status: ThreadStatus | None = None,
        subject: str | None = None,
        request_options: RequestOptions | None = None,
    ) -> ThreadWithMessages:
        """``PATCH /messages/{thread_id}`` — requires a paid plan."""
        payload = self._body({"status": status, "subject": subject})
        return self._get_model(
            ThreadWithMessages,
            "PATCH",
            _thread_path(thread_id),
            body=payload,
            options=request_options,
        )

    def delete(self, thread_id: str, *, request_options: RequestOptions | None = None) -> None:
        """``DELETE /messages/{thread_id}`` — requires a paid plan."""
        self._no_content("DELETE", _thread_path(thread_id), options=request_options)

    def add_message(
        self,
        thread_id: str,
        *,
        body: str,
        sender: MessageSender | None = None,
        locale: Locale | None = None,
        request_options: RequestOptions | None = None,
    ) -> Message:
        """``POST /messages/{thread_id}/messages`` — appends a reply. Requires a paid plan."""
        payload = self._body({"body": body, "sender": sender, "locale": locale})
        return self._get_model(
            Message,
            "POST",
            f"{_thread_path(thread_id)}/messages",
            body=payload,
            options=request_options,
        )


class AsyncMessages(AsyncAPIResource):
    """``/messages``"""

    async def list(
        self,
        *,
        status: ThreadStatus | None = None,
        limit: int | None = None,
        offset: int | None = None,
        request_options: RequestOptions | None = None,
    ) -> AsyncPage[Thread]:
        """``GET /messages`` — auto-paging over threads."""
        params = self._query({"status": status, "limit": limit, "offset": offset})
        return await self._list_page(Thread, "/messages", params, request_options)

    async def get(
        self, thread_id: str, *, request_options: RequestOptions | None = None
    ) -> ThreadWithMessages:
        """``GET /messages/{thread_id}`` — includes the thread's messages."""
        return await self._get_model(
            ThreadWithMessages, "GET", _thread_path(thread_id), options=request_options
        )

    async def create(
        self,
        *,
        email: str,
        name: str | None = None,
        subject: str | None = None,
        body: str | None = None,
        locale: Locale | None = None,
        request_options: RequestOptions | None = None,
    ) -> ThreadWithMessages:
        """``POST /messages`` — opens a thread with its initial message. Requires a paid plan."""
        payload = self._body(
            {
                "email": email,
                "name": name,
                "subject": subject,
                "body": body,
                "locale": locale,
            }
        )
        return await self._get_model(
            ThreadWithMessages, "POST", "/messages", body=payload, options=request_options
        )

    async def update(
        self,
        thread_id: str,
        *,
        status: ThreadStatus | None = None,
        subject: str | None = None,
        request_options: RequestOptions | None = None,
    ) -> ThreadWithMessages:
        """``PATCH /messages/{thread_id}`` — requires a paid plan."""
        payload = self._body({"status": status, "subject": subject})
        return await self._get_model(
            ThreadWithMessages,
            "PATCH",
            _thread_path(thread_id),
            body=payload,
            options=request_options,
        )

    async def delete(
        self, thread_id: str, *, request_options: RequestOptions | None = None
    ) -> None:
        """``DELETE /messages/{thread_id}`` — requires a paid plan."""
        await self._no_content("DELETE", _thread_path(thread_id), options=request_options)

    async def add_message(
        self,
        thread_id: str,
        *,
        body: str,
        sender: MessageSender | None = None,
        locale: Locale | None = None,
        request_options: RequestOptions | None = None,
    ) -> Message:
        """``POST /messages/{thread_id}/messages`` — appends a reply. Requires a paid plan."""
        payload = self._body({"body": body, "sender": sender, "locale": locale})
        return await self._get_model(
            Message,
            "POST",
            f"{_thread_path(thread_id)}/messages",
            body=payload,
            options=request_options,
        )
