"""Verify SupDesk webhook signatures.

SupDesk signs every webhook with the HMAC-SHA256 of the raw request body using
your webhook secret::

    X-SupDesk-Signature: sha256=<hex digest>

The signature covers the body *exactly as it arrived over the wire* — byte for
byte. **Always pass the raw request body, never a re-serialized dict**: JSON
does not preserve key order, so any re-serialization will fail verification
even though it "looks" like the same payload.

Frameworks that expose the raw bytes directly:

- **Flask**: ``request.get_data()``
- **FastAPI / Starlette**: ``await request.body()``
- **Django**: ``request.body``

::

    signature = request.headers["X-SupDesk-Signature"]
    if verify_webhook_signature(payload, signature, secret):
        event = construct_event(payload, signature, secret)
"""

from __future__ import annotations

import hashlib
import hmac
import json
import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any, Literal, Union

from .errors import SupDeskSignatureVerificationError

__all__ = [
    "SUPDESK_SIGNATURE_HEADER",
    "WebhookEvent",
    "WebhookEventType",
    "Webhooks",
    "compute_webhook_signature",
    "construct_event",
    "construct_event_from_headers",
    "verify_webhook_signature",
]

#: The header SupDesk signs every webhook delivery with.
SUPDESK_SIGNATURE_HEADER = "X-SupDesk-Signature"

#: Every event type SupDesk documents.
WebhookEventType = Literal[
    "post.created",
    "post.updated",
    "post.deleted",
    "post.status_changed",
    "comment.created",
    "comment.updated",
    "comment.deleted",
    "message.created",
    "message.updated",
    "message.deleted",
    "beta_feedback.created",
    "beta_feedback.deleted",
    "waitlist_signup.created",
    "waitlist_signup.invited",
    "waitlist_signup.joined",
    "csat_survey.completed",
]

Payload = Union[str, bytes]

_SIGNATURE_RE = re.compile(r"^sha256=([0-9a-f]+)$", re.IGNORECASE)


def compute_webhook_signature(payload: Payload, secret: str) -> str:
    """Compute the ``sha256=<hex>`` signature SupDesk would send for a payload."""
    return "sha256=" + _digest(payload, secret)


def verify_webhook_signature(payload: Payload, signature: str, secret: str) -> bool:
    """Return whether ``signature`` matches ``payload`` under ``secret``.

    Never raises: a malformed or missing ``signature`` — or a missing secret —
    simply returns ``False``. The digest comparison is constant-time.
    """
    provided = _parse_signature(signature)
    if not provided or not secret:
        return False

    return hmac.compare_digest(provided, _digest(payload, secret))


def construct_event(
    payload: Payload,
    signature: str,
    secret: str,
) -> WebhookEvent:
    """Verify the signature and parse the event, or raise.

    :raises SupDeskSignatureVerificationError: signature mismatch.
    :raises SupDeskSignatureVerificationError: a *verified* body that is still
        not a valid webhook event (defensive: the signature proves SupDesk sent
        it, but the envelope may not match this version of the SDK).
    """
    if not verify_webhook_signature(payload, signature, secret):
        raise SupDeskSignatureVerificationError(
            "Webhook signature verification failed. Was the raw request body passed "
            "unchanged? Re-serialized JSON never verifies."
        )

    try:
        parsed = json.loads(payload if isinstance(payload, bytes) else payload or b"")
    except (ValueError, TypeError) as error:
        raise SupDeskSignatureVerificationError(
            "Webhook signature verified but the body is not valid JSON."
        ) from error

    if not isinstance(parsed, dict):
        raise SupDeskSignatureVerificationError(
            "Webhook signature verified but the body is not a JSON object."
        )

    return WebhookEvent.from_dict(parsed)


def construct_event_from_headers(
    payload: Payload,
    headers: Mapping[str, str],
    secret: str,
) -> WebhookEvent:
    """Read ``X-SupDesk-Signature`` case-insensitively and construct the event."""
    signature = _header(headers, "x-supdesk-signature")
    if signature is None:
        raise SupDeskSignatureVerificationError(
            "Missing X-SupDesk-Signature header on the webhook request."
        )
    return construct_event(payload, signature, secret)


class Webhooks:
    """Bound helpers for callers who handle signatures in more than one place.

    ::

        webhooks = Webhooks(secret)
        if webhooks.verify(payload, signature):
            event = webhooks.construct(payload, signature)
    """

    def __init__(self, secret: str) -> None:
        self.secret = secret

    def compute(self, payload: Payload) -> str:
        return compute_webhook_signature(payload, self.secret)

    def verify(self, payload: Payload, signature: str) -> bool:
        return verify_webhook_signature(payload, signature, self.secret)

    def construct(self, payload: Payload, signature: str) -> WebhookEvent:
        return construct_event(payload, signature, self.secret)

    def construct_from_headers(self, payload: Payload, headers: Mapping[str, str]) -> WebhookEvent:
        return construct_event_from_headers(payload, headers, self.secret)


@dataclass(frozen=True)
class WebhookEvent:
    """A parsed and verified webhook payload."""

    #: One of :data:`WebhookEventType`.
    event: str = ""
    #: ISO 8601 timestamp of when the event was created.
    timestamp: str | None = None
    project_id: str = ""
    #: The resource that changed — the untouched object SupDesk sent.
    data: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, payload: Mapping[str, Any]) -> WebhookEvent:
        raw_data = payload.get("data")
        return cls(
            event=payload.get("event", ""),
            timestamp=payload.get("timestamp"),
            project_id=payload.get("project_id", ""),
            data=dict(raw_data) if isinstance(raw_data, dict) else {},
        )


def _digest(payload: Payload, secret: str) -> str:
    body = payload if isinstance(payload, bytes) else payload.encode("utf-8")
    return hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()


def _parse_signature(signature: str) -> str | None:
    """Extract the lowercase hex digest from a ``sha256=…`` header value."""
    match = _SIGNATURE_RE.match(signature.strip())
    return match.group(1).lower() if match else None


def _header(headers: Mapping[str, str], name: str) -> str | None:
    lowered = name.lower()
    for key, value in headers.items():
        if key.lower() == lowered:
            return str(value)
    return None
