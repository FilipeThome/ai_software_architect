# Patterns beyond the Gang of Four

Each line: what it is — use when — avoid when. Stack idioms in parentheses.

## Object construction and wiring

- **Dependency injection and inversion of control** — collaborators come in through the constructor; a container or `main` wires them — default for every service (Spring constructor injection; React context or props).
- **Composition root** — one place builds the object graph — keep wiring out of business code.
- **Service locator** — anti-pattern: hidden dependencies; use injection.
- **Lazy initialization** — create on first use (`by lazy`, `Supplier`, `React.lazy`) — for expensive, maybe-unused objects; mind thread safety.
- **Object pool** — reuse expensive objects (connections, threads) — use the library's pool (HikariCP, executors); do not hand-roll one.
- **Multiton** — a Singleton per key — usually a `Map` in a single-scope bean is clearer.
- **Static factory and named constructor** — `Money.of`, `Email.parse` returning a validated value or a typed error.
- **Fluent interface** — chained calls that read like a sentence (query builders, test assertions) — for builders and DSLs, not for domain methods with side effects.
- **Type-safe DSL** — Kotlin builders with `@DslMarker` for configuration and nested structures.

## Behavioral beyond GoF

- **Interceptor and middleware** — wrap every call through a pipeline (Spring `HandlerInterceptor`, `OncePerRequestFilter`, AOP, Axios interceptors, Redux middleware).
- **Plugin** — load implementations of a contract at runtime (`ServiceLoader`, Spring auto-configuration).
- **Event aggregator and event bus** — one channel for many publishers and subscribers in-process (Spring events) — not across services.
- **Double dispatch** — choose behavior by two runtime types; in Kotlin and Java 21 use sealed types with pattern matching instead.
- **Type object** — types defined as data instead of subclasses (product categories from a table).
- **Extension object and extension functions** — add behavior without changing the class (Kotlin extension functions, Java default methods).
- **Policy** — a small object or function that answers one decision (retry policy, pricing policy) and is injected.
- **Resource acquisition is release** — scope-bound cleanup (`use {}` in Kotlin, try-with-resources in Java, effect cleanup in React).
- **Retry, timeout, and circuit breaker in code** — wrap remote calls (Resilience4j, coroutine `withTimeout`); details in `architecture-patterns/CATALOG.md`.
- **Pipeline and collection operations** — transform data in stages (`Sequence`, `Stream`, `Flow`).
- **Guarded suspension and polling with backoff** — wait for a condition with a bounded, backed-off loop; never spin.

## Code organization

- **Package by feature** — group code by what it does, with the narrowest visibility (`internal`, package-private, a feature `index.ts`) — over package by layer.
- **Ports and adapters at code level** — interfaces owned by the caller, implementations at the edge.
- **Model-View-Controller, Presenter, ViewModel in code** — keep view code free of logic; in React, hooks play the controller or view-model role.
- **Mapper** — one place converts between DTO, domain, and persistence types (MapStruct, plain functions); never map in controllers and repositories at once.
- **Facade module** — one public entry per module; everything else is internal.
- **Feature toggle in code** — a flag check at one decision point, removed once the feature ships.

## Enterprise application (in code)

- **Repository** — collection-like access to aggregates behind an interface the domain owns — per aggregate root — not per table, and not a generic `CrudRepository` exposed to the domain (Spring Data stays in infrastructure).
- **Unit of Work** — track changes and commit them in one transaction — the application service owns it (`@Transactional` on the use case, never on the controller).
- **Data Mapper** — map between domain objects and persistence rows — when domain and schema differ (JPA entities in infrastructure, mapped to domain types).
- **Active Record** — the object saves itself — only for simple CRUD with no domain rules.
- **Data Transfer Object (DTO)** — a shape for crossing a boundary — at every transport boundary (records, Kotlin data classes, TypeScript types generated from OpenAPI).
- **Service Layer** — the application's use-case API — one public entry per use case.
- **Value Object** — immutable, validated, compared by value (Kotlin `@JvmInline value class`, Java records).
- **Special Case and Null Object** — an object that behaves correctly for the absent or special case — when `null` checks repeat across callers.
- **Specification** — composable business predicate — the same rule filters queries and validates objects (Spring Data JPA `Specification`).
- **Identity Map and Lazy Load** — load each entity once per transaction, defer loading — provided by JPA; watch N+1 queries.
- **Gateway** — wrap access to an external system behind your interface.
- **Registry** — a lookup of implementations by key — prefer DI collections (`Map<String, Handler>`).
- **Money and Quantity** — amounts with currency or unit, never `Double` (`BigDecimal` with explicit rounding, Joda Money, or a value object).

## Functional

- **Pure function** — output depends only on input, no side effects — for all business rules; push I/O to the edges (functional core, imperative shell).
- **Immutability** — values do not change after creation — default (`val`, `List`, records, `readonly` in TypeScript).
- **Higher-order function** — functions as arguments or results — replaces Strategy, Template Method, Command.
- **Function composition and pipelines** — `map`, `filter`, `fold`, `flatMap` — over loops with mutable accumulators.
- **Algebraic data types** — sealed sum types and product types — model states so illegal ones cannot be written.
- **Result / Either** — a return type that carries success or a typed error (Kotlin `Result` or a sealed `Outcome`, Arrow `Either`; Java sealed interface; TypeScript discriminated union) — for expected domain failures.
- **Option / nullable types** — absence in the type (Kotlin `T?`, Java `Optional` only as a return type).
- **Memoization** — cache the result of a pure function (`by lazy`, Caffeine, `useMemo`).
- **Lens and copy-on-write** — update nested immutable data (`copy` chains, Immer in React).

## Concurrency and async

- **Structured concurrency** — child tasks live inside a scope that waits and cancels them (Kotlin `coroutineScope`, `supervisorScope`; Java 21 `StructuredTaskScope`).
- **Producer/consumer and channels** — decouple producers from consumers with a bounded buffer (Kotlin `Channel`, `BlockingQueue`).
- **Actor** — one owner of mutable state processes messages one at a time — when shared mutable state is unavoidable.
- **Thread pool and virtual threads** — bounded pools for blocking work; Java 21 virtual threads for many blocking I/O tasks.
- **Immutable messages** — never share mutable objects across threads or coroutines.
- **Optimistic concurrency** — version and retry instead of locks.
- **Backpressure** — consumers signal capacity (`Flow` operators, Reactor).
- **Idempotent handler** — safe to run twice; required for retries and at-least-once delivery.
- **Avoid**: `GlobalScope`, `runBlocking` on request paths, double-checked locking written by hand, `synchronized` around I/O.

## Error handling

- **Fail fast at the boundary** — validate input where it enters; inside, trust it.
- **Exceptions for the unexpected, types for the expected** — domain failures are sealed types; infrastructure faults are exceptions mapped once at the edge.
- **Exception translation** — map low-level exceptions to the layer's own errors at the boundary (Spring `@ControllerAdvice`, `ProblemDetail`).
- **Guard clause** — return early instead of nested conditionals.
- **Error boundary** — contain UI failures per region (React error boundaries).
- **Avoid**: swallowed exceptions, returning `null` for errors, error codes threaded through every layer.

## Testing

- **Arrange, Act, Assert** (Given, When, Then) — one behavior per test.
- **Test Data Builder and Object Mother** — readable test fixtures with sensible defaults.
- **Test doubles** — dummy, stub, spy, mock, fake; prefer fakes for your own ports and mocks only at boundaries you do not own (MockK, Mockito).
- **Humble Object** — move logic out of hard-to-test code so the hard part is trivial.
- **Contract test** — verify both sides of an API or message against a shared contract.
- **Approval / snapshot test** — only for large stable outputs; review every snapshot change.
- **Property-based test** — generate inputs to check invariants (Kotest, jqwik, fast-check).

## React

- **Custom hook** — reusable stateful logic.
- **Composition with `children` and slots** — over configuration props and over inheritance.
- **Compound components** — related components share implicit state through context (`<Tabs>`, `<Tabs.Panel>`).
- **Controlled vs uncontrolled components** — controlled when the parent must own the value; uncontrolled with refs for simple forms.
- **Render props** — legacy in most cases; prefer hooks.
- **Higher-order component** — legacy; prefer hooks.
- **Context provider** — dependency injection for the tree; split contexts to avoid re-rendering everything.
- **Reducer and state machine** — complex local state transitions.
- **Optimistic update** — update the UI, then reconcile with the server (server-state library mutations).
- **Suspense and lazy loading** — declarative loading states and code splitting.

## Anti-patterns to reject

- **God object or class** — one type that knows and does too much.
- **Anemic domain model** — data classes with all rules in services — acceptable only for CRUD modules.
- **Primitive obsession** — `String` ids, `Double` money, `Int` status codes.
- **Feature envy and inappropriate intimacy** — logic that uses another object's data more than its own.
- **Shotgun surgery** — one change touches many files; knowledge is not in one place.
- **Speculative generality** — abstractions for futures that never come.
- **Singleton with mutable state, service locator** — hidden dependencies.
- **Deep inheritance trees** — more than one level of implementation inheritance.
- **Copy-paste code and magic numbers.**
- **Lava flow and dead code** — remove it; git keeps history.
- **Golden hammer** — the same pattern for every problem.
