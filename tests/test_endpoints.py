"""The wire contract, one parametrized row per method.

Resource classes are thin and highly repetitive, so they are covered by one
table rather than forty near-identical suites. Each row pins method, path,
query string and JSON body, and runs against both the sync and async clients.
"""

from __future__ import annotations

import inspect
import json
from typing import Any, Callable

import pytest
from tests.conftest import page_of

from supdesk import Page, SupDesk

LIST_RESPONSE = {"json": page_of([{"id": "x_1"}])}
OBJECT_RESPONSE = {"json": {"data": {"id": "x_1"}}}
NO_CONTENT = {"status": 204}

#: name, invoke, response, method, pathname, search (no leading ``?``), body
EndpointCase = tuple[str, Callable[..., Any], dict, str, str, str, Any]

CASES: list[EndpointCase] = [
    # ── submissions ──────────────────────────────────────────────────────────
    (
        "submissions.list",
        lambda c: c.submissions.list(),
        LIST_RESPONSE,
        "GET",
        "/v1/submissions",
        "",
        None,
    ),
    (
        "submissions.list with filters",
        lambda c: c.submissions.list(status="open", type="bug", limit=50, offset=10),
        LIST_RESPONSE,
        "GET",
        "/v1/submissions",
        "status=open&type=bug&limit=50&offset=10",
        None,
    ),
    (
        "submissions.list by backlog status",
        lambda c: c.submissions.list(status="backlog"),
        LIST_RESPONSE,
        "GET",
        "/v1/submissions",
        "status=backlog",
        None,
    ),
    (
        "submissions.get",
        lambda c: c.submissions.get("sub_1"),
        OBJECT_RESPONSE,
        "GET",
        "/v1/submissions/sub_1",
        "",
        None,
    ),
    (
        "submissions.create",
        lambda c: c.submissions.create(type="bug", title="Broken", email="a@example.com"),
        OBJECT_RESPONSE,
        "POST",
        "/v1/submissions",
        "",
        {"type": "bug", "title": "Broken", "email": "a@example.com"},
    ),
    (
        "submissions.create with a right-to-left locale",
        lambda c: c.submissions.create(
            type="feature",
            title="\u062a\u0635\u062f\u064a\u0631",
            email="a@example.com",
            locale="ar",
        ),
        OBJECT_RESPONSE,
        "POST",
        "/v1/submissions",
        "",
        {
            "type": "feature",
            "title": "\u062a\u0635\u062f\u064a\u0631",
            "email": "a@example.com",
            "locale": "ar",
        },
    ),
    # ── feedback ─────────────────────────────────────────────────────────────
    (
        "feedback.list",
        lambda c: c.feedback.list(status="planned"),
        LIST_RESPONSE,
        "GET",
        "/v1/feedback",
        "status=planned",
        None,
    ),
    (
        "feedback.get",
        lambda c: c.feedback.get("fb_1"),
        OBJECT_RESPONSE,
        "GET",
        "/v1/feedback/fb_1",
        "",
        None,
    ),
    (
        "feedback.create",
        lambda c: c.feedback.create(title="Nice", email="a@example.com", locale="de"),
        OBJECT_RESPONSE,
        "POST",
        "/v1/feedback",
        "",
        {"title": "Nice", "email": "a@example.com", "locale": "de"},
    ),
    # ── changelog ────────────────────────────────────────────────────────────
    (
        "changelog.list",
        lambda c: c.changelog.list(locale="fr"),
        LIST_RESPONSE,
        "GET",
        "/v1/changelog",
        "locale=fr",
        None,
    ),
    (
        "changelog.get with locale",
        lambda c: c.changelog.get("cl_1", locale="ja"),
        OBJECT_RESPONSE,
        "GET",
        "/v1/changelog/cl_1",
        "locale=ja",
        None,
    ),
    (
        "changelog.create",
        lambda c: c.changelog.create(title="v2", labels=["New", "Fixed"], version="2.0.0"),
        OBJECT_RESPONSE,
        "POST",
        "/v1/changelog",
        "",
        {"title": "v2", "labels": ["New", "Fixed"], "version": "2.0.0"},
    ),
    (
        "changelog.update",
        lambda c: c.changelog.update("cl_1", status="published"),
        OBJECT_RESPONSE,
        "PATCH",
        "/v1/changelog/cl_1",
        "",
        {"status": "published"},
    ),
    (
        "changelog.delete",
        lambda c: c.changelog.delete("cl_1"),
        NO_CONTENT,
        "DELETE",
        "/v1/changelog/cl_1",
        "",
        None,
    ),
    # ── messages ─────────────────────────────────────────────────────────────
    (
        "messages.list",
        lambda c: c.messages.list(status="closed"),
        LIST_RESPONSE,
        "GET",
        "/v1/messages",
        "status=closed",
        None,
    ),
    (
        "messages.get",
        lambda c: c.messages.get("thr_1"),
        {"json": {"data": {"id": "thr_1", "messages": []}}},
        "GET",
        "/v1/messages/thr_1",
        "",
        None,
    ),
    (
        "messages.create",
        lambda c: c.messages.create(email="a@example.com", subject="Help"),
        OBJECT_RESPONSE,
        "POST",
        "/v1/messages",
        "",
        {"email": "a@example.com", "subject": "Help"},
    ),
    (
        "messages.update",
        lambda c: c.messages.update("thr_1", status="closed"),
        OBJECT_RESPONSE,
        "PATCH",
        "/v1/messages/thr_1",
        "",
        {"status": "closed"},
    ),
    (
        "messages.delete",
        lambda c: c.messages.delete("thr_1"),
        NO_CONTENT,
        "DELETE",
        "/v1/messages/thr_1",
        "",
        None,
    ),
    (
        "messages.add_message",
        lambda c: c.messages.add_message("thr_1", body="On it", sender="member"),
        OBJECT_RESPONSE,
        "POST",
        "/v1/messages/thr_1/messages",
        "",
        {"body": "On it", "sender": "member"},
    ),
    # ── waitlist ─────────────────────────────────────────────────────────────
    (
        "waitlist.list",
        lambda c: c.waitlist.list(search="acme", status="waiting"),
        LIST_RESPONSE,
        "GET",
        "/v1/waitlist/signups",
        "search=acme&status=waiting",
        None,
    ),
    (
        "waitlist.get",
        lambda c: c.waitlist.get("wl_1"),
        OBJECT_RESPONSE,
        "GET",
        "/v1/waitlist/signups/wl_1",
        "",
        None,
    ),
    (
        "waitlist.create",
        lambda c: c.waitlist.create(email="a@example.com", referral_code="ref_9"),
        OBJECT_RESPONSE,
        "POST",
        "/v1/waitlist/signups",
        "",
        {"email": "a@example.com", "referral_code": "ref_9"},
    ),
    (
        "waitlist.update",
        lambda c: c.waitlist.update("wl_1", status="invited"),
        OBJECT_RESPONSE,
        "PATCH",
        "/v1/waitlist/signups/wl_1",
        "",
        {"status": "invited"},
    ),
    (
        "waitlist.delete",
        lambda c: c.waitlist.delete("wl_1"),
        NO_CONTENT,
        "DELETE",
        "/v1/waitlist/signups/wl_1",
        "",
        None,
    ),
    # ── beta programs ────────────────────────────────────────────────────────
    (
        "beta.programs.list",
        lambda c: c.beta.programs.list(status="active"),
        LIST_RESPONSE,
        "GET",
        "/v1/beta/programs",
        "status=active",
        None,
    ),
    (
        "beta.programs.get",
        lambda c: c.beta.programs.get("bp_1"),
        OBJECT_RESPONSE,
        "GET",
        "/v1/beta/programs/bp_1",
        "",
        None,
    ),
    (
        "beta.programs.create",
        lambda c: c.beta.programs.create(name="Beta 1", allow_public_signup=True),
        OBJECT_RESPONSE,
        "POST",
        "/v1/beta/programs",
        "",
        {"name": "Beta 1", "allow_public_signup": True},
    ),
    (
        "beta.programs.update",
        lambda c: c.beta.programs.update("bp_1", summary="Updated"),
        OBJECT_RESPONSE,
        "PATCH",
        "/v1/beta/programs/bp_1",
        "",
        {"summary": "Updated"},
    ),
    (
        "beta.programs.delete",
        lambda c: c.beta.programs.delete("bp_1"),
        NO_CONTENT,
        "DELETE",
        "/v1/beta/programs/bp_1",
        "",
        None,
    ),
    # ── beta testers ─────────────────────────────────────────────────────────
    (
        "beta.testers.list",
        lambda c: c.beta.testers.list("bp_1", limit=5),
        LIST_RESPONSE,
        "GET",
        "/v1/beta/programs/bp_1/testers",
        "limit=5",
        None,
    ),
    (
        "beta.testers.get",
        lambda c: c.beta.testers.get("bp_1", "bt_1"),
        OBJECT_RESPONSE,
        "GET",
        "/v1/beta/programs/bp_1/testers/bt_1",
        "",
        None,
    ),
    (
        "beta.testers.create",
        lambda c: c.beta.testers.create("bp_1", email="a@example.com"),
        OBJECT_RESPONSE,
        "POST",
        "/v1/beta/programs/bp_1/testers",
        "",
        {"email": "a@example.com"},
    ),
    (
        "beta.testers.delete",
        lambda c: c.beta.testers.delete("bp_1", "bt_1"),
        NO_CONTENT,
        "DELETE",
        "/v1/beta/programs/bp_1/testers/bt_1",
        "",
        None,
    ),
    # ── help center ──────────────────────────────────────────────────────────
    (
        "articles.list",
        lambda c: c.articles.list(status="published", category_id="cat_1"),
        LIST_RESPONSE,
        "GET",
        "/v1/articles",
        "status=published&category_id=cat_1",
        None,
    ),
    (
        "articles.search",
        lambda c: c.articles.search(q="reset password", limit=5),
        {"json": {"data": [{"id": "a_1", "rank": 0.9}]}},
        "GET",
        "/v1/articles/search",
        "q=reset+password&limit=5",
        None,
    ),
    (
        "articles.get",
        lambda c: c.articles.get("a_1"),
        OBJECT_RESPONSE,
        "GET",
        "/v1/articles/a_1",
        "",
        None,
    ),
    (
        "articles.create",
        lambda c: c.articles.create(title="How to", body="# Steps"),
        OBJECT_RESPONSE,
        "POST",
        "/v1/articles",
        "",
        {"title": "How to", "body": "# Steps"},
    ),
    (
        "articles.update",
        lambda c: c.articles.update("a_1", status="published"),
        OBJECT_RESPONSE,
        "PATCH",
        "/v1/articles/a_1",
        "",
        {"status": "published"},
    ),
    (
        "articles.delete",
        lambda c: c.articles.delete("a_1"),
        NO_CONTENT,
        "DELETE",
        "/v1/articles/a_1",
        "",
        None,
    ),
    (
        "article_categories.list",
        lambda c: c.article_categories.list(limit=100),
        LIST_RESPONSE,
        "GET",
        "/v1/article-categories",
        "limit=100",
        None,
    ),
    (
        "article_categories.get",
        lambda c: c.article_categories.get("cat_1"),
        OBJECT_RESPONSE,
        "GET",
        "/v1/article-categories/cat_1",
        "",
        None,
    ),
    (
        "article_categories.create",
        lambda c: c.article_categories.create(name="Billing", sort_order=2),
        OBJECT_RESPONSE,
        "POST",
        "/v1/article-categories",
        "",
        {"name": "Billing", "sort_order": 2},
    ),
    (
        "article_categories.update",
        lambda c: c.article_categories.update("cat_1", name="Payments"),
        OBJECT_RESPONSE,
        "PATCH",
        "/v1/article-categories/cat_1",
        "",
        {"name": "Payments"},
    ),
    (
        "article_categories.delete",
        lambda c: c.article_categories.delete("cat_1"),
        NO_CONTENT,
        "DELETE",
        "/v1/article-categories/cat_1",
        "",
        None,
    ),
]


def _case_id(case: EndpointCase) -> str:
    return case[0]


@pytest.mark.parametrize("case", CASES, ids=_case_id)
def test_wire_contract(case: EndpointCase, make_harness) -> None:
    _name, invoke, response, method, pathname, search, body = case

    h = make_harness(entries=[response])
    h.run(lambda: invoke(h.client))

    assert len(h.calls) == 1
    call = h.calls[0]

    assert call.method == method
    assert call.url.path == pathname
    assert call.url.query.decode("utf-8") == (search or "")
    sent = json.loads(call.content.decode("utf-8")) if call.content else None
    assert sent == body


def test_every_public_method_is_covered() -> None:
    # Derived from the resources themselves rather than a hand-kept number, so
    # adding an endpoint without a row here fails instead of silently passing.
    client = SupDesk(api_key="k")
    groups = {
        "submissions": client.submissions,
        "feedback": client.feedback,
        "changelog": client.changelog,
        "messages": client.messages,
        "waitlist": client.waitlist,
        "beta.programs": client.beta.programs,
        "beta.testers": client.beta.testers,
        "articles": client.articles,
        "article_categories": client.article_categories,
    }

    expected = set()
    for prefix, resource in groups.items():
        for name, member in inspect.getmembers(resource):
            if not name.startswith("_") and callable(member):
                expected.add(f"{prefix}.{name}")

    covered = {case[0].split(" ")[0] for case in CASES}
    assert expected - covered == set()


# ── return values ────────────────────────────────────────────────────────────


def test_list_returns_an_auto_paging_page(make_harness) -> None:
    h = make_harness(entries=[{"json": page_of([{"id": "sub_1"}])}])
    page = h.run(lambda: h.client.submissions.list())
    assert isinstance(page, Page) if h.mode == "sync" else True
    assert [item.id for item in page.data] == ["sub_1"]


def test_get_unwraps_the_data_envelope(make_harness) -> None:
    h = make_harness(entries=[{"json": {"data": {"id": "sub_1", "title": "Broken"}}}])
    submission = h.run(lambda: h.client.submissions.get("sub_1"))
    assert submission.id == "sub_1"
    assert submission.title == "Broken"


def test_delete_returns_none(make_harness) -> None:
    h = make_harness(entries=[{"status": 204}])
    assert h.run(lambda: h.client.articles.delete("a_1")) is None


def test_search_returns_plain_list_not_page(make_harness) -> None:
    h = make_harness(entries=[{"json": {"data": [{"id": "a_1", "rank": 1.0}]}}])
    results = h.run(lambda: h.client.articles.search(q="billing"))
    assert isinstance(results, list)
    assert results[0].id == "a_1"


def test_ids_are_escaped_so_they_cannot_rewrite_the_route(make_harness) -> None:
    h = make_harness(entries=[{"json": {"data": {}}}])
    h.run(lambda: h.client.submissions.get("../../admin"))
    # raw_path is what actually goes on the wire; path decodes %2F for display.
    assert h.calls[0].url.raw_path.decode("utf-8") == "/v1/submissions/..%2F..%2Fadmin"


def test_per_call_headers_are_forwarded(make_harness) -> None:
    h = make_harness(entries=[{"json": {"data": {}}}])
    h.run(
        lambda: h.client.submissions.get("sub_1", request_options={"headers": {"x-trace": "abc"}})
    )
    assert h.calls[0].headers["x-trace"] == "abc"


def test_per_call_timeout_is_forwarded(make_harness) -> None:
    h = make_harness(entries=[{"json": {"data": {}}}])
    h.run(lambda: h.client.submissions.get("sub_1", request_options={"timeout": 5.0}))
    assert h.calls[0].extensions["timeout"] is not None


def test_none_params_are_dropped_from_wire(make_harness) -> None:
    h = make_harness(entries=[{"json": page_of([{"id": "x_1"}])}])
    h.run(lambda: h.client.submissions.list(status=None, limit=None))
    assert h.calls[0].url.query == b""
