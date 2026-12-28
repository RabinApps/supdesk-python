"""Support conversations: threads and the messages inside them."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

from .common import Locale, Model, NotRequired, PaginationParams, TypedDict

__all__ = [
    "Message",
    "MessageCreateParams",
    "MessageSender",
    "Thread",
    "ThreadClaimParams",
    "ThreadCreateParams",
    "ThreadHandoff",
    "ThreadHandoffParams",
    "ThreadListParams",
    "ThreadNote",
    "ThreadNoteCreateParams",
    "ThreadNoteList",
    "ThreadNoteListParams",
    "ThreadPriority",
    "ThreadStatus",
    "ThreadUpdateParams",
    "ThreadWithMessages",
]

#: A customer message reopens a ``closed`` thread; a ``wont_fix`` thread stays
#: closed. Setting ``wont_fix``, or changing the status of a ``wont_fix`` thread,
#: needs a key with the ``admin`` scope.
ThreadStatus = Literal["open", "closed", "wont_fix"]
ThreadPriority = Literal["low", "normal", "high", "urgent"]
MessageSender = Literal["end_user", "member", "system"]


@dataclass(frozen=True)
class Message(Model):
    id: str = ""
    #: One of :data:`MessageSender`.
    sender: str = ""
    #: Set when a workspace member sent the message, ``None`` otherwise.
    member_id: str | None = None
    body: str = ""
    #: Channel the message arrived through.
    via: str = ""
    #: ISO 8601 timestamp.
    created_at: str | None = None
    #: Name of the agent key that wrote it, ``None`` otherwise.
    agent_name: str | None = None


@dataclass(frozen=True)
class Thread(Model):
    id: str = ""
    end_user_id: str = ""
    subject: str | None = ""
    #: One of :data:`ThreadStatus`.
    status: str = ""
    #: ISO 8601 timestamp.
    created_at: str | None = None
    #: Spam verdict from the portal or contact form. Threads made through the API
    #: are not assessed.
    moderation_status: str = ""
    #: One of :data:`ThreadPriority`.
    priority: str = ""
    #: Your own id for the thread, when you created it with one.
    external_id: str | None = None
    #: The API key holding the claim, or ``None`` when unclaimed.
    claimed_by_key_id: str | None = None
    claimed_at: str | None = None
    #: Last change. Pass it as ``if_match`` to update only if nothing changed since.
    updated_at: str | None = None


@dataclass(frozen=True)
class ThreadWithMessages(Thread):
    """A thread fetched by id, which includes its messages."""

    messages: list[Message] = field(default_factory=list)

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


@dataclass(frozen=True)
class ThreadNote(Model):
    """An internal note: your team and other API keys can read it, never the customer."""

    id: str = ""
    thread_id: str = ""
    body: str = ""
    #: Name of the agent key that wrote it, ``None`` for an unnamed key.
    agent_name: str | None = None
    #: ISO 8601 timestamp.
    created_at: str | None = None


@dataclass(frozen=True)
class ThreadNoteList(Model):
    """One page of notes. The first page holds the newest; each page is oldest first."""

    data: list[ThreadNote] = field(default_factory=list)
    #: Pass as ``cursor`` for the next-older page; ``None`` when there is none.
    next_cursor: str | None = None

    @classmethod
    def from_dict(cls, payload: Any) -> ThreadNoteList:
        page = super().from_dict(payload)
        items = page.raw.get("data")
        notes = [ThreadNote.from_dict(item) for item in (items if isinstance(items, list) else [])]
        object.__setattr__(page, "data", notes)
        return page


@dataclass(frozen=True)
class ThreadHandoff(Model):
    """The released thread and the note left on it."""

    thread: Thread = field(default_factory=Thread)
    note: ThreadNote = field(default_factory=ThreadNote)

    @classmethod
    def from_dict(cls, payload: Any) -> ThreadHandoff:
        handoff = super().from_dict(payload)
        object.__setattr__(handoff, "thread", Thread.from_dict(handoff.raw.get("thread")))
        object.__setattr__(handoff, "note", ThreadNote.from_dict(handoff.raw.get("note")))
        return handoff


class ThreadListParams(PaginationParams, total=False):
    status: ThreadStatus
    priority: ThreadPriority
    #: ``False`` returns only unclaimed threads, ``True`` only claimed ones.
    claimed: bool
    external_id: str
    #: ISO 8601 timestamp: only threads changed after it.
    updated_after: str
    #: Defaults to ``created_at``.
    sort: Literal["created_at", "updated_at"]
    #: Defaults to ``desc``.
    order: Literal["asc", "desc"]


class ThreadCreateParams(TypedDict):
    #: End-user email address.
    email: str
    name: NotRequired[str]
    subject: NotRequired[str]
    #: First message. Required when ``sender`` is ``end_user``.
    body: NotRequired[str]
    #: Who wrote ``body``. ``member`` (default) is your team reaching out, and
    #: emails the customer. ``end_user`` is the customer's own words passed on by
    #: your form, and notifies your team.
    sender: NotRequired[Literal["member", "end_user"]]
    #: Defaults to ``normal``.
    priority: NotRequired[ThreadPriority]
    #: Your own id, unique per project, max 200 characters. Creating again with the
    #: same id returns the existing thread and notifies nobody.
    external_id: NotRequired[str]
    #: ``False`` records the thread without notifying anyone. Defaults to ``True``.
    notify: NotRequired[bool]
    locale: NotRequired[Locale]


class ThreadUpdateParams(TypedDict, total=False):
    status: ThreadStatus
    #: ``""`` clears it.
    subject: str
    priority: ThreadPriority


class MessageCreateParams(TypedDict):
    body: str
    #: Defaults to ``member``.
    sender: NotRequired[MessageSender]
    locale: NotRequired[Locale]
    #: ``False`` records the message without notifying anyone. Defaults to ``True``.
    notify: NotRequired[bool]


class ThreadClaimParams(TypedDict, total=False):
    #: Act on a claim another key holds. Needs the ``admin`` scope.
    force: bool


class ThreadHandoffParams(TypedDict):
    #: What the next person or agent needs to know. Max 5,000 characters.
    note: str
    #: Who should pick it up. Informational, max 80 characters.
    to: NotRequired[str]


class ThreadNoteListParams(TypedDict, total=False):
    #: Defaults to 100, capped at 200 by the API.
    limit: int
    #: The ``next_cursor`` of the previous page, to read older notes.
    cursor: str


class ThreadNoteCreateParams(TypedDict):
    #: Max 5,000 characters.
    body: str
