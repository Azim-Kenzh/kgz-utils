"""Shared types and strict input parsing helpers for kgz_utils.words."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
from typing import Final, Literal, TypeAlias

MAX_ABS_NUMBER: Final[int] = 999_999_999_999_999  # 10**15 - 1 (up to 999 trillions)
_MAX_MONEY_BOUND: Final[Decimal] = Decimal(MAX_ABS_NUMBER + 1)

AmountInput: TypeAlias = Decimal | int | str
Lang: TypeAlias = Literal["ru", "ky"]
MonthStyle: TypeAlias = Literal["traditional", "standard"]

_VALID_LANGS: Final[frozenset[str]] = frozenset({"ru", "ky"})
_VALID_MONTH_STYLES: Final[frozenset[str]] = frozenset({"traditional", "standard"})


def validate_lang(lang: str) -> Lang:
    """Validate and narrow the language code."""
    if lang == "ru":
        return "ru"
    if lang == "ky":
        return "ky"
    expected = ", ".join(sorted(_VALID_LANGS))
    raise ValueError(f"Unsupported language: {lang!r}. Expected one of: {expected}.")


def validate_month_style(month_style: str) -> MonthStyle:
    """Validate and narrow the Kyrgyz month naming style."""
    if month_style == "traditional":
        return "traditional"
    if month_style == "standard":
        return "standard"
    expected = ", ".join(sorted(_VALID_MONTH_STYLES))
    raise ValueError(f"Unsupported month_style: {month_style!r}. Expected one of: {expected}.")


def validate_int_number(number: object) -> int:
    """Validate an integer number for spelling out."""
    if isinstance(number, bool) or not isinstance(number, int):
        raise TypeError(f"Expected int (not bool), got {type(number).__name__}.")
    if abs(number) > MAX_ABS_NUMBER:
        raise ValueError(f"Number out of supported range: |{number}| > {MAX_ABS_NUMBER}.")
    return number


def parse_money_amount(amount: object) -> tuple[bool, int, int]:
    """Parse a monetary amount into ``(is_negative, soms, tyiyns)``.

    Accepts ``Decimal``, ``int``, or ``str``. Explicitly rejects ``float`` and
    ``bool`` to prevent silent precision bugs or unintended type coercion.
    """
    if isinstance(amount, bool):
        raise TypeError("bool is not a valid monetary amount; use Decimal, int, or str.")
    if isinstance(amount, float):
        raise TypeError(
            "float is forbidden for monetary amounts due to binary rounding errors; "
            "use Decimal, int, or str."
        )

    if isinstance(amount, int):
        if abs(amount) > MAX_ABS_NUMBER:
            raise ValueError(f"Amount out of supported range: |{amount}| > {MAX_ABS_NUMBER}.")
        return (amount < 0, abs(amount), 0)

    if isinstance(amount, str):
        stripped = amount.strip()
        if not stripped:
            raise ValueError("Monetary amount string must not be empty.")
        if "_" in stripped:
            raise ValueError(f"Invalid monetary amount string: {amount!r}.")
        try:
            dec = Decimal(stripped)
        except InvalidOperation as exc:
            raise ValueError(f"Invalid monetary amount string: {amount!r}.") from exc
    elif isinstance(amount, Decimal):
        dec = amount
    else:
        raise TypeError(
            f"Unsupported amount type: {type(amount).__name__}. Expected Decimal, int, or str."
        )

    if not dec.is_finite():
        raise ValueError(f"Monetary amount must be finite, got {dec!r}.")

    abs_dec = abs(dec)
    # Check magnitude before scaling by 100 to avoid DoS on huge exponents.
    if abs_dec >= _MAX_MONEY_BOUND:
        raise ValueError(f"Amount out of supported range: |{dec}| > {MAX_ABS_NUMBER}.")

    scaled = abs_dec * Decimal(100)
    if scaled != scaled.to_integral_value():
        raise ValueError("Amount must have at most 2 decimal places (tyiyns).")

    total_tyiyns = int(scaled)
    soms, tyiyns = divmod(total_tyiyns, 100)
    if soms > MAX_ABS_NUMBER:
        raise ValueError(f"Amount out of supported range: |{dec}| > {MAX_ABS_NUMBER}.")

    is_negative = dec.is_signed() and (soms > 0 or tyiyns > 0)
    return (is_negative, soms, tyiyns)


def capitalize_first(text: str) -> str:
    """Capitalize only the first character of ``text``, preserving the rest."""
    return text[0].upper() + text[1:] if text else text
