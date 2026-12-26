---
name: clean-code
description: The authoritative catalog of clean-code practice with citable IDs. Martin's Clean Code rules and SOLID, Beck's four rules of simple design, Object Calisthenics, The Pragmatic Programmer, Code Complete, A Philosophy of Software Design, measurable thresholds with their sources, naming conventions, formatters, and linters, plus Fowler's code smells, the refactoring catalog, legacy-code techniques, and the Mikado method, mapped to Kotlin, Java, React and TypeScript, Rust, Python, and Go. Use when writing guidelines.md for an architecture package, when an implementer writes or refactors code, and when a reviewer cites a smell or a rule.
disable-model-invocation: true
---

# Clean code

This skill states what good code looks like and how to get there safely. The test-first workflow is in `.agents/skills/testing-strategy/SKILL.md`. Principles with IDs (`DES-`, `ARC-`, `TST-`, `SEC-`, `COL-`) are in [PRINCIPLES.md](../engineering-principles/PRINCIPLES.md); this skill links them and does not repeat them.

- [PRACTICES.md](PRACTICES.md): `CC-` practices. Clean Code by chapter, simple design, Object Calisthenics, Pragmatic Programmer, Code Complete, Ousterhout, thresholds, naming per stack, formatters and linters.
- [SMELLS_REFACTORING.md](SMELLS_REFACTORING.md): `SM-` smells (Fowler, Martin ch. 17, test smells), `RF-` refactorings, the safe-refactoring workflow, legacy-code techniques, the Mikado method.
- [LANGUAGE_HAZARDS.md](LANGUAGE_HAZARDS.md): per-language defects that block a change.

Read only the entries the task needs.

## Scope

- The dependency rule, rings, and component principles (REP, CCP, CRP, ADP, SDP, SAP) belong to `hexagonal-architecture`. Cite ARC-DEP and ARC-ACYC.
- Pattern choice belongs to `design-patterns`. A refactoring toward a pattern names the force there.
- Stack idioms and build commands belong to the stack skills: `kotlin-spring`, `java-spring`, `react-frontend`, `rust-backend`, `python-backend`, `go-backend`.

## SOLID per stack

The rules are DES-SRP, DES-OCP, DES-LSP, DES-ISP, and DES-DIP. This table maps them to each stack.

| Principle | Kotlin and Java | React and TypeScript | Python | Go | Rust |
| --- | --- | --- | --- | --- | --- |
| SRP | Split a class when two actors ask for different changes | One component renders one concern; fetching moves to a hook | One module per concern; no `utils.py` grab bag | One package per concept; no `util` or `common` package | One module per concern; split a crate when features change apart |
| OCP | Sealed hierarchies, injected strategies, extension functions | Composition and props; a new variant is a new component | Protocols and injected callables | Small interfaces and function values | Traits and enums with exhaustive `match` |
| LSP | No override that throws `UnsupportedOperationException` | A wrapper accepts the full props of what it wraps | A subclass keeps the base signature and contract | Every implementation honors the interface contract | Every `impl Trait` honors the documented trait contract |
| ISP | Client-owned ports (`LoadOrder`, `SaveOrder`) | Narrow props; no whole store passed down | Small `typing.Protocol` per client | Accept interfaces, return concrete types; one-method interfaces | Small traits; generic bounds name only what is used |
| DIP | Domain owns the port; constructor injection | Components depend on hooks or context, not on `fetch` | Domain depends on a `Protocol`; wire in the composition root | Consumer defines the interface; wire in `main` | Domain defines the trait; wire in `main` or the binary crate |

## Core rules

The short form. Full entries are in [PRACTICES.md](PRACTICES.md).

- Names reveal intent; one word per concept from the domain glossary (CC-NAME-INTENT, CC-NAME-ONE).
- Functions are small, do one thing, at one level of abstraction, with few arguments and no flag or output arguments (CC-FN-*).
- Comments explain why. No commented-out code. Public contracts are documented (CC-CMT-*).
- The formatter decides layout; the linter runs in CI with the thresholds below (CC-FMT-TOOL).
- Expected failures are typed values; unexpected failures are exceptions or panics translated once at the boundary. No `null` as an error (CC-ERR-*).
- Third-party APIs sit behind your own interface; learning tests pin their behavior (CC-BND-*).
- Simple design, in order: passes the tests, reveals intention, no duplication, fewest elements (CC-SD-*).
- Modules are deep: a small interface over real work; errors are defined out of existence where the API allows (CC-POS-DEEP, CC-POS-NOERR).
- Validate at the barricade; assert inside it (CC-CCM-BARRICADE, DES-PARSE).
- Refactor only under green tests, in small steps, in commits apart from behavior changes (RF-FLOW, COL-SEPARATE).

## Default thresholds

Sources and per-tool defaults are in [PRACTICES.md](PRACTICES.md#measurable-thresholds).

| Metric | Review | Block |
| --- | --- | --- |
| Function length | above 30 lines | above 60 lines, unless a data table |
| Parameters | above 3 | above 5, or an injected constructor above 6 |
| Cyclomatic complexity | above 10 | above 15 |
| Cognitive complexity | above 10 | above 15 |
| Nesting depth | above 2 | above 3 |

## Stack mapping

| Stack | Skill | Formatter and linter | Clean-code idioms |
| --- | --- | --- | --- |
| Kotlin | `kotlin-spring` | ktlint, detekt | Sealed types for results and states; value classes for ids; `require`/`check` for contracts; no `!!` |
| Java | `java-spring` | google-java-format, Checkstyle, PMD, SpotBugs, Error Prone | Records for values; sealed interfaces with pattern-matching `switch`; `Optional` only as a return type |
| React and TypeScript | `react-frontend` | Prettier, ESLint with typescript-eslint and react-hooks | `strict` TypeScript; components small and pure; logic in hooks; discriminated unions for state |
| Python | `python-backend` | Ruff (lint and format), mypy or Pyright | Type hints everywhere; frozen dataclasses for values; `Protocol` for ports; exceptions with context |
| Go | `go-backend` | gofmt, go vet, Staticcheck, golangci-lint | Errors as values wrapped with `%w`; small interfaces at the consumer; `context` first parameter |
| Rust | `rust-backend` | rustfmt, Clippy | `Result` with typed errors; newtypes for domain values; no `unwrap` on outside values |

## Smells that block the implement gate

- A function above the block thresholds, or at more than one level of abstraction (SM-LONGFN, CC-FN-LEVEL).
- A class or module with two reasons to change (SM-DIVERGENT, DES-SRP).
- A flag argument, an output argument, or a function that changes state and returns a value (CC-FN-FLAG, CC-FN-OUT, DES-CQS).
- A dependency from domain to framework, or a module cycle (ARC-DEP, ARC-ACYC).
- A swallowed error, `!!`, `unwrap`, an ignored `Result`, or an ignored Go `error` on outside data ([LANGUAGE_HAZARDS.md](LANGUAGE_HAZARDS.md)).
- Duplicated logic that must change together (SM-DUP, DES-DRY).
- A refactoring and a behavior change in one commit (COL-SEPARATE).

## Use in guidelines.md

The architect writes `guidelines.md` in the architecture package (template: `.agents/skills/architect-workflow/templates/guidelines.md`; procedure: `developer-guidelines`). Cite IDs; do not copy the rule text.

- **`## Clean code`** (shared section): the baseline for every container. CC-SD-*, CC-NAME-*, CC-FN-SMALL, CC-FN-ONE, CC-FN-ARGS, CC-ERR-TYPE, CC-FMT-TOOL, RF-FLOW; the thresholds, each with the tool and rule that checks it ([PRACTICES.md](PRACTICES.md#measurable-thresholds)); the formatter and linter per stack; and the blocking smells above.
- **`## Per container`**: only the IDs the container kind adds, from the table below, and any exception.

| Container kind | Add these IDs | Leave out |
| --- | --- | --- |
| Core-domain service (rich rules) | CC-OBJ-ASYM, CC-OC-WRAP, CC-OC-COLL, CC-OC-NOGET, CC-POS-DEEP, CC-POS-NOERR, CC-PP-DBC, CC-CLS-SMALL, SM-PRIMITIVE, SM-ENVY, SM-DATACLASS | none |
| CRUD or supporting service | CC-OBJ-DTO, CC-CCM-BARRICADE, CC-SD-FEW | Object Calisthenics (CC-OC-*) |
| Integration adapter, gateway, anti-corruption layer | CC-BND-WRAP, CC-BND-LEARN, CC-ERR-CTX, CC-ERR-CALLER, CC-PP-CRASH, CC-CCM-BARRICADE | CC-OC-FIELDS |
| Worker, consumer, scheduler, concurrent code | CC-CON-*, CC-PP-FINISH, CC-PP-CRASH, SM-MUTABLE, SM-GLOBAL | none |
| Frontend (React SPA or micro-frontend) | CC-NAME stack row for React, CC-FN-SMALL for components, CC-OBJ-DTO for API types, SM-LONGPARAM for props, SM-DUP | CC-OC-* |
| Shared library or SDK | CC-POS-DEEP, CC-POS-GENERAL, CC-POS-LEAK, CC-CMT-API, CC-ERR-CALLER, ARC-HYRUM | none |
| Legacy or migrating container | RF-LEG-*, RF-MIKADO, RF-PREP, SM-T-*, CC-PP-WINDOW | Block thresholds on untouched code |
| Prototype or spike | CC-PP-PROTO, CC-PP-TRACER | Everything else; the prototype does not ship |

Lines to write:

```text
## Clean code
Baseline: CC-SD-*, CC-NAME-*, CC-FN-SMALL, CC-FN-ONE, CC-FN-ARGS, CC-ERR-TYPE, CC-FMT-TOOL, RF-FLOW
Thresholds: function <n> lines (<tool rule>), parameters <n> (<tool rule>), cyclomatic <n> (<tool rule>), cognitive <n> (<tool rule>), nesting <n> (<tool rule>)
Tooling: <stack>: <formatter>, <linters>: the build fails on findings
Blocking smells: <SM- IDs>

### <container>
Clean code: + <IDs from the table>: <container kind>
Exception: <ID>: <why>: <scope>
```

An exception without a reason and a scope is `changes required` in review.

## Sources

*Clean Code* (2008; 2nd edition 2025), *Clean Architecture* (2017), *The Clean Coder* (2011), and *Clean Craftsmanship* (2021), Robert C. Martin; *Refactoring* (2nd edition 2018), Martin Fowler; *Working Effectively with Legacy Code* (2004), Michael Feathers; *The Pragmatic Programmer*, 20th Anniversary Edition (2019), David Thomas and Andrew Hunt; *Code Complete* (2nd edition 2004), Steve McConnell; *A Philosophy of Software Design* (2nd edition 2021), John Ousterhout; Jeff Bay, "Object Calisthenics", in *The ThoughtWorks Anthology* (2008); *The Mikado Method* (2014), Ola Ellnestam and Daniel Brolund; *xUnit Test Patterns* (2007), Gerard Meszaros. Full lists, tool documentation, and style guides are in the Sources sections of [PRACTICES.md](PRACTICES.md) and [SMELLS_REFACTORING.md](SMELLS_REFACTORING.md).
