"""Support conversations.

A thread is the conversation; :meth:`Messages.add_message` appends a reply to
one.
"""

from __future__ import annotations

from typing import Literal

from .._query import encode_path_segment
from ..pagination import AsyncPage, Page
from ..types.common import Locale
from ..types.messages import (
    Message,
    MessageSender,
    Thread,
    ThreadHandoff,
    ThreadNote,
    ThreadNoteList,
    ThreadPriority,
    ThreadStatus,
    ThreadWithMessages,
)
from ._base import APIResource, AsyncAPIResource, RequestOptions

__all__ = ["AsyncMessages", "Messages"]


def _thread_path(thread_id: str) -> str:
    return f"/messages/{encode_path_segment(thread_id)}"


def _with_if_match(options: RequestOptions | None, if_match: str | None) -> RequestOptions | None:
    if if_match is None:
        return options
    merged: RequestOptions = {**(options or {})}
    merged["headers"] = {**merged.get("headers", {}), "if-match": if_match}
    return merged


class Messages(APIResource):
    """``/messages``"""

    def list(
        self,
        *,
        status: ThreadStatus | None = None,
        priority: ThreadPriority | None = None,
        claimed: bool | None = None,
        external_id: str | None = None,
        updated_after: str | None = None,
        sort: Literal["created_at", "updated_at"] | None = None,
        order: Literal["asc", "desc"] | None = None,
        limit: int | None = None,
        offset: int | None = None,
        request_options: RequestOptions | None = None,
    ) -> Page[Thread]:
        """``GET /messages`` — auto-paging over threads.

        ``claimed=False`` returns only threads nobody has claimed.
        """
        params = self._query(
            {
                "status": status,
                "priority": priority,
                "claimed": claimed,
                "external_id": external_id,
                "updated_after": updated_after,
                "sort": sort,
                "order": order,
                "limit": limit,
                "offset": offset,
            }
        )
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
        sender: Literal["member", "end_user"] | None = None,
        priority: ThreadPriority | None = None,
        external_id: str | None = None,
        notify: bool | None = None,
        locale: Locale | None = None,
        request_options: RequestOptions | None = None,
    ) -> ThreadWithMessages:
        """``POST /messages`` — opens a thread with its initial message.

        By default the message is from your team and is emailed to the customer.
        Pass ``sender="end_user"`` for the customer's own words. Repeating an
        ``external_id`` returns the thread that already has it.
        """
        payload = self._body(
            {
                "email": email,
                "name": name,
                "subject": subject,
                "body": body,
                "sender": sender,
                "priority": priority,
                "external_id": external_id,
                "notify": notify,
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
        priority: ThreadPriority | None = None,
        if_match: str | None = None,
        request_options: RequestOptions | None = None,
    ) -> Thread:
        """``PATCH /messages/{thread_id}`` — returns the thread without its messages.

        Pass the ``updated_at`` you last read as ``if_match`` to raise
        :class:`~supdesk.errors.PreconditionFailedError`, and write nothing, if
        the thread changed since. ``subject=""`` clears it.
        """
        payload = self._body({"status": status, "subject": subject, "priority": priority})
        return self._get_model(
            Thread,
            "PATCH",
            _thread_path(thread_id),
            body=payload,
            options=_with_if_match(request_options, if_match),
        )

    def delete(self, thread_id: str, *, request_options: RequestOptions | None = None) -> None:
        """``DELETE /messages/{thread_id}``"""
        self._no_content("DELETE", _thread_path(thread_id), options=request_options)

    def add_message(
        self,
        thread_id: str,
        *,
        body: str,
        sender: MessageSender | None = None,
        locale: Locale | None = None,
        notify: bool | None = None,
        request_options: RequestOptions | None = None,
    ) -> Message:
        """``POST /messages/{thread_id}/messages`` — appends a reply."""
        payload = self._body({"body": body, "sender": sender, "locale": locale, "notify": notify})
        return self._get_model(
            Message,
            "POST",
            f"{_thread_path(thread_id)}/messages",
            body=payload,
            options=request_options,
        )

    def claim(
        self,
        thread_id: str,
        *,
        force: bool | None = None,
        request_options: RequestOptions | None = None,
    ) -> Thread:
        """``POST /messages/{thread_id}/claim`` — take ownership of a thread.

        Raises :class:`~supdesk.errors.ConflictError` if another key holds it.
        Claiming a thread you already hold succeeds, which is also how a claim is
        kept alive: one not refreshed for 60 minutes can be taken by anyone.
        ``force=True`` takes over a live claim and needs the ``admin`` scope.
        """
        return self._get_model(
            Thread,
            "POST",
            f"{_thread_path(thread_id)}/claim",
            body=self._body({"force": force}),
            options=request_options,
        )

    def release(
        self,
        thread_id: str,
        *,
        force: bool | None = None,
        request_options: RequestOptions | None = None,
    ) -> Thread:
        """``POST /messages/{thread_id}/release`` — give up a claim.

        ``force=True`` releases another key's claim and needs the ``admin`` scope.
        """
        return self._get_model(
            Thread,
            "POST",
            f"{_thread_path(thread_id)}/release",
            body=self._body({"force": force}),
            options=request_options,
        )

    def handoff(
        self,
        thread_id: str,
        *,
        note: str,
        to: str | None = None,
        request_options: RequestOptions | None = None,
    ) -> ThreadHandoff:
        """``POST /messages/{thread_id}/handoff`` — release a claim and leave a note."""
        return self._get_model(
            ThreadHandoff,
            "POST",
            f"{_thread_path(thread_id)}/handoff",
            body=self._body({"note": note, "to": to}),
            options=request_options,
        )

    def list_notes(
        self,
        thread_id: str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        request_options: RequestOptions | None = None,
    ) -> ThreadNoteList:
        """``GET /messages/{thread_id}/notes`` — notes left through the API.

        The first page holds the newest. Notes a teammate wrote in the console
        are not included.
        """
        return self._get_envelope(
            ThreadNoteList,
            "GET",
            f"{_thread_path(thread_id)}/notes",
            query=self._query({"limit": limit, "cursor": cursor}),
            options=request_options,
        )

    def add_note(
        self,
        thread_id: str,
        *,
        body: str,
        request_options: RequestOptions | None = None,
    ) -> ThreadNote:
        """``POST /messages/{thread_id}/notes`` — never shown to the customer."""
        return self._get_model(
            ThreadNote,
            "POST",
            f"{_thread_path(thread_id)}/notes",
            body=self._body({"body": body}),
            options=request_options,
        )


class AsyncMessages(AsyncAPIResource):
    """``/messages``"""

    async def list(
        self,
        *,
        status: ThreadStatus | None = None,
        priority: ThreadPriority | None = None,
        claimed: bool | None = None,
        external_id: str | None = None,
        updated_after: str | None = None,
        sort: Literal["created_at", "updated_at"] | None = None,
        order: Literal["asc", "desc"] | None = None,
        limit: int | None = None,
        offset: int | None = None,
        request_options: RequestOptions | None = None,
    ) -> AsyncPage[Thread]:
        """``GET /messages`` — auto-paging over threads.

        ``claimed=False`` returns only threads nobody has claimed.
        """
        params = self._query(
            {
                "status": status,
                "priority": priority,
                "claimed": claimed,
                "external_id": external_id,
                "updated_after": updated_after,
                "sort": sort,
                "order": order,
                "limit": limit,
                "offset": offset,
            }
        )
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
        sender: Literal["member", "end_user"] | None = None,
        priority: ThreadPriority | None = None,
        external_id: str | None = None,
        notify: bool | None = None,
        locale: Locale | None = None,
        request_options: RequestOptions | None = None,
    ) -> ThreadWithMessages:
        """``POST /messages`` — opens a thread with its initial message.

        By default the message is from your team and is emailed to the customer.
        Pass ``sender="end_user"`` for the customer's own words. Repeating an
        ``external_id`` returns the thread that already has it.
        """
        payload = self._body(
            {
                "email": email,
                "name": name,
                "subject": subject,
                "body": body,
                "sender": sender,
                "priority": priority,
                "external_id": external_id,
                "notify": notify,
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
        priority: ThreadPriority | None = None,
        if_match: str | None = None,
        request_options: RequestOptions | None = None,
    ) -> Thread:
        """``PATCH /messages/{thread_id}`` — returns the thread without its messages.

        Pass the ``updated_at`` you last read as ``if_match`` to raise
        :class:`~supdesk.errors.PreconditionFailedError`, and write nothing, if
        the thread changed since. ``subject=""`` clears it.
        """
        payload = self._body({"status": status, "subject": subject, "priority": priority})
        return await self._get_model(
            Thread,
            "PATCH",
            _thread_path(thread_id),
            body=payload,
            options=_with_if_match(request_options, if_match),
        )

    async def delete(
        self, thread_id: str, *, request_options: RequestOptions | None = None
    ) -> None:
        """``DELETE /messages/{thread_id}``"""
        await self._no_content("DELETE", _thread_path(thread_id), options=request_options)

    async def add_message(
        self,
        thread_id: str,
        *,
        body: str,
        sender: MessageSender | None = None,
        locale: Locale | None = None,
        notify: bool | None = None,
        request_options: RequestOptions | None = None,
    ) -> Message:
        """``POST /messages/{thread_id}/messages`` — appends a reply."""
        payload = self._body({"body": body, "sender": sender, "locale": locale, "notify": notify})
        return await self._get_model(
            Message,
            "POST",
            f"{_thread_path(thread_id)}/messages",
            body=payload,
            options=request_options,
        )

    async def claim(
        self,
        thread_id: str,
        *,
        force: bool | None = None,
        request_options: RequestOptions | None = None,
    ) -> Thread:
        """``POST /messages/{thread_id}/claim`` — take ownership of a thread.

        Raises :class:`~supdesk.errors.ConflictError` if another key holds it.
        Claiming a thread you already hold succeeds, which is also how a claim is
        kept alive: one not refreshed for 60 minutes can be taken by anyone.
        ``force=True`` takes over a live claim and needs the ``admin`` scope.
        """
        return await self._get_model(
            Thread,
            "POST",
            f"{_thread_path(thread_id)}/claim",
            body=self._body({"force": force}),
            options=request_options,
        )

    async def release(
        self,
        thread_id: str,
        *,
        force: bool | None = None,
        request_options: RequestOptions | None = None,
    ) -> Thread:
        """``POST /messages/{thread_id}/release`` — give up a claim.

        ``force=True`` releases another key's claim and needs the ``admin`` scope.
        """
        return await self._get_model(
            Thread,
            "POST",
            f"{_thread_path(thread_id)}/release",
            body=self._body({"force": force}),
            options=request_options,
        )

    async def handoff(
        self,
        thread_id: str,
        *,
        note: str,
        to: str | None = None,
        request_options: RequestOptions | None = None,
    ) -> ThreadHandoff:
        """``POST /messages/{thread_id}/handoff`` — release a claim and leave a note."""
        return await self._get_model(
            ThreadHandoff,
            "POST",
            f"{_thread_path(thread_id)}/handoff",
            body=self._body({"note": note, "to": to}),
            options=request_options,
        )

    async def list_notes(
        self,
        thread_id: str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        request_options: RequestOptions | None = None,
    ) -> ThreadNoteList:
        """``GET /messages/{thread_id}/notes`` — notes left through the API.

        The first page holds the newest. Notes a teammate wrote in the console
        are not included.
        """
        return await self._get_envelope(
            ThreadNoteList,
            "GET",
            f"{_thread_path(thread_id)}/notes",
            query=self._query({"limit": limit, "cursor": cursor}),
            options=request_options,
        )

    async def add_note(
        self,
        thread_id: str,
        *,
        body: str,
        request_options: RequestOptions | None = None,
    ) -> ThreadNote:
        """``POST /messages/{thread_id}/notes`` — never shown to the customer."""
        return await self._get_model(
            ThreadNote,
            "POST",
            f"{_thread_path(thread_id)}/notes",
            body=self._body({"body": body}),
            options=request_options,
        )
