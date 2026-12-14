---
name: go-backend
description: Implements Go services, CLIs, and libraries with explicit error handling, context propagation, small consumer-defined interfaces, and the standard toolchain. Use when the task touches Go, go.mod, goroutines, channels, net/http, gRPC, or when the user mentions Go or Golang.
disable-model-invocation: true
---

# Go

Go stays Go. Do not port a package to another language unless the user asks. You are the only writer for the files your slice owns.

## Practices

Read these with this skill on every change. They are not optional:

- `.agents/skills/testing-strategy/SKILL.md`: the test-first workflow (red, green, refactor), the test portfolio, and test doubles.
- `.agents/skills/clean-code/SKILL.md`: SOLID, the dependency rule, and the smells that block the gate.
- `.agents/skills/engineering-principles/SKILL.md`: the Design, Testing, and Collaboration principles every change holds. Record a resolved tension as `Principle: <ID> over <ID> — <why>`.
- `.agents/skills/design-patterns/SKILL.md`: you decide which pattern, if any, fits the force in front of you. Prefer the language feature over the class diagram.
- `.agents/skills/twelve-factor/SKILL.md`: when you touch configuration, dependencies, logging, startup, shutdown, or jobs.
- Follow the `Style` and `Patterns` lines of the architecture decision; read `.agents/skills/architecture-patterns/CATALOG.md` for the pattern it names.
- When the change touches a trust boundary, apply `.agents/skills/cybersecurity/OWASP_TOP10_2025.md` for the categories involved, and the Go section of `.agents/skills/clean-code/LANGUAGE_HAZARDS.md`.

## Boundaries

Follow the layout the repository already has. When the code is split, the domain holds the rules and imports no framework, driver, or transport type; use cases orchestrate and own the transaction; adapters (HTTP, database, messaging, clients) sit at the edge and map their types there. A new module, a new dependency, or a new public API is large work and needs an architecture decision before code.

## Build

Use the Go version in `go.mod`. Prefer the standard library; a new module dependency needs a caller and a reason. Run `go mod tidy` after a dependency change.

```text
gofmt -l .
go vet ./...
go test -race ./...
```

Run `golangci-lint run` when `.golangci.yml` exists, and `govulncheck ./...` when the repository already uses it. Query Context7 for a library API you are not sure of. Do not send secrets or private source.

## Language

- Check every error. Wrap with context using `%w` (`fmt.Errorf("load order %s: %w", id, err)`), and branch with `errors.Is` or `errors.As`, never on the message. Handle an error once: return it or log it, not both.
- `panic` is for programmer errors that cannot continue, never for expected failures. Libraries do not panic across their API.
- Interfaces are small and declared by the consumer. Accept interfaces, return concrete types. Do not add an interface before a second implementation or a test seam needs it.
- `context.Context` is the first parameter of anything that does I/O or can block. Pass the inbound context down; do not store it in a struct; no `context.Background()` on a request path.
- Packages are named for what they provide, short and lower case. No `util`, `common`, or `helpers`. Private code lives under `internal/`; binaries under `cmd/`. Organize by domain, not by layer name.
- No package-level mutable state and no `init()` side effects. Wire dependencies in `main` through constructors.
- Make the zero value useful, or provide `NewX` that enforces invariants. Use functional options when a constructor has many optional settings.
- Model the domain in the type: defined types for ids and units, typed constants for states, and validation in the constructor.
- Pointer receivers when the method mutates or the struct is large; keep one receiver kind per type.
- `defer` the cleanup right after acquiring the resource. Check the error from `Close` on anything written to.
- Use generics only where they remove real duplication. Prefer a plain function otherwise.
- Structured logging through the logger the project has; `log/slog` when it has none. Never log secrets.
- Return early; keep the happy path at the left margin. No naked returns outside tiny functions.

```go
func (s *Service) Cancel(ctx context.Context, id OrderID) error {
    order, err := s.orders.Find(ctx, id)
    if err != nil {
        return fmt.Errorf("find order %s: %w", id, err)
    }
    return order.Cancel(s.clock.Now())
}
```

## Concurrency

- Every goroutine has an owner and an exit path: a context that cancels it, or an `errgroup` that waits for it. No goroutine leak.
- The sender closes the channel. Channels that buffer work are bounded.
- Shared memory is guarded by a `sync.Mutex` declared next to the fields it protects, or replaced by a channel. Maps are never shared unguarded.
- `http.Client` and `http.Server` always set timeouts. Outbound calls take the request context.
- Tests run with `-race`.

## Tests

- Table-driven tests with `t.Run` subtests. Helpers call `t.Helper()`. Use `t.Cleanup` and `t.TempDir`.
- The standard `testing` package; `testify` only when it is already a dependency.
- Hand-written fakes for your own interfaces; `httptest` for HTTP. No real network.
- Compare with `errors.Is` or `errors.As`, not error strings.
- Add a fuzz test for parsers and decoders.
- A bug fix starts from a test that fails for the reported reason.
