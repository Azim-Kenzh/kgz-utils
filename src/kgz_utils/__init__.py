"""Zero-dependency Python utilities for Kyrgyzstan."""

from __future__ import annotations

from kgz_utils import inn, words
from kgz_utils.exceptions import (
    INNError,
    KGUtilsError,
    PhoneError,
    PlateError,
    ValidationError,
)
from kgz_utils.validation import ValidationResult

__version__ = "0.2.0"

__all__ = [
    "INNError",
    "KGUtilsError",
    "PhoneError",
    "PlateError",
    "ValidationError",
    "ValidationResult",
    "__version__",
    "inn",
    "words",
]
