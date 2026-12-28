"""supdesk — server-side Python client for the SupDesk API.

Named exports only, mirroring the JavaScript client::

    from supdesk import SupDesk

    client = SupDesk()
    for submission in client.submissions.list(status="open"):
        print(submission.title)

Security: the API key grants full read/write access to your project and the
webhook secret lets anyone forge events that will pass verification. Keep both
server-side; never ship them in browser or mobile code, and never hard-code
them into a repository.
"""

from __future__ import annotations

from ._http import (
    DEFAULT_BASE_URL,
    DEFAULT_TIMEOUT,
    MAX_REQUEST_BYTES,
)
from ._retry import (
    BASE_RETRY_DELAY,
    DEFAULT_MAX_RETRIES,
    MAX_RETRY_DELAY,
)
from ._version import __version__
from .client import AsyncSupDesk, SupDesk
from .errors import (
    ConflictError,
    ErrorDetail,
    ForbiddenError,
    InternalServerError,
    InvalidRequestError,
    LimitReachedError,
    NotFoundError,
    PreconditionFailedError,
    RateLimitedError,
    RequestTooLargeError,
    SupDeskAPIError,
    SupDeskConfigurationError,
    SupDeskConnectionError,
    SupDeskError,
    SupDeskSignatureVerificationError,
    SupDeskTimeoutError,
    UnauthorizedError,
    create_api_error,
)
from .pagination import AsyncPage, Page, PaginationMeta
from .resources import (
    APIResource,
    ArticleCategories,
    Articles,
    AsyncAPIResource,
    AsyncArticleCategories,
    AsyncArticles,
    AsyncBeta,
    AsyncBetaPrograms,
    AsyncBetaTesters,
    AsyncChangelog,
    AsyncCustomers,
    AsyncEvents,
    AsyncFeedbackResource,
    AsyncMessages,
    AsyncSubmissions,
    AsyncWaitlist,
    Beta,
    BetaPrograms,
    BetaTesters,
    Changelog,
    Customers,
    Events,
    FeedbackResource,
    Messages,
    RequestOptions,
    Submissions,
    Waitlist,
)
from .types import *  # noqa: F403
from .webhooks import (
    DEFAULT_WEBHOOK_TOLERANCE,
    SUPDESK_EVENT_ID_HEADER,
    SUPDESK_SIGNATURE_HEADER,
    SUPDESK_SIGNATURE_V2_HEADER,
    SUPDESK_TIMESTAMP_HEADER,
    WebhookEvent,
    WebhookEventType,
    Webhooks,
    compute_webhook_signature,
    construct_event,
    construct_event_from_headers,
    construct_event_v2,
    construct_event_v2_from_headers,
    verify_webhook_signature,
    verify_webhook_signature_v2,
)

__all__ = [
    "BASE_RETRY_DELAY",
    "DEFAULT_BASE_URL",
    "DEFAULT_MAX_RETRIES",
    "DEFAULT_TIMEOUT",
    "DEFAULT_WEBHOOK_TOLERANCE",
    "MAX_REQUEST_BYTES",
    "MAX_RETRY_DELAY",
    "SUPDESK_EVENT_ID_HEADER",
    "SUPDESK_SIGNATURE_HEADER",
    "SUPDESK_SIGNATURE_V2_HEADER",
    "SUPDESK_TIMESTAMP_HEADER",
    "AsyncPage",
    "AsyncSupDesk",
    "ConflictError",
    "ErrorDetail",
    "ForbiddenError",
    "InternalServerError",
    "InvalidRequestError",
    "LimitReachedError",
    "NotFoundError",
    "Page",
    "PaginationMeta",
    "PreconditionFailedError",
    "RateLimitedError",
    "RequestTooLargeError",
    "SupDesk",
    "SupDeskAPIError",
    "SupDeskConfigurationError",
    "SupDeskConnectionError",
    "SupDeskError",
    "SupDeskSignatureVerificationError",
    "SupDeskTimeoutError",
    "UnauthorizedError",
    "WebhookEvent",
    "WebhookEventType",
    "Webhooks",
    "__version__",
    "compute_webhook_signature",
    "construct_event",
    "construct_event_from_headers",
    "construct_event_v2",
    "construct_event_v2_from_headers",
    "create_api_error",
    "verify_webhook_signature",
    "verify_webhook_signature_v2",
]

from .types import __all__ as _types_all

__all__ += _types_all

__all__ += [
    # Resource classes, for callers who want to use them directly.
    "APIResource",
    "ArticleCategories",
    "Articles",
    "AsyncAPIResource",
    "AsyncArticleCategories",
    "AsyncArticles",
    "AsyncBeta",
    "AsyncBetaPrograms",
    "AsyncBetaTesters",
    "AsyncChangelog",
    "AsyncCustomers",
    "AsyncEvents",
    "AsyncFeedbackResource",
    "AsyncMessages",
    "AsyncSubmissions",
    "AsyncWaitlist",
    "Beta",
    "BetaPrograms",
    "BetaTesters",
    "Changelog",
    "Customers",
    "Events",
    "FeedbackResource",
    "Messages",
    "RequestOptions",
    "Submissions",
    "Waitlist",
]

del _types_all
