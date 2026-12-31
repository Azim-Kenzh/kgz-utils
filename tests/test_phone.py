"""Tests for kgz_utils.phone using strictly synthetic placeholder numbers."""

from __future__ import annotations

import json
from importlib import resources
from typing import Any

import pytest

import kgz_utils
from kgz_utils import PhoneError, phone
from kgz_utils.phone import (
    COUNTRY_CODE,
    NSN_LENGTH,
    PhoneInfo,
    detect_prefix_operator,
    is_valid,
    normalize,
    parse,
    validate,
)


class TestPhoneDataFile:
    def test_top_level_export_and_constants(self) -> None:
        assert kgz_utils.phone is phone
        assert COUNTRY_CODE == "996"
        assert NSN_LENGTH == 9

    def test_prefix_json_metadata_integrity(self) -> None:
        raw_text = (
            resources.files("kgz_utils.data")
            .joinpath("phone_prefixes.json")
            .read_text(encoding="utf-8")
        )
        data = json.loads(raw_text)
        assert data["country_code"] == "996"
        assert data["nsn_length"] == 9
        assert "ITU-T" in data["source"]
        assert data["updated_at"] == "2025-07-18"
        assert "MNP" in data["mnp_note"]
        assert isinstance(data["todos"], list) and len(data["todos"]) >= 1
        assert isinstance(data["prefixes"], dict) and len(data["prefixes"]) > 100


class TestPhoneValid:
    @pytest.mark.parametrize(
        ("prefix", "expected_operator", "expected_legal"),
        [
            *[
                (str(p), "Beeline", "ООО «Скай Мобайл»")
                for p in (*range(220, 230), 600, *range(770, 780))
            ],
            *[
                (str(p), "MEGA", "ЗАО «Альфа Телеком»")
                for p in (*range(550, 560), 755, 880, 990, *range(995, 1000))
            ],
            *[
                (str(p), "O!", "ОсОО «НУР Телеком»")
                for p in (500, 501, 502, 505, 506, 507, 508, 509, *range(700, 710))
            ],
            ("503", "7 Mobile", "7 Mobile"),
            ("504", "7 Mobile", "7 Mobile"),
            ("623", "City Soft", "ОсОО «City Soft»"),
            ("200", "Fonex", "Aktel (Fonex)"),
            ("517", "Katel", "Katel"),
            ("543", "Fonex", "Aktel (Fonex)"),
            ("565", "Winline", "Winline"),
            ("577", "Sotel", "Sotel"),
        ],
    )
    def test_mobile_prefixes(
        self, prefix: str, expected_operator: str, expected_legal: str
    ) -> None:
        raw = f"+996 {prefix} 000 000"
        assert is_valid(raw) is True
        info = parse(raw)
        assert isinstance(info, PhoneInfo)
        assert info.e164 == f"+996{prefix}000000"
        assert info.national == f"0{prefix} 00 00 00"
        assert info.country_code == "996"
        assert info.nsn == f"{prefix}000000"
        assert info.prefix == prefix
        assert info.subscriber == "000000"
        assert info.number_type == "mobile"
        assert info.prefix_operator == expected_operator
        assert info.operator_legal_name == expected_legal
        assert info.region is None
        assert info.mnp_possible is True
        assert detect_prefix_operator(raw) == expected_operator

    @pytest.mark.parametrize(
        ("nsn", "expected_prefix", "expected_national", "expected_region", "expected_operator"),
        [
            ("312000000", "312", "0312 00 00 00", "г. Бишкек", None),
            ("315000000", "315", "0315 00 00 00", "г. Бишкек (CDMA-450)", "Кыргызтелеком"),
            ("313800000", "3138", "03138 0 00 00", "Токмок", None),
            ("322200000", "3222", "03222 0 00 00", "г. Ош", None),
            ("342200000", "3422", "03422 0 00 00", "г. Талас", None),
            ("352200000", "3522", "03522 0 00 00", "г. Нарын", None),
            ("362200000", "3622", "03622 0 00 00", "г. Баткен", None),
            ("372200000", "3722", "03722 0 00 00", "г. Джалал-Абад", None),
            ("392200000", "3922", "03922 0 00 00", "г. Каракол", None),
        ],
    )
    def test_landlines(
        self,
        nsn: str,
        expected_prefix: str,
        expected_national: str,
        expected_region: str,
        expected_operator: str | None,
    ) -> None:
        raw = f"+996{nsn}"
        info = parse(raw)
        assert info.e164 == raw
        assert info.prefix == expected_prefix
        assert info.national == expected_national
        assert info.number_type == "landline"
        assert info.region == expected_region
        assert info.prefix_operator == expected_operator
        assert info.mnp_possible is False
        assert detect_prefix_operator(raw) == expected_operator

    def test_satellite_and_freephone(self) -> None:
        sat = parse("+996 522 00 00 00")
        assert sat.number_type == "satellite"
        assert sat.prefix_operator == "Ay Sat Systems"
        assert sat.mnp_possible is False

        free = parse("+996 800 00 00 00")
        assert free.number_type == "special"
        assert free.prefix_operator == "Freephone"
        assert free.mnp_possible is False

    @pytest.mark.parametrize(
        ("raw", "expected"),
        [
            ("+996555000000", "+996555000000"),
            ("+996 (555) 00-00-00", "+996555000000"),
            ("  00996 555.00.00.00  ", "+996555000000"),
            ("996\u00a0555\u00a0000000", "+996555000000"),
            ("0(555) 00-00-00", "+996555000000"),
            ("0555000000", "+996555000000"),
            ("555 00 00 00", "+996555000000"),
            ("555123456", "+996555123456"),
        ],
    )
    def test_input_formats(self, raw: str, expected: str) -> None:
        assert is_valid(raw) is True
        assert normalize(raw) == expected
        assert parse(raw).e164 == expected


class TestPhoneInvalid:
    @pytest.mark.parametrize("raw", ["", "   ", "()-.", "+ - "])
    def test_empty_value(self, raw: str) -> None:
        result = validate(raw)
        assert result.is_valid is False
        assert result.code == "EMPTY_VALUE"

    @pytest.mark.parametrize(
        "raw",
        [
            "+996 555 00 00 0A",
            "++996555000000",
            "+996+555000000",
            "+996 555 00 00 0٢",  # Arabic-Indic digit
            "0555_00_00_00",
        ],
    )
    def test_invalid_characters(self, raw: str) -> None:
        result = validate(raw)
        assert result.is_valid is False
        assert result.code == "INVALID_CHARACTERS"

    @pytest.mark.parametrize(
        "raw",
        [
            "+7 999 000 00 00",
            "+1 555 000 0000",
            "007 999 000 00 00",
            "777712345678",
        ],
    )
    def test_invalid_country_code(self, raw: str) -> None:
        result = validate(raw)
        assert result.is_valid is False
        assert result.code == "INVALID_COUNTRY_CODE"

    @pytest.mark.parametrize(
        "raw",
        [
            "+996 555 00 00",
            "+996 555 00 00 000",
            "00996 555 00 00",
            "55500000",  # 8 digits
            "5550000000",  # 10 digits not starting with 0
            "055500000",  # 9 digits starting with 0
            "9965550000000",  # 13 digits
        ],
    )
    def test_invalid_length(self, raw: str) -> None:
        result = validate(raw)
        assert result.is_valid is False
        assert result.code == "INVALID_LENGTH"

    @pytest.mark.parametrize(
        "raw",
        [
            "+996 111 000 000",
            "+996 444 000 000",
            "+996 900 000 000",
            "0319 00 00 00",
        ],
    )
    def test_unknown_prefix(self, raw: str) -> None:
        result = validate(raw)
        assert result.is_valid is False
        assert result.code == "UNKNOWN_PREFIX"

    def test_raises_phone_error(self) -> None:
        raw = "+996 111 000 000"
        expected = validate(raw)
        for fn in (normalize, parse, detect_prefix_operator):
            with pytest.raises(PhoneError) as exc_info:
                fn(raw)
            assert exc_info.value.code == expected.code
            assert exc_info.value.message == expected.message

    @pytest.mark.parametrize("bad_value", [None, 996555000000, True, False, []])
    def test_non_string_raises_type_error(self, bad_value: Any) -> None:
        for fn in (validate, is_valid, normalize, parse, detect_prefix_operator):
            with pytest.raises(TypeError):
                fn(bad_value)
