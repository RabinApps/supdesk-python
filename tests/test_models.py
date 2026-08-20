"""Response-model parsing: the fields, the defaults, and the tolerance for drift."""

from __future__ import annotations

import pytest

from supdesk.types import Feedback, Submission

PAYLOAD = {
    "id": "sub_1",
    "type": "bug",
    "title": "Export button unresponsive on Safari",
    "body": "Clicking Export does nothing.",
    "status": "backlog",
    "is_private": True,
    "moderation_status": "pending",
    "created_at": "2026-07-01T09:12:00Z",
}


@pytest.mark.parametrize("model", [Submission, Feedback])
def test_moderation_fields_round_trip(model) -> None:
    post = model.from_dict(PAYLOAD)
    assert post.is_private is True
    assert post.moderation_status == "pending"
    assert post.status == "backlog"
    assert post.raw == PAYLOAD


@pytest.mark.parametrize("model", [Submission, Feedback])
def test_moderation_fields_default_when_absent(model) -> None:
    # An older mock, or a payload from before the fields existed, must still parse.
    post = model.from_dict({"id": "sub_1", "title": "No moderation block"})
    assert post.is_private is False
    assert post.moderation_status == ""


@pytest.mark.parametrize("model", [Submission, Feedback])
def test_held_post_differs_from_published(model) -> None:
    held = model.from_dict(PAYLOAD)
    published = model.from_dict({**PAYLOAD, "is_private": False, "moderation_status": "published"})
    assert held != published
    assert published.moderation_status == "published"


@pytest.mark.parametrize("model", [Submission, Feedback])
def test_unknown_server_field_is_kept_in_raw(model) -> None:
    # A field this SDK version does not model is a runtime detail, not a crash.
    post = model.from_dict({**PAYLOAD, "sentiment_score": 0.8})
    assert post.moderation_status == "pending"
    assert post.raw["sentiment_score"] == 0.8
