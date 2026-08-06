"""Shared literals, the response-model base, and the pagination params."""

from __future__ import annotations

import dataclasses
import sys
from typing import Any, Dict, Type, TypeVar

from typing import Literal

if sys.version_info >= (3, 11):
    from typing import NotRequired, TypedDict
else:  # pragma: no cover - exercised on 3.9/3.10 in CI
    from typing_extensions import NotRequired, TypedDict

__all__ = [
    "Locale",
    "Model",
    "PaginationParams",
    "PostStatus",
    "NotRequired",
    "TypedDict",
]

#: Locales SupDesk accepts for end-user notification emails and content.
Locale = Literal["en", "de", "es", "fr", "it", "ja", "ru", "zh"]

#: Shared workflow status across submissions and feedback.
PostStatus = Literal["open", "planned", "in_progress", "done"]

M = TypeVar("M", bound="Model")


class Model:
    """Base for response models: builds one from a payload, tolerating drift.

    Unknown keys are ignored rather than raising, and missing keys fall back to
    the field's declared default. That is the Python answer to the JavaScript
    client's ``Open<T>`` pattern: a status or field added server-side is a
    runtime detail, not a crash in a pinned SDK version.

    The untouched payload is always available as :attr:`raw`, so nothing the API
    sends is ever lost — reach for it when you need a field this version of the
    SDK does not model yet.
    """

    #: The untouched response payload. Class-level fallback for hand-built
    #: instances; :meth:`from_dict` gives each instance its own.
    raw: Dict[str, Any] = {}

    @classmethod
    def from_dict(cls: Type[M], payload: Any) -> M:
        data = payload if isinstance(payload, dict) else {}
        names = {field.name for field in dataclasses.fields(cls)}  # type: ignore[arg-type]

        instance = cls(**{key: value for key, value in data.items() if key in names})
        object.__setattr__(instance, "raw", dict(data))
        return instance


class PaginationParams(TypedDict, total=False):
    """The ``limit``/``offset`` parameters shared by every list endpoint."""

    limit: int
    offset: int
