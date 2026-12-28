"""The top-level client classes.

``SupDesk`` is the synchronous client and ``AsyncSupDesk`` the asynchronous
one. They share every non-I/O decision — headers, retries, error taxonomy,
pagination — through :mod:`supdesk._http`, so nothing behaves differently on
the two code paths except the ``await``.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from typing import Any

import httpx

from ._http import (
    DEFAULT_BASE_URL,
    DEFAULT_TIMEOUT,
    AsyncHttpClient,
    HttpClient,
)
from ._retry import DEFAULT_MAX_RETRIES
from .errors import SupDeskConfigurationError
from .resources import (
    ArticleCategories,
    Articles,
    AsyncArticleCategories,
    AsyncArticles,
    AsyncBeta,
    AsyncChangelog,
    AsyncCustomers,
    AsyncEvents,
    AsyncFeedbackResource,
    AsyncMessages,
    AsyncSubmissions,
    AsyncWaitlist,
    Beta,
    Changelog,
    Customers,
    Events,
    FeedbackResource,
    Messages,
    Submissions,
    Waitlist,
)

__all__ = ["AsyncSupDesk", "SupDesk"]

_ENV_API_KEY = "SUPDESK_API_KEY"


def _resolve_api_key(api_key: str | None) -> str:
    """``api_key`` argument first, then ``$SUPDESK_API_KEY``, else an error."""
    resolved = api_key or os.environ.get(_ENV_API_KEY)
    if not resolved:
        raise SupDeskConfigurationError(
            "No API key provided. Pass api_key=... or set the SUPDESK_API_KEY environment variable."
        )
    return resolved


class SupDesk:
    """Synchronous client for the SupDesk API.

    ::

        client = SupDesk()  # api_key or $SUPDESK_API_KEY
        for article in client.articles.list(status="published"):
            print(article.title)

        with client:
            client.submissions.list()
    """

    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float | None = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        retry_unsafe_methods: bool = False,
        default_headers: Mapping[str, str] | None = None,
        http_client: httpx.Client | None = None,
    ) -> None:
        self.api_key = _resolve_api_key(api_key)
        self.base_url = base_url
        self.timeout = timeout
        self.max_retries = max_retries
        self.retry_unsafe_methods = retry_unsafe_methods
        self.default_headers = dict(default_headers or {})

        transport = HttpClient(
            api_key=self.api_key,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
            retry_unsafe_methods=retry_unsafe_methods,
            default_headers=self.default_headers,
            http_client=http_client,
        )
        self._http = transport

        self.articles = Articles(transport)
        self.article_categories = ArticleCategories(transport)
        self.beta = Beta(transport)
        self.changelog = Changelog(transport)
        self.customers = Customers(transport)
        self.events = Events(transport)
        self.feedback = FeedbackResource(transport)
        self.messages = Messages(transport)
        self.submissions = Submissions(transport)
        self.waitlist = Waitlist(transport)

    def close(self) -> None:
        """Close the underlying connection pool, unless an ``httpx.Client`` was injected."""
        self._http.close()

    def __enter__(self) -> SupDesk:
        return self

    def __exit__(self, *exc_info: Any) -> None:
        self.close()


class AsyncSupDesk:
    """Asynchronous client for the SupDesk API.

    ::

        client = AsyncSupDesk()
        async for article in await client.articles.list(status="published"):
            print(article.title)

        async with client:
            await client.submissions.list()
    """

    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float | None = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        retry_unsafe_methods: bool = False,
        default_headers: Mapping[str, str] | None = None,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        self.api_key = _resolve_api_key(api_key)
        self.base_url = base_url
        self.timeout = timeout
        self.max_retries = max_retries
        self.retry_unsafe_methods = retry_unsafe_methods
        self.default_headers = dict(default_headers or {})

        transport = AsyncHttpClient(
            api_key=self.api_key,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
            retry_unsafe_methods=retry_unsafe_methods,
            default_headers=self.default_headers,
            http_client=http_client,
        )
        self._http = transport

        self.articles = AsyncArticles(transport)
        self.article_categories = AsyncArticleCategories(transport)
        self.beta = AsyncBeta(transport)
        self.changelog = AsyncChangelog(transport)
        self.customers = AsyncCustomers(transport)
        self.events = AsyncEvents(transport)
        self.feedback = AsyncFeedbackResource(transport)
        self.messages = AsyncMessages(transport)
        self.submissions = AsyncSubmissions(transport)
        self.waitlist = AsyncWaitlist(transport)

    async def aclose(self) -> None:
        """Close the underlying connection pool, unless an ``httpx.AsyncClient`` was injected."""
        await self._http.aclose()

    async def __aenter__(self) -> AsyncSupDesk:
        return self

    async def __aexit__(self, *exc_info: Any) -> None:
        await self.aclose()
