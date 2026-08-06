"""``_query`` is pure string math; no network involved."""

from __future__ import annotations

import pytest

from supdesk._query import build_query, encode_path_segment, join_url, prune


@pytest.mark.parametrize(
    ("params", "expected"),
    [
        ({}, ""),
        ({"limit": 20}, "?limit=20"),
        ({"status": "open"}, "?status=open"),
        ({"limit": None}, ""),  # None means unset
        ({"limit": 0}, "?limit=0"),  # 0 is meaningful
        ({"enabled": False}, "?enabled=false"),  # False is meaningful
        ({"enabled": True}, "?enabled=true"),
        ({"offset": 0}, "?offset=0"),
        ({"labels": ["a", "b"]}, "?labels=a&labels=b"),  # repeated, not CSV
        ({"labels": ["a", "b"], "limit": 1}, "?labels=a&labels=b&limit=1"),
        ({"locale": "en"}, "?locale=en"),
        (
            {"status": "open", "type": "bug", "limit": 50, "offset": 10},
            "?status=open&type=bug&limit=50&offset=10",
        ),
        ({"search": "reset password"}, "?search=reset+password"),
        ({"status": None, "limit": 5}, "?limit=5"),
    ],
)
def test_build_query(params, expected) -> None:
    assert build_query(params) == expected


def test_build_query_keeps_false_and_zero() -> None:
    # The Python answer to the TS undefined/null distinction: None is dropped,
    # but a meaningful False/0 must survive.
    assert build_query({"flag": False, "count": 0}) == "?flag=false&count=0"


def test_join_url_normalises_slashes() -> None:
    assert join_url("https://api.supdesk.app/v1", "/submissions") == (
        "https://api.supdesk.app/v1/submissions"
    )
    assert join_url("https://api.supdesk.app/v1/", "submissions") == (
        "https://api.supdesk.app/v1/submissions"
    )
    assert join_url("https://api.supdesk.app/v1", "beta/programs") == (
        "https://api.supdesk.app/v1/beta/programs"
    )


@pytest.mark.parametrize(
    ("segment", "expected"),
    [
        ("sub_1", "sub_1"),
        ("a/b", "a%2Fb"),
        ("../admin", "..%2Fadmin"),
        ("a?b", "a%3Fb"),
        ("a b", "a%20b"),
        ("a#b", "a%23b"),
        (1, "1"),
    ],
)
def test_encode_path_segment_escapes_route_escapes(segment, expected) -> None:
    # A caller-supplied id must not be able to escape its route segment: the
    # slash is encoded even though the literal dots survive.
    assert encode_path_segment(segment) == expected


def test_prune_drops_none_keeps_others() -> None:
    assert prune({"a": None, "b": False, "c": 0, "d": "x"}) == {"b": False, "c": 0, "d": "x"}
    assert prune(None) == {}
    assert prune({}) == {}
