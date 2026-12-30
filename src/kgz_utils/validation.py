"""Common validation result types."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ValidationResult:
    """Result of validating a domain identifier without raising an exception.

    Attributes:
        is_valid: Whether the input value passed validation.
        code: Machine-readable error code when invalid, otherwise ``None``.
        message: Human-readable error description when invalid, otherwise ``None``.

    Examples:
        >>> result = ValidationResult(is_valid=True)
        >>> bool(result)
        True
        >>> err = ValidationResult(is_valid=False, code="INVALID_LENGTH", message="Bad length")
        >>> bool(err)
        False
    """

    is_valid: bool
    code: str | None = None
    message: str | None = None

    def __bool__(self) -> bool:
        return self.is_valid


__all__ = ["ValidationResult"]
