"""The people who contact you."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .common import Model, NotRequired, PaginationParams, TypedDict

__all__ = [
    "Customer",
    "CustomerCreateParams",
    "CustomerListParams",
    "CustomerUpdateParams",
    "CustomerWithLinks",
    "LinkedCustomer",
]


@dataclass(frozen=True)
class Customer(Model):
    id: str = ""
    email: str = ""
    name: str | None = None
    #: ISO 8601 timestamp.
    created_at: str | None = None
    #: Set when this customer is linked to another as the same person.
    primary_customer_id: str | None = None


@dataclass(frozen=True)
class LinkedCustomer(Model):
    id: str = ""
    email: str = ""
    name: str | None = None


@dataclass(frozen=True)
class CustomerWithLinks(Customer):
    """A customer fetched by id or updated, which includes the customers linked to it."""

    linked_customers: list[LinkedCustomer] = field(default_factory=list)

    @classmethod
    def from_dict(cls, payload: Any) -> CustomerWithLinks:
        customer = super().from_dict(payload)
        items = customer.raw.get("linked_customers")
        linked = [
            LinkedCustomer.from_dict(item) for item in (items if isinstance(items, list) else [])
        ]
        object.__setattr__(customer, "linked_customers", linked)
        return customer


class CustomerListParams(PaginationParams, total=False):
    #: Searches name and email.
    q: str


class CustomerCreateParams(TypedDict):
    email: str
    name: NotRequired[str]


class CustomerUpdateParams(TypedDict, total=False):
    #: ``""`` clears it.
    name: str
    #: Links this customer to another as the same person.
    primary_customer_id: str
