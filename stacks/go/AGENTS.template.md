# Go application template

Copy this file to the target application root as `AGENTS.md`. It is not a contract for ai_software_architect. The architecture package `guidelines.md` adds the project rules on top of it.

Go in that application stays Go.

## Build

```text
gofmt -l .
go vet ./...
go test -race ./...
```

Use the Go version in `go.mod`. Run `golangci-lint run` when `.golangci.yml` exists, and `govulncheck ./...` when the repository already uses it.

## Layout

Follow the packages that already exist. Binaries live under `cmd/`, private code under `internal/`. Handlers translate transport. Services own use cases. Stores and clients are adapters behind interfaces the consumer declares.

## Language

- Check every error, wrap with `%w`, and compare with `errors.Is` or `errors.As`.
- `context.Context` is the first parameter and is passed down. No `context.Background()` on a request path.
- Small consumer-defined interfaces. No package-level mutable state.
- Every goroutine has an owner and an exit path. HTTP clients and servers set timeouts.

## Tests

Table-driven tests with `t.Run`, run with `-race`. A bug fix starts from a failing test.

A new package, public API, persistence change, security change, or cross-stack change needs an architecture decision before code.
