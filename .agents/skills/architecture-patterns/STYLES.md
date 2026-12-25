# Architecture styles

The architect chooses after analyzing the requirements (see "Requirement signals" at the end). Each entry says what the style is, the forces it serves, what it costs, and the signal that it is the wrong choice. Ratings are relative within this file: ● strong, ◐ neutral, ○ weak.

## Quality-attribute matrix

| Style | Deploy unit | Simplicity | Cost | Testability | Deployability | Scalability | Elasticity | Fault isolation | Evolvability |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Layered (n-tier) | Monolith | ● | ● | ◐ | ○ | ○ | ○ | ○ | ○ |
| Hexagonal / onion / clean | Monolith or service | ◐ | ● | ● | ◐ | ◐ | ○ | ◐ | ● |
| Modular monolith | Monolith | ● | ● | ● | ◐ | ◐ | ○ | ◐ | ● |
| Microkernel (plug-in) | Monolith | ◐ | ● | ◐ | ◐ | ○ | ○ | ◐ | ● |
| Pipeline (pipes and filters) | Monolith or distributed | ● | ● | ● | ◐ | ◐ | ◐ | ◐ | ◐ |
| Service-based | Few coarse services | ◐ | ◐ | ◐ | ● | ◐ | ◐ | ● | ● |
| Service-oriented (SOA, ESB) | Services and bus | ○ | ○ | ○ | ○ | ◐ | ○ | ◐ | ○ |
| Microservices | Many fine services | ○ | ○ | ◐ | ● | ● | ● | ● | ● |
| Event-driven (broker or mediator) | Distributed | ○ | ◐ | ○ | ● | ● | ● | ● | ● |
| Space-based | Distributed, in-memory grid | ○ | ○ | ○ | ◐ | ● | ● | ◐ | ◐ |
| Serverless (FaaS and managed services) | Functions | ◐ | ● at low load | ◐ | ● | ● | ● | ● | ◐ |
| Cell-based | Replicated stacks | ○ | ○ | ◐ | ● | ● | ● | ● | ◐ |

Consistency and latency are not in the matrix because they depend on the data design more than on the style. Distributed styles make strong consistency across services expensive; name that cost in the decision.

## Monolithic styles

### Layered (n-tier)

- What: horizontal layers (presentation, application, domain or business, persistence); each calls only the layer below.
- Serves: small teams, CRUD-heavy apps, fast start, low cost.
- Costs: changes cut through every layer; layers turn into sinkholes that only pass calls through; the database leaks upward.
- Wrong when: most changes are features that touch all layers, or business rules are growing.
- Stack: classic Spring `controller → service → repository`. Keep the domain free of JPA when rules exist.

### Hexagonal (ports and adapters), onion, clean architecture

- What: policy in the center; ports are interfaces the core owns; adapters (web, database, messaging, clients) implement or call them. Onion and clean are the same dependency rule drawn as rings: entities, use cases, interface adapters, frameworks.
- Serves: testability without infrastructure, swapping adapters, long-lived business rules.
- Costs: more types and mapping; overkill for a module with no rules.
- Wrong when: the module is a thin pass-through over a table or an API.
- Stack: this repository's JVM split (`domain`, `application`, `infrastructure`, `api`) is this style. In React, keep domain logic in plain TypeScript modules and hooks as the adapter to the view.

### Modular monolith

- What: one deployable split into modules by business capability, each with a public surface and private internals, ideally its own schema.
- Serves: most new products and most teams under ~50 engineers; refactoring across modules is cheap; one transaction is still possible.
- Costs: discipline; without a fitness function, modules leak into each other.
- Wrong when: modules need independent release cadence, scaling profiles, or runtimes.
- Stack: Gradle or Maven modules, Spring Modulith, Kotlin `internal`; in React, feature folders with an `index.ts` public surface.

### Microkernel (plug-in)

- What: a minimal core plus plug-ins that add features through a registry or contract.
- Serves: products with per-customer or per-region variation, rule engines, IDEs, tools.
- Costs: the plug-in contract is a public API; versioning it is the hard part.
- Wrong when: there is one variant and no third party writes plug-ins.
- Stack: Java `ServiceLoader`, Spring auto-configuration, strategy beans keyed by name; React component registries.

### Pipeline (pipes and filters)

- What: a sequence of independent steps, each transforming input to output.
- Serves: ETL, ingestion, document processing, compilers, stream processing.
- Costs: shared state between filters breaks the model; error handling per step must be explicit.
- Wrong when: steps need to talk back to earlier steps.
- Stack: Kotlin `Sequence` or `Flow`, Java streams, Spring Batch, Kafka Streams.

## Distributed styles

### Service-based

- What: a handful (often 4 to 12) of coarse services by domain, frequently sharing one database.
- Serves: the step between a monolith and microservices; better deployability and fault isolation without the full distributed cost.
- Costs: a shared database couples schema changes.
- Wrong when: the services need independent data ownership and scaling.

### Service-oriented architecture (SOA with an ESB)

- What: enterprise services orchestrated through a central bus that also transforms and routes.
- Serves: integrating many legacy systems in large enterprises.
- Costs: the bus becomes a monolith of logic and a bottleneck. Mostly a legacy style.
- Wrong when: building something new. Prefer service-based or event-driven with dumb pipes.

### Microservices

- What: many small services, each owning one bounded context and its data, deployed independently.
- Serves: many teams that must release independently; parts with very different scaling or availability needs.
- Costs: network failure, distributed data, observability, platform engineering, contract versioning. The bill comes before the benefit.
- Wrong when: one team, unclear boundaries, or no CI/CD and observability platform. Start as a modular monolith and extract.
- Needs: database per service, API gateway or BFF, outbox, saga, idempotent consumers, distributed tracing, consumer-driven contract tests.

### Event-driven

- What: components react to events through a broker. Broker topology: choreography, no central coordinator. Mediator topology: an orchestrator drives the steps.
- Serves: decoupled reactions, high throughput, elasticity, audit of facts.
- Costs: eventual consistency, hard debugging, ordering and duplicate delivery, schema evolution of events.
- Wrong when: the caller needs an immediate answer, or one simple sequence of steps would do.
- Choose broker for independent reactions; mediator when the workflow needs error handling and a visible state.
- Stack: Kafka, RabbitMQ, cloud queues; Spring Cloud Stream, Spring Kafka; schemas in Avro, Protobuf, or JSON Schema with a registry.

### Space-based

- What: processing units with replicated in-memory data grids; the database is written asynchronously.
- Serves: extreme, spiky concurrent load (ticketing, auctions, flash sales).
- Costs: complexity, data collisions, memory cost, hard testing.
- Wrong when: the load is predictable or modest.

### Serverless (FaaS and managed services)

- What: functions triggered by events, plus managed storage and queues; the platform scales to zero.
- Serves: spiky or low traffic, glue code, event handlers, small teams avoiding operations.
- Costs: cold starts, vendor lock-in, execution limits, local testing, cost at sustained high load.
- Wrong when: long-running work, sustained heavy load, or strict latency.
- Stack: keep the handler a thin adapter over a hexagonal core so the logic stays portable. JVM cold starts need SnapStart, GraalVM native image, or provisioned concurrency.

### Cell-based

- What: the whole stack is replicated in isolated cells; a thin router sends each tenant or shard to one cell.
- Serves: blast-radius control and very high availability at large scale.
- Costs: operations, cross-cell features, data placement.
- Wrong when: one region and modest scale.

## Classic and foundational styles

- **Client-server** — clients request, a server serves — the base of nearly every web system; the question is what sits behind the server.
- **Peer-to-peer** — nodes are both clients and servers — for decentralized distribution (sync, file sharing, blockchain); hard consistency and trust.
- **Broker** — clients and servers talk through an intermediary that routes and locates (message brokers, ORBs) — the basis of event-driven systems.
- **Primary-replica (leader-follower)** — one node accepts writes, replicas serve reads or stand by — for read scaling and failover; replication lag is visible to readers.
- **Blackboard** — independent specialists write partial solutions to a shared store until one emerges — for problems with no deterministic algorithm (planning, recognition, some multi-agent AI systems).
- **Presentation-abstraction-control (PAC) and MVC** — hierarchies of agents or triads separating view, model, and control — mostly superseded by component UI frameworks.
- **Reflection** — the system exposes and changes its own structure at runtime — for highly configurable platforms; costly to reason about.
- **Interpreter and rules engine** — behavior defined as data or a small language evaluated at runtime (Drools, decision tables) — when rules change faster than releases.

## Reactive and data-intensive styles

- **Reactive systems** — responsive, resilient, elastic, message-driven (the Reactive Manifesto) — for high-concurrency services; Spring WebFlux, Kotlin coroutines and `Flow`, Project Reactor. Do not mix blocking calls into a reactive pipeline.
- **Actor model** — isolated actors own state and communicate by messages (Akka, Pekko, Orleans) — for many concurrent stateful entities. Virtual actors (Orleans) always exist logically; the runtime activates them on demand and reclaims idle ones, which suits devices, sessions, and game entities, not heavy cross-entity queries.
- **Stream processing** — continuous computation over event streams (Kafka Streams, Flink) — for real-time aggregation and enrichment.
- **Lambda architecture** — batch layer plus speed layer merged at query time — when both exact history and low latency are needed; two code paths to maintain.
- **Kappa architecture** — one streaming path; reprocess by replaying the log — simpler than Lambda when the log is the source of truth.
- **Data lake, warehouse, lakehouse** — raw storage, curated analytical schema, or both on open table formats — for analytics, not for transactional services.

## Frontend styles

| Style | Serves | Watch out |
| --- | --- | --- |
| Component-based SPA (React) | Rich interaction | Bundle size, SEO without SSR |
| Server-side rendering and React Server Components | First paint, SEO, data near the server | Clear client/server boundary; no secrets in client components |
| MVC, MVP, MVVM | Separating view from logic in classic UIs | In React, hooks plus plain modules play the controller or view-model role |
| Flux and unidirectional data flow (reducers, Redux, Zustand) | Predictable shared client state | Do not put server state there; use the server-state cache |
| Micro-frontends | Independent teams shipping parts of one UI | Duplicate dependencies, inconsistent UX, runtime integration cost |
| Backend for Frontend (BFF) | One API shaped per client | Business rules leak into the BFF |

## Cross-cutting choices

- Monorepo or polyrepo is a repository choice, not an architecture style. Do not let it decide the deploy unit.
- Multi-tenancy: shared schema with a tenant column, schema per tenant, or database per tenant. Trade isolation against cost; enforce the tenant filter in one place.
- Data mesh: domain-owned analytical data products. Only for organizations with many data-producing domains.

## Requirement signals

The architect reads the requirements first, then the matrix. A signal suggests candidates; it does not decide.

| Signal in the requirements | Candidates to evaluate |
| --- | --- |
| One team, new product, unclear domain boundaries | Modular monolith with hexagonal modules |
| CRUD over a few tables, no real rules | Layered |
| Rich, changing business rules | Hexagonal or clean, DDD tactical patterns |
| Several teams that must release independently | Service-based, then microservices along bounded contexts |
| Very uneven load between features | Extract the hot feature as a service, or serverless for it |
| Spiky, unpredictable bursts | Event-driven with queue-based load leveling, serverless, space-based at the extreme |
| Many independent reactions to one business fact | Event-driven (broker topology) |
| A long multi-step business process with failures and retries | Event-driven (mediator) or a workflow engine with a saga |
| Audit of every change is the product | Event sourcing, or an append-only audit log if replay is not needed |
| Reads far outnumber writes or need a different shape | CQRS with materialized views |
| Per-customer variation or third-party extensions | Microkernel |
| Batch or streaming transformation | Pipeline, stream processing, Kappa |
| Strict availability and blast-radius targets at scale | Cell-based, deployment stamps; then the `resilience-at-scale` skill |
| Many tenants on shared capacity; one tenant must not harm others | Shuffle sharding, prioritized load shedding (`resilience-at-scale`) |
| Language understanding or generation, question answering over documents, a copilot, or an agent that uses tools | Single model call first, then workflow, then agent (`ai-llm-systems`) |
| A prediction, score, ranking, recommendation, or forecast learned from data | Heuristic baseline first, then batch or online model serving (`ml-systems`) |
| Collaborative editing, offline use, or instant interaction | Sync engine, local-first |
| Integration with legacy or partner systems | Anti-corruption layer, messaging bridge, strangler fig |
| Several distinct clients (web, mobile, partners) | BFF per client, API gateway |
| Several frontend teams on one product | Micro-frontends, only with real team independence |

