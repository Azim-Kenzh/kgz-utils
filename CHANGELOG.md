# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned

- `inn` — validation, normalization, and parsing of Kyrgyz INN/PIN.
- `phone` — validation, E.164 normalization, and prefix-based operator detection for `+996` numbers (with MNP awareness).
- `plates` — validation and normalization of Kyrgyz Republic license plates.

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
