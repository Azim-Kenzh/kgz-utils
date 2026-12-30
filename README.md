# kgz-utils

Open-source Python-библиотека **без внешних зависимостей** для работы с данными и документами Кыргызстана (`Python 3.10+`).

## Статус модулей

- `words` — **готово**: числа, суммы в сомах/тыйынах и даты прописью на русском и кыргызском языках.
- `inn` — в разработке (проверка и разбор ИНН/ПИН КР).
- `phone` — в разработке (проверка, нормализация в E.164 и префиксы операторов `+996` с учётом MNP).
- `plates` — в разработке (проверка и нормализация госномеров КР).

## Установка

```bash
pip install kgz-utils
```

## Примеры (`words`)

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

## Кыргызча

`kgz-utils` — Кыргызстан үчүн тышкы көз карандылыгы жок Python китепканасы (`Python 3.10+`). Учурда `words` модулу даяр: сандарды, сом/тыйын суммаларын жана даталарды кыргызча жана орусча сөз менен жазууга болот. Кыргызча даталарда салттуу ай аттары (Үчтүн айы, Бирдин айы, Жалган куран, ..., Бештин айы) жана расмий календардык аталыштар (`month_style="standard"`) колдоого алынат. `inn`, `phone`, `plates` модулдары иштелип жатат.

## English

`kgz-utils` is a zero-dependency Python 3.10+ library for Kyrgyzstan. The `words` module is available now and converts numbers, KGS (som/tyiyn) monetary amounts (accepting `Decimal`, `int`, or `str`, rejecting `float`), and dates into Russian and Kyrgyz words (supporting both traditional and standard Kyrgyz month names). The `inn`, `phone`, and `plates` modules are in development.

## Лицензия

MIT
