# Rust application template

Copy this file to the target application root as `AGENTS.md`. It is not a contract for ai_software_architect. The architecture package `guidelines.md` adds the project rules on top of it.

Rust in that application stays Rust.

## Build

```text
cargo fmt --check
cargo clippy --all-targets --all-features -- -D warnings
cargo test
```

Use the toolchain in `rust-toolchain.toml` and the edition in `Cargo.toml`. Run `cargo audit` or `cargo deny check` when the repository already configures it.

## Layout

Follow the crates and modules that already exist. In a workspace, the domain crate has no framework or driver dependency, the application crate owns use cases, and adapter crates own HTTP, persistence, and clients.

## Language

- Expected failures return `Result` with typed errors. No `unwrap` or `expect` on outside values.
- Borrow before cloning. Newtypes and enums model the domain. Exhaustive `match`.
- No `unsafe` without a `// SAFETY:` comment.
- No blocking call on the async runtime. No lock held across `.await`. No detached task.

## Tests

Unit tests beside the code, integration tests in `tests/`. A bug fix starts from a failing test.

A new crate, public API, persistence change, security change, or cross-stack change needs an architecture decision before code.
