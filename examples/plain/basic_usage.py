"""Plain Python usage, no web framework required.

Install the SDK and run with your API key::

    pip install supdesk
    SUPDESK_API_KEY=sk_live_... python basic_usage.py

The key can also be passed explicitly: ``SupDesk(api_key="sk_live_...")``.
"""

from __future__ import annotations

import asyncio

from supdesk import AsyncSupDesk, SupDesk, SupDeskAPIError, SupDeskTimeoutError


def sync_example() -> None:
    """The synchronous client, for scripts and CLI tools."""
    with SupDesk() as client:
        created = client.feedback.create(
            title="Dark mode is missing",
            email="alice@example.com",
            body="Please add a dark mode toggle to the dashboard.",
            locale="en",
        )
        print(f"created feedback {created.id}")
        # Every post created through the API runs the same spam assessment as a
        # portal submission. A held post notifies nobody until a team member
        # clears it in the console.
        if created.moderation_status != "published":
            print(f"  held for moderation: {created.moderation_status}")

        # Iterating a list walks every page automatically.
        for entry in client.changelog.list(locale="en", limit=10):
            print(entry.title)

        # Or hold one page and step through it manually.
        page = client.submissions.list(status="backlog", limit=5)
        print(f"page of {len(page.data)}: offset {page.pagination.offset}")
        for submission in page.data:
            visibility = "private" if submission.is_private else "public"
            print(f"  {submission.title} [{visibility}/{submission.moderation_status}]")
        if page.has_next_page():
            next_page = page.get_next_page()
            print(f"next page holds {len(next_page.data)} entries")


async def async_example() -> None:
    """The async client, for asyncio applications."""

    async def run() -> None:
        async with AsyncSupDesk() as client:
            created = await client.submissions.create(
                type="bug",
                title="Export fails on large files",
                email="bob@example.com",
            )
            print(f"created submission {created.id}")

            async for entry in await client.changelog.list(locale="de", limit=10):
                print(entry.title)

    await run()


def error_handling() -> None:
    """Errors are typed, so each failure mode can be handled differently."""
    with SupDesk() as client:
        try:
            client.feedback.get("fb_does_not_exist")
        except SupDeskAPIError as error:
            # 404 -> NotFoundError, 401 -> UnauthorizedError, 429 -> RateLimitedError ...
            print(f"{error.status} {error.code}: {error.message}")
        except SupDeskTimeoutError:
            print("the request timed out")


if __name__ == "__main__":
    sync_example()
    asyncio.run(async_example())
    error_handling()
