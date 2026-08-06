"""Flask app using the sync client and verifying webhooks.

Install and run::

    pip install -r requirements.txt
    SUPDESK_API_KEY=sk_live_... flask --app app run

The webhook endpoint verifies ``X-SupDesk-Signature`` against
``request.get_data()`` — the raw body. ``request.get_json()`` would
re-serialize and break the signature.
"""

from __future__ import annotations

from flask import Flask, jsonify, request

from supdesk import SupDesk, SupDeskAPIError, SupDeskSignatureVerificationError
from supdesk.webhooks import construct_event_from_headers

# this should be an env variable, not hard-coded in production
WEBHOOK_SECRET = "whsec_..."  # your webhook secret

app = Flask(__name__)


@app.post("/api/submission")
def create_submission():
    payload = request.get_json(silent=True) or {}
    with SupDesk() as client:
        created = client.submissions.create(
            type="feature",
            title=payload.get("title", ""),
            email=payload.get("email", ""),
        )
    return jsonify({"id": created.id, "title": created.title}), 201


@app.post("/webhooks/supdesk")
def webhook():
    try:
        event = construct_event_from_headers(request.get_data(), request.headers, WEBHOOK_SECRET)
    except SupDeskSignatureVerificationError:
        return "", 401

    if event.event == "message.created":
        print("new message:", event.data.get("id"))
    return "", 200


@app.get("/api/feedback")
def list_feedback():
    with SupDesk() as client:
        try:
            titles = [item.title for item in client.feedback.list(status="planned", limit=20)]
        except SupDeskAPIError as error:
            return jsonify({"error": error.message}), error.status
    return jsonify({"count": len(titles), "titles": titles})
