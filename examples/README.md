# Examples

Runnable integrations for the `supdesk` SDK. These are **not** part of the
published package — they live in the source repository only, so the wheel and
sdist stay dependency-free.

Install the SDK once (any of the following):

```bash
pip install supdesk                 # from PyPI
pip install -e ".[dev]"             # editable, from the repo root
```

Every example reads `SUPDESK_API_KEY` from the environment, and most read a
webhook secret the same way. Point a webhook in the [SupDesk dashboard](https://docs.supdesk.app)
at the URL shown for each app.

| Example | Framework | Client | How to run |
| --- | --- | --- | --- |
| `plain/` | none | sync + async | `SUPDESK_API_KEY=sk_... python examples/plain/basic_usage.py` |
| `fastapi/` | FastAPI | async | `pip install -r examples/fastapi/requirements.txt` then `SUPDESK_API_KEY=sk_... uvicorn app:app --app-dir examples/fastapi --reload` |
| `django/` | Django | sync | `pip install -r examples/django/requirements.txt` then `SUPDESK_API_KEY=sk_... python examples/django/manage.py runserver` |
| `flask/` | Flask | sync | `pip install -r examples/flask/requirements.txt` then `SUPDESK_API_KEY=sk_... flask --app examples/flask/app run` |

## Webhooks

Each framework example verifies the `X-SupDesk-Signature` header against the
**raw request body** before doing anything with the event:

- **FastAPI**: `await request.body()`
- **Django**: `request.body`
- **Flask**: `request.get_data()`

Re-serializing the body (e.g. `await request.json()` or `request.get_json()`)
changes whitespace and key order and will always fail verification.
