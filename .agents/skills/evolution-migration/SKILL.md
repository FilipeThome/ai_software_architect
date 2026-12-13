---
name: evolution-migration
description: Incremental evolution and migration of an existing system - strangler fig, branch by abstraction, parallel run, dark launching, expand and contract (parallel change), feature toggles, anti-corruption layer during migration, the monolith to modular monolith to services path, database decomposition (split table, shared database to API, synchronization through change data capture), legacy modernization with the 7 Rs of cloud migration (retire, retain, rehost, relocate, replatform, repurchase, refactor), rollback safety, and transitional architectures recorded as C4 snapshots. Use when requirements replace, split, move, or modernize a running system, or when a decision cannot ship in one safe step.
disable-model-invocation: true
---

# Evolution and migration

A running system pays the bills during the migration. Every step ships, every step can roll back, and the old path dies only when the new one is proven.

The one-line entries are in [CATALOG.md](../architecture-patterns/CATALOG.md#migration-and-evolution). This skill gives the procedure, the order, and the exit criteria.

## When to use

- The request replaces, splits, rehosts, or modernizes a running system.
- A target architecture is more than one release away from the current one.
- A schema, contract, or vendor changes while consumers keep running.
- A big-bang rewrite is proposed. Challenge it with this skill.

## Decision procedure

1. Draw the current state (T0) as a C4 container view. Mark data owners and every consumer of each interface.
2. Draw the target state (Tn). Record why it is better against the scenarios from `requirements-analysis`.
3. Pick the disposition per application with the 7 Rs. Retire and retain first; they cost least.
4. Choose the seam per step: an HTTP route (strangler fig), an interface in code (branch by abstraction), a schema (expand and contract), or a message stream (CDC).
5. Order the steps by value and risk: low-risk, high-learning slices first; the core domain once the path is proven.
6. Draw each transitional architecture (T1, T2, …) as a C4 snapshot. Each snapshot must run in production.
7. Define per step: verification (parallel run, dark launch, metrics), rollback trigger, rollback action, and exit criterion.
8. Plan the decommission. A step is done when the old path is deleted, not when the new one is live.

## Techniques

| Technique | Seam | Use when | Exit criterion |
| --- | --- | --- | --- |
| Strangler fig | Routing layer (proxy, gateway, UI shell) in front of the old system | Replacing a system by feature, at the edge | Old route receives 0% traffic for an agreed period; then delete |
| Branch by abstraction | Interface inside the codebase | Replacing a component deep inside one deployable | All callers use the abstraction; new implementation on; old code and toggle deleted |
| Parallel run | Both paths execute; old one is authoritative | Correctness is critical (pricing, billing, ledgers) | Divergence rate under threshold for N days; differences explained |
| Dark launching | New path receives a copy of real traffic; results discarded | Load and latency of the new path are unknown | New path meets the performance scenarios at production load |
| Expand and contract | Schema or contract: add new, migrate, remove old | Any breaking change to data or an API with live consumers | No reader or writer uses the old field; then remove it |
| Feature toggles | Runtime switch per user, tenant, or percentage | Decoupling deploy from release; canary by cohort | Toggle at 100% and stable; toggle removed from code |
| Anti-corruption layer | Translator at the boundary between old and new models | The legacy model must not leak into the new model | Legacy retired; ACL removed or becomes the permanent adapter |

Feature toggle categories (Pete Hodgson): release toggles (short-lived), experiment toggles (A/B), ops toggles (kill switches), permission toggles (long-lived, per cohort). Give each toggle an owner and an expiry date.

## Monolith to modular monolith to services

Do not jump from a tangled monolith to microservices. Fix the boundaries first, inside one deployable, where refactoring is cheap.

```mermaid
flowchart LR
  A["Monolith<br/>shared model, shared tables"] -->|"find contexts<br/>(domain-driven-design)"| B["Modular monolith<br/>modules, public surfaces"]
  B -->|"data ownership<br/>schema per module"| C["Modular monolith<br/>enforced by fitness functions"]
  C -->|"a force demands it<br/>(deploy cadence, scale, runtime, team)"| D["Extract one module<br/>as a service"]
  D -->|"repeat only per force"| E["Service-based or<br/>microservices"]
```

- Extract a module only when a named force requires it (see the starting points in [architecture-patterns](../architecture-patterns/SKILL.md#starting-points)).
- Extract first the module with the fewest inbound dependencies and a clear data owner. Not the core domain.
- The extracted service keeps the module's port as its contract. Callers change the adapter, not the code that uses the port.

## Database decomposition

Split the data before or with the code. A service that shares tables is not independent.

| Pattern | How | Watch out |
| --- | --- | --- |
| Schema per module | Move each module's tables to its own schema inside one database | First step; keeps transactions while ownership becomes visible |
| Split table | One table that serves two contexts becomes two tables, each owned by one context | Shared columns need one owner; the other context reads through an API or event |
| Move foreign-key relationship to code | Replace a cross-context join or FK with a lookup by ID through the owner's API | Lost referential integrity: handle missing references explicitly |
| Shared database to API (database wrapping service) | Put a service in front of the shared tables; consumers move from SQL to the API | Interim step; the API becomes the contract to keep stable |
| Database view as contract | Expose a read-only view to legacy readers while tables change behind it | Read-only; short-lived |
| Synchronize through CDC | Stream changes from the old database log (for example Debezium) to the new store | Eventual consistency; order and idempotency per key; schema of the change stream is a contract |
| Tracer write | New service writes its own store; old store stays the source of truth until reads move | Two sources of truth for a while: define which wins on conflict |
| Change data ownership | Flip the source of truth from the old store to the new one in one controlled step | Do it after parallel run shows no divergence |

## Legacy modernization: the 7 Rs

| R | Meaning | Choose when |
| --- | --- | --- |
| Retire | Turn it off | No users or no business value (see TIME "eliminate" in `enterprise-sociotechnical`) |
| Retain | Keep as is, for now | Recently upgraded, a dependency blocks it, or value does not justify the cost yet |
| Rehost | Lift and shift to new infrastructure, no change | Data center exit with a deadline; optimize later |
| Relocate | Move the platform as is (for example VMware workloads to a cloud-hosted VMware) | Hypervisor-level move with no change to the machines |
| Replatform | Lift, tinker, and shift: small changes such as a managed database | A cheap gain in operations or cost without a redesign |
| Repurchase | Replace with a commercial product or SaaS | The capability is a commodity (generic subdomain) |
| Refactor (re-architect) | Redesign, often to cloud-native | The capability is core and the current design blocks the scenarios |

## Rollback safety

- Deploy is not release. Ship the code dark, release with a toggle.
- Every data change is backward compatible for at least one release: the previous version must run on the new schema.
- Never combine a schema contraction with the code change that stops using the field. Contract in a later release.
- Keep writes reversible during cut-over: dual write through the outbox or CDC, never two independent commits.
- Define the rollback trigger as a metric (error rate, p99, divergence), not an opinion.
- Rehearse the rollback before the cut-over. An untested rollback is not a rollback.
- Keep the old path runnable until the exit criterion holds.

## Transitional architectures

Record each step as a C4 container snapshot: what runs, who owns which data, where traffic flows.

```mermaid
flowchart LR
  subgraph T1["T1: strangler routes /orders"]
    U1[Users] --> P1[Routing proxy]
    P1 -->|/orders| N1[Order service]
    P1 -->|everything else| L1[Legacy monolith]
    N1 -->|reads customers via API| L1
    L1 -.->|CDC: order changes| N1
  end
```

## Rules

| Rule | Violation signal |
| --- | --- |
| Every step ships to production and adds value | A migration plan with a 9-month step and no release |
| Every step has a rollback trigger and action | "Roll back if needed" with no metric |
| One source of truth per data item at each snapshot | Two stores both accept writes for the same entity with no winner |
| The old path is deleted at the exit criterion | Toggles, adapters, and dual writes still in code a year later |
| Schema changes are expand, migrate, contract | A column rename in one migration |
| The legacy model stops at an ACL | Legacy codes and DTOs inside the new domain |

## Trade-offs and when not to use

- Incremental migration runs two systems for months. Budget the double run cost and the double on-call.
- A small system with few users and no uptime need may be cheaper to rewrite in one step. Record why.
- Parallel run needs deterministic outputs. Side effects (emails, payments) must be suppressed on the shadow path.
- CDC couples the new store to the old schema. Treat the change stream as a temporary contract.

## Anti-patterns

- **Big-bang rewrite**: feature freeze, new system, one cut-over date.
- **Distributed monolith**: services extracted, tables still shared, deploys still coupled.
- **Eternal strangler**: the proxy routes to both systems forever; nobody owns the decommission.
- **Toggle debt**: hundreds of stale toggles; nobody knows which paths are live.
- **Dual write without outbox**: two commits, one fails, data diverges.
- **Lift and shift as modernization**: rehost recorded as done; nothing changes.

## Record in the decision

```text
Migration: <current style> -> <target style> — <force that requires it>
Disposition: <application> — <retire | retain | rehost | relocate | replatform | repurchase | refactor> — <why>
Snapshots: T0 <summary>; T1 <summary>; … Tn <summary> (C4 container view per snapshot)
Step: <Tn> — <technique> — <seam> — verify <parallel run | dark launch | metric> — exit <criterion>
Rollback: <Tn> — trigger <metric and threshold> — action <steps> — rehearsed <yes | no>
Data: <entity> — source of truth at <Tn> — sync <CDC | dual write via outbox | API> — flip at <Tn>
Toggles: <name> — <category> — owner <role> — expires <date>
Decommission: <component> — removed at <Tn> — owner <role>
```

## Sources

*Monolith to Microservices* and *Building Microservices*, 2nd edition (Sam Newman); "StranglerFigApplication", "BranchByAbstraction", "ParallelChange" (Danilo Sato), "Feature Toggles (aka Feature Flags)" (Pete Hodgson), and "Patterns of Legacy Displacement" (Ian Cartwright, Rob Horn, James Lewis) on martinfowler.com; *Working Effectively with Legacy Code* (Michael Feathers); *Refactoring Databases* (Scott Ambler, Pramod Sadalage); *Continuous Delivery* (Jez Humble, David Farley); *Accelerate* (Nicole Forsgren, Jez Humble, Gene Kim); AWS Prescriptive Guidance, "Migration strategies" (the 7 Rs), building on Gartner's 5 Rs; Debezium documentation (debezium.io); *Domain-Driven Design* (Eric Evans) for the anti-corruption layer; *Kill It with Fire* (Marianne Bellotti); *Building Evolutionary Architectures* (Ford, Parsons, Kua, Sadalage).
