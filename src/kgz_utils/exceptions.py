"""Exception hierarchy for kgz-utils."""

from __future__ import annotations


class KGUtilsError(ValueError):
    """Base exception for all kgz-utils errors."""


class ValidationError(KGUtilsError):
    """Raised when input data fails validation.

    Attributes:
        code: Machine-readable error code (e.g. ``"INVALID_LENGTH"``).
        message: Human-readable description of the validation failure.
    """

    def __init__(self, code: str, message: str) -> None:
        self.code = code
        self.message = message
        super().__init__(message)


class INNError(ValidationError):
    """Raised when a Kyrgyz INN/PIN fails validation or parsing."""


class PhoneError(ValidationError):
    """Raised when a +996 phone number fails validation or parsing."""


class PlateError(ValidationError):
    """Raised when a Kyrgyz license plate fails validation or parsing."""


__all__ = [
    "INNError",
    "KGUtilsError",
    "PhoneError",
    "PlateError",
    "ValidationError",
]
