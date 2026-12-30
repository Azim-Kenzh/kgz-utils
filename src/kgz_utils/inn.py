"""Validation, normalization, and parsing of Kyrgyz Republic INN/PIN identifiers.

Official sources:
- Налоговый кодекс Кыргызской Республики — для физических лиц в качестве ИНН
  применяется 14-значный ПИН.
- Постановление Кабинета Министров КР от 04.03.2022 № 106 («Положение о порядке
  налоговой регистрации налогоплательщиков в Кыргызской Республике», Приложение 1) —
  структура 14-значного ИНН юридического лица (`0` — юрлицо-резидент).
- Постановление Кабинета Министров КР от 17.04.2025 № 207 в ред. ПКМ КР от
  22.09.2025 № 598 («Порядок присвоения и изменения персонального идентификационного
  номера», п. 3) — структура ПИН `ПЧЧММГГГГРНННК`:
  - `П`: `1` — женщина, `2` — мужчина (для граждан КР);
  - `ЧЧММГГГГ`: дата рождения (или первичной регистрации для юрлиц);
  - `Р`: отличительный признак (`0` — Соцфонд, `1` — налоговый орган,
    `4` — иностранные граждане и ЛБГ, `5` — орган регистрации населения / ЗАГС);
  - `ННН`: порядковый номер записи;
  - `К`: контрольная цифра.

Unverified rules (explicitly marked with TODO):
- TODO: Алгоритм вычисления 14-й контрольной цифры (`К`) не опубликован в открытых
  НПА КР (ПКМ № 207 содержит только формулировку «сформированная с применением
  специального алгоритма вычисления»). Контрольная сумма НЕ проверяется; в `INNInfo`
  всегда возвращается `checksum_verified=False`.
- TODO: Первые цифры `3`, `4`, `5` для юрлиц (нерезидент, филиал/представительство
  иностранной организации, диппредставительство) принимаются по решению автора
  библиотеки до сверки с дословным текстом Приложения 1 к ПКМ КР от 04.03.2022 № 106.
- TODO: Расшифровка 10-й цифры (`Р`) для юрлиц (`0` — Соцфонд, `1` — налоговый орган)
  требует сверки с дословным текстом Приложения 1 к ПКМ КР № 106. Остальные цифры `Р`
  не отклоняются при валидации, чтобы не блокировать исторические записи.
"""

from __future__ import annotations

import datetime
from dataclasses import dataclass
from typing import Final, Literal, TypeAlias

from kgz_utils.exceptions import INNError
from kgz_utils.validation import ValidationResult

INN_LENGTH: Final[int] = 14
MIN_YEAR: Final[int] = 1900
MAX_YEAR: Final[int] = 2100

EntityType: TypeAlias = Literal["individual", "legal"]
Gender: TypeAlias = Literal["female", "male"]

_INDIVIDUAL_FIRST_DIGITS: Final[dict[str, Gender]] = {
    "1": "female",
    "2": "male",
}

# TODO: Verify exact meanings of "3", "4", "5" against verbatim Annex 1
# to PKM KR No. 106 (04.03.2022).
_LEGAL_FIRST_DIGITS: Final[frozenset[str]] = frozenset({"0", "3", "4", "5"})
_ALLOWED_FIRST_DIGITS: Final[frozenset[str]] = frozenset(
    _INDIVIDUAL_FIRST_DIGITS.keys() | _LEGAL_FIRST_DIGITS
)

_INDIVIDUAL_REGISTRARS: Final[dict[str, str]] = {
    "0": "Социальный фонд КР (ранее присвоен)",
    "1": "Налоговый орган КР (ранее присвоен)",
    "4": "Иностранный гражданин / лицо без гражданства",
    "5": "Орган регистрации населения / ЗАГС",
}

# TODO: Verify legal-entity 10th-digit codes against verbatim Annex 1
# to PKM KR No. 106 (04.03.2022).
_LEGAL_REGISTRARS: Final[dict[str, str]] = {
    "0": "Социальный фонд КР",
    "1": "Налоговый орган КР",
}


@dataclass(frozen=True, slots=True)
class INNInfo:
    """Parsed structure of a Kyrgyz INN/PIN (14 digits).

    Attributes:
        value: Normalized 14-digit ASCII string.
        entity_type: ``"individual"`` (first digit 1 or 2) or ``"legal"`` (0, 3, 4, 5).
        first_digit: First digit (``П``).
        gender: ``"female"`` / ``"male"`` for individuals, ``None`` for legal entities.
        date: Birth date (individual) or primary registration date (legal entity).
        registrar_code: 10th digit (``Р``).
        registrar_label: Official/known description of ``registrar_code``, or ``None``.
        serial: Digits 11–13 (``ННН``).
        check_digit: 14th digit (``К``).
        checksum_verified: Always ``False`` until the official algorithm is published.
    """

    value: str
    entity_type: EntityType
    first_digit: str
    gender: Gender | None
    date: datetime.date
    registrar_code: str
    registrar_label: str | None
    serial: str
    check_digit: str
    checksum_verified: bool


def _clean_and_parse(value: object) -> tuple[INNInfo | None, ValidationResult]:
    if not isinstance(value, str):
        raise TypeError(f"Expected str, got {type(value).__name__}.")

    cleaned = value.strip().replace(" ", "").replace("\u00a0", "").replace("-", "")
    if not cleaned:
        return None, ValidationResult(
            is_valid=False,
            code="EMPTY_VALUE",
            message="ИНН/ПИН не может быть пустым.",
        )

    if not (cleaned.isascii() and cleaned.isdigit()):
        return None, ValidationResult(
            is_valid=False,
            code="INVALID_CHARACTERS",
            message=(
                "ИНН/ПИН должен содержать только арабские цифры 0–9 "
                "(допускаются пробелы и дефисы как разделители)."
            ),
        )

    if len(cleaned) != INN_LENGTH:
        return None, ValidationResult(
            is_valid=False,
            code="INVALID_LENGTH",
            message=f"ИНН/ПИН должен состоять ровно из 14 цифр (получено {len(cleaned)}).",
        )

    first_digit = cleaned[0]
    if first_digit not in _ALLOWED_FIRST_DIGITS:
        return None, ValidationResult(
            is_valid=False,
            code="INVALID_FIRST_DIGIT",
            message=f"Недопустимая первая цифра ИНН/ПИН: {first_digit!r} (допустимы 0–5).",
        )

    day = int(cleaned[1:3])
    month = int(cleaned[3:5])
    year = int(cleaned[5:9])
    if not (MIN_YEAR <= year <= MAX_YEAR):
        return None, ValidationResult(
            is_valid=False,
            code="INVALID_DATE",
            message=(
                f"Год {year} в дате {cleaned[1:9]!r} "
                f"вне допустимого диапазона {MIN_YEAR}–{MAX_YEAR}."
            ),
        )

    try:
        parsed_date = datetime.date(year, month, day)
    except ValueError:
        return None, ValidationResult(
            is_valid=False,
            code="INVALID_DATE",
            message=(
                f"Некорректная календарная дата в разрядах 2–9: {day:02d}.{month:02d}.{year}."
            ),
        )

    registrar_code = cleaned[9]
    if first_digit in _INDIVIDUAL_FIRST_DIGITS:
        entity_type: EntityType = "individual"
        gender: Gender | None = _INDIVIDUAL_FIRST_DIGITS[first_digit]
        registrar_label = _INDIVIDUAL_REGISTRARS.get(registrar_code)
    else:
        entity_type = "legal"
        gender = None
        registrar_label = _LEGAL_REGISTRARS.get(registrar_code)

    # TODO: Verify the 14th control digit (`К`) once the official KR algorithm is published.
    info = INNInfo(
        value=cleaned,
        entity_type=entity_type,
        first_digit=first_digit,
        gender=gender,
        date=parsed_date,
        registrar_code=registrar_code,
        registrar_label=registrar_label,
        serial=cleaned[10:13],
        check_digit=cleaned[13],
        checksum_verified=False,
    )
    return info, ValidationResult(is_valid=True)


def validate(value: str) -> ValidationResult:
    """Validate a Kyrgyz INN/PIN format and return a structured result.

    Does not verify the 14th control digit (``К``) because the official
    calculation algorithm is not published in open KR legislation.

    Args:
        value: INN/PIN string (spaces and hyphens are ignored as separators).

    Returns:
        ``ValidationResult`` with ``is_valid=True`` or an error ``code`` and ``message``.

    Raises:
        TypeError: If ``value`` is not a ``str``.

    Examples:
        >>> validate("10101200050000").is_valid
        True
        >>> validate("1010120005").code
        'INVALID_LENGTH'
    """
    _, result = _clean_and_parse(value)
    return result


def is_valid(value: str) -> bool:
    """Return ``True`` if ``value`` matches the Kyrgyz INN/PIN format.

    Args:
        value: INN/PIN string (spaces and hyphens are ignored as separators).

    Returns:
        ``True`` if valid, ``False`` otherwise.

    Raises:
        TypeError: If ``value`` is not a ``str``.

    Examples:
        >>> is_valid("1 0101 2000 5000 0")
        True
        >>> is_valid("90101200050000")
        False
    """
    return validate(value).is_valid


def normalize(value: str) -> str:
    """Normalize a Kyrgyz INN/PIN to a 14-digit ASCII string.

    Args:
        value: INN/PIN string (spaces and hyphens are stripped).

    Returns:
        Normalized 14-digit string.

    Raises:
        TypeError: If ``value`` is not a ``str``.
        INNError: If ``value`` fails format validation.

    Examples:
        >>> normalize("1-0101-2000-5000-0")
        '10101200050000'
        >>> normalize("0 0101 2020 1000 0")
        '00101202010000'
    """
    info, result = _clean_and_parse(value)
    if info is None:
        assert result.code is not None and result.message is not None
        raise INNError(result.code, result.message)
    return info.value


def parse(value: str) -> INNInfo:
    """Parse a Kyrgyz INN/PIN into an immutable ``INNInfo`` structure.

    Args:
        value: INN/PIN string (spaces and hyphens are stripped).

    Returns:
        ``INNInfo`` instance describing the identifier. Note that
        ``checksum_verified`` is always ``False``.

    Raises:
        TypeError: If ``value`` is not a ``str``.
        INNError: If ``value`` fails format validation.

    Examples:
        >>> info = parse("00101202010000")
        >>> info.entity_type, info.date.year, info.checksum_verified
        ('legal', 2020, False)
        >>> parse("10101200050000").gender
        'female'
    """
    info, result = _clean_and_parse(value)
    if info is None:
        assert result.code is not None and result.message is not None
        raise INNError(result.code, result.message)
    return info


__all__ = [
    "INN_LENGTH",
    "MAX_YEAR",
    "MIN_YEAR",
    "EntityType",
    "Gender",
    "INNInfo",
    "is_valid",
    "normalize",
    "parse",
    "validate",
]
