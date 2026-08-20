"""Request parameter TypedDicts and response models.

Response models are frozen dataclasses that tolerate unknown and missing
fields; request params are ``TypedDict``s mirroring the documented request
bodies, exported so callers can build params programmatically and splat them
(``client.submissions.create(**params)``).
"""

from __future__ import annotations

from .beta import (
    BetaProgram,
    BetaProgramCreateParams,
    BetaProgramListParams,
    BetaProgramUpdateParams,
    BetaTester,
    BetaTesterCreateParams,
    BetaTesterListParams,
)
from .changelog import (
    ChangelogCreateParams,
    ChangelogEntry,
    ChangelogGetParams,
    ChangelogListParams,
    ChangelogStatus,
    ChangelogUpdateParams,
)
from .common import Locale, Model, ModerationStatus, PaginationParams, PostStatus
from .feedback import Feedback, FeedbackCreateParams, FeedbackListParams
from .help_center import (
    Article,
    ArticleCategory,
    ArticleCategoryCreateParams,
    ArticleCategoryListParams,
    ArticleCategoryUpdateParams,
    ArticleCreateParams,
    ArticleListParams,
    ArticleSearchParams,
    ArticleSearchResult,
    ArticleStatus,
    ArticleUpdateParams,
)
from .messages import (
    Message,
    MessageCreateParams,
    MessageSender,
    Thread,
    ThreadCreateParams,
    ThreadListParams,
    ThreadStatus,
    ThreadUpdateParams,
    ThreadWithMessages,
)
from .submissions import (
    Submission,
    SubmissionCreateParams,
    SubmissionListParams,
    SubmissionType,
)
from .waitlist import (
    WaitlistCreateParams,
    WaitlistListParams,
    WaitlistSignup,
    WaitlistStatus,
    WaitlistUpdateParams,
)

__all__ = [
    "Article",
    "ArticleCategory",
    "ArticleCategoryCreateParams",
    "ArticleCategoryListParams",
    "ArticleCategoryUpdateParams",
    "ArticleCreateParams",
    "ArticleListParams",
    "ArticleSearchParams",
    "ArticleSearchResult",
    "ArticleStatus",
    "ArticleUpdateParams",
    "BetaProgram",
    "BetaProgramCreateParams",
    "BetaProgramListParams",
    "BetaProgramUpdateParams",
    "BetaTester",
    "BetaTesterCreateParams",
    "BetaTesterListParams",
    "ChangelogCreateParams",
    "ChangelogEntry",
    "ChangelogGetParams",
    "ChangelogListParams",
    "ChangelogStatus",
    "ChangelogUpdateParams",
    "Feedback",
    "FeedbackCreateParams",
    "FeedbackListParams",
    "Locale",
    "Message",
    "MessageCreateParams",
    "MessageSender",
    "Model",
    "ModerationStatus",
    "PaginationParams",
    "PostStatus",
    "Submission",
    "SubmissionCreateParams",
    "SubmissionListParams",
    "SubmissionType",
    "Thread",
    "ThreadCreateParams",
    "ThreadListParams",
    "ThreadStatus",
    "ThreadUpdateParams",
    "ThreadWithMessages",
    "WaitlistCreateParams",
    "WaitlistListParams",
    "WaitlistSignup",
    "WaitlistStatus",
    "WaitlistUpdateParams",
]
