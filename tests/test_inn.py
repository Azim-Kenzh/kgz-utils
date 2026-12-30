"""Tests for kgz_utils.inn using strictly synthetic placeholder numbers."""

from __future__ import annotations

from datetime import date
from typing import Any

import pytest

import kgz_utils
from kgz_utils import INNError, inn
from kgz_utils.inn import (
    INN_LENGTH,
    MAX_YEAR,
    MIN_YEAR,
    INNInfo,
    is_valid,
    normalize,
    parse,
    validate,
)


class TestInnValid:
    def test_top_level_export(self) -> None:
        assert kgz_utils.inn is inn
        assert INN_LENGTH == 14
        assert (MIN_YEAR, MAX_YEAR) == (1900, 2100)

    @pytest.mark.parametrize(
        ("raw", "expected_gender", "expected_registrar_label"),
        [
            ("10101200000000", "female", "Социальный фонд КР (ранее присвоен)"),
            ("10101200010000", "female", "Налоговый орган КР (ранее присвоен)"),
            ("10101200040000", "female", "Иностранный гражданин / лицо без гражданства"),
            ("10101200050000", "female", "Орган регистрации населения / ЗАГС"),
            ("10101200090000", "female", None),
            ("21505199000001", "male", "Социальный фонд КР (ранее присвоен)"),
            ("21505199010001", "male", "Налоговый орган КР (ранее присвоен)"),
            ("21505199040001", "male", "Иностранный гражданин / лицо без гражданства"),
            ("21505199050001", "male", "Орган регистрации населения / ЗАГС"),
            ("21505199020001", "male", None),
        ],
    )
    def test_individuals(
        self, raw: str, expected_gender: str, expected_registrar_label: str | None
    ) -> None:
        assert is_valid(raw) is True
        result = validate(raw)
        assert result.is_valid is True
        assert result.code is None
        assert result.message is None
        assert bool(result) is True

        info = parse(raw)
        assert isinstance(info, INNInfo)
        assert info.value == raw
        assert info.entity_type == "individual"
        assert info.first_digit == raw[0]
        assert info.gender == expected_gender
        assert info.registrar_code == raw[9]
        assert info.registrar_label == expected_registrar_label
        assert info.serial == raw[10:13]
        assert info.check_digit == raw[13]
        assert info.checksum_verified is False

    @pytest.mark.parametrize(
        ("raw", "expected_first", "expected_registrar_label"),
        [
            ("00101202000000", "0", "Социальный фонд КР"),
            ("00101202010000", "0", "Налоговый орган КР"),
            ("00101202070000", "0", None),
            ("30101202010000", "3", "Налоговый орган КР"),
            ("40101202000000", "4", "Социальный фонд КР"),
            ("50101202010000", "5", "Налоговый орган КР"),
        ],
    )
    def test_legal_entities(
        self, raw: str, expected_first: str, expected_registrar_label: str | None
    ) -> None:
        assert is_valid(raw) is True
        info = parse(raw)
        assert info.entity_type == "legal"
        assert info.first_digit == expected_first
        assert info.gender is None
        assert info.date == date(2020, 1, 1)
        assert info.registrar_label == expected_registrar_label
        assert info.checksum_verified is False

    @pytest.mark.parametrize(
        ("raw", "expected"),
        [
            ("1 0101 2000 5000 0", "10101200050000"),
            ("2-15051990-4-000-1", "21505199040001"),
            ("  0\u00a00101\u00a02020\u00a01000\u00a00  ", "00101202010000"),
            (" 3-01-01-2020-1-000-0 ", "30101202010000"),
        ],
    )
    def test_separators_stripped(self, raw: str, expected: str) -> None:
        assert is_valid(raw) is True
        assert normalize(raw) == expected
        assert parse(raw).value == expected


class TestInnDateBoundaries:
    @pytest.mark.parametrize(
        ("raw", "expected_date"),
        [
            ("10101190050000", date(1900, 1, 1)),
            ("13112210050000", date(2100, 12, 31)),
            ("22902200050000", date(2000, 2, 29)),  # divisible by 400
            ("22902202450000", date(2024, 2, 29)),  # standard leap year
            ("03101202010000", date(2020, 1, 31)),
            ("03004202010000", date(2020, 4, 30)),
            ("03112202010000", date(2020, 12, 31)),
        ],
    )
    def test_valid_dates(self, raw: str, expected_date: date) -> None:
        assert is_valid(raw) is True
        assert parse(raw).date == expected_date

    @pytest.mark.parametrize(
        "raw",
        [
            "12902190050000",  # 1900 is not a leap year
            "12902202550000",  # 2025 is not a leap year
            "13102200050000",  # Feb 31
            "13104202050000",  # Apr 31
            "10001200050000",  # day 00
            "13201200050000",  # day 32
            "10100200050000",  # month 00
            "10113200050000",  # month 13
            "13112189950000",  # year 1899 < MIN_YEAR
            "10101210150000",  # year 2101 > MAX_YEAR
        ],
    )
    def test_invalid_dates(self, raw: str) -> None:
        assert is_valid(raw) is False
        result = validate(raw)
        assert result.code == "INVALID_DATE"
        assert result.message is not None


class TestInnInvalid:
    @pytest.mark.parametrize("raw", ["", "   ", "---", " - \u00a0 "])
    def test_empty_value(self, raw: str) -> None:
        result = validate(raw)
        assert result.is_valid is False
        assert result.code == "EMPTY_VALUE"
        assert is_valid(raw) is False

    @pytest.mark.parametrize(
        "raw",
        [
            "1010120005000A",
            "1010120005000.",
            "+10101200050000",
            "1010120005000٢",  # Arabic-Indic digit 2
            "1010120005000²",  # Unicode superscript digit
            "10101_2000_50000",
        ],
    )
    def test_invalid_characters(self, raw: str) -> None:
        result = validate(raw)
        assert result.is_valid is False
        assert result.code == "INVALID_CHARACTERS"

    @pytest.mark.parametrize(
        ("raw", "expected_len"),
        [
            ("1", 1),
            ("1010120005000", 13),
            ("101012000500000", 15),
        ],
    )
    def test_invalid_length(self, raw: str, expected_len: int) -> None:
        result = validate(raw)
        assert result.is_valid is False
        assert result.code == "INVALID_LENGTH"
        assert result.message is not None
        assert str(expected_len) in result.message

    @pytest.mark.parametrize("first_digit", ["6", "7", "8", "9"])
    def test_invalid_first_digit(self, first_digit: str) -> None:
        raw = f"{first_digit}0101200050000"
        result = validate(raw)
        assert result.is_valid is False
        assert result.code == "INVALID_FIRST_DIGIT"

    def test_normalize_and_parse_raise_inn_error(self) -> None:
        raw = "90101200050000"
        expected = validate(raw)
        with pytest.raises(INNError) as norm_exc:
            normalize(raw)
        assert norm_exc.value.code == expected.code
        assert norm_exc.value.message == expected.message

        with pytest.raises(INNError) as parse_exc:
            parse(raw)
        assert parse_exc.value.code == expected.code
        assert parse_exc.value.message == expected.message

    @pytest.mark.parametrize("bad_value", [None, 10101200050000, True, False, []])
    def test_non_string_raises_type_error(self, bad_value: Any) -> None:
        with pytest.raises(TypeError):
            validate(bad_value)
        with pytest.raises(TypeError):
            is_valid(bad_value)
        with pytest.raises(TypeError):
            normalize(bad_value)
        with pytest.raises(TypeError):
            parse(bad_value)
