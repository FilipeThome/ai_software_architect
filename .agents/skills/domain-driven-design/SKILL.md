---
name: domain-driven-design
description: Domain-driven design in depth for the architect - strategic design (subdomains, bounded contexts, ubiquitous language, every context-map relationship, Bounded Context Canvas, Core Domain Chart, distillation), tactical design (entities, value objects, aggregate rules, domain events, repositories, services, factories, specifications, modules, eventual consistency), and discovery (EventStorming, Domain Storytelling, Example Mapping, Event Modeling) simulated from written requirements. Goes deeper than the one-line DDD entries in architecture-patterns. Use when requirements describe a business domain with rules, when cutting module or service boundaries, when two models integrate, or when sizing aggregates and transactions.
disable-model-invocation: true
---

# Domain-driven design

DDD puts design effort where the business wins. Strategic design cuts the boundaries. Tactical design shapes the code inside one boundary. Discovery finds both from the requirements.

The one-line entries are in [CATALOG.md](../architecture-patterns/CATALOG.md#domain-driven-design). This skill gives the procedure, the rules, and the depth.

- [DISCOVERY.md](DISCOVERY.md): EventStorming, Domain Storytelling, Example Mapping, Event Modeling, and how an AI simulates them from written requirements.
- [STRATEGIC.md](STRATEGIC.md): subdomains, bounded contexts, language, context maps, canvas, Core Domain Chart, distillation.
- [TACTICAL.md](TACTICAL.md): building blocks, aggregate rules, events, consistency between aggregates.

Read only the file the step needs.

## When to use

- The requirements contain business rules, states, or policies, not only data entry.
- A new module, service, or public API needs a boundary.
- The same word means different things to different users.
- Two systems or teams integrate, including a legacy or partner system.
- A transaction, a lock, or a consistency rule spans several objects.

## Decision procedure

1. Discover. Run the simulated Big Picture EventStorming from [DISCOVERY.md](DISCOVERY.md) on the requirements. Output: a timeline of domain events, actors, external systems, and hot spots.
2. Classify subdomains. Mark each area core, supporting, or generic with the Core Domain Chart in [STRATEGIC.md](STRATEGIC.md). Spend design effort on core only.
3. Cut bounded contexts. Use pivotal events, language changes, and ownership of data. Fill one Bounded Context Canvas per context.
4. Map the relationships. Pick one context-map pattern per integration and name its direction (upstream, downstream).
5. Choose the internal style per context. Core with rules: rich domain model plus hexagonal (see `hexagonal-architecture`). Supporting: simple layered or transaction script. Generic: buy, or wrap a library behind a port.
6. Design aggregates for core contexts only. Run Process and Design Level EventStorming, then apply the four aggregate rules in [TACTICAL.md](TACTICAL.md).
7. Decide consistency. One aggregate per transaction. Name each rule that is eventually consistent and its maximum delay.
8. Record the decision. Ask the user about every hot spot that changes a boundary.

## Rules

| Rule | Violation signal |
| --- | --- |
| One model and one language per bounded context | A class with fields only some callers use; a term with two definitions in one module |
| A context owns its data | Another module reads its tables or joins across schemas |
| Every integration has a named context-map pattern | Calls between contexts with no stated direction or translation |
| A foreign model stops at an anti-corruption layer | Partner DTOs or legacy codes inside domain code |
| Invariants live in the aggregate that owns them | Validation in controllers; services that check then set fields |
| One aggregate per transaction | A use case that saves two aggregate roots in one commit |
| Reference other aggregates by identity | An aggregate holds an object reference to another root |
| Names come from the domain experts | `Manager`, `Processor`, `Data`, `Info` in domain code |

## Trade-offs and when not to use

- DDD costs modelling time. A CRUD form over a table does not need aggregates; use a transaction script or active record.
- Generic subdomains (auth, email, payments gateway) get no custom model. Buy or adopt.
- Many small contexts raise integration cost. Start with fewer, larger contexts inside a modular monolith; split when language or ownership diverges.
- Eventual consistency between aggregates adds failure modes. Accept it only where the business tolerates the delay.
- Without access to domain experts, the language is a guess. Mark it as an assumption in the decision.

## Anti-patterns

- **Anemic domain model**: entities with getters and setters, all rules in services.
- **Big ball of mud with DDD names**: packages named after contexts, but shared tables and shared entities.
- **One enterprise model**: one `Customer` class for sales, billing, and support.
- **Aggregate as object graph**: the root loads everything it can reach.
- **Tactical first**: entities and repositories before anyone names the contexts.
- **Shared kernel by default**: a common library that every context changes.
- **Events as commands**: `SendEmailEvent` instead of `OrderPlaced`.

## Record in the decision

Add these lines to the decision record next to the `architecture-patterns` lines:

```text
Subdomains: <name> — core | supporting | generic — <why>; one line each
Contexts: <context> — <purpose> — owns <data> — team <owner>
Context map: <upstream> -> <downstream> — <pattern> — <translation or contract>
Language: <term> — <meaning in context>; new or changed terms only
Aggregates: <root> — invariants <list> — size <entities inside>
Consistency: <rule> — immediate | eventual (<max delay>) — <mechanism>
Events: <EventName> — published by <context> — consumed by <contexts>
Hot spots: <open question> — <owner> — <blocks what>
```

A decision for a core context with no `Aggregates` and `Consistency` lines is `changes required`.

## Sources

*Domain-Driven Design: Tackling Complexity in the Heart of Software* (Eric Evans), *Implementing Domain-Driven Design* and *Domain-Driven Design Distilled* (Vaughn Vernon), *Learning Domain-Driven Design* (Vlad Khononov), *Patterns, Principles, and Practices of Domain-Driven Design* (Scott Millett, Nick Tune), Domain-Driven Design Reference (Evans), DDD Crew Bounded Context Canvas and Core Domain Chart (github.com/ddd-crew), *Introducing EventStorming* (Alberto Brandolini), *Domain Storytelling* (Stefan Hofer, Henning Schwentner), Example Mapping (Matt Wynne, Cucumber), Event Modeling (Adam Dymitruk, eventmodeling.org), *Team Topologies* (Matthew Skelton, Manuel Pais).
