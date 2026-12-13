# Microservices patterns in depth

Each section adds depth to the one-line entries in [CATALOG.md](../architecture-patterns/CATALOG.md). Read only the sections the decision needs.

## Readiness checklist

Answer each item yes or no from the requirements and the organization. Three or more "no": choose a modular monolith and record the reopen trigger.

| # | Question | "No" means |
| --- | --- | --- |
| 1 | Are there two or more teams that need independent release cadence? | No organizational force for independent deploys |
| 2 | Are the bounded contexts stable and known? | Boundaries will move; moving them across a network is expensive |
| 3 | Does each service candidate have one owning team? | Shared ownership becomes coordinated releases |
| 4 | Is there CI/CD that builds, tests, and deploys one service alone? | Every deploy becomes manual and coupled |
| 5 | Is there central logging, metrics, and distributed tracing? | Incidents cannot be diagnosed |
| 6 | Can the team run containers or a managed runtime with automated rollout? | Operations cost per service is too high |
| 7 | Do parts have different scaling, availability, or runtime needs? | No technical force for distribution |
| 8 | Can the business accept eventual consistency between the candidates? | Sagas and compensations will dominate the design |
| 9 | Is there on-call capacity for more moving parts? | Reliability drops |

The modular monolith wins when the domain is new, the team is one or two squads, or items 4 to 6 fail. Build it with enforced module boundaries and a schema per module so that extraction later is mechanical.

## Decomposition

### By business capability

- Start from what the business does: catalog, ordering, payments, shipping, invoicing.
- Capabilities are stable. Org charts and screens are not; do not decompose by them.
- Test: the capability has its own vocabulary, owner, and lifecycle.

### By subdomain

- Use DDD strategic design. Classify each subdomain as core, supporting, or generic.
- Core subdomains get the most careful boundaries and the best team.
- Generic subdomains (identity, email, payments gateway) are bought or wrapped, not built.
- Use event storming to find aggregates, commands, and events, then group them into bounded contexts.

### By team (Conway's law)

- System structure mirrors communication structure. Design the team topology and the service boundaries together (inverse Conway maneuver).
- One stream-aligned team owns one or more services end to end. Never two teams on one service.
- Platform teams provide the paved road. Enabling teams coach. Complicated-subsystem teams own deep specialist parts.

### Extraction from a monolith

1. Pick the module with the clearest boundary and the strongest force (scale, cadence).
2. Separate its schema inside the monolith first.
3. Put an interface in front of it (branch by abstraction).
4. Route traffic to the new service with the strangler fig.
5. Migrate data with CDC or expand and contract, never dual writes from application code.
6. Delete the old code.

## Service sizing heuristics

There is no correct line count. Use these signals.

| Too big | Too small |
| --- | --- |
| Two teams commit to it | One team owns ten or more services |
| Parts with different scaling needs share it | Most requests need two or more services to answer |
| Unrelated changes block each other's release | Services always deploy together |
| It holds several bounded contexts with different languages | It has no invariant of its own; it is a table with an API |
| Build and test take too long for one team's flow | It shares a database with its sibling |

- A service owns at least one aggregate and its invariants.
- A team can rewrite the service in a few weeks if needed.
- Merge services that change together in most commits.

## Data ownership

- Database per service: private tables, private schema, or private server. The service API or its events are the only access path.
- Choose the isolation level by cost: schema per service on a shared server is acceptable; tables shared between services are not.
- Queries across services:
  - **API composition** for low-volume joins.
  - **CQRS read model** fed by events for high-volume or complex joins.
  - **Command-side replica** when a service must validate a command against another service's data.
- Reference data owned elsewhere is cached with a named staleness bound.
- Reporting goes to an analytical store fed by CDC or events, not to service databases.

### Shared database anti-pattern

- Signal: two services read or write the same tables; schema changes need joint releases.
- Cost: hidden coupling, no independent deploy, no clear owner for invariants.
- Fix: assign an owner, expose an API or events, migrate readers, then revoke direct grants.

## Communication

### Sync or async

| Need | Choose |
| --- | --- |
| The caller needs the answer to continue (query, validation) | Sync: REST or gRPC |
| Several services react to one fact | Async: publish an event |
| Work is long-running or bursty | Async: queue, or 202 with a status URL |
| The caller must not fail when the callee is down | Async, or a local replica |
| Strict ordering per entity | Async with a partition key per entity |
| Internal, high-throughput, typed contract | gRPC |
| Public or partner-facing | REST with OpenAPI; see `api-design` |

Event design, delivery semantics, and brokers are in `event-driven`.

### API gateway

- One entry point for external clients: routing, TLS termination, authentication, rate limits, request size limits.
- No business logic, no orchestration of domain workflows.
- Every service still authorizes the request; the gateway does not replace that.

### Backend for Frontend

- One BFF per client type (web, mobile, partner) owned by that client's team.
- It aggregates and shapes data. Business rules stay in services.
- Signal of failure: BFFs duplicate rules or call each other.

### Service mesh

- A sidecar or ambient data plane handles mTLS, retries, timeouts, traffic shifting, and telemetry.
- Use when many services, many languages, and a platform team exist. Examples: Istio, Linkerd.
- Do not configure retries both in code and in the mesh; retries multiply.

### Service discovery

- Prefer the platform: Kubernetes Services and DNS, cloud load balancers.
- Client-side discovery with a registry (Consul, Eureka) only off such platforms.

## Distributed transactions

Two-phase commit across services is not an option: it couples availability and is rarely supported by brokers. Use sagas.

### Saga orchestration vs choreography

| Aspect | Orchestration | Choreography |
| --- | --- | --- |
| Control | One orchestrator sends commands | Each service reacts to events |
| Visibility | State in one place | State spread across services |
| Coupling | Orchestrator knows participants | Participants know events only |
| Error handling | Central, explicit compensations | Each service handles its part |
| Fits | Four or more steps, branching, timeouts | Two or three steps, linear flow |
| Tools | Temporal, Camunda, AWS Step Functions, a state machine in the owning service | Broker topics only |

```mermaid
sequenceDiagram
  participant O as Order saga
  participant P as Payment
  participant I as Inventory
  participant S as Shipping
  O->>P: AuthorizePayment
  P-->>O: PaymentAuthorized
  O->>I: ReserveStock
  I-->>O: StockUnavailable
  O->>P: VoidAuthorization (compensation)
  P-->>O: AuthorizationVoided
  O->>O: Mark order Rejected
```

Saga rules:

- Order steps: compensatable steps first, the pivot step (point of no return) next, retriable steps last.
- Every compensation is idempotent and semantically undoes the step (refund, release), not a database rollback.
- Counter isolation anomalies with semantic locks (status PENDING), commutative updates, or rereading values.
- Persist saga state. A restart resumes; it does not start over.

### Outbox and inbox

- **Outbox**: write the state change and the outgoing message in one local transaction. A relay publishes from the outbox table by polling or by CDC (Debezium).
- **Inbox**: store each received message id in the same transaction as the handler's change; skip ids already seen.
- **Idempotent consumer**: either the inbox, or a natural key (upsert by business id, conditional update by version).

## Resilience

| Mechanism | Rule | Signal it is missing |
| --- | --- | --- |
| Timeout | Every remote call; below the caller's own deadline; propagate the deadline | Threads blocked for the socket default |
| Retry | Only idempotent operations and transient errors; at most 2 to 3 attempts; exponential backoff with full jitter; retry budget per client | Retry storms after a short outage |
| Circuit breaker | Per dependency; open on error rate or slow-call rate; half-open probe | A failing dependency drags down every caller |
| Bulkhead | Separate pools or semaphores per dependency | One slow dependency exhausts all threads |
| Rate limiting | Per client or tenant at the edge; 429 with `Retry-After` | One client degrades everyone |
| Load shedding | Reject early by priority when saturated; keep health checks cheap | Latency rises for all requests under overload |
| Fallback | A defined degraded answer (cached, default, partial) | Silent wrong data, or a hard error where degradation was acceptable |

- Retries at several layers multiply: 3 retries at 3 layers is 27 calls. Retry at one layer only.
- Time budgets: the user-facing deadline is split across hops; each hop gets less than its caller.

## Deployment

- One container image per service, built once, promoted through environments. Config from the environment (`twelve-factor`).
- Rollout strategies:
  - **Rolling**: default; needs backward-compatible contracts and schema.
  - **Blue/green**: instant switch and rollback; double capacity during the switch.
  - **Canary**: a small share of traffic first; promote on SLO metrics; needs good telemetry.
- **Feature flags** separate deploy from release. Every flag has an owner and a removal date.
- Database changes use expand and contract so old and new versions run side by side.
- Each service has its own pipeline. A change to one service does not rebuild the others.

## Observability

- **Distributed tracing** with OpenTelemetry. Propagate W3C Trace Context (`traceparent`) over HTTP, gRPC, and message headers.
- **Correlation id**: the trace id, or a business correlation id carried in events, logged on every line.
- **Structured logs** in JSON to stdout, collected centrally. No secrets or personal data.
- **RED** per service endpoint: rate, errors, duration. **USE** per resource: utilization, saturation, errors.
- **SLOs** per user journey with error budgets. Alert on symptoms (SLO burn), not on causes.
- Health: liveness says "restart me", readiness says "send me traffic". Readiness does not check downstream services, or one outage cascades.

## Testing

### Shape

- **Pyramid**: many unit tests, fewer integration, few end-to-end. Fits services with rich domain logic.
- **Honeycomb** (Spotify): mostly integration tests per service with real infrastructure in containers, few implementation-detail tests, few end-to-end. Fits thin services whose risk is integration.
- Choose per service by where its risk sits. Record the choice.

### Contract tests

- **Consumer-driven contracts**: each consumer records its expectations; the provider verifies them in its pipeline. Tools: Pact with a Pact Broker, Spring Cloud Contract.
- Gate deploys with "can I deploy": a provider version ships only if it satisfies every consumer in that environment.
- Cover events too: Pact message contracts or schema-registry compatibility checks.
- Replace most cross-service end-to-end tests with contract tests. Keep a few journey tests in a production-like environment.

## Versioning

- Change contracts additively: add optional fields, new endpoints, new event types.
- Tolerant reader: consumers ignore unknown fields and do not depend on field order.
- A breaking change gets a new version (`/v2`, new Protobuf package, new event type) run in parallel until consumers migrate.
- Track consumers. A version is removed only when telemetry shows no callers.
- API rules are in `api-design`; event schema rules are in `event-driven`.

## Platform concerns

| Concern | Minimum |
| --- | --- |
| Service template or chassis | Logging, tracing, metrics, health, config, security defaults |
| CI/CD | Pipeline per service, contract verification, automated rollout and rollback |
| Runtime | Kubernetes or a managed container platform; resource limits per service |
| Secrets | A secret manager; no secrets in images or repos |
| Identity | Workload identity, mTLS or signed tokens between services |
| Observability | Central logs, metrics, traces, dashboards per service |
| Catalog | Service ownership, on-call, docs, dependencies (Backstage or equivalent) |
| Cost | Per-service cost visibility |

A missing row is a `Risk` line in the decision, not a reason to build the platform inside the change.

## Anti-patterns

| Anti-pattern | Signal | Fix |
| --- | --- | --- |
| Distributed monolith | Services must deploy together; shared database; synchronous chains | Redraw boundaries along contexts; async for reactions; merge services that always change together |
| Chatty services | One user request makes many calls between the same pair | Merge the pair, move the data, or use events and a local read model |
| Nano-services | Services smaller than one invariant; more services than engineers | Merge into capability-sized services |
| Shared library with domain logic | A library bump forces coordinated releases | Keep libraries technical (logging, tracing); duplicate small domain code or own it in one service |
| Entity services | `CustomerService`, `OrderService` as CRUD over one table; workflows orchestrate them | Cut by capability and use case; put behavior with data |
| Shared database | Several services on the same tables | One owner; API or events for others |
| Synchronous saga | A saga implemented as a chain of blocking HTTP calls | Orchestrator with persisted state, async commands, compensations |
| Gateway with logic | Business rules in gateway config or plugins | Move rules into services |
| No ownership | Services without an owning team or on-call | Assign an owner in the catalog, or retire the service |
| Big-bang migration | Rewrite all services before any ships | Strangler fig, one capability at a time |
