"""Spell out numbers, KGS amounts, and dates in Russian and Kyrgyz."""

from __future__ import annotations

from datetime import date

from kgz_utils.words._common import (
    AmountInput,
    Lang,
    MonthStyle,
    capitalize_first,
    parse_money_amount,
    validate_int_number,
    validate_lang,
    validate_month_style,
)
from kgz_utils.words._ky import amount_to_words_ky, date_to_words_ky, number_to_words_ky
from kgz_utils.words._ru import amount_to_words_ru, date_to_words_ru, number_to_words_ru


def number_to_words(number: int, *, lang: Lang = "ru") -> str:
    """Convert an integer into words in Russian or Kyrgyz.

    Supports integers in ``[-999_999_999_999_999, 999_999_999_999_999]``.
    In Kyrgyz, ``100`` is always rendered as ``бир жүз`` and ``1000`` as ``бир миң``.

    Args:
        number: Integer to convert (``bool`` is rejected).
        lang: Output language, ``"ru"`` or ``"ky"``.

    Returns:
        Text representation of ``number`` in lowercase.

    Raises:
        TypeError: If ``number`` is not an ``int`` or is a ``bool``.
        ValueError: If ``number`` is out of range or ``lang`` is unsupported.

    Examples:
        >>> number_to_words(1250, lang="ru")
        'одна тысяча двести пятьдесят'
        >>> number_to_words(1250, lang="ky")
        'бир миң эки жүз элүү'
        >>> number_to_words(-42, lang="ru")
        'минус сорок два'
    """
    validated_lang = validate_lang(lang)
    validated_number = validate_int_number(number)
    if validated_lang == "ru":
        return number_to_words_ru(validated_number)
    return number_to_words_ky(validated_number)


def amount_to_words(
    amount: AmountInput,
    *,
    lang: Lang = "ru",
    tyiyn_as_words: bool = False,
    include_zero_tyiyn: bool = True,
    capitalize: bool = False,
) -> str:
    """Convert a monetary amount in Kyrgyz som (KGS) into words.

    Accepts ``Decimal``, ``int``, or ``str`` with at most 2 decimal places.
    ``float`` and ``bool`` are explicitly rejected to avoid rounding errors.

    Args:
        amount: Monetary amount in soms (e.g. ``Decimal("1250.50")``, ``100``, ``"5.05"``).
        lang: Output language, ``"ru"`` or ``"ky"``.
        tyiyn_as_words: If ``True``, spell out tyiyns in words; if ``False`` (default),
            render tyiyns as two digits (``00``–``99``) per NBKR payment order rules.
        include_zero_tyiyn: Whether to include ``00 тыйынов`` / ``00 тыйын`` when the
            fractional part is zero.
        capitalize: Whether to capitalize the first letter of the result.

    Returns:
        Formatted monetary amount in words.

    Raises:
        TypeError: If ``amount`` is ``float``, ``bool``, or another unsupported type.
        ValueError: If ``amount`` cannot be parsed, is non-finite, exceeds the supported
            range, has more than 2 decimal places, or ``lang`` is unsupported.

    Examples:
        >>> from decimal import Decimal
        >>> amount_to_words(Decimal("1250.50"), lang="ru", capitalize=True)
        'Одна тысяча двести пятьдесят сомов 50 тыйынов'
        >>> amount_to_words("1000", lang="ky", tyiyn_as_words=True)
        'бир миң сом нөл тыйын'
        >>> amount_to_words(21, lang="ru", include_zero_tyiyn=False)
        'двадцать один сом'
    """
    validated_lang = validate_lang(lang)
    is_negative, soms, tyiyns = parse_money_amount(amount)

    if validated_lang == "ru":
        result = amount_to_words_ru(
            is_negative,
            soms,
            tyiyns,
            tyiyn_as_words=tyiyn_as_words,
            include_zero_tyiyn=include_zero_tyiyn,
        )
    else:
        result = amount_to_words_ky(
            is_negative,
            soms,
            tyiyns,
            tyiyn_as_words=tyiyn_as_words,
            include_zero_tyiyn=include_zero_tyiyn,
        )

    return capitalize_first(result) if capitalize else result


def date_to_words(
    value: date,
    *,
    lang: Lang = "ru",
    month_style: MonthStyle = "traditional",
    capitalize: bool = False,
) -> str:
    """Convert a calendar date into words in Russian or Kyrgyz.

    In Kyrgyz, ``month_style="traditional"`` (default) uses traditional Kyrgyz
    month names (``үчтүн айы``, ``бирдин айы``, ``жалган куран``, ...), while
    ``month_style="standard"`` uses official calendar names (``январы``, ``февралы``, ...).
    ``month_style`` is still validated even when ``lang="ru"`` to catch typos early.

    Args:
        value: ``datetime.date`` (or ``datetime.datetime``) instance to format.
        lang: Output language, ``"ru"`` or ``"ky"``.
        month_style: Kyrgyz month naming style, ``"traditional"`` or ``"standard"``.
        capitalize: Whether to capitalize the first letter of the result.

    Returns:
        Text representation of the date.

    Raises:
        TypeError: If ``value`` is not an instance of ``datetime.date``.
        ValueError: If ``lang`` or ``month_style`` is unsupported.

    Examples:
        >>> from datetime import date
        >>> date_to_words(date(2026, 5, 9), lang="ru")
        'девятое мая две тысячи двадцать шестого года'
        >>> date_to_words(date(2026, 5, 9), lang="ky")
        'эки миң жыйырма алтынчы жылдын бугу айынын тогузу'
        >>> date_to_words(date(2026, 5, 9), lang="ky", month_style="standard")
        'эки миң жыйырма алтынчы жылдын тогузунчу майы'
    """
    validated_lang = validate_lang(lang)
    validated_month_style = validate_month_style(month_style)
    if not isinstance(value, date):
        raise TypeError(f"Expected datetime.date, got {type(value).__name__}.")

    if validated_lang == "ru":
        result = date_to_words_ru(value)
    else:
        result = date_to_words_ky(value, month_style=validated_month_style)

    return capitalize_first(result) if capitalize else result


__all__ = [
    "AmountInput",
    "Lang",
    "MonthStyle",
    "amount_to_words",
    "date_to_words",
    "number_to_words",
]
