"""Webhook signing and verification."""

from __future__ import annotations

import hashlib
import hmac
import json
import time

import pytest

from supdesk.errors import SupDeskSignatureVerificationError
from supdesk.webhooks import (
    SUPDESK_SIGNATURE_HEADER,
    WebhookEvent,
    Webhooks,
    compute_webhook_signature,
    construct_event,
    construct_event_from_headers,
    construct_event_v2,
    construct_event_v2_from_headers,
    verify_webhook_signature,
    verify_webhook_signature_v2,
)

SECRET = "whsec_test_secret"
PAYLOAD_STR = json.dumps(
    {
        "event": "post.created",
        "timestamp": "2026-01-01T00:00:00Z",
        "project_id": "p_1",
        "data": {"id": "post_1"},
    },
    separators=(",", ":"),
)
PAYLOAD_BYTES = PAYLOAD_STR.encode("utf-8")


def _sign(payload, secret=SECRET):
    return (
        "sha256="
        + hmac.new(
            secret.encode("utf-8"),
            payload if isinstance(payload, bytes) else payload.encode(),
            hashlib.sha256,
        ).hexdigest()
    )


def test_compute_signature_matches_manual_hmac() -> None:
    assert compute_webhook_signature(PAYLOAD_STR, SECRET) == _sign(PAYLOAD_STR)


def test_compute_signature_format() -> None:
    signature = compute_webhook_signature(PAYLOAD_STR, SECRET)
    assert signature.startswith("sha256=")
    assert len(signature) == len("sha256=") + 64


def test_round_trip_sign_and_verify() -> None:
    signature = compute_webhook_signature(PAYLOAD_STR, SECRET)
    assert verify_webhook_signature(PAYLOAD_STR, signature, SECRET) is True


def test_tampered_payload_fails() -> None:
    signature = compute_webhook_signature(PAYLOAD_STR, SECRET)
    tampered = PAYLOAD_STR.replace("post.created", "post.updated")
    assert verify_webhook_signature(tampered, signature, SECRET) is False


def test_wrong_secret_fails() -> None:
    signature = compute_webhook_signature(PAYLOAD_STR, "whsec_other")
    assert verify_webhook_signature(PAYLOAD_STR, signature, SECRET) is False


def test_bytes_and_str_payloads_are_equivalent() -> None:
    signature = compute_webhook_signature(PAYLOAD_BYTES, SECRET)
    assert verify_webhook_signature(PAYLOAD_STR, signature, SECRET) is True
    assert verify_webhook_signature(PAYLOAD_BYTES, signature, SECRET) is True


@pytest.mark.parametrize(
    "signature",
    [
        "",
        "sha256=",
        "sha256=zzzz",
        "sha1=abc",
        "not-a-signature",
        "sha256=abc",  # too short
        "sha256=" + "f" * 63,
    ],
)
def test_malformed_signatures_verify_false_never_raise(signature) -> None:
    assert verify_webhook_signature(PAYLOAD_STR, signature, SECRET) is False


def test_empty_secret_fails() -> None:
    signature = compute_webhook_signature(PAYLOAD_STR, "")
    assert verify_webhook_signature(PAYLOAD_STR, signature, SECRET) is False


def test_uppercase_hex_header_accepted() -> None:
    signature = _sign(PAYLOAD_STR).replace("sha256=", "SHA256=")
    assert verify_webhook_signature(PAYLOAD_STR, signature, SECRET) is True


def test_construct_event_returns_typed_event() -> None:
    event = construct_event(PAYLOAD_STR, _sign(PAYLOAD_STR), SECRET)
    assert isinstance(event, WebhookEvent)
    assert event.event == "post.created"
    assert event.timestamp == "2026-01-01T00:00:00Z"
    assert event.project_id == "p_1"
    assert event.data == {"id": "post_1"}


def test_construct_event_raises_on_mismatch() -> None:
    with pytest.raises(SupDeskSignatureVerificationError):
        construct_event(PAYLOAD_STR, _sign("different"), SECRET)


def test_construct_event_raises_on_verified_but_unparseable() -> None:
    # Verified body that is not JSON.
    payload = b"not json"
    signature = _sign(payload)
    with pytest.raises(SupDeskSignatureVerificationError):
        construct_event(payload, signature, SECRET)


def test_construct_event_raises_on_verified_but_not_object() -> None:
    payload = b'["an", "array"]'
    signature = _sign(payload)
    with pytest.raises(SupDeskSignatureVerificationError):
        construct_event(payload, signature, SECRET)


def test_construct_event_from_headers_round_trip() -> None:
    signature = compute_webhook_signature(PAYLOAD_STR, SECRET)
    headers = {"X-SupDesk-Signature": signature}
    event = construct_event_from_headers(PAYLOAD_STR, headers, SECRET)
    assert event.event == "post.created"


def test_header_lookup_is_case_insensitive() -> None:
    signature = compute_webhook_signature(PAYLOAD_STR, SECRET)
    for header_name in (
        "X-SupDesk-Signature",
        "x-supdesk-signature",
        "X-SUPDESK-SIGNATURE",
    ):
        event = construct_event_from_headers(PAYLOAD_STR, {header_name: signature}, SECRET)
        assert event.event == "post.created"


def test_construct_event_from_headers_missing_header_raises() -> None:
    with pytest.raises(SupDeskSignatureVerificationError):
        construct_event_from_headers(PAYLOAD_STR, {}, SECRET)


def test_constant_header_name_is_exported() -> None:
    assert SUPDESK_SIGNATURE_HEADER == "X-SupDesk-Signature"


def test_webhooks_class_binds_all_helpers() -> None:
    webhooks = Webhooks(SECRET)

    signature = webhooks.compute(PAYLOAD_STR)
    assert webhooks.verify(PAYLOAD_STR, signature) is True
    assert webhooks.verify(PAYLOAD_STR, signature + "0") is False

    event = webhooks.construct(PAYLOAD_STR, signature)
    assert event.event == "post.created"

    event = webhooks.construct_from_headers(PAYLOAD_STR, {"x-supdesk-signature": signature})
    assert event.project_id == "p_1"


def test_webhooks_class_rejects_tampering() -> None:
    webhooks = Webhooks(SECRET)
    signature = webhooks.compute(PAYLOAD_STR)
    with pytest.raises(SupDeskSignatureVerificationError):
        webhooks.construct(PAYLOAD_STR.replace("post", "comment"), signature)


def test_event_data_preserves_unknown_fields() -> None:
    payload = json.dumps(
        {
            "event": "csat_survey.completed",
            "timestamp": "t",
            "project_id": "p",
            "data": {"rating": 5, "future": True},
        }
    )
    event = construct_event(payload, _sign(payload), SECRET)
    assert event.data == {"rating": 5, "future": True}


def test_event_tolerates_missing_fields() -> None:
    event = WebhookEvent.from_dict({})
    assert event.event == ""
    assert event.timestamp is None
    assert event.project_id == ""
    assert event.data == {}


def _v2(offset: int = 0) -> tuple[str, str]:
    timestamp = str(int(time.time()) + offset)
    return _sign(f"{timestamp}.{PAYLOAD_STR}"), timestamp


@pytest.mark.parametrize("payload", [PAYLOAD_STR, PAYLOAD_BYTES])
def test_v2_round_trip(payload) -> None:
    signature, timestamp = _v2()
    assert verify_webhook_signature_v2(payload, signature, timestamp, SECRET) is True
    assert verify_webhook_signature_v2(payload, signature, timestamp, "other") is False
    assert construct_event_v2(payload, signature, timestamp, SECRET).event == "post.created"


@pytest.mark.parametrize("offset", [-310, 310])
def test_v2_rejects_a_timestamp_outside_the_tolerance(offset) -> None:
    signature, timestamp = _v2(offset)
    assert verify_webhook_signature_v2(PAYLOAD_STR, signature, timestamp, SECRET) is False
    assert (
        verify_webhook_signature_v2(PAYLOAD_STR, signature, timestamp, SECRET, tolerance=600)
        is True
    )


@pytest.mark.parametrize("timestamp", ["", "1e9", "-1", "nan", "9" * 5000])
def test_v2_rejects_a_malformed_timestamp(timestamp) -> None:
    signature = _sign(f"{timestamp}.{PAYLOAD_STR}")
    assert verify_webhook_signature_v2(PAYLOAD_STR, signature, timestamp, SECRET) is False


def test_v2_signature_covers_the_timestamp() -> None:
    signature, timestamp = _v2(-100)
    with pytest.raises(SupDeskSignatureVerificationError):
        construct_event_v2(PAYLOAD_STR, signature, str(int(timestamp) + 100), SECRET)


def test_v2_from_headers() -> None:
    signature, timestamp = _v2()
    headers = {"x-supdesk-signature-v2": signature, "X-SupDesk-Timestamp": timestamp}
    assert construct_event_v2_from_headers(PAYLOAD_STR, headers, SECRET).project_id == "p_1"
    assert Webhooks(SECRET).construct_v2_from_headers(PAYLOAD_STR, headers).project_id == "p_1"

    with pytest.raises(SupDeskSignatureVerificationError):
        construct_event_v2_from_headers(PAYLOAD_STR, {"X-SupDesk-Signature": signature}, SECRET)
