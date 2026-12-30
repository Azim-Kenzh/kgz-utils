"""Kyrgyz number, KGS currency amount, and date spelling rules.

Official sources:
- «Кыргыз тилинин жазуу эрежелери» (Постановление ЖК КР от 26.06.2008 № 567-IV) —
  правила образования порядковых числительных и сингармонизма.
- Постановление Правления НБКР от 25.07.2007 № 36/5 — правила оформления сумм
  в платёжных документах.
- Традиционные кыргызские названия месяцев (подтверждены пользователем) и
  официальные календарные названия месяцев из НПА КР (``cbd.minjust.gov.kg``).

Note: ``100`` is always spelled as ``бир жүз`` and ``1000`` as ``бир миң``
(uniformly across numbers and monetary amounts, safe for financial documents).
"""

from __future__ import annotations

from datetime import date
from typing import Final

from kgz_utils.words._common import MonthStyle

_UNITS: Final[tuple[str, ...]] = (
    "",
    "бир",
    "эки",
    "үч",
    "төрт",
    "беш",
    "алты",
    "жети",
    "сегиз",
    "тогуз",
)

_TENS: Final[tuple[str, ...]] = (
    "",
    "он",
    "жыйырма",
    "отуз",
    "кырк",
    "элүү",
    "алтымыш",
    "жетимиш",
    "сексен",
    "токсон",
)

_SCALES: Final[tuple[str, ...]] = (
    "",
    "миң",
    "миллион",
    "миллиард",
    "триллион",
)

_ORDINAL_LAST_WORD: Final[dict[str, str]] = {
    "нөл": "нөлүнчү",
    "бир": "биринчи",
    "эки": "экинчи",
    "үч": "үчүнчү",
    "төрт": "төртүнчү",
    "беш": "бешинчи",
    "алты": "алтынчы",
    "жети": "жетинчи",
    "сегиз": "сегизинчи",
    "тогуз": "тогузунчу",
    "он": "онунчу",
    "жыйырма": "жыйырманчы",
    "отуз": "отузунчу",
    "кырк": "кыркынчы",
    "элүү": "элүүнчү",
    "алтымыш": "алтымышынчы",
    "жетимиш": "жетимишинчи",
    "сексен": "сексенинчи",
    "токсон": "токсонунчу",
    "жүз": "жүзүнчү",
    "миң": "миңинчи",
}

_POSSESSIVE_DAY_LAST_WORD: Final[dict[str, str]] = {
    "бир": "бири",
    "эки": "экиси",
    "үч": "үчү",
    "төрт": "төртү",
    "беш": "беши",
    "алты": "алтысы",
    "жети": "жетиси",
    "сегиз": "сегизи",
    "тогуз": "тогузу",
    "он": "ону",
    "жыйырма": "жыйырмасы",
    "отуз": "отузу",
}

_TRADITIONAL_MONTHS_GEN: Final[tuple[str, ...]] = (
    "үчтүн айынын",
    "бирдин айынын",
    "жалган куран айынын",
    "чын куран айынын",
    "бугу айынын",
    "кулжа айынын",
    "теке айынын",
    "баш оона айынын",
    "аяк оона айынын",
    "тогуздун айынын",
    "жетинин айынын",
    "бештин айынын",
)

_STANDARD_MONTHS_POSS: Final[tuple[str, ...]] = (
    "январы",
    "февралы",
    "марты",
    "апрели",
    "майы",
    "июну",
    "июлу",
    "августу",
    "сентябры",
    "октябры",
    "ноябры",
    "декабры",
)


def _triplet_tokens(value: int) -> list[str]:
    tokens: list[str] = []
    hundreds, rem = divmod(value, 100)
    if hundreds:
        tokens.append(_UNITS[hundreds])
        tokens.append("жүз")
    tens, units = divmod(rem, 10)
    if tens:
        tokens.append(_TENS[tens])
    if units:
        tokens.append(_UNITS[units])
    return tokens


def _number_tokens_ky(number: int) -> list[str]:
    if number == 0:
        return ["нөл"]

    remaining = abs(number)
    scale_idx = 0
    groups: list[list[str]] = []

    while remaining > 0:
        remaining, triplet = divmod(remaining, 1000)
        if triplet > 0:
            group_tokens = _triplet_tokens(triplet)
            if scale_idx > 0:
                group_tokens.append(_SCALES[scale_idx])
            groups.append(group_tokens)
        scale_idx += 1

    tokens: list[str] = []
    if number < 0:
        tokens.append("минус")
    for group in reversed(groups):
        tokens.extend(group)
    return tokens


def _ordinal_ky(number: int) -> str:
    tokens = _number_tokens_ky(number)
    tokens[-1] = _ORDINAL_LAST_WORD[tokens[-1]]
    return " ".join(tokens)


def _day_possessive_ky(day: int) -> str:
    tokens = _number_tokens_ky(day)
    tokens[-1] = _POSSESSIVE_DAY_LAST_WORD[tokens[-1]]
    return " ".join(tokens)


def number_to_words_ky(number: int) -> str:
    """Spell out an integer in Kyrgyz (using ``бир жүз`` and ``бир миң``)."""
    return " ".join(_number_tokens_ky(number))


def amount_to_words_ky(
    is_negative: bool,
    soms: int,
    tyiyns: int,
    *,
    tyiyn_as_words: bool,
    include_zero_tyiyn: bool,
) -> str:
    """Spell out a KGS monetary amount in Kyrgyz."""
    parts: list[str] = []
    if is_negative:
        parts.append("минус")
    parts.append(f"{number_to_words_ky(soms)} сом")

    if tyiyns > 0 or include_zero_tyiyn:
        if tyiyn_as_words:
            parts.append(f"{number_to_words_ky(tyiyns)} тыйын")
        else:
            parts.append(f"{tyiyns:02d} тыйын")

    return " ".join(parts)


def date_to_words_ky(value: date, *, month_style: MonthStyle = "traditional") -> str:
    """Spell out a calendar date in Kyrgyz."""
    year_part = f"{_ordinal_ky(value.year)} жылдын"
    if month_style == "traditional":
        month_part = _TRADITIONAL_MONTHS_GEN[value.month - 1]
        day_part = _day_possessive_ky(value.day)
        return f"{year_part} {month_part} {day_part}"
    day_part = _ordinal_ky(value.day)
    month_part = _STANDARD_MONTHS_POSS[value.month - 1]
    return f"{year_part} {day_part} {month_part}"
