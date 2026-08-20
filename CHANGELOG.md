# Changelog

All notable changes to this project are documented here. This project follows
[semantic versioning](https://semver.org/); while the major version is `0`, the minor
slot carries breaking changes.

## 0.2.0

### Removed

- `ForbiddenError` and the `"forbidden"` entry in `SUPDESK_ERROR_CODES`. SupDesk no
  longer returns the `forbidden` code — write access is available on every plan, and the
  plan gate was the only thing that raised it. A 403 from anywhere else (a proxy, a WAF)
  now arrives as the base `SupDeskAPIError` with its status and body intact.

  Delete any `except ForbiddenError:` clause; `except SupDeskAPIError:` covers it.
  `from supdesk import ForbiddenError` now fails loudly at import. If instead you catch it
  as `supdesk.ForbiddenError`, that shape fails only while handling another exception —
  grep for it before upgrading.

### Added

- `"backlog"` in `PostStatus`, accepted by `submissions.list(status=...)` and
  `feedback.list(status=...)`.
- `is_private` and `moderation_status` on `Submission` and `Feedback`, plus the
  `ModerationStatus` alias (`published`, `pending`, `spam`). Every post created through
  the API now runs the same spam assessment as a portal submission; a held post triggers
  no notifications until a team member clears it in the console.
- `"ar"`, `"he"` and `"hi"` in `Locale`, bringing it to the eleven the API accepts.

### Changed

- Writes no longer require a paid plan. The docstrings, README and examples throughout
  say so.

## 0.1.0

Initial release.

- `SupDesk` (sync) and `AsyncSupDesk` (async) clients over a shared transport core, with
  `httpx` as the only runtime dependency.
- Nine resources: `submissions`, `feedback`, `changelog`, `messages`, `waitlist`,
  `beta.programs`, `beta.testers`, `articles` and `article_categories`.
- Auto-paging `Page` / `AsyncPage` over the `{"data": [...], "pagination": {...}}`
  envelope.
- Typed error hierarchy under `SupDeskError`, dispatching on the documented error code
  before falling back to HTTP status.
- Retries with exponential backoff and jitter, honouring `Retry-After`; `limit_reached`
  is never retried and `POST` is not replayed unless `retry_unsafe_methods=True`.
- Webhook signature verification (`hmac` + `hashlib`, constant-time), with
  `construct_event` and `construct_event_from_headers`.
