# Architecture pattern catalog

Patterns that sit inside or between the styles in [STYLES.md](STYLES.md). Each line states what the pattern is, when to use it, and when to avoid it.

## Domain-driven design

### Strategic

- **Bounded context**: a boundary inside which one model and one language hold. Use for every module or service boundary. Never skip; an unnamed context is still there, only unmanaged.
- **Ubiquitous language**: the same terms in conversation, code, and tests. Always; record new terms in the module's glossary.
- **Context map**: how contexts relate: partnership, shared kernel, customer/supplier, conformist, anti-corruption layer, open host service, published language, separate ways. Use when two or more contexts integrate.
- **Anti-corruption layer**: a translator that keeps a foreign model out. Use at a legacy or partner boundary. Avoid when the foreign model is already your language.
- **Subdomain types**: core (build and invest), supporting (build simply), generic (buy or use a library). Use to decide where design effort goes.

### Tactical

- **Entity**: identity that persists through change. Use for things tracked over time.
- **Value object**: immutable, compared by value, validates itself. Use for money, email, ranges, ids; prefer it over primitives.
- **Aggregate**: a cluster changed only through its root, one transaction per aggregate. Use when invariants span objects. Keep it small; reference other aggregates by id.
- **Domain event**: a past-tense fact the domain cares about. Use to decouple reactions. Avoid as a disguised command.
- **Repository**: collection-like access to aggregates, interface in the domain, implementation in infrastructure. Use per aggregate root, not per table.
- **Domain service**: an operation that belongs to no single entity. Use sparingly; most logic belongs on entities and value objects.
- **Application service (use case)**: orchestrates one use case and owns the transaction. No business rules inside.
- **Factory**: builds complex aggregates in a valid state.
- **Specification**: a composable business predicate. Use when the same rule filters queries and validates objects.

## Application structure

- **Ports and adapters**: inbound ports (use cases) and outbound ports (repositories, clients) owned by the core.
- **Vertical slice**: one folder per feature holding its endpoint, handler, and data access. Use when features rarely share logic. Avoid when strong domain rules cut across features.
- **Command Query Responsibility Segregation (CQRS)**: separate write model and read model. Use when read and write shapes or loads diverge. Avoid as a default.
- **Command bus and mediator**: dispatch commands or queries to handlers. Use when cross-cutting behavior (validation, transactions, auditing) wraps every handler. Avoid when it only adds indirection.
- **Humble object**: keep logic out of hard-to-test boundaries (UI, controllers, schedulers). Always.

## Decomposition

- **Decompose by business capability**: services or modules follow what the business does (billing, shipping). Default way to cut boundaries.
- **Decompose by subdomain**: boundaries follow DDD subdomains and bounded contexts. When the domain model is rich.
- **Self-contained service**: a service answers a request without synchronously calling others. When availability matters more than freshness.
- **Service per team**: one team owns one service end to end. Align boundaries with team topology (Conway's law).

## Integration

- **Request/response (REST, gRPC, GraphQL)**: use when the caller needs the answer now. REST for resources, gRPC for internal high-throughput contracts, GraphQL for client-shaped reads.
- **API-first and contract**: publish OpenAPI, AsyncAPI, or Protobuf before implementing; version additively. Always for public or cross-team APIs.
- **API gateway**: one entry for routing, auth, rate limits. No business logic inside. Variants: gateway routing (one endpoint to many services), gateway aggregation (one call fans out and merges), gateway offloading (TLS, auth, compression at the edge).
- **Service discovery**: client-side or server-side discovery with a service registry and self or third-party registration. On platforms without built-in DNS discovery; Kubernetes services cover most cases.
- **Ambassador**: an out-of-process helper that handles network concerns for a client (retries, TLS, routing).
- **Backend for Frontend (BFF)**: one API shaped per client type.
- **Publish/subscribe**: one event, many independent consumers.
- **Point-to-point queue**: one consumer handles each message; load leveling.
- **Event-carried state transfer**: the event carries the data consumers need. Trade payload size against fewer callbacks.
- **Event notification**: a thin event; consumers call back for detail. Avoid when callbacks would overload the source.
- **Transactional outbox**: write state and the message in one local transaction; a relay publishes. Required whenever a state change must also publish.
- **Inbox and idempotent consumer**: record processed message ids, or make the handler naturally idempotent. Required for every consumer of at-least-once delivery.
- **Saga**: a sequence of local transactions with compensations. Orchestration: one coordinator, visible state, easier errors. Choreography: services react to events, fewer central parts, harder to follow. Use when one business transaction spans services.
- **Process manager / workflow engine (durable execution)**: orchestration with durable state, timers, and retries (Temporal, Camunda, AWS Step Functions); durable-execution engines such as Temporal record every step and replay the code after a crash, so that workflow code must be deterministic. Use for long-running workflows, sagas, and agent loops that wait for people or slow systems. Avoid for short stateless requests.
- **Asynchronous request-reply**: accept with 202 and a status URL; the client polls or gets a callback. For long-running backend work behind HTTP.
- **Competing consumers**: several consumers on one queue. For throughput and load leveling.
- **Queue-based load leveling**: a queue absorbs bursts in front of a slow service.
- **Priority queue**: urgent messages processed first.
- **Sequential convoy**: process related messages in order (per key or partition) while unrelated ones run in parallel.
- **Claim check**: store a large payload elsewhere and send only a reference.
- **Messaging bridge**: connect two messaging systems that cannot talk directly.
- **Compensating transaction**: undo completed steps when a later step fails; the core of a saga.
- **Scheduler agent supervisor**: coordinate distributed steps, detect failures, and retry or compensate.
- **Federated GraphQL**: one composed graph; each domain team owns its part of the schema behind a gateway and a schema registry. Use with many clients over many domain teams. Avoid with one team or a simple API; the gateway and registry need an owner.
- **API composition**: a composer calls several services and joins the results. For queries across services; mind latency and partial failure.
- **Command-side replica**: keep a read-only copy of another service's data to validate commands locally.
- **Transaction log tailing and polling publisher**: the two ways to relay the outbox (CDC on the log, or polling the table).
- **Dead-letter queue and parking lot**: isolate poison messages; alert and replay.
- **Consumer-driven contract tests**: consumers publish expectations; providers verify (Pact, Spring Cloud Contract).
- **Schema registry and compatibility rules**: backward-compatible event evolution.

## Data

- **Database per service or per module**: one owner per table.
- **Shared database**: acceptable inside a modular monolith or service-based style with schema-per-module ownership.
- **Event sourcing**: state is the fold of an event log. Use when history is the product. Costs: snapshots, upcasting, projections, GDPR erasure.
- **Materialized view and projection**: a read model built from events or change data capture.
- **Change data capture (CDC)**: stream database changes (Debezium). Use to feed read models or migrate without dual writes.
- **Index table**: a secondary index over a store that lacks one.
- **Cache-aside, read-through, write-through, write-behind**: name the invalidation rule with the cache; a cache without one is a bug.
- **Sharding and partitioning**: split by a key with even load; choose the key from access patterns.
- **Optimistic locking**: version column; retry on conflict. Default for concurrent updates of one aggregate.
- **Multi-tenancy**: shared schema with a tenant column, schema per tenant, or database per tenant; enforce the tenant filter in one place.

## Resilience and operability

- **Timeout**: on every remote call. Always.
- **Retry with exponential backoff and jitter**: only for idempotent, transient failures; bounded.
- **Circuit breaker**: stop calling a failing dependency; fail fast; half-open probe.
- **Bulkhead**: isolate pools so one dependency cannot exhaust all threads or connections.
- **Rate limiting and load shedding**: protect the service; reject early with a clear status.
- **Fallback and graceful degradation**: a defined reduced answer, never a silent wrong one.
- **Idempotency key**: clients can safely retry a write.
- **Health checks**: liveness for "restart me", readiness for "send me traffic".
- **Observability**: structured logs, metrics, traces with correlation ids (OpenTelemetry).
- **Feature flags**: decouple deploy from release; remove dead flags.
- **Blue/green and canary releases**: limit the blast radius of a deploy.
- **Health endpoint monitoring**: external probes of a health endpoint.
- **Log aggregation, audit logging, exception tracking, deployment logging**: central logs, a tamper-evident audit trail of who did what, error tracking, and a record of every deploy and config change.
- **Leader election**: one instance coordinates a shared task (scheduled jobs, partition ownership). Use the platform's lease (Kubernetes Lease, ShedLock, database lock).
- **Throttling**: cap the resources a tenant or client may use; return 429 with `Retry-After`.
- **Deployment stamps and geodes**: replicate the whole stack per region or tenant group (stamps), or serve any request from any region (geodes). For scale and locality.
- **Compute resource consolidation**: run several small workloads on shared compute to cut cost.
- **Microservice chassis and service template**: a shared base (config, logging, tracing, health, security) every service starts from.
- **External configuration store**: configuration in a central store (Spring Cloud Config, Consul, a parameter store), not in the artifact.
- **Static content hosting**: serve static assets from storage and a CDN.
- **Control plane and data plane separation, static stability, shuffle sharding, prioritized load shedding, adaptive concurrency limits, hedged requests, retry budgets**: patterns for large multi-tenant fleets. Use only with an availability, blast-radius, or tail-latency scenario that pays for them. Detail in the `resilience-at-scale` skill.
- **Sidecar and service mesh**: move network concerns (mTLS, retries) out of code. Use only with a platform team to run it.

Stack: Resilience4j or Spring Retry on the JVM; Kotlin coroutines `withTimeout`; in React, abort controllers, retry policy in the server-state library, error boundaries.

## Security architecture

- **Federated identity**: delegate authentication to an identity provider (OIDC, SAML). Default for user login.
- **Access token**: the gateway or edge authenticates and passes a token (JWT) downstream; every service still authorizes.
- **Gatekeeper**: a hardened broker validates and sanitizes requests before they reach trusted services.
- **Valet key**: a short-lived, scoped token lets the client access a resource directly (pre-signed upload URL).
- **Quarantine**: validate external artifacts or files before the system uses them.
- **Zero trust**: authenticate and authorize every call, including internal ones; mTLS between services.
- **Defense in depth and least privilege**: independent layers, minimal permissions per service and per identity.

Detail and threat modeling belong to the `cybersecurity` skill.

## Frontend

- **Container and presentational split, now hooks plus pure components**: logic in hooks, rendering in pure components.
- **Feature-based folders**: group by feature, expose a public `index.ts`.
- **Server-state cache**: React Query, SWR, router loaders, or Server Components; one per app.
- **Client state store**: only for state shared across distant components.
- **Error boundary**: contain render failures per region.
- **Design system**: shared tokens and components, owned by one team.
- **Server-driven UI**: the server sends screens as sections and actions; clients render them from a shared component set. Use to change native and web screens without an app release. Avoid for highly custom or offline screens.
- **Islands architecture**: static HTML with independently hydrated interactive regions. Use for content-heavy sites. Avoid for app-like pages that are interactive everywhere.
- **Sync engine and local-first**: the client writes to a local store and a sync service orders and merges changes (server-ordered last-writer-wins, or CRDTs for concurrent text). Use for collaborative editing, offline use, and instant interaction. Avoid for server-authoritative data such as balances and stock.
- **Edge compute on isolates and WebAssembly components**: request logic runs in lightweight sandboxes at the network edge; WebAssembly components give language-neutral sandboxed plug-ins. Use for latency-sensitive request handling and untrusted extensions. Avoid for long CPU work, large memory, or where the toolchain is immature.
- **Micro-frontends**: module federation, client-side UI composition, or server-side page fragment composition at the edge. Only with independent teams.

## AI and LLM

One line each; the decision procedure, security patterns, and evaluation are in the `ai-llm-systems` skill.

- **Complexity ladder**: single model call, then a fixed workflow, then one agent with tools, then several agents. Always; stop at the first rung that passes the evaluation set.
- **Retrieval-augmented generation (RAG)**: retrieve documents and put them in the prompt; hybrid keyword and vector search with a reranker as the production default. Use for private or changing knowledge. Avoid when the knowledge fits the prompt.
- **LLM gateway**: one internal endpoint for credentials, quotas, fallback, caching, and telemetry. Use with more than one team or provider.
- **Workflow patterns**: prompt chaining, routing, parallelization, evaluator-optimizer. Use when the steps are known in advance.
- **Agent patterns**: tool loop, plan-and-execute, orchestrator-workers, handoff. Use when the steps cannot be fixed in advance. Avoid as a default; each needs step, cost, and retry limits.
- **Tool interface and Model Context Protocol**: few task-shaped, least-privilege tools; MCP for integrations shared across applications. Avoid one tool per API endpoint.
- **Trust boundary on text (lethal trifecta)**: untrusted input, private data, and external action never meet in one session without human approval. Required for every agent that reads external content.
- **Guardrails and human approval**: input, output, and tool-call checks; approval before irreversible actions.
- **Evaluation set and gate**: real cases with expected outcomes run in CI and sampled in production. Required; it is the fitness function of an LLM feature.

## Machine learning

One line each; the decision procedure and monitoring are in the `ml-systems` skill.

- **Heuristic baseline**: ship a rule first and require the model to beat it online. Always.
- **ML pipeline and continuous training**: versioned steps from data validation to registration, retrained on a schedule or trigger. Use for any model that is retrained. Avoid automation with late or unreliable labels.
- **Feature store and point-in-time joins**: one feature definition for training and serving, with training data as of the label time. Use when features are shared or served online. Avoid a store for one batch model.
- **Model registry**: versioned models with lineage; serving loads by alias, so promotion and rollback are one change.
- **Serving mode**: batch, online, streaming, or on-device, chosen from freshness and latency.
- **Shadow, canary, A/B test, interleaving, bandit**: release a model in stages and prove benefit on the business metric.
- **Two-stage retrieval and ranking**: cheap candidate generation, then a feature-rich ranker. Use when the corpus is too large to score in full.
- **Drift and skew monitoring with a fallback**: watch inputs, predictions, and delayed performance; serve a default or the heuristic on failure. Required for every served model.

## Migration and evolution

- **Strangler fig**: route traffic piece by piece from old to new.
- **Branch by abstraction**: put an interface in front of the old implementation, build the new one behind it, switch, delete the old one.
- **Parallel run**: run old and new side by side and compare outputs before switching.
- **Expand and contract**: add the new schema or field, migrate readers and writers, then remove the old one.
- **Architecture decision record (ADR)**: context, decision, consequences; one per significant decision, in `docs/`.
- **Fitness functions**: automated checks that a property still holds (dependency rules, latency budgets, bundle size).
