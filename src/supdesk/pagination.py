"""Auto-paging over SupDesk's ``{"data": [...], "pagination": {...}}`` envelope."""

from __future__ import annotations

from dataclasses import dataclass
from typing import (
    Any,
    AsyncIterator,
    Awaitable,
    Callable,
    Dict,
    Generic,
    Iterator,
    List,
    Optional,
    TypeVar,
)

__all__ = ["AsyncPage", "Page", "PaginationMeta"]

T = TypeVar("T")


@dataclass(frozen=True)
class PaginationMeta:
    """The ``pagination`` object every SupDesk list endpoint returns."""

    limit: int
    offset: int
    has_more: bool

    @classmethod
    def from_dict(cls, payload: Any, fallback_count: int = 0) -> PaginationMeta:
        if not isinstance(payload, dict):
            return cls(limit=fallback_count, offset=0, has_more=False)

        return cls(
            limit=int(payload.get("limit", fallback_count)),
            offset=int(payload.get("offset", 0)),
            has_more=bool(payload.get("has_more", False)),
        )


class _BasePage(Generic[T]):
    """State and paging arithmetic shared by the sync and async pages."""

    def __init__(
        self,
        response: Any,
        params: Dict[str, Any],
        parse: Callable[[Any], T],
    ) -> None:
        raw_data = response.get("data") if isinstance(response, dict) else None
        items = raw_data if isinstance(raw_data, list) else []

        #: The items on *this* page. Iterating the page walks every page.
        self.data: List[T] = [parse(item) for item in items]
        #: Limit, offset and ``has_more`` as reported by the server.
        self.pagination = PaginationMeta.from_dict(
            response.get("pagination") if isinstance(response, dict) else None,
            fallback_count=len(self.data),
        )
        self._params = params
        self._parse = parse

    def has_next_page(self) -> bool:
        """Whether another page exists.

        An empty page is treated as the end even when the server says
        ``has_more``. Trusting the flag alone would spin forever against a buggy
        or racing response, which is a much worse failure than stopping one page
        early.
        """
        return self.pagination.has_more and len(self.data) > 0

    def next_page_params(self) -> Optional[Dict[str, Any]]:
        """Query parameters that would fetch the next page, or ``None``."""
        if not self.has_next_page():
            return None

        return {
            **self._params,
            # Advance by what was actually returned rather than by `limit`, so a
            # short page never causes items to be skipped.
            "offset": self.pagination.offset + len(self.data),
            "limit": self.pagination.limit,
        }

    def __len__(self) -> int:
        return len(self.data)

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}(items={len(self.data)}, "
            f"offset={self.pagination.offset}, has_more={self.pagination.has_more})"
        )


class Page(_BasePage[T]):
    """One page of results, which also knows how to fetch the next one.

    Iterating a page walks *every* remaining page, so callers rarely need to
    touch offsets by hand::

        for submission in client.submissions.list(status="open"):
            print(submission.title)

        page = client.submissions.list()
        page.data          # just this page
        page.pagination    # PaginationMeta(limit=20, offset=0, has_more=True)
    """

    def __init__(
        self,
        response: Any,
        fetch_page: Callable[[Dict[str, Any]], Any],
        params: Dict[str, Any],
        parse: Callable[[Any], T],
    ) -> None:
        super().__init__(response, params, parse)
        self._fetch_page = fetch_page

    def get_next_page(self) -> Page[T]:
        """Fetch the next page. Raises :class:`IndexError` if there is not one."""
        params = self.next_page_params()
        if params is None:
            raise IndexError("No next page: this is the last page of results.")

        return Page(self._fetch_page(params), self._fetch_page, params, self._parse)

    def __iter__(self) -> Iterator[T]:
        """Iterate every item across every remaining page."""
        page = self
        while True:
            yield from page.data
            if not page.has_next_page():
                return
            page = page.get_next_page()

    def to_list(self) -> List[T]:
        """Collect every remaining item into a list.

        Convenience for small result sets — this buys the whole collection into
        memory and issues one request per page, so prefer iteration for large
        ones.
        """
        return list(self)


class AsyncPage(_BasePage[T]):
    """The async counterpart of :class:`Page`.

    ::

        async for submission in await client.submissions.list(status="open"):
            print(submission.title)
    """

    def __init__(
        self,
        response: Any,
        fetch_page: Callable[[Dict[str, Any]], Awaitable[Any]],
        params: Dict[str, Any],
        parse: Callable[[Any], T],
    ) -> None:
        super().__init__(response, params, parse)
        self._fetch_page = fetch_page

    async def get_next_page(self) -> AsyncPage[T]:
        """Fetch the next page. Raises :class:`IndexError` if there is not one."""
        params = self.next_page_params()
        if params is None:
            raise IndexError("No next page: this is the last page of results.")

        return AsyncPage(await self._fetch_page(params), self._fetch_page, params, self._parse)

    async def __aiter__(self) -> AsyncIterator[T]:
        """Iterate every item across every remaining page."""
        page = self
        while True:
            for item in page.data:
                yield item
            if not page.has_next_page():
                return
            page = await page.get_next_page()

    async def to_list(self) -> List[T]:
        """Collect every remaining item into a list."""
        return [item async for item in self]
