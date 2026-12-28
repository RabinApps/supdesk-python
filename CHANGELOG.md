# Changelog

All notable changes to this project are documented here. This project follows
[semantic versioning](https://semver.org/); while the major version is `0`, the minor
slot carries breaking changes.

## 0.3.0

### Breaking

- `messages.update` returns `Thread`, not `ThreadWithMessages`. The API never sent
  `messages` in that response, so the list was always empty.
- Response fields the API can send as `null` are now annotated `str | None`: `body` on posts
  and changelog entries, `Thread.subject`, `Article.excerpt`, `ArticleSearchResult.snippet`,
  `ArticleCategory.description`, and `version`, `summary`, `access_url` and
  `access_instructions` on `BetaProgram`. Runtime values have not changed.
- `status` on beta program and tester parameters is a `Literal` rather than `str`.
- A 403 with the `forbidden` code raises `ForbiddenError`, which is back after its removal in
  0.2.0: the API returns the code when a key lacks a scope. It subclasses `SupDeskAPIError`,
  so existing handlers still catch it.
- `MAX_REQUEST_BYTES` is 1,000,000, the limit the API enforces, not 1,048,576.

### Added

- `customers`: `list`, `get`, `create`, `update` (including linking), `unlink` and `delete`.
- `events.list`, the project's change feed.
- `submissions` and `feedback`: `update`, `delete`, and `device` on create.
- `messages`: `claim`, `release`, `handoff`, `list_notes` and `add_note`.
- `messages.list` filters `priority`, `claimed`, `external_id`, `updated_after`, `sort` and
  `order`; `sender`, `priority`, `external_id` and `notify` on `messages.create`; `priority`
  on `messages.update`; `notify` on `messages.add_message`.
- The `wont_fix` thread status, `priority`, `moderation_status`, `external_id`,
  `claimed_by_key_id`, `claimed_at` and `updated_at` on `Thread`, `agent_name` on `Message`,
  and `device_context` on posts.
- `idempotency_key` in `request_options`, which also makes a failed `POST` safe to retry, and
  `if_match` on `messages.update`.
- `ConflictError` (409), `PreconditionFailedError` (412) and `error.details`.
- Webhooks: `event.id`, the `post.merged` event, and `verify_webhook_signature_v2`,
  `construct_event_v2` and `construct_event_v2_from_headers`, which reject replayed deliveries.
- `ChangelogLocale`, the 26 languages a changelog entry accepts, `BetaProgramStatus` and
  `BetaTesterStatus`.

### Fixed

- The docs for changelog labels. The API accepts only `new`, `improved` and `fixed`, in
  lowercase, and silently drops anything else.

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
