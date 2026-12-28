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
    # ── added in 0.3.0 ───────────────────────────────────────────────────────
    (
        "submissions.update",
        lambda c: c.submissions.update("sub_1", status="done", is_private=False, body=""),
        OBJECT_RESPONSE,
        "PATCH",
        "/v1/submissions/sub_1",
        "",
        {"status": "done", "is_private": False, "body": ""},
    ),
    (
        "submissions.delete",
        lambda c: c.submissions.delete("sub_1"),
        NO_CONTENT,
        "DELETE",
        "/v1/submissions/sub_1",
        "",
        None,
    ),
    (
        "feedback.update",
        lambda c: c.feedback.update("fb_1", status="done", is_private=False, body=""),
        OBJECT_RESPONSE,
        "PATCH",
        "/v1/feedback/fb_1",
        "",
        {"status": "done", "is_private": False, "body": ""},
    ),
    (
        "feedback.delete",
        lambda c: c.feedback.delete("fb_1"),
        NO_CONTENT,
        "DELETE",
        "/v1/feedback/fb_1",
        "",
        None,
    ),
    (
        "submissions.create with a device",
        lambda c: c.submissions.create(
            type="bug", title="T", email="a@example.com", device={"os": "iOS"}
        ),
        OBJECT_RESPONSE,
        "POST",
        "/v1/submissions",
        "",
        {"type": "bug", "title": "T", "email": "a@example.com", "device": {"os": "iOS"}},
    ),
    (
        "feedback.create with a device",
        lambda c: c.feedback.create(title="T", email="a@example.com", device={"appVersion": "2.0"}),
        OBJECT_RESPONSE,
        "POST",
        "/v1/feedback",
        "",
        {"title": "T", "email": "a@example.com", "device": {"appVersion": "2.0"}},
    ),
    (
        "changelog.create in a changelog-only locale",
        lambda c: c.changelog.create(title="v2", locale="pt"),
        OBJECT_RESPONSE,
        "POST",
        "/v1/changelog",
        "",
        {"title": "v2", "locale": "pt"},
    ),
    (
        "messages.list with queue filters",
        lambda c: c.messages.list(
            priority="high",
            claimed=False,
            external_id="crm-42",
            updated_after="2026-07-01T00:00:00Z",
            sort="updated_at",
            order="asc",
        ),
        LIST_RESPONSE,
        "GET",
        "/v1/messages",
        "priority=high&claimed=false&external_id=crm-42&updated_after=2026-07-01T00%3A00%3A00Z&sort=updated_at&order=asc",
        None,
    ),
    (
        "messages.create for a customer",
        lambda c: c.messages.create(
            email="a@example.com",
            body="Help",
            sender="end_user",
            priority="urgent",
            external_id="crm-42",
            notify=False,
        ),
        OBJECT_RESPONSE,
        "POST",
        "/v1/messages",
        "",
        {
            "email": "a@example.com",
            "body": "Help",
            "sender": "end_user",
            "priority": "urgent",
            "external_id": "crm-42",
            "notify": False,
        },
    ),
    (
        "messages.update to wont_fix",
        lambda c: c.messages.update("thr_1", status="wont_fix", priority="low"),
        OBJECT_RESPONSE,
        "PATCH",
        "/v1/messages/thr_1",
        "",
        {"status": "wont_fix", "priority": "low"},
    ),
    (
        "messages.add_message without notifying",
        lambda c: c.messages.add_message("thr_1", body="On it", notify=False),
        OBJECT_RESPONSE,
        "POST",
        "/v1/messages/thr_1/messages",
        "",
        {"body": "On it", "notify": False},
    ),
    (
        "messages.claim",
        lambda c: c.messages.claim("thr_1"),
        OBJECT_RESPONSE,
        "POST",
        "/v1/messages/thr_1/claim",
        "",
        {},
    ),
    (
        "messages.claim by force",
        lambda c: c.messages.claim("thr_1", force=True),
        OBJECT_RESPONSE,
        "POST",
        "/v1/messages/thr_1/claim",
        "",
        {"force": True},
    ),
    (
        "messages.release",
        lambda c: c.messages.release("thr_1"),
        OBJECT_RESPONSE,
        "POST",
        "/v1/messages/thr_1/release",
        "",
        {},
    ),
    (
        "messages.release by force",
        lambda c: c.messages.release("thr_1", force=True),
        OBJECT_RESPONSE,
        "POST",
        "/v1/messages/thr_1/release",
        "",
        {"force": True},
    ),
    (
        "messages.handoff",
        lambda c: c.messages.handoff("thr_1", note="Charged twice", to="billing"),
        OBJECT_RESPONSE,
        "POST",
        "/v1/messages/thr_1/handoff",
        "",
        {"note": "Charged twice", "to": "billing"},
    ),
    (
        "messages.list_notes",
        lambda c: c.messages.list_notes("thr_1", limit=200, cursor="abc"),
        LIST_RESPONSE,
        "GET",
        "/v1/messages/thr_1/notes",
        "limit=200&cursor=abc",
        None,
    ),
    (
        "messages.add_note",
        lambda c: c.messages.add_note("thr_1", body="Checked logs"),
        OBJECT_RESPONSE,
        "POST",
        "/v1/messages/thr_1/notes",
        "",
        {"body": "Checked logs"},
    ),
    (
        "customers.list",
        lambda c: c.customers.list(q="jamie", limit=5),
        LIST_RESPONSE,
        "GET",
        "/v1/customers",
        "q=jamie&limit=5",
        None,
    ),
    (
        "customers.get",
        lambda c: c.customers.get("cus_1"),
        OBJECT_RESPONSE,
        "GET",
        "/v1/customers/cus_1",
        "",
        None,
    ),
    (
        "customers.create",
        lambda c: c.customers.create(email="a@example.com", name="Jamie"),
        OBJECT_RESPONSE,
        "POST",
        "/v1/customers",
        "",
        {"email": "a@example.com", "name": "Jamie"},
    ),
    (
        "customers.update",
        lambda c: c.customers.update("cus_1", primary_customer_id="cus_2"),
        OBJECT_RESPONSE,
        "PATCH",
        "/v1/customers/cus_1",
        "",
        {"primary_customer_id": "cus_2"},
    ),
    (
        "customers.unlink",
        lambda c: c.customers.unlink("cus_1"),
        OBJECT_RESPONSE,
        "PATCH",
        "/v1/customers/cus_1",
        "",
        {"primary_customer_id": None},
    ),
    (
        "customers.delete",
        lambda c: c.customers.delete("cus_1"),
        NO_CONTENT,
        "DELETE",
        "/v1/customers/cus_1",
        "",
        None,
    ),
    (
        "events.list",
        lambda c: c.events.list(after=1280, type="thread.reopened", limit=100),
        LIST_RESPONSE,
        "GET",
        "/v1/events",
        "after=1280&type=thread.reopened&limit=100",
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
        "customers": client.customers,
        "events": client.events,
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


def test_notes_and_events_keep_the_cursor_outside_data(make_harness) -> None:
    h = make_harness(
        entries=[
            {"json": {"data": [{"id": "n_1", "body": "hi"}], "next_cursor": "older"}},
            {
                "json": {
                    "data": [{"id": 7, "type": "post.updated"}],
                    "pagination": {"limit": 25, "has_more": True, "next_cursor": 7},
                }
            },
        ]
    )
    notes = h.run(lambda: h.client.messages.list_notes("thr_1"))
    assert (notes.data[0].body, notes.next_cursor) == ("hi", "older")

    events = h.run(lambda: h.client.events.list())
    assert (events.data[0].id, events.data[0].type) == (7, "post.updated")
    assert events.pagination.next_cursor == 7
    assert events.pagination.has_more is True


def test_nested_models_are_parsed(make_harness) -> None:
    h = make_harness(
        entries=[
            {"json": {"data": {"thread": {"id": "thr_1"}, "note": {"id": "n_1"}}}},
            {"json": {"data": {"id": "cus_1", "linked_customers": [{"id": "cus_2"}]}}},
        ]
    )
    handoff = h.run(lambda: h.client.messages.handoff("thr_1", note="x"))
    assert (handoff.thread.id, handoff.note.id) == ("thr_1", "n_1")

    customer = h.run(lambda: h.client.customers.get("cus_1"))
    assert customer.linked_customers[0].id == "cus_2"


def test_if_match_is_sent_alongside_other_headers(make_harness) -> None:
    h = make_harness(entries=[{"json": {"data": {}}}])
    options = {"headers": {"x-trace": "abc"}}
    h.run(
        lambda: h.client.messages.update(
            "thr_1",
            status="closed",
            if_match="2026-03-01T10:00:00.123456+00:00",
            request_options=options,
        )
    )
    assert h.calls[0].headers["if-match"] == "2026-03-01T10:00:00.123456+00:00"
    assert h.calls[0].headers["x-trace"] == "abc"
    assert options == {"headers": {"x-trace": "abc"}}


def test_idempotency_key_is_sent_and_makes_a_post_retryable(make_harness, monkeypatch) -> None:
    monkeypatch.setattr("supdesk._http.backoff_delay", lambda **_: 0)
    h = make_harness(entries=[{"status": 503}, {"json": {"data": {"id": "thr_1"}}}])
    thread = h.run(
        lambda: h.client.messages.create(
            email="a@example.com", request_options={"idempotency_key": "job-1"}
        )
    )
    assert thread.id == "thr_1"
    assert [call.headers["idempotency-key"] for call in h.calls] == ["job-1", "job-1"]
    assert h.calls[0].content == h.calls[1].content
