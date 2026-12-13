# Architecture pattern catalog

Patterns that sit inside or between the styles in [STYLES.md](STYLES.md). Each line: what it is — use when — avoid when.

## Domain-driven design

### Strategic

- **Bounded context** — a boundary inside which one model and one language hold — use for every module or service boundary — never skip; an unnamed context is still there, only unmanaged.
- **Ubiquitous language** — the same terms in conversation, code, and tests — always; record new terms in the module's glossary.
- **Context map** — how contexts relate: partnership, shared kernel, customer/supplier, conformist, anti-corruption layer, open host service, published language, separate ways — use when two or more contexts integrate.
- **Anti-corruption layer** — a translator that keeps a foreign model out — use at a legacy or partner boundary — avoid when the foreign model is already your language.
- **Subdomain types** — core (build and invest), supporting (build simply), generic (buy or use a library) — use to decide where design effort goes.

### Tactical

- **Entity** — identity that persists through change — use for things tracked over time.
- **Value object** — immutable, compared by value, validates itself — use for money, email, ranges, ids; prefer it over primitives.
- **Aggregate** — a cluster changed only through its root, one transaction per aggregate — use when invariants span objects — keep it small; reference other aggregates by id.
- **Domain event** — a past-tense fact the domain cares about — use to decouple reactions — avoid as a disguised command.
- **Repository** — collection-like access to aggregates, interface in the domain, implementation in infrastructure — use per aggregate root, not per table.
- **Domain service** — an operation that belongs to no single entity — use sparingly; most logic belongs on entities and value objects.
- **Application service (use case)** — orchestrates one use case and owns the transaction — no business rules inside.
- **Factory** — builds complex aggregates in a valid state.
- **Specification** — a composable business predicate — use when the same rule filters queries and validates objects.

## Application structure

- **Ports and adapters** — inbound ports (use cases) and outbound ports (repositories, clients) owned by the core.
- **Vertical slice** — one folder per feature holding its endpoint, handler, and data access — use when features rarely share logic — avoid when strong domain rules cut across features.
- **Command Query Responsibility Segregation (CQRS)** — separate write model and read model — use when read and write shapes or loads diverge — avoid as a default.
- **Command bus and mediator** — dispatch commands or queries to handlers — use when cross-cutting behavior (validation, transactions, auditing) wraps every handler — avoid when it only adds indirection.
- **Humble object** — keep logic out of hard-to-test boundaries (UI, controllers, schedulers) — always.

## Decomposition

- **Decompose by business capability** — services or modules follow what the business does (billing, shipping) — default way to cut boundaries.
- **Decompose by subdomain** — boundaries follow DDD subdomains and bounded contexts — when the domain model is rich.
- **Self-contained service** — a service answers a request without synchronously calling others — when availability matters more than freshness.
- **Service per team** — one team owns one service end to end — align boundaries with team topology (Conway's law).

## Integration

- **Request/response (REST, gRPC, GraphQL)** — use when the caller needs the answer now — REST for resources, gRPC for internal high-throughput contracts, GraphQL for client-shaped reads.
- **API-first and contract** — publish OpenAPI, AsyncAPI, or Protobuf before implementing; version additively — always for public or cross-team APIs.
- **API gateway** — one entry for routing, auth, rate limits — no business logic inside. Variants: gateway routing (one endpoint to many services), gateway aggregation (one call fans out and merges), gateway offloading (TLS, auth, compression at the edge).
- **Service discovery** — client-side or server-side discovery with a service registry and self or third-party registration — on platforms without built-in DNS discovery; Kubernetes services cover most cases.
- **Ambassador** — an out-of-process helper that handles network concerns for a client (retries, TLS, routing).
- **Backend for Frontend (BFF)** — one API shaped per client type.
- **Publish/subscribe** — one event, many independent consumers.
- **Point-to-point queue** — one consumer handles each message; load leveling.
- **Event-carried state transfer** — the event carries the data consumers need — trade payload size against fewer callbacks.
- **Event notification** — a thin event; consumers call back for detail — avoid when callbacks would overload the source.
- **Transactional outbox** — write state and the message in one local transaction; a relay publishes — required whenever a state change must also publish.
- **Inbox and idempotent consumer** — record processed message ids, or make the handler naturally idempotent — required for every consumer of at-least-once delivery.
- **Saga** — a sequence of local transactions with compensations. Orchestration: one coordinator, visible state, easier errors. Choreography: services react to events, fewer central parts, harder to follow — use when one business transaction spans services.
- **Process manager / workflow engine** — durable orchestration with timers and retries (Temporal, Camunda) — use for long-running workflows.
- **Asynchronous request-reply** — accept with 202 and a status URL; the client polls or gets a callback — for long-running backend work behind HTTP.
- **Competing consumers** — several consumers on one queue — for throughput and load leveling.
- **Queue-based load leveling** — a queue absorbs bursts in front of a slow service.
- **Priority queue** — urgent messages processed first.
- **Sequential convoy** — process related messages in order (per key or partition) while unrelated ones run in parallel.
- **Claim check** — store a large payload elsewhere and send only a reference.
- **Messaging bridge** — connect two messaging systems that cannot talk directly.
- **Compensating transaction** — undo completed steps when a later step fails; the core of a saga.
- **Scheduler agent supervisor** — coordinate distributed steps, detect failures, and retry or compensate.
- **API composition** — a composer calls several services and joins the results — for queries across services; mind latency and partial failure.
- **Command-side replica** — keep a read-only copy of another service's data to validate commands locally.
- **Transaction log tailing and polling publisher** — the two ways to relay the outbox (CDC on the log, or polling the table).
- **Dead-letter queue and parking lot** — isolate poison messages; alert and replay.
- **Consumer-driven contract tests** — consumers publish expectations; providers verify (Pact, Spring Cloud Contract).
- **Schema registry and compatibility rules** — backward-compatible event evolution.

## Data

- **Database per service or per module** — one owner per table.
- **Shared database** — acceptable inside a modular monolith or service-based style with schema-per-module ownership.
- **Event sourcing** — state is the fold of an event log — use when history is the product — costs: snapshots, upcasting, projections, GDPR erasure.
- **Materialized view and projection** — a read model built from events or change data capture.
- **Change data capture (CDC)** — stream database changes (Debezium) — use to feed read models or migrate without dual writes.
- **Index table** — a secondary index over a store that lacks one.
- **Cache-aside, read-through, write-through, write-behind** — name the invalidation rule with the cache; a cache without one is a bug.
- **Sharding and partitioning** — split by a key with even load; choose the key from access patterns.
- **Optimistic locking** — version column; retry on conflict — default for concurrent updates of one aggregate.
- **Multi-tenancy** — shared schema with a tenant column, schema per tenant, or database per tenant; enforce the tenant filter in one place.

## Resilience and operability

- **Timeout** — on every remote call — always.
- **Retry with exponential backoff and jitter** — only for idempotent, transient failures; bounded.
- **Circuit breaker** — stop calling a failing dependency; fail fast; half-open probe.
- **Bulkhead** — isolate pools so one dependency cannot exhaust all threads or connections.
- **Rate limiting and load shedding** — protect the service; reject early with a clear status.
- **Fallback and graceful degradation** — a defined reduced answer, never a silent wrong one.
- **Idempotency key** — clients can safely retry a write.
- **Health checks** — liveness for "restart me", readiness for "send me traffic".
- **Observability** — structured logs, metrics, traces with correlation ids (OpenTelemetry).
- **Feature flags** — decouple deploy from release; remove dead flags.
- **Blue/green and canary releases** — limit the blast radius of a deploy.
- **Health endpoint monitoring** — external probes of a health endpoint.
- **Log aggregation, audit logging, exception tracking, deployment logging** — central logs, a tamper-evident audit trail of who did what, error tracking, and a record of every deploy and config change.
- **Leader election** — one instance coordinates a shared task (scheduled jobs, partition ownership) — use the platform's lease (Kubernetes Lease, ShedLock, database lock).
- **Throttling** — cap the resources a tenant or client may use; return 429 with `Retry-After`.
- **Deployment stamps and geodes** — replicate the whole stack per region or tenant group (stamps), or serve any request from any region (geodes) — for scale and locality.
- **Compute resource consolidation** — run several small workloads on shared compute to cut cost.
- **Microservice chassis and service template** — a shared base (config, logging, tracing, health, security) every service starts from.
- **External configuration store** — configuration in a central store (Spring Cloud Config, Consul, a parameter store), not in the artifact.
- **Static content hosting** — serve static assets from storage and a CDN.
- **Sidecar and service mesh** — move network concerns (mTLS, retries) out of code — use only with a platform team to run it.

Stack: Resilience4j or Spring Retry on the JVM; Kotlin coroutines `withTimeout`; in React, abort controllers, retry policy in the server-state library, error boundaries.

## Security architecture

- **Federated identity** — delegate authentication to an identity provider (OIDC, SAML) — default for user login.
- **Access token** — the gateway or edge authenticates and passes a token (JWT) downstream; every service still authorizes.
- **Gatekeeper** — a hardened broker validates and sanitizes requests before they reach trusted services.
- **Valet key** — a short-lived, scoped token lets the client access a resource directly (pre-signed upload URL).
- **Quarantine** — validate external artifacts or files before the system uses them.
- **Zero trust** — authenticate and authorize every call, including internal ones; mTLS between services.
- **Defense in depth and least privilege** — independent layers, minimal permissions per service and per identity.

Detail and threat modeling belong to the `cybersecurity` skill.

## Frontend

- **Container and presentational split, now hooks plus pure components** — logic in hooks, rendering in pure components.
- **Feature-based folders** — group by feature, expose a public `index.ts`.
- **Server-state cache** — React Query, SWR, router loaders, or Server Components; one per app.
- **Client state store** — only for state shared across distant components.
- **Error boundary** — contain render failures per region.
- **Design system** — shared tokens and components, owned by one team.
- **Micro-frontends** — module federation, client-side UI composition, or server-side page fragment composition at the edge — only with independent teams.

## Migration and evolution

- **Strangler fig** — route traffic piece by piece from old to new.
- **Branch by abstraction** — put an interface in front of the old implementation, build the new one behind it, switch, delete the old one.
- **Parallel run** — run old and new side by side and compare outputs before switching.
- **Expand and contract** — add the new schema or field, migrate readers and writers, then remove the old one.
- **Architecture decision record (ADR)** — context, decision, consequences; one per significant decision, in `docs/`.
- **Fitness functions** — automated checks that a property still holds (dependency rules, latency budgets, bundle size).
