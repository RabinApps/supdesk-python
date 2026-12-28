"""The people who contact you."""

from __future__ import annotations

from .._query import encode_path_segment
from ..pagination import AsyncPage, Page
from ..types.customers import Customer, CustomerWithLinks
from ._base import APIResource, AsyncAPIResource, RequestOptions

__all__ = ["AsyncCustomers", "Customers"]


def _customer_path(customer_id: str) -> str:
    return f"/customers/{encode_path_segment(customer_id)}"


class Customers(APIResource):
    """``/customers`` — available whichever features the project has on."""

    def list(
        self,
        *,
        q: str | None = None,
        limit: int | None = None,
        offset: int | None = None,
        request_options: RequestOptions | None = None,
    ) -> Page[Customer]:
        """``GET /customers`` — auto-paging. ``q`` searches name and email."""
        params = self._query({"q": q, "limit": limit, "offset": offset})
        return self._list_page(Customer, "/customers", params, request_options)

    def get(
        self, customer_id: str, *, request_options: RequestOptions | None = None
    ) -> CustomerWithLinks:
        """``GET /customers/{id}``"""
        return self._get_model(
            CustomerWithLinks, "GET", _customer_path(customer_id), options=request_options
        )

    def create(
        self,
        *,
        email: str,
        name: str | None = None,
        request_options: RequestOptions | None = None,
    ) -> Customer:
        """``POST /customers`` — returns the existing customer for a known email."""
        payload = self._body({"email": email, "name": name})
        return self._get_model(
            Customer, "POST", "/customers", body=payload, options=request_options
        )

    def update(
        self,
        customer_id: str,
        *,
        name: str | None = None,
        primary_customer_id: str | None = None,
        request_options: RequestOptions | None = None,
    ) -> CustomerWithLinks:
        """``PATCH /customers/{id}`` — rename, or link to another customer.

        ``primary_customer_id`` marks this customer as the same person as that
        one; :meth:`unlink` undoes it. ``name=""`` clears the name.
        """
        payload = self._body({"name": name, "primary_customer_id": primary_customer_id})
        return self._get_model(
            CustomerWithLinks,
            "PATCH",
            _customer_path(customer_id),
            body=payload,
            options=request_options,
        )

    def unlink(
        self, customer_id: str, *, request_options: RequestOptions | None = None
    ) -> CustomerWithLinks:
        """``PATCH /customers/{id}`` — stop treating it as the same person as another."""
        return self._get_model(
            CustomerWithLinks,
            "PATCH",
            _customer_path(customer_id),
            body={"primary_customer_id": None},
            options=request_options,
        )

    def delete(self, customer_id: str, *, request_options: RequestOptions | None = None) -> None:
        """``DELETE /customers/{id}`` — needs the ``admin`` scope.

        **Also deletes the customer's threads, posts and satisfaction ratings.**
        To stop grouping two customers, use :meth:`unlink` instead.
        """
        self._no_content("DELETE", _customer_path(customer_id), options=request_options)


class AsyncCustomers(AsyncAPIResource):
    """``/customers`` — available whichever features the project has on."""

    async def list(
        self,
        *,
        q: str | None = None,
        limit: int | None = None,
        offset: int | None = None,
        request_options: RequestOptions | None = None,
    ) -> AsyncPage[Customer]:
        """``GET /customers`` — auto-paging. ``q`` searches name and email."""
        params = self._query({"q": q, "limit": limit, "offset": offset})
        return await self._list_page(Customer, "/customers", params, request_options)

    async def get(
        self, customer_id: str, *, request_options: RequestOptions | None = None
    ) -> CustomerWithLinks:
        """``GET /customers/{id}``"""
        return await self._get_model(
            CustomerWithLinks, "GET", _customer_path(customer_id), options=request_options
        )

    async def create(
        self,
        *,
        email: str,
        name: str | None = None,
        request_options: RequestOptions | None = None,
    ) -> Customer:
        """``POST /customers`` — returns the existing customer for a known email."""
        payload = self._body({"email": email, "name": name})
        return await self._get_model(
            Customer, "POST", "/customers", body=payload, options=request_options
        )

    async def update(
        self,
        customer_id: str,
        *,
        name: str | None = None,
        primary_customer_id: str | None = None,
        request_options: RequestOptions | None = None,
    ) -> CustomerWithLinks:
        """``PATCH /customers/{id}`` — rename, or link to another customer.

        ``primary_customer_id`` marks this customer as the same person as that
        one; :meth:`unlink` undoes it. ``name=""`` clears the name.
        """
        payload = self._body({"name": name, "primary_customer_id": primary_customer_id})
        return await self._get_model(
            CustomerWithLinks,
            "PATCH",
            _customer_path(customer_id),
            body=payload,
            options=request_options,
        )

    async def unlink(
        self, customer_id: str, *, request_options: RequestOptions | None = None
    ) -> CustomerWithLinks:
        """``PATCH /customers/{id}`` — stop treating it as the same person as another."""
        return await self._get_model(
            CustomerWithLinks,
            "PATCH",
            _customer_path(customer_id),
            body={"primary_customer_id": None},
            options=request_options,
        )

    async def delete(
        self, customer_id: str, *, request_options: RequestOptions | None = None
    ) -> None:
        """``DELETE /customers/{id}`` — needs the ``admin`` scope.

        **Also deletes the customer's threads, posts and satisfaction ratings.**
        To stop grouping two customers, use :meth:`unlink` instead.
        """
        await self._no_content("DELETE", _customer_path(customer_id), options=request_options)
