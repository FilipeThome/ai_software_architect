---
name: architecture-patterns
description: Catalog of every mainstream architecture style (layered, hexagonal, onion, clean, modular monolith, microservices, service-based, SOA, event-driven, space-based, microkernel, pipeline, serverless, cell-based, micro-frontends, MVC/MVVM/Flux) and the integration, data, resilience, and migration patterns around them. The architect decides which one fits by the forces in the change and records why. Use in the architecture gate, before a new module, service, integration, or persistence model, and when an implementer asks which pattern fits.
disable-model-invocation: true
---

# Architecture patterns

A pattern is a named answer to a recurring force. Name the force first, then the pattern. A pattern with no force behind it is a defect.

The architect owns the choice. This skill gives the options and the trade-offs; it does not pick for the change.

- [STYLES.md](STYLES.md): every architecture style, with a quality-attribute matrix and a table from requirement signals to candidates.
- [CATALOG.md](CATALOG.md): domain, integration, data, resilience, frontend, and migration patterns.

Read only the sections the change needs.

## How the architect decides

0. Analyze the requirements before any style. Functional: the use cases and the bounded contexts they imply. Quality attributes as scenarios (source, stimulus, environment, response, measure), for example "at 2,000 orders per minute, p99 checkout stays under 300 ms". Constraints: existing style, team size and topology, runtime, budget, compliance, deadline. Ask the user when a quality attribute that would change the style is unknown.
1. Name the forces: the quality attributes that matter for this change (deployability, scalability, elasticity, availability, latency, consistency, evolvability, testability, cost, team topology) and the constraints (existing style, team size, runtime, compliance).
2. Rank at most three forces. Every style is a trade-off; optimizing all of them is not a design.
3. Read the matching rows of the STYLES.md matrix. Shortlist two or three candidates, including the style the repository already uses.
4. Pick the simplest candidate that satisfies the top forces. Record why the others lost.
5. Add the patterns from CATALOG.md that the chosen style needs (for example outbox with event-driven, saga with microservices).
6. Name the fitness function that will keep the choice true.

## Starting points

These are starting points, not rules. The architect moves off one when a force in the change demands it, and says which force.

| Concern | Default | Move when |
| --- | --- | --- |
| Deployment unit | Modular monolith, one deployable, modules with enforced boundaries | A module needs independent deploys, scaling, a different runtime, or a separate team cadence |
| Inside a module | Hexagonal (ports and adapters) with the dependency rule from `hexagonal-architecture` | The module is plain CRUD with no rules; then a thin layered module is fine |
| Domain model | Entities and value objects with invariants in the type | Rules span several objects that must change together; then add an aggregate |
| Reads and writes | One model | Read shape and write shape diverge, or reads dwarf writes; then CQRS on that module only |
| Module integration | In-process call through a port | The callee must not block the caller, or several modules react to one fact; then a domain event |
| Cross-service consistency | Avoid it: keep the invariant inside one service | It cannot be avoided; then saga with compensations and the outbox |
| State history | Current state in tables, plus an audit trail when required | The history itself is the product (ledger, compliance replay); then event sourcing |
| Remote calls | Timeout, bounded retry with backoff and jitter, idempotency key | Fan-out or a slow dependency can cascade; add circuit breaker and bulkhead |

Microservices, event sourcing, and CQRS are costs. Approve them only with the force named in the decision.

## Rules

- The dependency rule holds: source dependencies point inward, toward policy. Domain code does not import a framework, a driver, or a transport type.
- One owner per piece of data. Another module reads it through that owner's port or an event it publishes, never its tables.
- A bounded context has one ubiquitous language. A term that means two things is two contexts, or one is wrong.
- A boundary to a foreign model (legacy system, partner API) gets an anti-corruption layer that translates at the edge.
- Every message consumer is idempotent. Every state change that also publishes uses the transactional outbox, or the publish can be lost or duplicated.
- Every remote call has a timeout. A retry is bounded and only retries an idempotent operation.
- A pattern the repository already uses wins over a better one it does not use, unless the change is a migration the user asked for.
- Replace a legacy part with the strangler fig or branch by abstraction, in steps that each ship.

## Enforce the boundaries

Boundaries that are not checked decay. Use the check the repository already runs; when none exists, name the missing one in `Risk` instead of adding a tool mid-change.

| Stack | Fitness function |
| --- | --- |
| Kotlin | Gradle modules with `implementation` edges, Konsist or ArchUnit rules |
| Java | Maven or Gradle modules, ArchUnit, Spring Modulith `verify()` |
| React | Feature folders with an `index.ts` public surface, ESLint `no-restricted-imports` or dependency-cruiser |

## In the architecture gate

Add these lines to the decision record (`architect-workflow/templates/decision.md`):

```text
Requirements: <use cases and quality-attribute scenarios this decision rests on>
Forces: <top quality attributes, ranked, at most three>
Style: <style from STYLES.md> — <why it fits the forces>; "unchanged" when the change stays inside the current style
Patterns: <pattern from CATALOG.md> — <force it answers>; one line per pattern
Rejected: <style or pattern> — <why not now>
Fitness: <check that keeps the choice true, or the missing one>
Twelve-factor: factors this change touches, or none
Security: threat model from security-architect, or "not needed" with the reason
```

A decision that changes the style, or adds a service, a broker, CQRS, or event sourcing, without `Forces` and `Rejected` lines is `changes required`.

## Sources

*Software Architecture in Practice* (Bass, Clements, Kazman) for quality-attribute scenarios, *Pattern-Oriented Software Architecture* volume 1 (Buschmann et al.), the Azure Architecture Center cloud design patterns, ports and adapters (Cockburn), *Clean Architecture* (Martin), *Domain-Driven Design* (Evans) and *Implementing Domain-Driven Design* (Vernon), *Patterns of Enterprise Application Architecture* and the strangler fig (Fowler), *Enterprise Integration Patterns* (Hohpe, Woolf), *Building Microservices* (Newman), *Microservices Patterns* and microservices.io (Richardson), *Release It!* (Nygard), *Fundamentals of Software Architecture* (Richards, Ford), *Building Evolutionary Architectures* (Ford, Parsons, Kua).
