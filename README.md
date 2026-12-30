# kgz-utils

[![CI](https://github.com/Azim-Kenzh/kgz-utils/actions/workflows/ci.yml/badge.svg)](https://github.com/Azim-Kenzh/kgz-utils/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](pyproject.toml)
[![Typed](https://img.shields.io/badge/typing-typed-blue.svg)](src/kgz_utils/py.typed)

[English](#module-status) | [Кыргызча](#кыргызча) | [Русский](#русский)

`kgz-utils` is a zero-dependency open-source Python (`3.10+`) utility library for Kyrgyzstan — built for websites, CRM systems, bots, and accounting software.

## Module Status

- `words` — **ready**: spell out numbers, KGS (som/tyiyn) monetary amounts, and calendar dates in Russian and Kyrgyz.
- `inn` — **ready**: Kyrgyz INN/PIN format validation, normalization, and parsing (the 14th check digit is not verified because the official algorithm is not published in open KR legislation).
- `phone` — in development (`+996` phone validation, E.164 normalization, and prefix-based operator detection with MNP awareness).
- `plates` — in development (Kyrgyz Republic license plate validation and normalization).

## Installation

```bash
pip install kgz-utils
```

## Examples (`words`)

```python
from datetime import date
from decimal import Decimal

from kgz_utils.words import amount_to_words, date_to_words, number_to_words

# Numbers in words
number_to_words(1250, lang="ru")
# 'одна тысяча двести пятьдесят'

number_to_words(1250, lang="ky")
# 'бир миң эки жүз элүү'

# KGS monetary amounts (Decimal, int, or str; float is rejected)
amount_to_words(Decimal("1250.50"), lang="ru", capitalize=True)
# 'Одна тысяча двести пятьдесят сомов 50 тыйынов'

amount_to_words("1250.50", lang="ky", tyiyn_as_words=True, capitalize=True)
# 'Бир миң эки жүз элүү сом элүү тыйын'

# Dates in words (traditional and standard Kyrgyz month names)
date_to_words(date(2026, 5, 9), lang="ru")
# 'девятое мая две тысячи двадцать шестого года'

date_to_words(date(2026, 5, 9), lang="ky")
# 'эки миң жыйырма алтынчы жылдын бугу айынын тогузу'

date_to_words(date(2026, 5, 9), lang="ky", month_style="standard")
# 'эки миң жыйырма алтынчы жылдын тогузунчу майы'
```

## Examples (`inn`)

```python
from kgz_utils import inn

# Synthetic placeholder numbers only
inn.is_valid("1 0101 2000 5000 0")
# True

inn.normalize("1-0101-2000-5000-0")
# '10101200050000'

inn.validate("1010120005").code
# 'INVALID_LENGTH'

info = inn.parse("00101202010000")
# info.entity_type == 'legal', info.checksum_verified is False
```

## Development

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

ruff check src tests
ruff format --check src tests
mypy src tests
pytest
pytest --doctest-modules src
```

See [CONTRIBUTING.md](CONTRIBUTING.md), [CHANGELOG.md](CHANGELOG.md), and [SECURITY.md](SECURITY.md) for guidelines, release history, and vulnerability reporting.

## License & Contact

This project is licensed under the **MIT License** — you are free to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the software (including in commercial projects), provided the copyright notice and license text are included. See [LICENSE](LICENSE) for the full text.

- Copyright (c) 2026 Azim-Kenzh
- Author & maintainer: **Azim-Kenzh**
- Email: [azimkozho.developer@gmail.com](mailto:azimkozho.developer@gmail.com)
- Issues & feature requests: [GitHub Issues](https://github.com/Azim-Kenzh/kgz-utils/issues)

---

## Кыргызча

`kgz-utils` — Кыргызстандын маалыматтары жана документтери менен иштөө үчүн тышкы көз карандылыгы жок open-source Python китепканасы (`Python 3.10+`). Веб-сайттар, CRM, боттор жана бухгалтердик системалар үчүн ылайыктуу.

### Модулдардын абалы

- `words` — **даяр**: сандарды, сом/тыйын суммаларын жана даталарды кыргызча жана орусча сөз менен жазуу.
- `inn` — **даяр**: КР ИСН/ПИН форматын текшерүү, нормалдаштыруу жана талдоо (14-текшерүү цифрасынын расмий алгоритми ачык жарыяланбагандыктан текшерилбейт).
- `phone` — иштелип жатат (`+996` телефон номерлерин текшерүү, E.164 форматына келтирүү жана MNP эске алуу менен оператор префикстерин аныктоо).
- `plates` — иштелип жатат (КР мамлекеттик автономерлерин текшерүү жана нормалдаштыруу).

### Орнотуу

```bash
pip install kgz-utils
```

### Мисалдар (`words`)

```python
from datetime import date
from decimal import Decimal

from kgz_utils.words import amount_to_words, date_to_words, number_to_words

# Сандарды сөз менен жазуу (ар дайым «бир жүз» жана «бир миң»)
number_to_words(1250, lang="ky")
# 'бир миң эки жүз элүү'

# Сом жана тыйын суммалары (Decimal, int же str; float тыюу салынган)
amount_to_words(Decimal("1250.50"), lang="ky", capitalize=True)
# 'Бир миң эки жүз элүү сом 50 тыйын'

amount_to_words("1250.50", lang="ky", tyiyn_as_words=True, capitalize=True)
# 'Бир миң эки жүз элүү сом элүү тыйын'

# Датаны сөз менен жазуу (салттуу жана расмий календардык ай аттары)
date_to_words(date(2026, 5, 9), lang="ky")
# 'эки миң жыйырма алтынчы жылдын бугу айынын тогузу'

date_to_words(date(2026, 5, 9), lang="ky", month_style="standard")
# 'эки миң жыйырма алтынчы жылдын тогузунчу майы'
```

### Мисалдар (`inn`)

```python
from kgz_utils import inn

# Ойдон чыгарылган (тесттик) номерлер
inn.is_valid("1 0101 2000 5000 0")
# True

inn.normalize("1-0101-2000-5000-0")
# '10101200050000'

inn.parse("00101202010000").entity_type
# 'legal'
```

### Лицензия жана байланыш

Бул долбоор **MIT** лицензиясы менен таратылат — автордук укук эскертүүсүн жана лицензия текстин сактоо шартында эркин колдонууга, өзгөртүүгө жана коммерциялык долбоорлордо пайдаланууга болот. Толук текст: [LICENSE](LICENSE).

- Copyright (c) 2026 Azim-Kenzh
- Автор жана мейнтейнер: **Azim-Kenzh**
- Email: [azimkozho.developer@gmail.com](mailto:azimkozho.developer@gmail.com)
- Суроолор жана каталар: [GitHub Issues](https://github.com/Azim-Kenzh/kgz-utils/issues)

---

## Русский

Open-source Python-библиотека **без внешних зависимостей** для работы с данными и документами Кыргызстана (`Python 3.10+`). Подходит для сайтов, CRM, ботов и бухгалтерских систем.

### Статус модулей

- `words` — **готово**: числа, суммы в сомах/тыйынах и даты прописью на русском и кыргызском языках.
- `inn` — **готово**: проверка формата, нормализация и разбор ИНН/ПИН КР (контрольная цифра пока не проверяется — алгоритм не опубликован в открытых НПА).
- `phone` — в разработке (проверка, нормализация в E.164 и префиксы операторов `+996` с учётом MNP).
- `plates` — в разработке (проверка и нормализация госномеров КР).

### Установка

```bash
pip install kgz-utils
```

### Примеры (`words`)

```python
from datetime import date
from decimal import Decimal

from kgz_utils.words import amount_to_words, date_to_words, number_to_words

# Числа прописью
number_to_words(1250, lang="ru")
# 'одна тысяча двести пятьдесят'

number_to_words(1250, lang="ky")
# 'бир миң эки жүз элүү'

# Сумма в сомах и тыйынах (Decimal, int или str; float запрещён)
amount_to_words(Decimal("1250.50"), lang="ru", capitalize=True)
# 'Одна тысяча двести пятьдесят сомов 50 тыйынов'

amount_to_words("1250.50", lang="ky", tyiyn_as_words=True, capitalize=True)
# 'Бир миң эки жүз элүү сом элүү тыйын'

# Дата прописью
date_to_words(date(2026, 5, 9), lang="ru")
# 'девятое мая две тысячи двадцать шестого года'

date_to_words(date(2026, 5, 9), lang="ky")
# 'эки миң жыйырма алтынчы жылдын бугу айынын тогузу'

date_to_words(date(2026, 5, 9), lang="ky", month_style="standard")
# 'эки миң жыйырма алтынчы жылдын тогузунчу майы'
```

### Примеры (`inn`)

В примерах ниже используются **вымышленные** номера. Проверка 14-й контрольной цифры не выполняется, так как официальный алгоритм не опубликован в открытых НПА КР (`checksum_verified=False`).

```python
from kgz_utils import inn

inn.is_valid("1 0101 2000 5000 0")
# True

inn.normalize("1-0101-2000-5000-0")
# '10101200050000'

inn.validate("1010120005")
# ValidationResult(is_valid=False, code='INVALID_LENGTH', message='ИНН/ПИН должен состоять ровно из 14 цифр (получено 10).')

info = inn.parse("00101202010000")
# info.entity_type == 'legal', info.date == date(2020, 1, 1), info.checksum_verified is False
```

### Разработка

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

ruff check src tests
ruff format --check src tests
mypy src tests
pytest
pytest --doctest-modules src
```

Правила участия описаны в [CONTRIBUTING.md](CONTRIBUTING.md), история изменений — в [CHANGELOG.md](CHANGELOG.md), политика безопасности — в [SECURITY.md](SECURITY.md).

### Лицензия

Проект распространяется под лицензией **MIT** — разрешается свободно использовать, копировать, изменять, объединять, публиковать, распространять, сублицензировать и/или продавать копии программного обеспечения (в том числе в коммерческих проектах) при условии сохранения уведомления об авторских правах и текста лицензии.

Полный текст лицензии доступен в файле [LICENSE](LICENSE).

Copyright (c) 2026 Azim-Kenzh

### Контакты и автор

- Автор и мейнтейнер: **Azim-Kenzh**
- Email: [azimkozho.developer@gmail.com](mailto:azimkozho.developer@gmail.com)
- Вопросы и баг-репорты: [GitHub Issues](https://github.com/Azim-Kenzh/kgz-utils/issues)
