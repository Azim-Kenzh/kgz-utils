"""Validation, E.164 normalization, and prefix lookup for Kyrgyz (+996) phone numbers.

Official source:
- ITU-T E.164 National Numbering Plan for Kyrgyzstan (``T02020000740008MSWE.docx``,
  https://www.itu.int/oth/T0202000074/en), based on official filings by the Service
  for Regulation and Supervision in the Communication Industry under the Ministry
  of Digital Development of the Kyrgyz Republic (``nas.gov.kg``), updated through
  2025-07-18.

Prefix data is stored separately in ``kgz_utils/data/phone_prefixes.json`` so it
can be updated independently of code.

Important note about MNP (Mobile Number Portability):
- A prefix only identifies the operator originally allocated that numbering block
  in the official numbering plan; it does **not** guarantee the current serving
  operator due to possible number portability (MNP) or block reallocations.
- See ``todos`` inside ``phone_prefixes.json`` for open verification items
  (``503``/``504``, sub-ranges of ``880`` and ``623``, and allocations after 2025-07-18).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from importlib import resources
from typing import Final, Literal, TypeAlias, cast

from kgz_utils.exceptions import PhoneError
from kgz_utils.validation import ValidationResult

COUNTRY_CODE: Final[str] = "996"
NSN_LENGTH: Final[int] = 9

NumberType: TypeAlias = Literal["mobile", "landline", "satellite", "special"]
_VALID_NUMBER_TYPES: Final[frozenset[str]] = frozenset(
    {"mobile", "landline", "satellite", "special"}
)


@dataclass(frozen=True, slots=True)
class _PrefixEntry:
    number_type: NumberType
    operator: str | None
    legal_name: str | None
    region: str | None


@dataclass(frozen=True, slots=True)
class PhoneInfo:
    """Parsed structure of a Kyrgyz (+996) phone number.

    Attributes:
        e164: Canonical international E.164 representation (``+996XXXXXXXXX``).
        national: Formatted national representation (e.g. ``0555 00 00 00``).
        country_code: Country calling code (always ``"996"``).
        nsn: 9-digit National Significant Number.
        prefix: Matched 3-digit or 4-digit NDC prefix from ``phone_prefixes.json``.
        subscriber: Remaining subscriber digits after ``prefix``.
        number_type: ``"mobile"``, ``"landline"``, ``"satellite"``, or ``"special"``.
        prefix_operator: Operator assigned this prefix in the numbering plan, or ``None``.
        operator_legal_name: Operator legal entity name from the numbering plan, or ``None``.
        region: Geographic region description for landline numbers, or ``None``.
        mnp_possible: ``True`` for mobile numbers where MNP or reallocation may apply.
    """

    e164: str
    national: str
    country_code: str
    nsn: str
    prefix: str
    subscriber: str
    number_type: NumberType
    prefix_operator: str | None
    operator_legal_name: str | None
    region: str | None
    mnp_possible: bool


@lru_cache(maxsize=1)
def _load_prefix_table() -> dict[str, _PrefixEntry]:
    data_path = resources.files("kgz_utils.data").joinpath("phone_prefixes.json")
    raw = json.loads(data_path.read_text(encoding="utf-8"))
    raw_prefixes = raw["prefixes"]
    table: dict[str, _PrefixEntry] = {}
    for prefix, meta in raw_prefixes.items():
        num_type = meta["type"]
        if num_type not in _VALID_NUMBER_TYPES:
            raise RuntimeError(f"Invalid number type {num_type!r} for prefix {prefix!r}.")
        table[str(prefix)] = _PrefixEntry(
            number_type=cast(NumberType, num_type),
            operator=meta.get("operator"),
            legal_name=meta.get("legal_name"),
            region=meta.get("region"),
        )
    return table


def _format_national(prefix: str, subscriber: str) -> str:
    if len(prefix) == 4:
        return f"0{prefix} {subscriber[0:1]} {subscriber[1:3]} {subscriber[3:5]}"
    return f"0{prefix} {subscriber[0:2]} {subscriber[2:4]} {subscriber[4:6]}"


def _clean_and_parse(value: object) -> tuple[PhoneInfo | None, ValidationResult]:
    if not isinstance(value, str):
        raise TypeError(f"Expected str, got {type(value).__name__}.")

    stripped = value.strip()
    if not stripped:
        return None, ValidationResult(
            is_valid=False,
            code="EMPTY_VALUE",
            message="Номер телефона не может быть пустым.",
        )

    has_plus = stripped.startswith("+")
    body = stripped[1:] if has_plus else stripped
    for sep in (" ", "\u00a0", "-", "(", ")", "."):
        body = body.replace(sep, "")

    if not body:
        return None, ValidationResult(
            is_valid=False,
            code="EMPTY_VALUE",
            message="Номер телефона не может быть пустым.",
        )

    if not (body.isascii() and body.isdigit()):
        return None, ValidationResult(
            is_valid=False,
            code="INVALID_CHARACTERS",
            message=(
                "Номер телефона должен содержать только арабские цифры 0–9 "
                "(допускается ведущий «+» и разделители: пробелы, дефисы, скобки, точки)."
            ),
        )

    if has_plus:
        if not body.startswith(COUNTRY_CODE):
            return None, ValidationResult(
                is_valid=False,
                code="INVALID_COUNTRY_CODE",
                message="Ожидается код страны Кыргызстана (+996).",
            )
        nsn = body[len(COUNTRY_CODE) :]
        if len(nsn) != NSN_LENGTH:
            return None, ValidationResult(
                is_valid=False,
                code="INVALID_LENGTH",
                message=(
                    f"После кода +996 должно быть ровно {NSN_LENGTH} цифр (получено {len(nsn)})."
                ),
            )
    elif body.startswith("00"):
        if not body.startswith(f"00{COUNTRY_CODE}"):
            return None, ValidationResult(
                is_valid=False,
                code="INVALID_COUNTRY_CODE",
                message="Ожидается международный префикс 00996 для Кыргызстана.",
            )
        nsn = body[len(COUNTRY_CODE) + 2 :]
        if len(nsn) != NSN_LENGTH:
            return None, ValidationResult(
                is_valid=False,
                code="INVALID_LENGTH",
                message=(
                    f"После префикса 00996 должно быть ровно {NSN_LENGTH} цифр "
                    f"(получено {len(nsn)})."
                ),
            )
    elif len(body) == len(COUNTRY_CODE) + NSN_LENGTH:
        if not body.startswith(COUNTRY_CODE):
            return None, ValidationResult(
                is_valid=False,
                code="INVALID_COUNTRY_CODE",
                message="12-значный номер должен начинаться с кода страны 996.",
            )
        nsn = body[len(COUNTRY_CODE) :]
    elif len(body) == NSN_LENGTH + 1:
        if not body.startswith("0"):
            return None, ValidationResult(
                is_valid=False,
                code="INVALID_LENGTH",
                message=(
                    "10-значный национальный номер должен начинаться с «0» "
                    "(форматы: +996XXXXXXXXX, 0XXXXXXXXX или 9 цифр без нуля)."
                ),
            )
        nsn = body[1:]
    elif len(body) == NSN_LENGTH and not body.startswith("0"):
        nsn = body
    else:
        return None, ValidationResult(
            is_valid=False,
            code="INVALID_LENGTH",
            message=(
                f"Неверная длина номера ({len(body)} цифр). "
                "Допустимые форматы: +996XXXXXXXXX, 00996XXXXXXXXX, "
                "996XXXXXXXXX, 0XXXXXXXXX или 9 цифр."
            ),
        )

    prefixes = _load_prefix_table()
    matched_prefix: str | None = None
    entry: _PrefixEntry | None = None
    for length in (4, 3):
        candidate = nsn[:length]
        found = prefixes.get(candidate)
        if found is not None:
            matched_prefix = candidate
            entry = found
            break

    if matched_prefix is None or entry is None:
        return None, ValidationResult(
            is_valid=False,
            code="UNKNOWN_PREFIX",
            message=(
                f"Неизвестный префикс оператора или региона: {nsn[:3]!r} "
                "(не найден в официальном плане нумерации КР)."
            ),
        )

    subscriber = nsn[len(matched_prefix) :]
    info = PhoneInfo(
        e164=f"+{COUNTRY_CODE}{nsn}",
        national=_format_national(matched_prefix, subscriber),
        country_code=COUNTRY_CODE,
        nsn=nsn,
        prefix=matched_prefix,
        subscriber=subscriber,
        number_type=entry.number_type,
        prefix_operator=entry.operator,
        operator_legal_name=entry.legal_name,
        region=entry.region,
        mnp_possible=entry.number_type == "mobile",
    )
    return info, ValidationResult(is_valid=True)


def validate(value: str) -> ValidationResult:
    """Validate a Kyrgyz (+996) phone number and return a structured result.

    Args:
        value: Phone number string (international, national, or 9-digit local format).

    Returns:
        ``ValidationResult`` with ``is_valid=True`` or an error ``code`` and ``message``.

    Raises:
        TypeError: If ``value`` is not a ``str``.

    Examples:
        >>> validate("+996 555 00 00 00").is_valid
        True
        >>> validate("+7 999 000 00 00").code
        'INVALID_COUNTRY_CODE'
    """
    _, result = _clean_and_parse(value)
    return result


def is_valid(value: str) -> bool:
    """Return ``True`` if ``value`` is a valid Kyrgyz (+996) phone number.

    Args:
        value: Phone number string.

    Returns:
        ``True`` if valid, ``False`` otherwise.

    Raises:
        TypeError: If ``value`` is not a ``str``.

    Examples:
        >>> is_valid("0555 00-00-00")
        True
        >>> is_valid("+996 111 000 000")
        False
    """
    return validate(value).is_valid


def normalize(value: str) -> str:
    """Normalize a Kyrgyz (+996) phone number to canonical E.164 format.

    Args:
        value: Phone number string.

    Returns:
        Canonical E.164 string (``"+996XXXXXXXXX"``).

    Raises:
        TypeError: If ``value`` is not a ``str``.
        PhoneError: If ``value`` fails validation.

    Examples:
        >>> normalize("0(555) 00-00-00")
        '+996555000000'
        >>> normalize("00996 312 00 00 00")
        '+996312000000'
    """
    info, result = _clean_and_parse(value)
    if info is None:
        assert result.code is not None and result.message is not None
        raise PhoneError(result.code, result.message)
    return info.e164


def parse(value: str) -> PhoneInfo:
    """Parse a Kyrgyz (+996) phone number into an immutable ``PhoneInfo`` structure.

    Args:
        value: Phone number string.

    Returns:
        ``PhoneInfo`` instance describing the phone number.

    Raises:
        TypeError: If ``value`` is not a ``str``.
        PhoneError: If ``value`` fails validation.

    Examples:
        >>> info = parse("0312 00-00-00")
        >>> info.e164, info.number_type, info.region
        ('+996312000000', 'landline', 'г. Бишкек')
        >>> parse("+996 700 00 00 00").prefix_operator
        'O!'
    """
    info, result = _clean_and_parse(value)
    if info is None:
        assert result.code is not None and result.message is not None
        raise PhoneError(result.code, result.message)
    return info


def detect_prefix_operator(value: str) -> str | None:
    """Return the operator allocated the number's prefix in the official numbering plan.

    Warning:
        Due to possible Mobile Number Portability (MNP) and operator block
        reallocations, a prefix does **not** guarantee the current serving operator.

    Args:
        value: Phone number string.

    Returns:
        Operator brand/name from ``phone_prefixes.json``, or ``None`` if the prefix
        is geographic/non-operator-specific (e.g. ``312``).

    Raises:
        TypeError: If ``value`` is not a ``str``.
        PhoneError: If ``value`` fails validation.

    Examples:
        >>> detect_prefix_operator("+996 555 00 00 00")
        'MEGA'
        >>> detect_prefix_operator("0312 00 00 00") is None
        True
    """
    return parse(value).prefix_operator


__all__ = [
    "COUNTRY_CODE",
    "NSN_LENGTH",
    "NumberType",
    "PhoneInfo",
    "detect_prefix_operator",
    "is_valid",
    "normalize",
    "parse",
    "validate",
]
