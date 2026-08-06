"""Views showing the sync client and raw-body webhook verification.

The webhook verifies ``X-SupDesk-Signature`` against ``request.body`` — the
exact bytes Django received. A JSON request parser would re-serialize the body
and break the signature.
"""

from __future__ import annotations

from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from supdesk import SupDesk, SupDeskSignatureVerificationError
from supdesk.webhooks import construct_event_from_headers

# this should be an env variable or Django setting, not hard-coded in production
WEBHOOK_SECRET = "whsec_..."  # your webhook secret


def feedback_summary(_request):
    """A synchronous SupDesk call straight from a view."""
    with SupDesk() as client:
        titles = [item.title for item in client.feedback.list(status="planned", limit=20)]
    return JsonResponse({"count": len(titles), "titles": titles})


@csrf_exempt
@require_POST
def webhook(request):
    """Verify the signature, then dispatch on the event type."""
    try:
        event = construct_event_from_headers(request.body, request.headers, WEBHOOK_SECRET)
    except SupDeskSignatureVerificationError:
        return HttpResponse(status=401)

    if event.event == "waitlist_signup.joined":
        print("new signup:", event.data.get("email"))
    return HttpResponse(status=200)
