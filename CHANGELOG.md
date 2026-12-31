# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.3.0] - 2026-12-31

### Added

- `kgz_utils.phone` module:
  - Unified API (`validate()`, `is_valid()`, `normalize()`, `parse()`) plus `detect_prefix_operator()` and immutable `PhoneInfo` dataclass for Kyrgyz `+996` phone numbers.
  - External, independently updatable prefix table `src/kgz_utils/data/phone_prefixes.json` sourced from the ITU-T E.164 National Numbering Plan for Kyrgyzstan (updated through `2025-07-18`), with `mnp_possible` flag and explicit `TODO` notes.
  - Support for international (`+996`, `00996`, `996`), national (`0...`), and bare 9-digit local formats, normalizing to E.164 (`+996XXXXXXXXX`) and formatted national strings.
- `kgz_utils.plates` module:
  - Unified API (`validate()`, `is_valid()`, `normalize()`, `parse()`) and immutable `PlateInfo` dataclass for Kyrgyz Republic license plates (modern KMS 1090 individual/legal/foreign, diplomatic, and legacy 1994–2016 formats).
  - Cyrillic homoglyph normalization (including `КГ`/`КG`/`KГ` country code variants), region codes `01`–`11` and legacy letters `A, B, C, D, E, I, N, O, S, T, Z`, and explicit `TODO` markers for unpublished KMS 1090:2023 details.
- Comprehensive pytest tests (`tests/test_phone.py`, `tests/test_plates.py`) and doctests using strictly synthetic placeholder data.

### Changed

- Updated `README.md` across English, Kyrgyz, and Russian sections to mark all four modules (`words`, `inn`, `phone`, `plates`) ready and added `phone`/`plates` usage examples.

## [0.2.0] - 2026-12-30

### Added

- `kgz_utils.inn` module:
  - Unified API (`validate()`, `is_valid()`, `normalize()`, `parse()`) and immutable `INNInfo` dataclass for 14-digit Kyrgyz INN/PIN identifiers.
  - Strict calendar date validation (including leap years) restricted to `1900–2100`, ASCII-only digit checking, and separator stripping (spaces, non-breaking spaces, hyphens).
  - Official source citations for PKM KR No. 106 (04.03.2022) and No. 207 / No. 598 (17.04.2025 / 22.09.2025), with explicit `TODO` markers for the unpublished 14th check digit algorithm (`checksum_verified=False`), legal-entity first digits `3/4/5`, and legal-entity registrar codes.
  - Comprehensive pytest tests (`61` unit tests and `4` doctests) using strictly synthetic placeholder numbers.

### Changed

- Reordered `README.md` documentation to **English → Kyrgyz → Russian** and added `inn` status and usage examples across all three languages.

## [0.1.0] - 2026-12-30

### Added

- Zero-dependency Python 3.10+ package scaffold (`src/kgz_utils`) with PEP 561 `py.typed` marker, MIT license, `pyproject.toml` (hatchling), `ruff`, and strict `mypy` configuration.
- Shared exception hierarchy (`KGUtilsError`, `ValidationError`, `INNError`, `PhoneError`, `PlateError`) and `ValidationResult` dataclass.
- `kgz_utils.words` module:
  - `number_to_words()` for Russian (`ru`) and Kyrgyz (`ky`), using `бир жүз` and `бир миң` uniformly in Kyrgyz.
  - `amount_to_words()` for KGS (som/tyiyn) supporting `Decimal`, `int`, and `str` (explicitly rejecting `float` and `bool`), NBKR Instruction No. 36/5 formatting rules, digit/word tyiyns, zero-tyiyn toggling, negative amounts, and capitalization.
  - `date_to_words()` for Russian (`ru`) and Kyrgyz (`ky`) with traditional Kyrgyz month names (`month_style="traditional"`, default) and official calendar names (`month_style="standard"`).
- Comprehensive test suite (`202` pytest unit tests and `4` doctests).
- GitHub Actions CI workflow (`.github/workflows/ci.yml`) for Python 3.10–3.14 and Trusted Publishing workflow (`.github/workflows/publish.yml`) for TestPyPI and PyPI.
- Multilingual documentation in `README.md` (RU/KY/EN), plus `CONTRIBUTING.md` and `SECURITY.md`.
