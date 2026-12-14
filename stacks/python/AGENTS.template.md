# Python application template

Copy this file to the target application root as `AGENTS.md`. It is not a contract for ai_software_architect. The architecture package `guidelines.md` adds the project rules on top of it.

Python in that application stays Python.

## Build

Use the package manager and tools the repository already has:

```text
ruff check .
ruff format --check .
mypy .
pytest
```

Target the Python version in `requires-python` or `.python-version`. Work inside the project's virtual environment.

## Layout

Follow the packages that already exist. Routers or views translate HTTP. Services own use cases and transactions. Persistence and clients stay in adapters. Domain modules import no framework.

## Language

- Type hints on every signature. Frozen dataclasses or pydantic models instead of untyped dicts.
- Specific exceptions. No bare `except`. No mutable default arguments.
- No `eval`, `pickle` on untrusted data, or `shell=True` on outside input.
- No blocking call inside `async def`. Child tasks live in a `TaskGroup`.

## Tests

pytest with fixtures and `parametrize`. Fakes for your own ports. A bug fix starts from a failing test.

A new package, public API, persistence change, security change, or cross-stack change needs an architecture decision before code.
