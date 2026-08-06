"""Support conversations: threads and the messages inside them."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, List, Literal, Optional

from .common import Locale, Model, NotRequired, PaginationParams, TypedDict

__all__ = [
    "Message",
    "MessageCreateParams",
    "MessageSender",
    "Thread",
    "ThreadCreateParams",
    "ThreadListParams",
    "ThreadStatus",
    "ThreadUpdateParams",
    "ThreadWithMessages",
]

ThreadStatus = Literal["open", "closed"]
MessageSender = Literal["end_user", "member", "system"]


@dataclass(frozen=True)
class Message(Model):
    id: str = ""
    #: One of :data:`MessageSender`.
    sender: str = ""
    #: Set when a workspace member sent the message, ``None`` otherwise.
    member_id: Optional[str] = None
    body: str = ""
    #: Channel the message arrived through.
    via: str = ""
    #: ISO 8601 timestamp.
    created_at: Optional[str] = None


@dataclass(frozen=True)
class Thread(Model):
    id: str = ""
    end_user_id: str = ""
    subject: str = ""
    #: One of :data:`ThreadStatus`.
    status: str = ""
    #: ISO 8601 timestamp.
    created_at: Optional[str] = None


@dataclass(frozen=True)
class ThreadWithMessages(Thread):
    """A thread fetched by id, which includes its messages."""

    messages: List[Message] = field(default_factory=list)

    @classmethod
    def from_dict(cls, payload: Any) -> ThreadWithMessages:
        thread = super().from_dict(payload)
        raw_messages = thread.raw.get("messages")
        messages = [
            Message.from_dict(item)
            for item in (raw_messages if isinstance(raw_messages, list) else [])
        ]
        object.__setattr__(thread, "messages", messages)
        return thread


class ThreadListParams(PaginationParams, total=False):
    status: ThreadStatus


class ThreadCreateParams(TypedDict):
    #: End-user email address.
    email: str
    name: NotRequired[str]
    subject: NotRequired[str]
    body: NotRequired[str]
    locale: NotRequired[Locale]


class ThreadUpdateParams(TypedDict, total=False):
    status: ThreadStatus
    subject: str


class MessageCreateParams(TypedDict):
    body: str
    #: Defaults to ``member``.
    sender: NotRequired[MessageSender]
    locale: NotRequired[Locale]
