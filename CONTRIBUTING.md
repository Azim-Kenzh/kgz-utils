# Вклад в проект (`CONTRIBUTING.md`)

Спасибо за интерес к развитию **kgz-utils**!

## Настройка окружения

Требования: Python `3.10+`, без внешних runtime-зависимостей (все дополнительные пакеты — только для разработки).

```bash
git clone https://github.com/Azim-Kenzh/kgz-utils.git
cd kgz-utils
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Обязательные проверки перед PR

```bash
ruff check src tests
ruff format --check src tests
mypy src tests
pytest
pytest --doctest-modules src
```

## Правила проекта

1. **Без внешних зависимостей.** Код в `src/kgz_utils/` использует только стандартную библиотеку Python.
2. **Официальные источники.** Для каждого формата, правила валидации, контрольной суммы или таблицы префиксов обязательно указывайте официальный источник (НПА КР, регламент НБКР, план нумерации и т.д.). Если официального источника нет — не выдумывайте правило, оставьте пометку `TODO` и опишите вопрос в PR/Issue.
3. **Запрет настоящих персональных данных.** В тестах, примерах и документации используйте только вымышленные данные. Никогда не добавляйте реальные ИНН/ПИН, номера телефонов или госномера.
4. **Типизация и докстринги.** Все публичные функции и классы должны иметь полные аннотации типов (`mypy --strict`) и докстринги с примерами, проверяемыми через `pytest --doctest-modules src`.
5. **Аккуратная работа с деньгами.** Денежные суммы принимаются как `Decimal`, `int` или `str` — тип `float` запрещён.

## English Summary

Pull requests are welcome! Set up a virtual environment with `pip install -e ".[dev]"` and ensure `ruff check`, `ruff format --check`, `mypy`, `pytest`, and `pytest --doctest-modules src` all pass. Runtime code must stay zero-dependency, cite official sources for every domain rule (leave a `TODO` if unverified), and never include real personal data in tests or examples.
