---
name: python-backend
description: Implements Python services, CLIs, and libraries with type hints, explicit errors, the project's own package manager, and pytest. Use when the task touches Python, pyproject.toml, FastAPI, Django, Flask, pydantic, SQLAlchemy, asyncio, or when the user mentions Python.
disable-model-invocation: true
---

# Python

Python stays Python. Do not port a module to another language unless the user asks. You are the only writer for the files your slice owns.

## Practices

Read these with this skill on every change. They are not optional:

- `.agents/skills/testing-strategy/SKILL.md`: the test-first workflow (red, green, refactor), the test portfolio, and test doubles.
- `.agents/skills/clean-code/SKILL.md`: SOLID, the dependency rule, and the smells that block the gate.
- `.agents/skills/engineering-principles/SKILL.md`: the Design, Testing, and Collaboration principles every change holds. Record a resolved tension as `Principle: <ID> over <ID> — <why>`.
- `.agents/skills/design-patterns/SKILL.md`: you decide which pattern, if any, fits the force in front of you. Prefer the language feature over the class diagram.
- `.agents/skills/twelve-factor/SKILL.md`: when you touch configuration, dependencies, logging, startup, shutdown, or jobs.
- Follow the `Style` and `Patterns` lines of the architecture decision; read `.agents/skills/architecture-patterns/CATALOG.md` for the pattern it names.
- When the change touches a trust boundary, apply `.agents/skills/cybersecurity/OWASP_TOP10_2025.md` for the categories involved, and the Python section of `.agents/skills/clean-code/LANGUAGE_HAZARDS.md`.

## Boundaries

Follow the layout the repository already has. When the code is split, the domain holds the rules and imports no framework, driver, or transport type; use cases orchestrate and own the transaction; adapters (HTTP, database, messaging, clients) sit at the edge and map their types there. A new module, a new dependency, or a new public API is large work and needs an architecture decision before code.

## Build

Use the package manager the repository already has, named by its lockfile or `pyproject.toml` (uv, Poetry, PDM, Hatch, or pip-tools). Do not introduce a second one. Work inside the project's virtual environment; never install globally. Target the Python version in `requires-python` or `.python-version`; when nothing is set, use 3.12.

```text
ruff check .
ruff format --check .
mypy .        # or pyright, whichever the repository configures
pytest
```

Run the linter, formatter, and type checker the repository configures (Ruff, Black, Flake8, mypy, pyright). Do not add one during an unrelated change. Query Context7 for a library API you are not sure of. Do not send secrets or private source.

## Language

- Type hints on every function signature and public attribute. Use built-in generics and `X | None`. `Any` needs a reason.
- Data that crosses a function boundary has a type: `@dataclass(frozen=True, slots=True)` for domain values, pydantic models at transport boundaries when pydantic is already a dependency, `Enum` or `Literal` for states. No untyped dict passed through layers.
- Ports are `typing.Protocol`. Collaborators arrive through the constructor or function parameters (`Depends` in FastAPI). No module-level singletons with state.
- Raise specific exceptions; domain failures have their own hierarchy. No bare `except`, and no `except Exception` that discards the failure. Chain with `raise ... from err`. Map exceptions to HTTP once, at the edge.
- Parse at the boundary: validate input into a typed value once, then trust it inside.
- Resources use context managers (`with`, `async with`).
- No mutable default arguments. No `import *`. Absolute imports. No work at import time beyond definitions.
- `pathlib` for paths, f-strings for formatting, `logging` with lazy arguments instead of `print`, timezone-aware datetimes (`datetime.now(UTC)`), and `Decimal` for money.
- Prefer functions and small modules. A class with only `__init__` and one method is a function.
- Never use `eval`, `exec`, `pickle` on untrusted data, `yaml.load` without a safe loader, or `subprocess` with `shell=True` on outside input. SQL is always parameterized.
- Configuration comes from the environment (pydantic-settings when it is already present), read once at startup.

```python
@dataclass(frozen=True, slots=True)
class Email:
    value: str

    def __post_init__(self) -> None:
        if "@" not in self.value:
            raise InvalidEmail(self.value)
```

## Frameworks

Follow the one already chosen. FastAPI: routers translate HTTP, services hold use cases, dependencies are injected. Django: keep rules out of views and templates; follow the app layout that exists. Keep the ORM out of the domain when the project is split that way. Migrations (Alembic, Django) are part of the change that needs them.

## Async and concurrency

- Do not call blocking I/O inside `async def`; use an async client or `asyncio.to_thread`.
- Child tasks live in `asyncio.TaskGroup` (or anyio task groups when the project uses anyio). No `create_task` whose result nobody holds.
- Every network call has a timeout (`asyncio.timeout` or the client's own).
- Do not mix sync and async variants of the same service without a clear boundary.
- CPU-bound work goes to a process pool or a worker, not to threads.

## Tests

- pytest with fixtures and `parametrize`. Keep `unittest.TestCase` only where the suite already uses it.
- Fakes for your own ports; mock only at boundaries you do not own. Patch where the name is used.
- Control time and randomness by injection (or `freezegun` / `time-machine` when present). No real network.
- Async tests use the plugin the repository already has (`pytest-asyncio` or anyio).
- Use `hypothesis` for invariants when it is already a dependency.
- A bug fix starts from a test that fails for the reported reason.
