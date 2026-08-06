"""Client construction, config, and lifecycle."""

from __future__ import annotations

import httpx
import pytest

from supdesk import AsyncSupDesk, SupDesk
from supdesk._http import DEFAULT_BASE_URL
from supdesk.errors import SupDeskConfigurationError
from supdesk.resources import (
    ArticleCategories,
    Articles,
    AsyncArticleCategories,
    AsyncArticles,
    AsyncBeta,
    AsyncBetaPrograms,
    AsyncBetaTesters,
    AsyncChangelog,
    AsyncFeedbackResource,
    AsyncMessages,
    AsyncSubmissions,
    AsyncWaitlist,
    Beta,
    BetaPrograms,
    BetaTesters,
    Changelog,
    FeedbackResource,
    Messages,
    Submissions,
    Waitlist,
)


def test_api_key_argument_wins(monkeypatch) -> None:
    monkeypatch.setenv("SUPDESK_API_KEY", "from_env")
    client = SupDesk(api_key="from_arg")
    assert client.api_key == "from_arg"
    client.close()


def test_env_var_fallback(monkeypatch) -> None:
    monkeypatch.setenv("SUPDESK_API_KEY", "env_key")
    client = SupDesk()
    assert client.api_key == "env_key"
    client.close()


def test_missing_key_raises_configuration_error(monkeypatch) -> None:
    monkeypatch.delenv("SUPDESK_API_KEY", raising=False)
    with pytest.raises(SupDeskConfigurationError):
        SupDesk()
    with pytest.raises(SupDeskConfigurationError):
        SupDesk(api_key="")
    with pytest.raises(SupDeskConfigurationError):
        SupDesk(api_key=None)


def test_async_missing_key_raises(monkeypatch) -> None:
    monkeypatch.delenv("SUPDESK_API_KEY", raising=False)
    with pytest.raises(SupDeskConfigurationError):
        AsyncSupDesk()


def test_base_url_default() -> None:
    assert SupDesk(api_key="k").base_url == DEFAULT_BASE_URL
    SupDesk(api_key="k").close()


def test_base_url_override_with_trailing_slash(make_harness) -> None:
    h = make_harness(
        entries=[{"json": {"data": {"id": "sub_1"}}}], base_url="https://example.test/v1/"
    )
    h.run(lambda: h.client.submissions.get("sub_1"))
    assert str(h.calls[0].url).startswith("https://example.test/v1/submissions/sub_1")


def test_client_default_headers_are_sent(make_harness) -> None:
    h = make_harness(
        entries=[{"json": {"data": {"id": "sub_1"}}}], default_headers={"x-app": "svc"}
    )
    h.run(lambda: h.client.submissions.get("sub_1"))
    assert h.calls[0].headers["x-app"] == "svc"


def test_sync_close_and_context_manager() -> None:
    client = SupDesk(api_key="k")
    client.close()
    client.close()  # idempotent


def test_sync_context_manager_closes_without_error() -> None:
    with SupDesk(api_key="k") as client:
        assert isinstance(client, SupDesk)


def test_async_context_manager_closes() -> None:
    import asyncio

    async def go() -> None:
        async with AsyncSupDesk(api_key="k") as client:
            assert isinstance(client, AsyncSupDesk)
        await client.aclose()  # double close is idempotent

    asyncio.run(go())


def test_injected_http_client_is_not_closed(make_harness, harness) -> None:
    # The caller owns an injected client; close() must leave it usable.
    h = make_harness(entries=[{"json": {"data": {"id": "sub_1"}}}])
    client = h.client
    http = client._http._client

    if harness == "sync":
        client.close()
    else:
        h.run(lambda: client.aclose())

    assert not http.is_closed


def test_all_resource_accessors_attached(make_harness, harness) -> None:
    h = make_harness(entries=[])
    c = h.client

    if harness == "sync":
        assert isinstance(c.submissions, Submissions)
        assert isinstance(c.feedback, FeedbackResource)
        assert isinstance(c.changelog, Changelog)
        assert isinstance(c.messages, Messages)
        assert isinstance(c.waitlist, Waitlist)
        assert isinstance(c.beta, Beta)
        assert isinstance(c.beta.programs, BetaPrograms)
        assert isinstance(c.beta.testers, BetaTesters)
        assert isinstance(c.articles, Articles)
        assert isinstance(c.article_categories, ArticleCategories)
    else:
        assert isinstance(c.submissions, AsyncSubmissions)
        assert isinstance(c.feedback, AsyncFeedbackResource)
        assert isinstance(c.changelog, AsyncChangelog)
        assert isinstance(c.messages, AsyncMessages)
        assert isinstance(c.waitlist, AsyncWaitlist)
        assert isinstance(c.beta, AsyncBeta)
        assert isinstance(c.beta.programs, AsyncBetaPrograms)
        assert isinstance(c.beta.testers, AsyncBetaTesters)
        assert isinstance(c.articles, AsyncArticles)
        assert isinstance(c.article_categories, AsyncArticleCategories)


def test_injected_httpx_client_used(harness) -> None:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json={"data": {"id": "sub_1"}})

    if harness == "sync":
        client = SupDesk(
            api_key="k",
            http_client=httpx.Client(transport=httpx.MockTransport(handler)),
        )
        client.submissions.get("sub_1")
    else:
        import asyncio

        async def go() -> None:
            client = AsyncSupDesk(
                api_key="k",
                http_client=httpx.AsyncClient(transport=httpx.MockTransport(handler)),
            )
            await client.submissions.get("sub_1")

        asyncio.run(go())

    assert len(seen) == 1


def test_timeout_zero_disables(make_harness) -> None:
    # 0/None disables the timeout; construction must not reject it.
    h = make_harness(entries=[{"json": {"data": {"id": "sub_1"}}}], timeout=0)
    h.run(lambda: h.client.submissions.get("sub_1"))
