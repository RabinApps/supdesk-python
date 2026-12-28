"""The project's change feed."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

from .common import Model, TypedDict

__all__ = ["EventList", "EventListParams", "EventPagination", "EventType", "ProjectEvent"]

EventType = Literal[
    "thread.created",
    "thread.updated",
    "thread.reopened",
    "thread.deleted",
    "thread.claimed",
    "thread.released",
    "thread.handed_off",
    "message.created",
    "note.created",
    "post.updated",
    "post.deleted",
]


@dataclass(frozen=True)
class ProjectEvent(Model):
    #: Increases with every event; doubles as the feed's cursor.
    id: int = 0
    #: One of :data:`EventType`.
    type: str = ""
    #: ``thread``, ``message`` or ``post``.
    resource_type: str = ""
    resource_id: str = ""
    #: Name of the agent key that caused it, ``None`` otherwise.
    actor_name: str | None = None
    data: dict[str, Any] = field(default_factory=dict)
    #: ISO 8601 timestamp.
    created_at: str | None = None


@dataclass(frozen=True)
class EventPagination(Model):
    limit: int = 0
    has_more: bool = False
    #: Store this and pass it as ``after`` next time, even when ``data`` is empty.
    next_cursor: int = 0


@dataclass(frozen=True)
class EventList(Model):
    data: list[ProjectEvent] = field(default_factory=list)
    pagination: EventPagination = field(default_factory=EventPagination)

    @classmethod
    def from_dict(cls, payload: Any) -> EventList:
        page = super().from_dict(payload)
        items = page.raw.get("data")
        events = [
            ProjectEvent.from_dict(item) for item in (items if isinstance(items, list) else [])
        ]
        object.__setattr__(page, "data", events)
        object.__setattr__(
            page, "pagination", EventPagination.from_dict(page.raw.get("pagination"))
        )
        return page


class EventListParams(TypedDict, total=False):
    #: Return events after this id. Omit to start from the oldest kept event.
    after: int
    type: EventType
    #: Defaults to 25, max 100.
    limit: int
