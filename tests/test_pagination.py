"""Auto-paging: page state, iteration, and the empty-page guard."""

from __future__ import annotations

from typing import Any

import pytest
from tests.conftest import page_of

from supdesk import AsyncPage, Page, PaginationMeta

OBJ = lambda i: {"id": f"sub_{i}", "title": f"Item {i}"}  # noqa: E731


def _ids(items: list[Any]) -> list[str]:
    return [item.id for item in items]


def collect_sync(page: Page[Any]) -> list[str]:
    return _ids(list(page))


async def collect_async(page: AsyncPage[Any]) -> list[str]:
    return _ids([item async for item in page])


def test_single_page_returns_page_with_data_and_meta(make_harness) -> None:
    h = make_harness(entries=[{"json": page_of([OBJ(1)])}])
    page = h.run(lambda: h.client.submissions.list())

    assert isinstance(page, Page if h.mode == "sync" else AsyncPage)
    assert _ids(page.data) == ["sub_1"]
    assert page.pagination == PaginationMeta(limit=20, offset=0, has_more=False)
    assert not page.has_next_page()
    assert page.next_page_params() is None


def test_meta_from_missing_payload() -> None:
    assert PaginationMeta.from_dict(None) == PaginationMeta(limit=0, offset=0, has_more=False)
    assert PaginationMeta.from_dict("junk") == PaginationMeta(limit=0, offset=0, has_more=False)
    assert PaginationMeta.from_dict({}) == PaginationMeta(limit=0, offset=0, has_more=False)


def test_len_repr(make_harness) -> None:
    h = make_harness(entries=[{"json": page_of([OBJ(1), OBJ(2)], has_more=True)}])
    page = h.run(lambda: h.client.submissions.list())
    assert len(page) == 2
    assert "Page(" in repr(page)


def test_iteration_walks_every_page_preserving_filters(make_harness) -> None:
    h = make_harness(
        entries=[
            {"json": page_of([OBJ(1)], limit=1, offset=0, has_more=True)},
            {"json": page_of([OBJ(2)], limit=1, offset=1, has_more=False)},
        ]
    )
    page = h.run(lambda: h.client.submissions.list(status="open", limit=1))

    ids = h.run(lambda: collect_sync(page) if h.mode == "sync" else collect_async(page))

    assert ids == ["sub_1", "sub_2"]
    assert len(h.calls) == 2
    # The second page carried the original filter plus the advanced offset.
    query = h.calls[1].url.query.decode("utf-8")
    assert "status=open" in query
    assert "limit=1" in query
    assert "offset=1" in query


def test_offset_advances_by_len_data_not_limit(make_harness) -> None:
    # A short page must not skip items: a page claiming limit=20 that returned
    # 2 rows advances the offset by 2, not 20.
    h = make_harness(
        entries=[
            {"json": page_of([OBJ(1), OBJ(2)], limit=20, offset=0, has_more=True)},
            {"json": page_of([OBJ(3)], limit=20, offset=2, has_more=False)},
        ]
    )
    page = h.run(lambda: h.client.submissions.list())

    ids = h.run(lambda: collect_sync(page) if h.mode == "sync" else collect_async(page))
    assert ids == ["sub_1", "sub_2", "sub_3"]
    assert h.calls[1].url.query.decode("utf-8") == "offset=2&limit=20"


def test_empty_page_terminates_even_when_server_says_more(make_harness) -> None:
    # Trusting has_more alone would spin forever against a buggy response.
    h = make_harness(entries=[{"json": page_of([], has_more=True)}])
    page = h.run(lambda: h.client.submissions.list())

    assert page.pagination.has_more  # the flag is reported faithfully
    assert not page.has_next_page()  # but iteration stops on an empty page
    assert len(h.calls) == 1


def test_to_list_collects_everything(make_harness) -> None:
    h = make_harness(
        entries=[
            {"json": page_of([OBJ(1)], limit=1, has_more=True)},
            {"json": page_of([OBJ(2)], limit=1, has_more=False)},
        ]
    )
    page = h.run(lambda: h.client.submissions.list(limit=1))
    items = h.run(lambda: page.to_list())
    assert len(items) == 2


def test_get_next_page_past_the_end_raises_index_error(make_harness) -> None:
    h = make_harness(entries=[{"json": page_of([OBJ(1)])}])
    page = h.run(lambda: h.client.submissions.list())

    with pytest.raises(IndexError):
        h.run(lambda: page.get_next_page())


def test_get_next_page_returns_next_page(make_harness) -> None:
    h = make_harness(
        entries=[
            {"json": page_of([OBJ(1)], limit=1, has_more=True)},
            {"json": page_of([OBJ(2)], limit=1, offset=1, has_more=False)},
        ]
    )
    page = h.run(lambda: h.client.submissions.list(limit=1))
    second = h.run(lambda: page.get_next_page())

    assert _ids(second.data) == ["sub_2"]
    assert not second.has_next_page()


def test_next_page_params_none_on_last_page(make_harness) -> None:
    h = make_harness(entries=[{"json": page_of([OBJ(1)])}])
    page = h.run(lambda: h.client.submissions.list())
    assert page.next_page_params() is None


def test_broken_response_payload_is_tolerated(make_harness) -> None:
    # A response without a data list must degrade to an empty page, not crash.
    h = make_harness(entries=[{"json": {"pagination": {"has_more": False}}}])
    page = h.run(lambda: h.client.submissions.list())
    assert page.data == []
    assert not page.has_next_page()


def test_raw_payload_preserved(make_harness) -> None:
    h = make_harness(entries=[{"json": page_of([{"id": "sub_1", "future_field": 42}])}])
    page = h.run(lambda: h.client.submissions.list())
    assert page.data[0].raw["future_field"] == 42
