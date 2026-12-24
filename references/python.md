# Python

Read `pyproject.toml` first: `requires-python` decides which standard modules exist.

## Line length and layout

- The limit is Ruff or Black `line-length`, then `max-line-length` of Flake8, pycodestyle, or Pylint.
- Ruff reports `E501` only when the project selects it, and the Ruff and Black formatters do not split strings and comments. Clean output does not prove that no line crosses the limit.
- Black and Ruff keep one argument per line only after a trailing comma; without it they join arguments that fit. Break inside parentheses, not with a backslash.

## Looks redundant, is not

- `x is None` instead of `not x` or `x or default`: `0`, `Decimal("0")`, `""`, and empty collections are false too.
- A check behind a type hint: hints and dataclasses validate nothing. Pydantic validates on construction; by default `model_construct()` and later assignment bypass it.
- A check behind FastAPI or a serializer: it protects only that entry, not a CLI command, a task, or a direct call.
- `raise` instead of `assert`: `python -O` removes assertions.
- `list(…)` around a generator that is read twice or whose side effects must happen now.
- A list inside `any([…])` or `all([…])` when every call must run: a generator stops at the first answer.
- `d[key]` instead of `d.get(key)`: the exception reports missing data.

## Usually redundant

- `isinstance` on a field that Pydantic has validated on every path to the code.
- Splitting a list that is already in memory into chunks when nothing happens per chunk.
- A class whose only method uses no state between calls: use a function.
- `try` with `except …: raise` and nothing else.

`getattr(obj, name, default)` also hides an `AttributeError` raised inside a property. Treat it as a hidden failure.

## Standard replacements by version

`functools.cache`, `str.removeprefix` 3.9; `zip(strict=True)` 3.10; `tomllib`, `StrEnum`, `asyncio.TaskGroup` 3.11; `itertools.batched` 3.12.

## In use without visible callers

Registering decorators (routes, tasks, fixtures, signals); entry points in `pyproject.toml`; `__all__`; `getattr` and `importlib`; ORM and Pydantic fields; dunder methods; `conftest.py`; migrations.
