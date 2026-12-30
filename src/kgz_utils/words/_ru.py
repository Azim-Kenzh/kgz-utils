"""Russian number, KGS currency amount, and date spelling rules.

Official sources:
- Постановление Правления НБКР от 25.07.2007 № 36/5 «Инструкция о порядке
  заполнения платежных документов» (реквизит 18 «Сумма прописью»): сомы
  указываются прописью, слова «сом» («сома», «сомов») и «тыйын» («тыйына»,
  «тыйынов») не сокращаются, тыйыны обычно указываются цифрами.
"""

from __future__ import annotations

from datetime import date
from typing import Final

_UNITS_MASC: Final[tuple[str, ...]] = (
    "",
    "один",
    "два",
    "три",
    "четыре",
    "пять",
    "шесть",
    "семь",
    "восемь",
    "девять",
)

_UNITS_FEM: Final[tuple[str, ...]] = (
    "",
    "одна",
    "две",
    "три",
    "четыре",
    "пять",
    "шесть",
    "семь",
    "восемь",
    "девять",
)

_TEENS: Final[tuple[str, ...]] = (
    "десять",
    "одиннадцать",
    "двенадцать",
    "тринадцать",
    "четырнадцать",
    "пятнадцать",
    "шестнадцать",
    "семнадцать",
    "восемнадцать",
    "девятнадцать",
)

_TENS: Final[tuple[str, ...]] = (
    "",
    "",
    "двадцать",
    "тридцать",
    "сорок",
    "пятьдесят",
    "шестьдесят",
    "семьдесят",
    "восемьдесят",
    "девяносто",
)

_HUNDREDS: Final[tuple[str, ...]] = (
    "",
    "сто",
    "двести",
    "триста",
    "четыреста",
    "пятьсот",
    "шестьсот",
    "семьсот",
    "восемьсот",
    "девятьсот",
)

# (singular, few, many, is_feminine)
_SCALES: Final[tuple[tuple[tuple[str, str, str], bool], ...]] = (
    (("", "", ""), False),
    (("тысяча", "тысячи", "тысяч"), True),
    (("миллион", "миллиона", "миллионов"), False),
    (("миллиард", "миллиарда", "миллиардов"), False),
    (("триллион", "триллиона", "триллионов"), False),
)

_SOM_FORMS: Final[tuple[str, str, str]] = ("сом", "сома", "сомов")
_TYIYN_FORMS: Final[tuple[str, str, str]] = ("тыйын", "тыйына", "тыйынов")

_DAYS_NOM_NEUT: Final[tuple[str, ...]] = (
    "",
    "первое",
    "второе",
    "третье",
    "четвёртое",
    "пятое",
    "шестое",
    "седьмое",
    "восьмое",
    "девятое",
    "десятое",
    "одиннадцатое",
    "двенадцатое",
    "тринадцатое",
    "четырнадцатое",
    "пятнадцатое",
    "шестнадцатое",
    "семнадцатое",
    "восемнадцатое",
    "девятнадцатое",
    "двадцатое",
    "двадцать первое",
    "двадцать второе",
    "двадцать третье",
    "двадцать четвёртое",
    "двадцать пятое",
    "двадцать шестое",
    "двадцать седьмое",
    "двадцать восьмое",
    "двадцать девятое",
    "тридцатое",
    "тридцать первое",
)

_MONTHS_GEN: Final[tuple[str, ...]] = (
    "января",
    "февраля",
    "марта",
    "апреля",
    "мая",
    "июня",
    "июля",
    "августа",
    "сентября",
    "октября",
    "ноября",
    "декабря",
)

_ORD_1_19_GEN: Final[tuple[str, ...]] = (
    "",
    "первого",
    "второго",
    "третьего",
    "четвёртого",
    "пятого",
    "шестого",
    "седьмого",
    "восьмого",
    "девятого",
    "десятого",
    "одиннадцатого",
    "двенадцатого",
    "тринадцатого",
    "четырнадцатого",
    "пятнадцатого",
    "шестнадцатого",
    "семнадцатого",
    "восемнадцатого",
    "девятнадцатого",
)

_ORD_TENS_GEN: Final[tuple[str, ...]] = (
    "",
    "",
    "двадцатого",
    "тридцатого",
    "сорокового",
    "пятидесятого",
    "шестидесятого",
    "семидесятого",
    "восьмидесятого",
    "девяностого",
)

_ORD_HUNDREDS_GEN: Final[tuple[str, ...]] = (
    "",
    "сотого",
    "двухсотого",
    "трёхсотого",
    "четырёхсотого",
    "пятисотого",
    "шестисотого",
    "семисотого",
    "восьмисотого",
    "девятисотого",
)

_ORD_THOUSANDS_GEN: Final[tuple[str, ...]] = (
    "",
    "тысячного",
    "двухтысячного",
    "трёхтысячного",
    "четырёхтысячного",
    "пятитысячного",
    "шеститысячного",
    "семитысячного",
    "восьмитысячного",
    "девятитысячного",
)


def plural_ru(n: int, forms: tuple[str, str, str]) -> str:
    """Select the Russian plural form for ``n`` from ``(singular, few, many)``."""
    abs_n = abs(n)
    mod100 = abs_n % 100
    if 11 <= mod100 <= 14:
        return forms[2]
    mod10 = abs_n % 10
    if mod10 == 1:
        return forms[0]
    if 2 <= mod10 <= 4:
        return forms[1]
    return forms[2]


def _triplet_to_words(value: int, *, feminine: bool) -> list[str]:
    words: list[str] = []
    hundreds, rem = divmod(value, 100)
    if hundreds:
        words.append(_HUNDREDS[hundreds])
    if 10 <= rem <= 19:
        words.append(_TEENS[rem - 10])
    else:
        tens, units = divmod(rem, 10)
        if tens:
            words.append(_TENS[tens])
        if units:
            words.append(_UNITS_FEM[units] if feminine else _UNITS_MASC[units])
    return words


def _year_thousands_prefix(thousands: int) -> str:
    if thousands == 1:
        return "тысяча"
    if 2 <= thousands <= 4:
        return f"{_UNITS_FEM[thousands]} тысячи"
    return f"{_UNITS_FEM[thousands]} тысяч"


def _year_to_words_gen_ru(year: int) -> str:
    thousands, rem1000 = divmod(year, 1000)
    if rem1000 == 0:
        return _ORD_THOUSANDS_GEN[thousands]

    words: list[str] = []
    if thousands:
        words.append(_year_thousands_prefix(thousands))

    hundreds, rem100 = divmod(rem1000, 100)
    if rem100 == 0:
        words.append(_ORD_HUNDREDS_GEN[hundreds])
        return " ".join(words)

    if hundreds:
        words.append(_HUNDREDS[hundreds])

    if 1 <= rem100 <= 19:
        words.append(_ORD_1_19_GEN[rem100])
    else:
        tens, units = divmod(rem100, 10)
        if units == 0:
            words.append(_ORD_TENS_GEN[tens])
        else:
            words.append(_TENS[tens])
            words.append(_ORD_1_19_GEN[units])

    return " ".join(words)


def number_to_words_ru(number: int) -> str:
    """Spell out an integer in Russian."""
    if number == 0:
        return "ноль"

    parts: list[str] = []
    remaining = abs(number)
    scale_idx = 0
    groups: list[str] = []

    while remaining > 0:
        remaining, triplet = divmod(remaining, 1000)
        if triplet > 0:
            forms, feminine = _SCALES[scale_idx]
            group_words = _triplet_to_words(triplet, feminine=feminine)
            if scale_idx > 0:
                group_words.append(plural_ru(triplet, forms))
            groups.append(" ".join(group_words))
        scale_idx += 1

    if number < 0:
        parts.append("минус")
    parts.extend(reversed(groups))
    return " ".join(parts)


def amount_to_words_ru(
    is_negative: bool,
    soms: int,
    tyiyns: int,
    *,
    tyiyn_as_words: bool,
    include_zero_tyiyn: bool,
) -> str:
    """Spell out a KGS monetary amount in Russian."""
    parts: list[str] = []
    if is_negative:
        parts.append("минус")
    parts.append(f"{number_to_words_ru(soms)} {plural_ru(soms, _SOM_FORMS)}")

    if tyiyns > 0 or include_zero_tyiyn:
        if tyiyn_as_words:
            parts.append(f"{number_to_words_ru(tyiyns)} {plural_ru(tyiyns, _TYIYN_FORMS)}")
        else:
            parts.append(f"{tyiyns:02d} {plural_ru(tyiyns, _TYIYN_FORMS)}")

    return " ".join(parts)


def date_to_words_ru(value: date) -> str:
    """Spell out a calendar date in Russian (nominative neuter day)."""
    day_word = _DAYS_NOM_NEUT[value.day]
    month_word = _MONTHS_GEN[value.month - 1]
    year_word = _year_to_words_gen_ru(value.year)
    return f"{day_word} {month_word} {year_word} года"
