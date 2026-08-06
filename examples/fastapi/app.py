"""FastAPI app using the async client and verifying webhooks.

Install and run::

    pip install -r requirements.txt
    SUPDESK_API_KEY=sk_live_... uvicorn app:app --reload

The webhook endpoint verifies the ``X-SupDesk-Signature`` header against the
*raw* request body — never ``await request.json()``, which re-serializes and
breaks the signature — then dispatches on ``event.event``.
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response, status
from pydantic import BaseModel

from supdesk import AsyncSupDesk, SupDeskSignatureVerificationError
from supdesk.webhooks import Webhooks


class FeedbackIn(BaseModel):
    title: str
    email: str
    body: str | None = None


@asynccontextmanager
async def lifespan(_: FastAPI):
    app.state.supdesk = AsyncSupDesk()
    yield
    await app.state.supdesk.aclose()


app = FastAPI(lifespan=lifespan)


@app.post("/api/feedback", status_code=status.HTTP_201_CREATED)
async def create_feedback(feedback: FeedbackIn) -> dict:
    client: AsyncSupDesk = app.state.supdesk
    created = await client.feedback.create(
        title=feedback.title,
        email=feedback.email,
        body=feedback.body,
    )
    return {"id": created.id, "title": created.title}


@app.post("/webhooks/supdesk")
async def webhook(request: Request) -> Response:
    webhooks = Webhooks("whsec_...")  # your webhook secret
    try:
        event = webhooks.construct_from_headers(await request.body(), request.headers)
    except SupDeskSignatureVerificationError:
        return Response(status_code=status.HTTP_401_UNAUTHORIZED)

    if event.event == "post.created":
        print("new submission:", event.data.get("id"))
    elif event.event == "beta_feedback.created":
        print("new beta feedback")
    return Response(status_code=status.HTTP_200_OK)
