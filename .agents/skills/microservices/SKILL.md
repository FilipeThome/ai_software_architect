---
name: microservices
description: Deep guidance for the microservices style - readiness checklist and when a modular monolith wins, decomposition by business capability, subdomain, and team, service sizing, data ownership, synchronous and asynchronous communication, API gateway, BFF, service mesh, discovery, sagas with outbox and idempotent consumers, resilience, deployment, observability with OpenTelemetry, contract testing, versioning, platform concerns, and anti-patterns. Use when the requirements push toward independently deployable services, when the architect must decide between a modular monolith and microservices, or when a decision extracts, splits, or merges services.
disable-model-invocation: true
---

# Microservices

Microservices buy independent deployability and scaling with distributed-systems cost. Pay that cost only when a ranked force demands it. The style entry is in [STYLES.md](../architecture-patterns/STYLES.md#microservices); the one-line patterns are in [CATALOG.md](../architecture-patterns/CATALOG.md). This skill goes deeper.

- [PATTERNS.md](PATTERNS.md): readiness checklist, decomposition, sizing, data, communication, sagas, resilience, deployment, observability, testing, versioning, platform, anti-patterns.

## When to use

- The requirements name several teams that must release on their own cadence.
- Parts of the system have very different scaling, availability, runtime, or compliance needs.
- A modular monolith exists and one module keeps blocking the release of the others.
- The decision extracts, splits, or merges a service.

## Decision procedure

1. Run the readiness checklist in PATTERNS.md. Three or more "no" answers: choose a modular monolith and record the trigger that would reopen the decision.
2. List the bounded contexts from the use cases. Map each to a business capability and to one owning team.
3. Draw service candidates along those contexts. Apply the sizing heuristics. Merge candidates that always change together.
4. Give each candidate its data. One owner per table. Name how others read it: owner API, event, or replica.
5. For each interaction, choose sync or async with the table in PATTERNS.md. Default to async for reactions, sync for queries that need an answer now.
6. Find every invariant that spans services. Move it into one service if possible. Otherwise design a saga and name the compensations.
7. Set the resilience budget per call: timeout, retry policy, breaker, bulkhead.
8. Name the platform the services need: CI/CD per service, tracing, central logs, secrets, service template. Missing platform parts go to `Risk`.
9. Name the fitness functions: contract tests, dependency checks, latency budgets.

```mermaid
flowchart TD
  R[Requirements] --> Q{Readiness checklist passes?}
  Q -- no --> MM[Modular monolith with enforced modules]
  Q -- yes --> BC[Bounded contexts and capabilities]
  BC --> T[Map to teams]
  T --> S[Service candidates and sizing]
  S --> D[Data ownership per service]
  D --> C[Sync or async per interaction]
  C --> X{Cross-service invariant?}
  X -- yes --> SG[Saga plus outbox plus idempotent consumers]
  X -- no --> RS[Resilience budget]
  SG --> RS
  MM -. extract when trigger fires .-> BC
```

## Rules

| Rule | Violation signal |
| --- | --- |
| One service owns each piece of data | Two services write the same table; a migration needs two teams |
| A service deploys alone | A release train; "deploy A before B" in the runbook |
| No synchronous call chain deeper than two hops on a user path | p99 grows with each new service; one outage takes the page down |
| Every remote call has a timeout and a bounded retry | Thread pools exhausted during a dependency slowdown |
| Every consumer is idempotent; every publish uses the outbox | Duplicate orders or lost events after a crash |
| Contracts are versioned additively and verified by consumer tests | Breaking change found in production |
| Every request carries a trace context | An incident cannot follow a request across services |
| Shared libraries carry no domain logic | A library bump forces every service to redeploy |

## Trade-offs and when not to use

- Do not use with one team, unclear boundaries, or no CI/CD and observability platform.
- Do not use to fix a poorly modularized monolith. Fix the modules first; distribution amplifies bad boundaries.
- Do not use when the core requirement is strong consistency across most of the data.
- Prefer service-based (a few coarse services) as the step between monolith and microservices.
- Cost: network latency, partial failure, eventual consistency, duplicated infrastructure, harder debugging, more on-call surface.

## Anti-patterns

Distributed monolith, chatty services, nano-services, shared libraries with domain logic, entity services, shared database, synchronous saga, missing ownership. Detail and fixes are in PATTERNS.md.

## Record in the decision

```text
Readiness: <checklist score and the failing items>
Services: <name> — <bounded context> — <owning team>; one line per service
Data: <service> owns <data>; others read via <API | event | replica>
Interactions: <caller> -> <callee> — <sync REST/gRPC | async event> — <why>
Consistency: <invariant> — <local transaction | saga orchestration | saga choreography> — <compensations>
Resilience: <call> — timeout <ms>, retries <n with jitter>, breaker <yes/no>, bulkhead <yes/no>
Deployment: <unit per service, rollout strategy: blue/green | canary | rolling>
Observability: <OpenTelemetry traces, correlation id, RED metrics per service>
Contracts: <OpenAPI | Protobuf | AsyncAPI> per interface, consumer-driven tests <Pact | Spring Cloud Contract>
Platform: <parts that exist> / <parts missing, moved to Risk>
Rejected: <modular monolith | service-based | other split> — <why not now>
Reopen when: <trigger that would change the decision>
```

## Sources

*Building Microservices*, 2nd ed., and *Monolith to Microservices* (Sam Newman); *Microservices Patterns* and microservices.io (Chris Richardson); *Domain-Driven Design* (Eric Evans); *Team Topologies* (Skelton, Pais); *Release It!*, 2nd ed. (Michael Nygard); *Fundamentals of Software Architecture* and *Software Architecture: The Hard Parts* (Ford, Richards, Sadalage, Dehghani); Martin Fowler and James Lewis, "Microservices" and "MicroservicePremium" (martinfowler.com); *Accelerate* (Forsgren, Humble, Kim); the OpenTelemetry specification (opentelemetry.io); Pact documentation (docs.pact.io); Google SRE books (sre.google).
