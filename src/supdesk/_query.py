"""URL and query-string construction."""

from __future__ import annotations

from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple, Union
from urllib.parse import quote, urlencode

QueryValue = Union[str, int, float, bool, None, Sequence[str]]
QueryParams = Mapping[str, QueryValue]

__all__ = ["QueryParams", "QueryValue", "build_query", "encode_path_segment", "join_url", "prune"]


def prune(params: Optional[Mapping[str, Any]]) -> Dict[str, Any]:
    """Drop keys whose value is ``None``.

    TypeScript distinguishes ``undefined`` (unset) from ``null`` (send empty);
    Python has only ``None``, so this library reads ``None`` as *unset*. Every
    documented SupDesk parameter is optional-by-omission and none accepts an
    explicitly empty value, so nothing is lost. ``False`` and ``0`` are
    meaningful and are kept.
    """
    if not params:
        return {}

    return {key: value for key, value in params.items() if value is not None}


def build_query(params: Optional[QueryParams] = None) -> str:
    """Serialize query parameters, including the leading ``?``.

    Sequence values are repeated (``?labels=a&labels=b``). Booleans are
    lowercased to match JSON and the JavaScript client. Returns ``""`` when
    there is nothing to append, so callers can concatenate unconditionally.
    """
    if not params:
        return ""

    pairs: List[Tuple[str, str]] = []

    for key, value in params.items():
        if value is None:
            continue

        if isinstance(value, (list, tuple)):
            pairs.extend((key, _stringify(item)) for item in value)
            continue

        pairs.append((key, _stringify(value)))

    if not pairs:
        return ""

    return f"?{urlencode(pairs)}"


def _stringify(value: Any) -> str:
    # `str(True)` is "True", which no HTTP API expects.
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def join_url(base_url: str, path: str) -> str:
    """Join a base URL and a path with exactly one slash between them.

    So ``https://api.supdesk.app/v1`` and ``https://api.supdesk.app/v1/``
    behave identically.
    """
    return f"{base_url.rstrip('/')}/{path.lstrip('/')}"


def encode_path_segment(segment: Union[str, int]) -> str:
    """Percent-encode a path segment.

    Ids come from the caller, so an id containing ``/`` or ``?`` must not be
    able to escape its segment and rewrite the route.
    """
    return quote(str(segment), safe="")
