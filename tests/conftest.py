"""Shared fixtures: a replaying mock transport, envelope builders, and a
sync/async harness so one test body covers both clients.

The handler is the Python analogue of the JavaScript client's mock-fetch.ts —
it replays a queue of responses in order, records every request, and raises
loudly when a test fires more requests than it queued.
"""

from __future__ import annotations

import asyncio
import inspect
from typing import Any, Callable, Union

import httpx
import pytest

from supdesk import AsyncSupDesk, SupDesk
from supdesk._http import DEFAULT_BASE_URL

#: A queued response spec, or a transport error to raise (network failure).
MockEntry = Union[dict[str, Any], Exception]

__all__ = ["error_envelope", "harness", "page_of", "response_for"]


def response_for(entry: MockEntry) -> httpx.Response:
    """Turn a response spec into an ``httpx.Response``.

    A 204/205 must not carry a body. ``text`` wins over ``json``. Missing
    bodies become an empty 200.
    """
    if isinstance(entry, BaseException):
        raise entry

    status = entry.get("status", 200)
    headers = httpx.Headers(entry.get("headers") or {})
    text = entry.get("text")
    json = entry.get("json")

    if status in (204, 205):
        return httpx.Response(status, headers=headers)
    if text is not None:
        return httpx.Response(status, text=text, headers=headers)
    if json is not None:
        headers.setdefault("content-type", "application/json")
        return httpx.Response(status, json=json, headers=headers)
    return httpx.Response(status, headers=headers)


def page_of(data: list[Any], **overrides: Any) -> dict[str, Any]:
    """Build a ``{data, pagination}`` list envelope."""
    return {
        "data": data,
        "pagination": {
            "limit": overrides.pop("limit", 20),
            "offset": overrides.pop("offset", 0),
            "has_more": overrides.pop("has_more", False),
        },
    }


def error_envelope(code: str, message: str | None = None) -> dict[str, Any]:
    """Build a SupDesk error envelope."""
    return {"error": {"code": code, "message": message or f"{code} occurred"}}


class ClientHarness:
    """Binds a sync or async client to a replaying mock transport.

    ``run(fn)`` executes ``fn()`` directly for the sync client and via
    ``asyncio.run`` for the async one, so a single test body covers both.
    """

    def __init__(
        self,
        mode: str,
        *,
        entries: list[MockEntry] | None = None,
        api_key: str = "sd_test_key",
        base_url: str = DEFAULT_BASE_URL,
        **client_kwargs: Any,
    ) -> None:
        self.mode = mode
        self.api_key = api_key
        self.base_url = base_url
        self.client_kwargs = client_kwargs
        self.queue: list[MockEntry] = list(entries or [])
        self.calls: list[httpx.Request] = []

        self.client: SupDesk | AsyncSupDesk = self._build()

    def _handler(self, request: httpx.Request) -> httpx.Response:
        self.calls.append(request)

        if not self.queue:
            raise AssertionError(
                f"mock transport: request #{len(self.calls)} to {request.url} "
                "had no queued response."
            )

        entry = self.queue.pop(0)
        return response_for(entry)

    def _build(self) -> SupDesk | AsyncSupDesk:
        transport = httpx.MockTransport(self._handler)

        if self.mode == "sync":
            return SupDesk(
                api_key=self.api_key,
                base_url=self.base_url,
                http_client=httpx.Client(transport=transport),
                **self.client_kwargs,
            )

        return AsyncSupDesk(
            api_key=self.api_key,
            base_url=self.base_url,
            http_client=httpx.AsyncClient(transport=transport),
            **self.client_kwargs,
        )

    def run(self, fn: Callable[[], Any]) -> Any:
        result = fn()
        if self.mode == "async":
            if not inspect.isawaitable(result):
                raise TypeError("async harness: fn() must return an awaitable.")
            return asyncio.run(result)
        return result


@pytest.fixture(params=["sync", "async"], ids=["sync", "async"])
def harness(request: pytest.FixtureRequest) -> str:
    """Parametrize a test over both clients; the value is the mode name."""
    return request.param


@pytest.fixture
def make_harness(harness: str) -> Callable[..., ClientHarness]:
    """Build a :class:`ClientHarness` bound to the parametrized mode.

    ::

        def test_thing(make_harness):
            h = make_harness(entries=[...])
            result = h.run(lambda: h.client.submissions.get("sub_1"))
    """

    def build(**kwargs: Any) -> ClientHarness:
        return ClientHarness(harness, **kwargs)

    return build
