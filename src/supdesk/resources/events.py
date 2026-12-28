"""The project's change feed."""

from __future__ import annotations

from ..types.events import EventList, EventType
from ._base import APIResource, AsyncAPIResource, RequestOptions

__all__ = ["AsyncEvents", "Events"]


class Events(APIResource):
    """``/events``"""

    def list(
        self,
        *,
        after: int | None = None,
        type: EventType | None = None,
        limit: int | None = None,
        request_options: RequestOptions | None = None,
    ) -> EventList:
        """``GET /events`` — what changed in the project, oldest first.

        Not auto-paging: store ``pagination.next_cursor`` and pass it as ``after``
        next time. It is set even when nothing is new. Events are kept for 90 days.
        """
        return self._get_envelope(
            EventList,
            "GET",
            "/events",
            query=self._query({"after": after, "type": type, "limit": limit}),
            options=request_options,
        )


class AsyncEvents(AsyncAPIResource):
    """``/events``"""

    async def list(
        self,
        *,
        after: int | None = None,
        type: EventType | None = None,
        limit: int | None = None,
        request_options: RequestOptions | None = None,
    ) -> EventList:
        """``GET /events`` — what changed in the project, oldest first.

        Not auto-paging: store ``pagination.next_cursor`` and pass it as ``after``
        next time. It is set even when nothing is new. Events are kept for 90 days.
        """
        return await self._get_envelope(
            EventList,
            "GET",
            "/events",
            query=self._query({"after": after, "type": type, "limit": limit}),
            options=request_options,
        )
