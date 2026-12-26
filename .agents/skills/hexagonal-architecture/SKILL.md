---
name: hexagonal-architecture
description: Inside-a-module architecture in depth. Ports and Adapters (Cockburn, with driving and driven ports, primary and secondary adapters, configurator), Onion (Palermo), Clean Architecture (Martin, with the dependency rule, entities, use cases, interface adapters, frameworks, and the component principles REP, CCP, CRP, ADP, SDP, SAP), functional core with imperative shell, vertical slice versus hexagonal, module layouts per stack, testing per ring, and boundary enforcement tools. Replaces the `clean-code` skill for the dependency rule and the component principles wherever other skills cite it. Use when deciding the internal structure of a module or service, when placing a port, when choosing module or package edges, or when a reviewer flags a dependency that points outward.
disable-model-invocation: true
---

# Hexagonal architecture

The application core holds policy. Everything else is a detail plugged in through a port. Source dependencies point inward, toward policy.

The one-line entries are in [CATALOG.md](../architecture-patterns/CATALOG.md#application-structure) and [STYLES.md](../architecture-patterns/STYLES.md). This skill gives the procedure and the depth. Where another skill cites `clean-code` for the dependency rule or the component principles, use this skill.

- [REFERENCE.md](REFERENCE.md): the four variants compared, component principles, folder trees per stack, testing per ring, enforcement tools, common mistakes.

## When to use

- A module has business rules worth testing without a database, a web server, or a broker.
- A module talks to more than one driver (HTTP, CLI, messages, scheduler) or more than one infrastructure (database, partner API).
- A core or complex supporting bounded context (see `domain-driven-design`).
- A reviewer finds a domain class importing a framework, driver, or transport type.

## Decision procedure

1. Classify the module with `domain-driven-design`: core, supporting, or generic. Generic: an adapter behind a port, no ring structure. Plain CRUD supporting: thin layered or vertical slice.
2. List the drivers: who calls the module (UI, REST, gRPC, consumer, job, test). Each becomes a driving adapter on a driving port (use case).
3. List the driven needs: what the module calls (persistence, messaging, clock, partner API, identity). Each becomes a driven port owned by the core, named by the core's need (`LoadOrder`, `PublishEvents`), not by the technology.
4. Pick the variant from [REFERENCE.md](REFERENCE.md#variants-compared). Default: ports and adapters with a domain ring inside (onion-style). Pure logic with heavy I/O at edges: functional core, imperative shell. Features that share no rules: vertical slices, each slice still keeps I/O at its edge.
5. Choose the physical layout per stack from [REFERENCE.md](REFERENCE.md#layouts-per-stack). Prefer build-module edges over package conventions when the stack supports them.
6. Name the configurator: the composition root that wires adapters to ports (Spring context, `main`, DI container).
7. Name the fitness function from [REFERENCE.md](REFERENCE.md#enforcement). No check exists: record it in `Risk`.
8. Plan the tests per ring.

## Rules

| Rule | Violation signal |
| --- | --- |
| Dependency rule: source dependencies point inward (`engineering-principles` ARC-DEP) | Domain imports `jakarta.persistence`, `org.springframework`, `express`, `sqlalchemy`, `net/http` |
| The core owns every port interface | A port interface in the adapter package; core imports an SDK type |
| Ports speak the domain language | `saveRow(Map)`, `executeSql`, `HttpResponse` in a port signature |
| One driving port per use case or cohesive use-case group | One `OrderService` port with forty methods |
| Adapters hold no business rules | `if` on domain state in a controller or repository adapter |
| Data crossing a boundary is in the inner ring's shape | ORM entity or JSON DTO passed into the domain |
| Wiring lives only in the configurator | `new PostgresRepository()` inside a use case |
| No cycles between modules (ARC-ACYC, ADP) | Gradle or import cycle; `shared` module importing a feature |
| The boundary is checked by a build or test | Layout by convention only, no ArchUnit, Konsist, or linter rule |

## Trade-offs and when not to use

- Ports and mappers cost code. A CRUD module with no rules pays it for nothing; use layered or vertical slice.
- Mapping at every ring adds development cost. Skip a ring (application and domain in one module) for small contexts.
- An interface with one implementation is fine at an architectural boundary; it is waste inside the core (`engineering-principles` DES-YAGNI).
- Strict rings can fight frameworks that want annotations on domain types. Decide once: pure domain plus mapping, or annotated domain as a recorded compromise.
- A pure functional core needs effects pushed out; long workflows with many I/O decisions may read better as an imperative use case over ports.

## Anti-patterns

- **Port per table** or per CRUD method: ports follow use cases and needs, not the schema.
- **Leaking ORM entities**: the JPA or Prisma entity is the domain model.
- **Anemic core**: rules live in use cases or adapters; the domain is data.
- **Hexagon in name only**: `ports/` folder, but the domain imports the framework.
- **Mapper explosion**: four DTO types per field with no boundary between them.
- **Shared kernel as dumping ground**: a `common` module every module depends on and changes.
- **Framework as configurator everywhere**: component scanning across rings so wiring is invisible.

## Record in the decision

Add these lines to the decision record next to the `architecture-patterns` lines:

```text
Inner style: ports-and-adapters | onion | clean | functional-core | vertical-slice | layered: <force>
Rings: <ring>: <module or package>: may depend on <rings>
Driving ports: <UseCase>: <adapters that call it>
Driven ports: <Port>: <adapter>: <technology>
Configurator: <composition root>
Layout: <build modules or packages per stack>
Fitness: <ArchUnit | Konsist | Spring Modulith | dependency-cruiser | import-linter | go-arch-lint | cargo workspace>: <rule>
Tests: core <unit>; adapters <contract or integration>; end-to-end <scope>
Compromises: <rule bent>: <why>: <how contained>
```

A decision for a core module with no `Fitness` line, or with a domain ring that depends on a framework without a `Compromises` line, is `changes required`.

## Sources

Hexagonal Architecture (Alistair Cockburn, alistair.cockburn.us) and *Hexagonal Architecture Explained* (Cockburn, Juan Manuel Garrido de Paz), The Onion Architecture series (Jeffrey Palermo, jeffreypalermo.com), *Clean Architecture* (Robert C. Martin), *Get Your Hands Dirty on Clean Architecture* (Tom Hombergs), Functional Core, Imperative Shell (Gary Bernhardt, Destroy All Software "Boundaries" talk), Vertical Slice Architecture (Jimmy Bogard, jimmybogard.com), *Growing Object-Oriented Software, Guided by Tests* (Steve Freeman, Nat Pryce), *Domain-Driven Design* (Eric Evans), ArchUnit (archunit.org), Konsist (docs.konsist.lemonappdev.com), Spring Modulith (spring.io/projects/spring-modulith), dependency-cruiser (github.com/sverweij/dependency-cruiser), import-linter (import-linter.readthedocs.io), go-arch-lint (github.com/fe3dback/go-arch-lint), The Cargo Book on workspaces (doc.rust-lang.org/cargo).
