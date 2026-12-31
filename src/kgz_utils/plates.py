"""Validation, normalization, and parsing of Kyrgyz Republic license plates.

Official sources:
- Национальный стандарт КР **КМС 1090** (в ред. **КМС 1090:2023**) «Знаки
  государственные регистрационные транспортных средств. Типы и основные размеры.
  Технические требования» (выдача: ГЦРТСВС / ГУ «Унаа»).
- Коды регионов ``01``–``09`` (введены с 01.06.2016), код ``10`` для
  легализованных ТС (Указ Президента КР № 398 от 31.12.2024, ПКМ КР № 168 от
  31.03.2025 и № 595 от 20.09.2025), код ``11`` для временного учёта иностранных
  ТС (ГУ «Унаа»).
- Старый образец 1994–2016 гг. с однобуквенными кодами регионов
  (``A, B, C, D, E, I, N, O, S, T, Z``).

Unverified details (explicitly marked with TODO):
- TODO: Полный дословный текст стандарта КМС 1090:2023 не опубликован в открытом
  доступе. Необходимо уточнить:
  1. допустимый поднабор латинских букв (сейчас разрешены ``A–Z``);
  2. правило запрета нулевых цифровых комбинаций (``000`` / ``0000``);
  3. точные текстовые форматы прицепов, транзитных, именных («энчилүү белги»)
     и ведомственных спецномеров (МВД/МЧС/МО);
  4. точный номер и дату НПА для кода региона ``11``;
  5. точную разрядность дипломатических номеров серии ``HC``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Final, Literal, TypeAlias

from kgz_utils.exceptions import PlateError
from kgz_utils.validation import ValidationResult

PlateFormat: TypeAlias = Literal[
    "modern_individual",
    "modern_legal",
    "modern_foreign",
    "diplomatic",
    "legacy_individual",
    "legacy_legal",
]

# TODO: Confirm exact normative act number/date for region code "11".
MODERN_REGIONS: Final[dict[str, str]] = {
    "01": "г. Бишкек",
    "02": "г. Ош",
    "03": "Баткенская область",
    "04": "Джалал-Абадская область",
    "05": "Нарынская область",
    "06": "Ошская область",
    "07": "Таласская область",
    "08": "Чуйская область",
    "09": "Иссык-Кульская область",
    "10": "Легализованные ТС",
    "11": "Временный учёт иностранных ТС",
}

_FOREIGN_REGIONS: Final[frozenset[str]] = frozenset(
    {"01", "02", "03", "04", "05", "06", "07", "08", "09"}
)

LEGACY_REGIONS: Final[dict[str, str]] = {
    "A": "Баткенская область",
    "B": "г. Бишкек",
    "C": "Чуйская область",
    "D": "Джалал-Абадская область",
    "E": "г. Бишкек",
    "I": "Иссык-Кульская область",
    "N": "Нарынская область",
    "O": "Ошская область",
    "S": "Чуйская область",
    "T": "Таласская область",
    "Z": "г. Ош",
}

_CYRILLIC_HOMOGLYPHS: Final[str] = "АВЕКМНОРСТУХ"
_LATIN_HOMOGLYPHS: Final[str] = "ABEKMHOPCTYX"
_HOMOGLYPH_TABLE: Final[dict[int, int]] = str.maketrans(_CYRILLIC_HOMOGLYPHS, _LATIN_HOMOGLYPHS)

# TODO: Restrict letter subset and confirm zero-number rules against KMS 1090:2023.
_RE_MODERN_INDIVIDUAL: Final[re.Pattern[str]] = re.compile(r"^(\d{2})(?:KG)?(\d{3})([A-Z]{3})$")
_RE_MODERN_LEGAL: Final[re.Pattern[str]] = re.compile(r"^(\d{2})(?:KG)?(\d{3})([A-Z]{2})$")
_RE_MODERN_FOREIGN: Final[re.Pattern[str]] = re.compile(r"^(\d{2})(?:KG)?(\d{4})([HPMK])$")
# TODO: Confirm exact digit format for diplomatic `HC` plates against KMS 1090:2023.
_RE_DIPLOMATIC: Final[re.Pattern[str]] = re.compile(r"^(HC|[DTC])(\d{2})(\d{3})$")
_RE_LEGACY_INDIVIDUAL: Final[re.Pattern[str]] = re.compile(r"^([A-Z])(\d{4})([A-Z]{2})$")
_RE_LEGACY_LEGAL: Final[re.Pattern[str]] = re.compile(r"^([A-Z])(\d{4})([A-Z])$")

_COUNTRY_CYRILLIC_VARIANTS: Final[frozenset[str]] = frozenset({"КГ", "КG", "KГ"})


@dataclass(frozen=True, slots=True)
class PlateInfo:
    """Parsed structure of a Kyrgyz Republic vehicle registration plate.

    Attributes:
        normalized: Canonical uppercase representation (e.g. ``"01 KG 123 ABC"``).
        format_type: Detected plate format category.
        region_code: Numeric (``"01"``–``"11"``) or legacy letter region code, or ``None``
            for diplomatic plates.
        region_name: Human-readable region/category name in Russian, or ``None``.
        number: Numeric part of the plate (for diplomatic plates: ``mission + number``).
        series: Letter series or diplomatic category prefix (``D``, ``T``, ``C``, ``HC``).
    """

    normalized: str
    format_type: PlateFormat
    region_code: str | None
    region_name: str | None
    number: str
    series: str


def _clean_plate(value: str) -> str:
    compact = value.strip().upper()
    for sep in (" ", "\u00a0", "-", "·", "."):
        compact = compact.replace(sep, "")
    if not compact:
        return ""
    if (
        len(compact) >= 4
        and compact[:2].isascii()
        and compact[:2].isdigit()
        and compact[2:4] in _COUNTRY_CYRILLIC_VARIANTS
    ):
        compact = f"{compact[:2]}KG{compact[4:]}"
    return compact.translate(_HOMOGLYPH_TABLE)


def _clean_and_parse(value: object) -> tuple[PlateInfo | None, ValidationResult]:
    if not isinstance(value, str):
        raise TypeError(f"Expected str, got {type(value).__name__}.")

    compact = _clean_plate(value)
    if not compact:
        return None, ValidationResult(
            is_valid=False,
            code="EMPTY_VALUE",
            message="Госномер не может быть пустым.",
        )

    if not (compact.isascii() and compact.isalnum()):
        return None, ValidationResult(
            is_valid=False,
            code="INVALID_CHARACTERS",
            message=(
                "Госномер должен содержать только латинские буквы A–Z "
                "(или визуально совпадающую кириллицу) и цифры 0–9."
            ),
        )

    if match := _RE_MODERN_INDIVIDUAL.match(compact):
        region, number, series = match.groups()
        region_name = MODERN_REGIONS.get(region)
        if region_name is None:
            return None, ValidationResult(
                is_valid=False,
                code="INVALID_REGION",
                message=f"Неизвестный код региона: {region!r} (допустимы 01–11).",
            )
        if number == "000":
            return None, ValidationResult(
                is_valid=False,
                code="INVALID_NUMBER",
                message="Цифровая часть госномера не может быть '000'.",
            )
        return (
            PlateInfo(
                normalized=f"{region} KG {number} {series}",
                format_type="modern_individual",
                region_code=region,
                region_name=region_name,
                number=number,
                series=series,
            ),
            ValidationResult(is_valid=True),
        )

    if match := _RE_MODERN_LEGAL.match(compact):
        region, number, series = match.groups()
        region_name = MODERN_REGIONS.get(region)
        if region_name is None:
            return None, ValidationResult(
                is_valid=False,
                code="INVALID_REGION",
                message=f"Неизвестный код региона: {region!r} (допустимы 01–11).",
            )
        if number == "000":
            return None, ValidationResult(
                is_valid=False,
                code="INVALID_NUMBER",
                message="Цифровая часть госномера не может быть '000'.",
            )
        return (
            PlateInfo(
                normalized=f"{region} KG {number} {series}",
                format_type="modern_legal",
                region_code=region,
                region_name=region_name,
                number=number,
                series=series,
            ),
            ValidationResult(is_valid=True),
        )

    if match := _RE_MODERN_FOREIGN.match(compact):
        region, number, series = match.groups()
        if region not in _FOREIGN_REGIONS:
            return None, ValidationResult(
                is_valid=False,
                code="INVALID_REGION",
                message=(
                    f"Недопустимый код региона для иностранного номера: {region!r} "
                    "(допустимы 01–09)."
                ),
            )
        if number == "0000":
            return None, ValidationResult(
                is_valid=False,
                code="INVALID_NUMBER",
                message="Цифровая часть госномера не может быть '0000'.",
            )
        return (
            PlateInfo(
                normalized=f"{region} KG {number} {series}",
                format_type="modern_foreign",
                region_code=region,
                region_name=MODERN_REGIONS[region],
                number=number,
                series=series,
            ),
            ValidationResult(is_valid=True),
        )

    if match := _RE_DIPLOMATIC.match(compact):
        series, mission, num = match.groups()
        if mission == "00" or num == "000":
            return None, ValidationResult(
                is_valid=False,
                code="INVALID_NUMBER",
                message="Код миссии и номер дипломатического знака не могут состоять из нулей.",
            )
        return (
            PlateInfo(
                normalized=f"{series} {mission} {num}",
                format_type="diplomatic",
                region_code=None,
                region_name=None,
                number=f"{mission}{num}",
                series=series,
            ),
            ValidationResult(is_valid=True),
        )

    if match := _RE_LEGACY_INDIVIDUAL.match(compact):
        region, number, series = match.groups()
        region_name = LEGACY_REGIONS.get(region)
        if region_name is None:
            return None, ValidationResult(
                is_valid=False,
                code="INVALID_REGION",
                message=f"Неизвестный буквенный код региона (1994–2016): {region!r}.",
            )
        if number == "0000":
            return None, ValidationResult(
                is_valid=False,
                code="INVALID_NUMBER",
                message="Цифровая часть госномера не может быть '0000'.",
            )
        return (
            PlateInfo(
                normalized=f"{region} {number} {series}",
                format_type="legacy_individual",
                region_code=region,
                region_name=region_name,
                number=number,
                series=series,
            ),
            ValidationResult(is_valid=True),
        )

    if match := _RE_LEGACY_LEGAL.match(compact):
        region, number, series = match.groups()
        region_name = LEGACY_REGIONS.get(region)
        if region_name is None:
            return None, ValidationResult(
                is_valid=False,
                code="INVALID_REGION",
                message=f"Неизвестный буквенный код региона (1994–2016): {region!r}.",
            )
        if number == "0000":
            return None, ValidationResult(
                is_valid=False,
                code="INVALID_NUMBER",
                message="Цифровая часть госномера не может быть '0000'.",
            )
        return (
            PlateInfo(
                normalized=f"{region} {number} {series}",
                format_type="legacy_legal",
                region_code=region,
                region_name=region_name,
                number=number,
                series=series,
            ),
            ValidationResult(is_valid=True),
        )

    return None, ValidationResult(
        is_valid=False,
        code="INVALID_FORMAT",
        message=(
            "Неверный формат госномера КР. Поддерживаются: "
            "01 KG 123 ABC (физлица), 01 KG 123 AB (юрлица), "
            "01 KG 1234 H/P/M/K (иностранные), D/T/C/HC 01 123 (дипломатические), "
            "B 1234 AB / B 1234 A (образец 1994–2016)."
        ),
    )


def validate(value: str) -> ValidationResult:
    """Validate a Kyrgyz Republic license plate and return a structured result.

    Args:
        value: License plate string (spaces, hyphens, lowercase, and visually
            matching Cyrillic letters are accepted).

    Returns:
        ``ValidationResult`` with ``is_valid=True`` or an error ``code`` and ``message``.

    Raises:
        TypeError: If ``value`` is not a ``str``.

    Examples:
        >>> validate("01 KG 123 ABC").is_valid
        True
        >>> validate("99 KG 123 ABC").code
        'INVALID_REGION'
    """
    _, result = _clean_and_parse(value)
    return result


def is_valid(value: str) -> bool:
    """Return ``True`` if ``value`` is a valid Kyrgyz Republic license plate.

    Args:
        value: License plate string.

    Returns:
        ``True`` if valid, ``False`` otherwise.

    Raises:
        TypeError: If ``value`` is not a ``str``.

    Examples:
        >>> is_valid("01 кг 123 авс")
        True
        >>> is_valid("01 KG 000 ABC")
        False
    """
    return validate(value).is_valid


def normalize(value: str) -> str:
    """Normalize a Kyrgyz Republic license plate to canonical uppercase Latin format.

    Args:
        value: License plate string.

    Returns:
        Canonical string (e.g. ``"01 KG 123 ABC"``, ``"B 1234 AB"``, ``"D 01 123"``).

    Raises:
        TypeError: If ``value`` is not a ``str``.
        PlateError: If ``value`` fails validation.

    Examples:
        >>> normalize("01-кг-123-авс")
        '01 KG 123 ABC'
        >>> normalize("в 1234 ав")
        'B 1234 AB'
    """
    info, result = _clean_and_parse(value)
    if info is None:
        assert result.code is not None and result.message is not None
        raise PlateError(result.code, result.message)
    return info.normalized


def parse(value: str) -> PlateInfo:
    """Parse a Kyrgyz Republic license plate into an immutable ``PlateInfo`` structure.

    Args:
        value: License plate string.

    Returns:
        ``PlateInfo`` instance describing the plate.

    Raises:
        TypeError: If ``value`` is not a ``str``.
        PlateError: If ``value`` fails validation.

    Examples:
        >>> info = parse("01 123 AB")
        >>> info.format_type, info.region_name, info.normalized
        ('modern_legal', 'г. Бишкек', '01 KG 123 AB')
        >>> parse("B 1234 AB").format_type
        'legacy_individual'
    """
    info, result = _clean_and_parse(value)
    if info is None:
        assert result.code is not None and result.message is not None
        raise PlateError(result.code, result.message)
    return info


__all__ = [
    "LEGACY_REGIONS",
    "MODERN_REGIONS",
    "PlateFormat",
    "PlateInfo",
    "is_valid",
    "normalize",
    "parse",
    "validate",
]
