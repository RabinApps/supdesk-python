"""Single source of truth for the package version.

Hatchling reads it at build time, the `User-Agent` header reads it at runtime,
and the release workflow checks it against the git tag.
"""

__version__ = "0.1.0"
