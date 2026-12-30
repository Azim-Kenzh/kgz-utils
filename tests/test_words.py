"""Comprehensive tests for kgz_utils.words and core validation helpers."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Any

import pytest

import kgz_utils
from kgz_utils import (
    INNError,
    KGUtilsError,
    PhoneError,
    PlateError,
    ValidationError,
    ValidationResult,
)
from kgz_utils.words import amount_to_words, date_to_words, number_to_words
from kgz_utils.words._common import MAX_ABS_NUMBER


class TestCoreTypes:
    def test_version_and_exports(self) -> None:
        assert kgz_utils.__version__ == "0.2.0"
        assert kgz_utils.words.number_to_words is number_to_words

    def test_validation_result_bool(self) -> None:
        ok = ValidationResult(is_valid=True)
        bad = ValidationResult(is_valid=False, code="INVALID_LENGTH", message="Wrong length")
        assert bool(ok) is True
        assert ok.code is None
        assert ok.message is None
        assert bool(bad) is False
        assert bad.code == "INVALID_LENGTH"
        assert bad.message == "Wrong length"

    @pytest.mark.parametrize("exc_cls", [ValidationError, INNError, PhoneError, PlateError])
    def test_exception_hierarchy(self, exc_cls: type[ValidationError]) -> None:
        err = exc_cls("ERR_CODE", "Readable error")
        assert isinstance(err, KGUtilsError)
        assert isinstance(err, ValueError)
        assert err.code == "ERR_CODE"
        assert err.message == "Readable error"
        assert str(err) == "Readable error"


class TestNumberToWordsRu:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            (0, "ноль"),
            (1, "один"),
            (2, "два"),
            (5, "пять"),
            (10, "десять"),
            (11, "одиннадцать"),
            (14, "четырнадцать"),
            (19, "девятнадцать"),
            (20, "двадцать"),
            (21, "двадцать один"),
            (42, "сорок два"),
            (100, "сто"),
            (101, "сто один"),
            (112, "сто двенадцать"),
            (999, "девятьсот девяносто девять"),
            (1_000, "одна тысяча"),
            (1_100, "одна тысяча сто"),
            (2_000, "две тысячи"),
            (5_000, "пять тысяч"),
            (11_000, "одиннадцать тысяч"),
            (21_000, "двадцать одна тысяча"),
            (22_000, "двадцать две тысячи"),
            (100_000, "сто тысяч"),
            (1_000_000, "один миллион"),
            (2_000_000, "два миллиона"),
            (5_000_000, "пять миллионов"),
            (1_000_000_000, "один миллиард"),
            (1_000_000_000_000, "один триллион"),
            (
                MAX_ABS_NUMBER,
                "девятьсот девяносто девять триллионов "
                "девятьсот девяносто девять миллиардов "
                "девятьсот девяносто девять миллионов "
                "девятьсот девяносто девять тысяч "
                "девятьсот девяносто девять",
            ),
            (-1, "минус один"),
            (-1_000, "минус одна тысяча"),
            (
                -MAX_ABS_NUMBER,
                "минус девятьсот девяносто девять триллионов "
                "девятьсот девяносто девять миллиардов "
                "девятьсот девяносто девять миллионов "
                "девятьсот девяносто девять тысяч "
                "девятьсот девяносто девять",
            ),
        ],
    )
    def test_values(self, value: int, expected: str) -> None:
        assert number_to_words(value, lang="ru") == expected


class TestNumberToWordsKy:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            (0, "нөл"),
            (1, "бир"),
            (2, "эки"),
            (3, "үч"),
            (4, "төрт"),
            (5, "беш"),
            (6, "алты"),
            (7, "жети"),
            (8, "сегиз"),
            (9, "тогуз"),
            (10, "он"),
            (11, "он бир"),
            (19, "он тогуз"),
            (20, "жыйырма"),
            (21, "жыйырма бир"),
            (30, "отуз"),
            (40, "кырк"),
            (50, "элүү"),
            (60, "алтымыш"),
            (70, "жетимиш"),
            (80, "сексен"),
            (90, "токсон"),
            (100, "бир жүз"),
            (101, "бир жүз бир"),
            (200, "эки жүз"),
            (999, "тогуз жүз токсон тогуз"),
            (1_000, "бир миң"),
            (1_100, "бир миң бир жүз"),
            (1_250, "бир миң эки жүз элүү"),
            (2_000, "эки миң"),
            (5_000, "беш миң"),
            (21_000, "жыйырма бир миң"),
            (100_000, "бир жүз миң"),
            (1_000_000, "бир миллион"),
            (1_000_000_000, "бир миллиард"),
            (1_000_000_000_000, "бир триллион"),
            (
                MAX_ABS_NUMBER,
                "тогуз жүз токсон тогуз триллион "
                "тогуз жүз токсон тогуз миллиард "
                "тогуз жүз токсон тогуз миллион "
                "тогуз жүз токсон тогуз миң "
                "тогуз жүз токсон тогуз",
            ),
            (-15, "минус он беш"),
            (-1_000, "минус бир миң"),
            (
                -MAX_ABS_NUMBER,
                "минус тогуз жүз токсон тогуз триллион "
                "тогуз жүз токсон тогуз миллиард "
                "тогуз жүз токсон тогуз миллион "
                "тогуз жүз токсон тогуз миң "
                "тогуз жүз токсон тогуз",
            ),
        ],
    )
    def test_values(self, value: int, expected: str) -> None:
        assert number_to_words(value, lang="ky") == expected


class TestAmountToWordsRu:
    @pytest.mark.parametrize(
        ("amount", "expected"),
        [
            (0, "ноль сомов 00 тыйынов"),
            (1, "один сом 00 тыйынов"),
            (2, "два сома 00 тыйынов"),
            (3, "три сома 00 тыйынов"),
            (4, "четыре сома 00 тыйынов"),
            (5, "пять сомов 00 тыйынов"),
            (11, "одиннадцать сомов 00 тыйынов"),
            (12, "двенадцать сомов 00 тыйынов"),
            (13, "тринадцать сомов 00 тыйынов"),
            (14, "четырнадцать сомов 00 тыйынов"),
            (21, "двадцать один сом 00 тыйынов"),
            (22, "двадцать два сома 00 тыйынов"),
            (25, "двадцать пять сомов 00 тыйынов"),
            (101, "сто один сом 00 тыйынов"),
            (111, "сто одиннадцать сомов 00 тыйынов"),
            (Decimal("1.01"), "один сом 01 тыйын"),
            (Decimal("1.02"), "один сом 02 тыйына"),
            (Decimal("1.03"), "один сом 03 тыйына"),
            (Decimal("1.04"), "один сом 04 тыйына"),
            (Decimal("1.05"), "один сом 05 тыйынов"),
            (Decimal("1.11"), "один сом 11 тыйынов"),
            (Decimal("1.12"), "один сом 12 тыйынов"),
            (Decimal("1.13"), "один сом 13 тыйынов"),
            (Decimal("1.14"), "один сом 14 тыйынов"),
            (Decimal("1.21"), "один сом 21 тыйын"),
            (Decimal("1.22"), "один сом 22 тыйына"),
            (Decimal("1.25"), "один сом 25 тыйынов"),
            (Decimal("1.500"), "один сом 50 тыйынов"),
            (Decimal("1E+3"), "одна тысяча сомов 00 тыйынов"),
            (Decimal("-0.00"), "ноль сомов 00 тыйынов"),
            (Decimal("-0.05"), "минус ноль сомов 05 тыйынов"),
            ("  +125.40  ", "сто двадцать пять сомов 40 тыйынов"),
            ("-1000.01", "минус одна тысяча сомов 01 тыйын"),
            ("0.00", "ноль сомов 00 тыйынов"),
        ],
    )
    def test_default_format(self, amount: Decimal | int | str, expected: str) -> None:
        assert amount_to_words(amount, lang="ru") == expected

    @pytest.mark.parametrize(
        ("amount", "expected"),
        [
            (Decimal("0.00"), "ноль сомов ноль тыйынов"),
            (Decimal("1.01"), "один сом один тыйын"),
            (Decimal("2.02"), "два сома два тыйына"),
            (Decimal("5.11"), "пять сомов одиннадцать тыйынов"),
            (Decimal("21.14"), "двадцать один сом четырнадцать тыйынов"),
            (Decimal("22.21"), "двадцать два сома двадцать один тыйын"),
            (Decimal("25.22"), "двадцать пять сомов двадцать два тыйына"),
            (Decimal("101.25"), "сто один сом двадцать пять тыйынов"),
        ],
    )
    def test_tyiyn_as_words(self, amount: Decimal, expected: str) -> None:
        assert amount_to_words(amount, lang="ru", tyiyn_as_words=True) == expected

    def test_options(self) -> None:
        assert amount_to_words(100, lang="ru", include_zero_tyiyn=False) == "сто сомов"
        assert (
            amount_to_words(Decimal("100.05"), lang="ru", include_zero_tyiyn=False)
            == "сто сомов 05 тыйынов"
        )
        assert (
            amount_to_words(Decimal("1250.50"), lang="ru", capitalize=True)
            == "Одна тысяча двести пятьдесят сомов 50 тыйынов"
        )
        assert (
            amount_to_words(Decimal("-0.05"), lang="ru", capitalize=True)
            == "Минус ноль сомов 05 тыйынов"
        )


class TestAmountToWordsKy:
    @pytest.mark.parametrize(
        ("amount", "tyiyn_as_words", "expected"),
        [
            (0, False, "нөл сом 00 тыйын"),
            (0, True, "нөл сом нөл тыйын"),
            (1, False, "бир сом 00 тыйын"),
            (1, True, "бир сом нөл тыйын"),
            (Decimal("1.01"), False, "бир сом 01 тыйын"),
            (Decimal("1.01"), True, "бир сом бир тыйын"),
            (Decimal("2.05"), False, "эки сом 05 тыйын"),
            (Decimal("2.05"), True, "эки сом беш тыйын"),
            (100, False, "бир жүз сом 00 тыйын"),
            (1_000, False, "бир миң сом 00 тыйын"),
            ("1250.50", False, "бир миң эки жүз элүү сом 50 тыйын"),
            ("1250.50", True, "бир миң эки жүз элүү сом элүү тыйын"),
            (1_000_000, False, "бир миллион сом 00 тыйын"),
            (Decimal("-150.25"), False, "минус бир жүз элүү сом 25 тыйын"),
            (Decimal("-150.25"), True, "минус бир жүз элүү сом жыйырма беш тыйын"),
            (Decimal("-0.00"), False, "нөл сом 00 тыйын"),
            (Decimal("-0.05"), True, "минус нөл сом беш тыйын"),
            ("  +100.00 ", False, "бир жүз сом 00 тыйын"),
        ],
    )
    def test_values(self, amount: Decimal | int | str, tyiyn_as_words: bool, expected: str) -> None:
        assert amount_to_words(amount, lang="ky", tyiyn_as_words=tyiyn_as_words) == expected

    def test_options(self) -> None:
        assert amount_to_words(1000, lang="ky", include_zero_tyiyn=False) == "бир миң сом"
        assert (
            amount_to_words(Decimal("1000.50"), lang="ky", capitalize=True)
            == "Бир миң сом 50 тыйын"
        )


class TestDateToWords:
    @pytest.mark.parametrize(
        ("month", "expected_ru", "expected_ky_trad", "expected_ky_std"),
        [
            (
                1,
                "первое января две тысячи двадцать шестого года",
                "эки миң жыйырма алтынчы жылдын үчтүн айынын бири",
                "эки миң жыйырма алтынчы жылдын биринчи январы",
            ),
            (
                2,
                "первое февраля две тысячи двадцать шестого года",
                "эки миң жыйырма алтынчы жылдын бирдин айынын бири",
                "эки миң жыйырма алтынчы жылдын биринчи февралы",
            ),
            (
                3,
                "первое марта две тысячи двадцать шестого года",
                "эки миң жыйырма алтынчы жылдын жалган куран айынын бири",
                "эки миң жыйырма алтынчы жылдын биринчи марты",
            ),
            (
                4,
                "первое апреля две тысячи двадцать шестого года",
                "эки миң жыйырма алтынчы жылдын чын куран айынын бири",
                "эки миң жыйырма алтынчы жылдын биринчи апрели",
            ),
            (
                5,
                "первое мая две тысячи двадцать шестого года",
                "эки миң жыйырма алтынчы жылдын бугу айынын бири",
                "эки миң жыйырма алтынчы жылдын биринчи майы",
            ),
            (
                6,
                "первое июня две тысячи двадцать шестого года",
                "эки миң жыйырма алтынчы жылдын кулжа айынын бири",
                "эки миң жыйырма алтынчы жылдын биринчи июну",
            ),
            (
                7,
                "первое июля две тысячи двадцать шестого года",
                "эки миң жыйырма алтынчы жылдын теке айынын бири",
                "эки миң жыйырма алтынчы жылдын биринчи июлу",
            ),
            (
                8,
                "первое августа две тысячи двадцать шестого года",
                "эки миң жыйырма алтынчы жылдын баш оона айынын бири",
                "эки миң жыйырма алтынчы жылдын биринчи августу",
            ),
            (
                9,
                "первое сентября две тысячи двадцать шестого года",
                "эки миң жыйырма алтынчы жылдын аяк оона айынын бири",
                "эки миң жыйырма алтынчы жылдын биринчи сентябры",
            ),
            (
                10,
                "первое октября две тысячи двадцать шестого года",
                "эки миң жыйырма алтынчы жылдын тогуздун айынын бири",
                "эки миң жыйырма алтынчы жылдын биринчи октябры",
            ),
            (
                11,
                "первое ноября две тысячи двадцать шестого года",
                "эки миң жыйырма алтынчы жылдын жетинин айынын бири",
                "эки миң жыйырма алтынчы жылдын биринчи ноябры",
            ),
            (
                12,
                "первое декабря две тысячи двадцать шестого года",
                "эки миң жыйырма алтынчы жылдын бештин айынын бири",
                "эки миң жыйырма алтынчы жылдын биринчи декабры",
            ),
        ],
    )
    def test_all_months(
        self, month: int, expected_ru: str, expected_ky_trad: str, expected_ky_std: str
    ) -> None:
        d = date(2026, month, 1)
        assert date_to_words(d, lang="ru") == expected_ru
        assert date_to_words(d, lang="ky") == expected_ky_trad
        assert date_to_words(d, lang="ky", month_style="standard") == expected_ky_std

    def test_all_31_days_ky_traditional_possessive(self) -> None:
        expected_days = [
            "бири",
            "экиси",
            "үчү",
            "төртү",
            "беши",
            "алтысы",
            "жетиси",
            "сегизи",
            "тогузу",
            "ону",
            "он бири",
            "он экиси",
            "он үчү",
            "он төртү",
            "он беши",
            "он алтысы",
            "он жетиси",
            "он сегизи",
            "он тогузу",
            "жыйырмасы",
            "жыйырма бири",
            "жыйырма экиси",
            "жыйырма үчү",
            "жыйырма төртү",
            "жыйырма беши",
            "жыйырма алтысы",
            "жыйырма жетиси",
            "жыйырма сегизи",
            "жыйырма тогузу",
            "отузу",
            "отуз бири",
        ]
        for day, expected_day in enumerate(expected_days, start=1):
            result = date_to_words(date(2026, 1, day), lang="ky")
            assert result == f"эки миң жыйырма алтынчы жылдын үчтүн айынын {expected_day}"

    def test_all_31_days_ru_and_ky_standard(self) -> None:
        for day in range(1, 32):
            ru = date_to_words(date(2026, 12, day), lang="ru")
            ky_std = date_to_words(date(2026, 12, day), lang="ky", month_style="standard")
            assert ru.endswith("декабря две тысячи двадцать шестого года")
            assert ky_std.startswith("эки миң жыйырма алтынчы жылдын ")
            assert ky_std.endswith(" декабры")

    @pytest.mark.parametrize(
        ("year", "expected_ru_year", "expected_ky_year"),
        [
            (1, "первого года", "биринчи жылдын"),
            (100, "сотого года", "бир жүзүнчү жылдын"),
            (1000, "тысячного года", "бир миңинчи жылдын"),
            (1900, "тысяча девятисотого года", "бир миң тогуз жүзүнчү жылдын"),
            (1940, "тысяча девятьсот сорокового года", "бир миң тогуз жүз кыркынчы жылдын"),
            (1980, "тысяча девятьсот восьмидесятого года", "бир миң тогуз жүз сексенинчи жылдын"),
            (
                1991,
                "тысяча девятьсот девяносто первого года",
                "бир миң тогуз жүз токсон биринчи жылдын",
            ),
            (2000, "двухтысячного года", "эки миңинчи жылдын"),
            (2001, "две тысячи первого года", "эки миң биринчи жылдын"),
            (2020, "две тысячи двадцатого года", "эки миң жыйырманчы жылдын"),
            (2026, "две тысячи двадцать шестого года", "эки миң жыйырма алтынчы жылдын"),
            (2100, "две тысячи сотого года", "эки миң бир жүзүнчү жылдын"),
            (3000, "трёхтысячного года", "үч миңинчи жылдын"),
            (
                9999,
                "девять тысяч девятьсот девяносто девятого года",
                "тогуз миң тогуз жүз токсон тогузунчу жылдын",
            ),
        ],
    )
    def test_edge_years(self, year: int, expected_ru_year: str, expected_ky_year: str) -> None:
        d = date(year, 5, 1)
        assert date_to_words(d, lang="ru") == f"первое мая {expected_ru_year}"
        assert date_to_words(d, lang="ky") == f"{expected_ky_year} бугу айынын бири"

    def test_leap_day_datetime_and_capitalize(self) -> None:
        assert (
            date_to_words(date(2024, 2, 29), lang="ru", capitalize=True)
            == "Двадцать девятое февраля две тысячи двадцать четвёртого года"
        )
        assert (
            date_to_words(date(2024, 2, 29), lang="ky", capitalize=True)
            == "Эки миң жыйырма төртүнчү жылдын бирдин айынын жыйырма тогузу"
        )
        assert date_to_words(datetime(2026, 5, 9, 14, 30), lang="ru") == date_to_words(
            date(2026, 5, 9), lang="ru"
        )


class TestInvalidInputs:
    @pytest.mark.parametrize("bad_value", [1.5, 0.0, True, False, "10", None])
    def test_number_to_words_type_errors(self, bad_value: Any) -> None:
        with pytest.raises(TypeError):
            number_to_words(bad_value)

    @pytest.mark.parametrize("bad_value", [MAX_ABS_NUMBER + 1, -(MAX_ABS_NUMBER + 1)])
    def test_number_to_words_out_of_range(self, bad_value: int) -> None:
        with pytest.raises(ValueError):
            number_to_words(bad_value)

    @pytest.mark.parametrize("bad_value", [1.0, 12.5, True, False, None, []])
    def test_amount_to_words_type_errors(self, bad_value: Any) -> None:
        with pytest.raises(TypeError):
            amount_to_words(bad_value)

    @pytest.mark.parametrize(
        "bad_value",
        [
            "1.005",
            Decimal("0.001"),
            Decimal("NaN"),
            Decimal("Infinity"),
            Decimal("-Infinity"),
            Decimal("1e1000"),
            Decimal(MAX_ABS_NUMBER + 1),
            Decimal(-(MAX_ABS_NUMBER + 1)),
            MAX_ABS_NUMBER + 1,
            -(MAX_ABS_NUMBER + 1),
            "",
            "   ",
            "abc",
            "12,50",
            "1_000",
        ],
    )
    def test_amount_to_words_value_errors(self, bad_value: Any) -> None:
        with pytest.raises(ValueError):
            amount_to_words(bad_value)

    @pytest.mark.parametrize("bad_date", ["2026-05-09", None, 20260509])
    def test_date_to_words_type_errors(self, bad_date: Any) -> None:
        with pytest.raises(TypeError):
            date_to_words(bad_date)

    def test_unsupported_lang_and_month_style(self) -> None:
        with pytest.raises(ValueError, match="Unsupported language"):
            number_to_words(1, lang="en")  # type: ignore[arg-type]
        with pytest.raises(ValueError, match="Unsupported language"):
            amount_to_words(1, lang="en")  # type: ignore[arg-type]
        with pytest.raises(ValueError, match="Unsupported language"):
            date_to_words(date(2026, 5, 9), lang="en")  # type: ignore[arg-type]
        with pytest.raises(ValueError, match="Unsupported month_style"):
            date_to_words(date(2026, 5, 9), lang="ky", month_style="custom")  # type: ignore[arg-type]
        with pytest.raises(ValueError, match="Unsupported month_style"):
            date_to_words(date(2026, 5, 9), lang="ru", month_style="custom")  # type: ignore[arg-type]
