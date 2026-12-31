"""Tests for kgz_utils.plates using strictly synthetic placeholder plates."""

from __future__ import annotations

from typing import Any

import pytest

import kgz_utils
from kgz_utils import PlateError, plates
from kgz_utils.plates import (
    LEGACY_REGIONS,
    MODERN_REGIONS,
    PlateInfo,
    is_valid,
    normalize,
    parse,
    validate,
)


class TestPlatesValid:
    def test_top_level_export(self) -> None:
        assert kgz_utils.plates is plates
        assert len(MODERN_REGIONS) == 11
        assert len(LEGACY_REGIONS) == 11

    @pytest.mark.parametrize("region", sorted(MODERN_REGIONS.keys()))
    def test_modern_individual_all_regions(self, region: str) -> None:
        with_kg = f"{region} KG 123 ABC"
        without_kg = f"{region} 123 ABC"
        for raw in (with_kg, without_kg, with_kg.lower()):
            assert is_valid(raw) is True
            info = parse(raw)
            assert isinstance(info, PlateInfo)
            assert info.normalized == f"{region} KG 123 ABC"
            assert info.format_type == "modern_individual"
            assert info.region_code == region
            assert info.region_name == MODERN_REGIONS[region]
            assert info.number == "123"
            assert info.series == "ABC"

    @pytest.mark.parametrize(
        ("raw", "expected_norm", "expected_region", "expected_name"),
        [
            ("01 KG 123 AB", "01 KG 123 AB", "01", "г. Бишкек"),
            ("09 456 CD", "09 KG 456 CD", "09", "Иссык-Кульская область"),
            ("10 123 AB", "10 KG 123 AB", "10", "Легализованные ТС"),
            ("11-123-ab", "11 KG 123 AB", "11", "Временный учёт иностранных ТС"),
        ],
    )
    def test_modern_legal(
        self, raw: str, expected_norm: str, expected_region: str, expected_name: str
    ) -> None:
        info = parse(raw)
        assert info.normalized == expected_norm
        assert info.format_type == "modern_legal"
        assert info.region_code == expected_region
        assert info.region_name == expected_name
        assert info.number == "123" if "123" in raw else "456"

    @pytest.mark.parametrize("letter", ["H", "P", "M", "K"])
    def test_modern_foreign(self, letter: str) -> None:
        raw = f"01 KG 1234 {letter}"
        info = parse(raw)
        assert info.normalized == raw
        assert info.format_type == "modern_foreign"
        assert info.region_code == "01"
        assert info.region_name == "г. Бишкек"
        assert info.number == "1234"
        assert info.series == letter

    @pytest.mark.parametrize(
        ("raw", "expected_norm", "expected_series", "expected_number"),
        [
            ("D 01 123", "D 01 123", "D", "01123"),
            ("t-05-001", "T 05 001", "T", "05001"),
            ("C12345", "C 12 345", "C", "12345"),
            ("HC 02 010", "HC 02 010", "HC", "02010"),
        ],
    )
    def test_diplomatic(
        self, raw: str, expected_norm: str, expected_series: str, expected_number: str
    ) -> None:
        info = parse(raw)
        assert info.normalized == expected_norm
        assert info.format_type == "diplomatic"
        assert info.region_code is None
        assert info.region_name is None
        assert info.series == expected_series
        assert info.number == expected_number

    @pytest.mark.parametrize("region", sorted(LEGACY_REGIONS.keys()))
    def test_legacy_all_regions(self, region: str) -> None:
        indiv = parse(f"{region} 1234 AB")
        assert indiv.normalized == f"{region} 1234 AB"
        assert indiv.format_type == "legacy_individual"
        assert indiv.region_code == region
        assert indiv.region_name == LEGACY_REGIONS[region]
        assert indiv.number == "1234"
        assert indiv.series == "AB"

        legal = parse(f"{region} 5678 A")
        assert legal.normalized == f"{region} 5678 A"
        assert legal.format_type == "legacy_legal"
        assert legal.region_code == region
        assert legal.region_name == LEGACY_REGIONS[region]
        assert legal.number == "5678"
        assert legal.series == "A"

    @pytest.mark.parametrize(
        ("raw", "expected"),
        [
            ("01 кг 123 авс", "01 KG 123 ABC"),
            ("01 КG 123 АВС", "01 KG 123 ABC"),
            ("01 KГ 123 АВС", "01 KG 123 ABC"),
            ("В 1234 АВ", "B 1234 AB"),
            ("01 123 КМН", "01 KG 123 KMH"),
            ("  08\u00a0кг\u00a0456\u00a0ар  ", "08 KG 456 AP"),
        ],
    )
    def test_cyrillic_homoglyphs_normalized(self, raw: str, expected: str) -> None:
        assert is_valid(raw) is True
        assert normalize(raw) == expected
        assert parse(raw).normalized == expected


class TestPlatesInvalid:
    @pytest.mark.parametrize("raw", ["", "   ", "---", " ·. "])
    def test_empty_value(self, raw: str) -> None:
        result = validate(raw)
        assert result.is_valid is False
        assert result.code == "EMPTY_VALUE"

    @pytest.mark.parametrize(
        "raw",
        [
            "01 KG 123 БЖШ",  # non-homoglyph Cyrillic
            "01 KG 123 AB!",
            "01 KG 123 А_B",
        ],
    )
    def test_invalid_characters(self, raw: str) -> None:
        result = validate(raw)
        assert result.is_valid is False
        assert result.code == "INVALID_CHARACTERS"

    @pytest.mark.parametrize(
        "raw",
        [
            "00 KG 123 ABC",
            "12 KG 123 ABC",
            "99 KG 123 ABC",
            "99 KG 123 AB",
            "10 KG 1234 H",  # foreign plate only 01-09
            "11 KG 1234 M",
            "Q 1234 AB",
            "Q 1234 A",
        ],
    )
    def test_invalid_region(self, raw: str) -> None:
        result = validate(raw)
        assert result.is_valid is False
        assert result.code == "INVALID_REGION"

    @pytest.mark.parametrize(
        "raw",
        [
            "01 KG 000 ABC",
            "01 KG 000 AB",
            "01 KG 0000 H",
            "B 0000 AB",
            "B 0000 A",
            "D 00 123",
            "D 01 000",
            "HC 00 123",
        ],
    )
    def test_invalid_number(self, raw: str) -> None:
        result = validate(raw)
        assert result.is_valid is False
        assert result.code == "INVALID_NUMBER"

    @pytest.mark.parametrize(
        "raw",
        [
            "01 KG 12 ABC",
            "01 KG 1234 ABC",
            "01 KG 123 A",
            "01 KG 123 ABCD",
            "ABC 123",
            "123456",
        ],
    )
    def test_invalid_format(self, raw: str) -> None:
        result = validate(raw)
        assert result.is_valid is False
        assert result.code == "INVALID_FORMAT"

    def test_raises_plate_error(self) -> None:
        raw = "99 KG 123 ABC"
        expected = validate(raw)
        for fn in (normalize, parse):
            with pytest.raises(PlateError) as exc_info:
                fn(raw)
            assert exc_info.value.code == expected.code
            assert exc_info.value.message == expected.message

    @pytest.mark.parametrize("bad_value", [None, 12345, True, False, []])
    def test_non_string_raises_type_error(self, bad_value: Any) -> None:
        for fn in (validate, is_valid, normalize, parse):
            with pytest.raises(TypeError):
                fn(bad_value)
