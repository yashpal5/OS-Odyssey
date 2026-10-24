"""Stable error types (API spec §6).

These carry an error code and a suggested HTTP status, but have no dependency
on any web framework so the CLI and the simulation core can raise them too.
"""

from __future__ import annotations

from typing import Any


class OdysseyError(Exception):
    code = "INTERNAL_ERROR"
    http_status = 500

    def __init__(self, message: str, details: list[dict[str, Any]] | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or []

    def to_dict(self) -> dict[str, Any]:
        body: dict[str, Any] = {"code": self.code, "message": self.message}
        if self.details:
            body["details"] = self.details
        return {"error": body}


class InvalidInputError(OdysseyError):
    """Malformed request or failed field validation."""

    code = "INVALID_INPUT"
    http_status = 400


class NotFoundError(OdysseyError):
    """Unknown topic, run or experiment."""

    code = "NOT_FOUND"
    http_status = 404


class InvalidOperationError(OdysseyError):
    """Operation incompatible with current run state."""

    code = "INVALID_OPERATION"
    http_status = 409


class InputLimitExceededError(OdysseyError):
    """Payload/workload exceeds a configured safety limit."""

    code = "INPUT_LIMIT_EXCEEDED"
    http_status = 413


class DomainConstraintError(OdysseyError):
    """Well-typed values that violate model constraints."""

    code = "DOMAIN_CONSTRAINT_VIOLATION"
    http_status = 422


def detail(field: str, issue: str) -> dict[str, str]:
    return {"field": field, "issue": issue}
