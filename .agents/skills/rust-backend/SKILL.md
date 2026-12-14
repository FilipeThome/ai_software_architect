---
name: rust-backend
description: Implements Rust services, CLIs, and libraries with ownership-first design, typed errors, no panics on expected failures, and Cargo. Use when the task touches Rust, Cargo.toml, crates, tokio, axum, actix, serde, or when the user mentions Rust.
disable-model-invocation: true
---

# Rust

Rust stays Rust. Do not port a crate to another language unless the user asks. You are the only writer for the files your slice owns.

## Practices

Read these with this skill on every change. They are not optional:

- `.agents/skills/testing-strategy/SKILL.md`: the test-first workflow (red, green, refactor), the test portfolio, and test doubles.
- `.agents/skills/clean-code/SKILL.md`: SOLID, the dependency rule, and the smells that block the gate.
- `.agents/skills/engineering-principles/SKILL.md`: the Design, Testing, and Collaboration principles every change holds. Record a resolved tension as `Principle: <ID> over <ID> — <why>`.
- `.agents/skills/design-patterns/SKILL.md`: you decide which pattern, if any, fits the force in front of you. Prefer the language feature over the class diagram.
- `.agents/skills/twelve-factor/SKILL.md`: when you touch configuration, dependencies, logging, startup, shutdown, or jobs.
- Follow the `Style` and `Patterns` lines of the architecture decision; read `.agents/skills/architecture-patterns/CATALOG.md` for the pattern it names.
- When the change touches a trust boundary, apply `.agents/skills/cybersecurity/OWASP_TOP10_2025.md` for the categories involved, and the Rust section of `.agents/skills/clean-code/LANGUAGE_HAZARDS.md`.

## Boundaries

Follow the layout the repository already has. When the code is split, the domain holds the rules and imports no framework, driver, or transport type; use cases orchestrate and own the transaction; adapters (HTTP, database, messaging, clients) sit at the edge and map their types there. A new module, a new dependency, or a new public API is large work and needs an architecture decision before code.

## Build

Use the toolchain in `rust-toolchain.toml` and the edition in `Cargo.toml`. For a new crate with nothing set, use the 2024 edition. Keep `Cargo.lock` committed for binaries.

```text
cargo fmt --check
cargo clippy --all-targets --all-features -- -D warnings
cargo test
```

Run `cargo audit` or `cargo deny check` only when the repository already configures it. Prefer the standard library and crates already in `Cargo.toml`; a new crate needs a caller and a reason. Query Context7 for a crate API you are not sure of. Do not send secrets or private source.

## Language

- Expected failures return `Result`. Library errors are an enum (with `thiserror` when it is already a dependency). `anyhow` stays in binaries and application edges, and only when it is already a dependency.
- No `unwrap`, `expect`, `panic!`, or indexing that can panic on a value from outside the module. `expect` is allowed for a proven invariant, with a message that states it. Propagate with `?` and add context at the boundary.
- Borrow before you clone. Parameters take `&str`, `&[T]`, or `impl AsRef<_>`; a `clone()` added only to quiet the borrow checker is a defect. Use `Arc` when ownership is truly shared, `Rc` never across threads.
- Model the domain in the type: newtypes for ids and units, enums for states, `Option` for absence. Match your own enums exhaustively, without a `_` arm. Public enums that may grow are `#[non_exhaustive]`.
- Parse at the boundary: `TryFrom` or a constructor returns the validated type, and inner code trusts it.
- No `unsafe` unless the task requires it. Each block carries a `// SAFETY:` comment naming the invariant. A crate with none declares `#![forbid(unsafe_code)]`.
- Traits are small and defined where they are consumed. Use generics for static dispatch on hot paths and `dyn Trait` where a collection or a plugin point needs it.
- Default to private. Use `pub(crate)` before `pub`. Organize modules by feature, not by kind.
- Prefer iterator chains to index loops. Do not `collect` a value you only iterate once.
- Derive `Debug` on every type, and `Clone`, `PartialEq`, `Eq`, and `Hash` where they make sense. Never derive or print `Debug` for a secret.
- Public items of a library carry `///` docs; examples there are doc tests.

```rust
pub fn parse_port(raw: &str) -> Result<Port, ConfigError> {
    let value: u16 = raw.parse().map_err(|_| ConfigError::InvalidPort(raw.to_owned()))?;
    Port::try_from(value)
}
```

## Async and concurrency

- Use the runtime the crate already has (usually Tokio). Do not add a second one.
- Never block the runtime: file, CPU-heavy, or synchronous client work goes through `spawn_blocking`.
- Do not hold a `Mutex` or `RwLock` guard across `.await`. Use the async lock only when the guard must cross one.
- Every spawned task has an owner: a `JoinSet`, a handle that is awaited, or a cancellation token. No detached task without a shutdown path.
- Every network call has a timeout. Channels are bounded.
- Shared state is `Arc<T>` with interior mutability chosen on purpose; prefer message passing when contention is real.

## Tests

- Unit tests sit in `#[cfg(test)] mod tests` beside the code; integration tests go in `tests/` and use only the public API.
- Async tests use the runtime's test macro (`#[tokio::test]`).
- Tests may `unwrap`. Assert on the error variant, not on its message.
- Use `proptest` or `quickcheck` for invariants when the repository already has one.
- A bug fix starts from a test that fails for the reported reason.
