# Hexagonal architecture reference

## Ports and Adapters (Cockburn)

Intent: let the application be driven equally by users, programs, tests, or batch scripts, and be developed and tested in isolation from its run-time devices and databases.

| Term | Meaning | Example |
| --- | --- | --- |
| Application (hexagon) | The core: use cases and domain | `ordering` |
| Driving (primary) port | Interface the outside calls to use the application; provided by the core | `PlaceOrder` |
| Driving (primary) adapter | Converts an outside request into a call on a driving port | REST controller, CLI, message listener, test |
| Driven (secondary) port | Interface the core requires; declared by the core in its own terms | `OrderRepository`, `PaymentAuthorizer`, `Clock` |
| Driven (secondary) adapter | Implements a driven port with a technology | JPA repository, HTTP client, in-memory fake |
| Configurator | Composition root that picks adapters and plugs them into ports at start | `main`, Spring `@Configuration`, DI module |

```mermaid
flowchart LR
    subgraph Driving adapters
        REST[REST controller]
        MQ[Message listener]
        T[Test]
    end
    subgraph Hexagon
        DP[[Driving port: PlaceOrder]]
        UC[Use case]
        D[Domain model]
        NP[[Driven port: OrderRepository]]
        PP[[Driven port: PaymentAuthorizer]]
        DP --> UC --> D
        UC --> NP
        UC --> PP
    end
    subgraph Driven adapters
        DB[(JPA adapter)]
        PAY[Payment HTTP adapter]
    end
    REST --> DP
    MQ --> DP
    T --> DP
    DB -. implements .-> NP
    PAY -. implements .-> PP
```

Rules from the pattern:

- The hexagon's shape is arbitrary; the number of sides means "several ports", not six.
- A port is a purposeful conversation, not one interface per adapter. Several adapters fit one port.
- Every driven port gets a test double so the hexagon runs with no infrastructure.
- Driving side: the adapter depends on the port. Driven side: the adapter implements the port. Both arrows point into the hexagon.

## Onion (Palermo)

Concentric rings: domain model at the center, then domain services, then application services; UI, infrastructure, and tests on the outside.

Tenets:

1. The application is built around an independent object model.
2. Inner layers define interfaces; outer layers implement them.
3. Coupling is toward the center.
4. Application core code can compile and run separate from infrastructure.

Onion adds explicit inner rings to ports and adapters. Use it when the domain is rich enough to separate domain services from application services.

## Clean Architecture (Martin)

```mermaid
flowchart TB
    FW["Frameworks and drivers: web, DB, UI, devices"] --> IA["Interface adapters: controllers, presenters, gateways"]
    IA --> UC["Use cases: application business rules"]
    UC --> EN["Entities: enterprise business rules"]
```

- **Dependency rule**: source code dependencies point only inward. Nothing in an inner circle knows a name from an outer circle: no class, function, variable, or data format.
- **Entities**: enterprise-wide rules; would exist without the application.
- **Use cases**: application-specific rules; orchestrate entities; define input ports and output ports (boundaries).
- **Interface adapters**: convert data between use-case format and external format (controllers, presenters, gateways, view models).
- **Frameworks and drivers**: glue code only.
- **Crossing boundaries**: control flow may go outward (use case calls a gateway); the source dependency is inverted with an interface owned by the inner ring (DIP, `engineering-principles` DES-DIP).
- **Data across boundaries**: simple structures or the inner ring's types. Never pass an ORM row or a framework request inward.
- **Humble object**: split hard-to-test behavior (presenter vs view, gateway vs database) so the testable part holds the logic.
- **Screaming architecture**: top-level folders name the use cases and domain, not the framework.

## Variants compared

| Aspect | Ports and adapters | Onion | Clean | Functional core, imperative shell | Vertical slice |
| --- | --- | --- | --- | --- | --- |
| Core idea | Inside vs outside via ports | Concentric rings, model at center | Four circles plus dependency rule | Pure decisions inside, effects outside | Cut by feature, not by layer |
| Rings inside the core | Not prescribed | Domain model, domain services, app services | Entities, use cases | Pure functions over values | Per slice, as needed |
| Best for | Many drivers or infrastructures | Rich domain | Large systems, many teams | Rule-heavy logic, simple I/O | CRUD-heavy apps, features rarely share rules |
| Cost | Ports, adapters, mapping | Plus ring discipline | Plus presenters and boundary models | Rewriting stateful logic as data in, data out | Duplication across slices; rules scatter if domain is rich |
| Test style | Core with fakes on driven ports | Same | Same | Unit tests with no doubles on the core; few integration tests on the shell | One test per slice, often end-to-end through the slice |

They are compatible. A common combination: ports and adapters at the module edge, onion rings inside, functional core inside the domain, vertical slices for the application layer.

### Functional core, imperative shell

- Core: pure functions. Input: values. Output: values or decisions (`Decision = Approve | Reject(reason)`, events to emit).
- Shell: reads state, calls the core, performs the effects the decision names. Few branches.
- Test the core with plain values; test the shell with a few integration tests.

```typescript
// core: pure
export function decide(order: Order, stock: Stock): Decision { /* rules only */ }
// shell: effects
const decision = decide(await orders.byId(id), await stock.forOrder(id));
await apply(decision); // save, publish
```

### Vertical slice versus hexagonal

- Vertical slice: one folder per request (`PlaceOrder/` with endpoint, handler, data access). Minimizes coupling between features; maximizes coupling inside one feature.
- Choose slices when features share no invariants and change independently.
- Choose hexagonal when invariants cross features; slices then call a shared domain ring.
- Hybrid: slices as driving adapters plus use cases; one shared domain and driven ports per module.

## Component principles (Martin)

Cohesion: which classes go into one component (module, package, jar, crate).

| Principle | Statement | Violation signal |
| --- | --- | --- |
| REP, Reuse/Release Equivalence | The unit of reuse is the unit of release; a component's classes are versioned and released together | Consumers copy files from a module instead of depending on a version |
| CCP, Common Closure | Group classes that change for the same reason at the same time (SRP for components) | One feature change touches five modules |
| CRP, Common Reuse | Do not force users to depend on things they do not use (ISP for components) | Importing a module pulls in a database driver the caller never uses |

The tension triangle: REP and CCP make components larger; CRP makes them smaller. Early projects favor CCP (developability); mature, reused components move toward REP and CRP.

Coupling: how components relate.

| Principle | Statement | Violation signal |
| --- | --- | --- |
| ADP, Acyclic Dependencies | No cycles in the component graph | A cycle in Gradle, Maven, import graph, or crate graph; break it with DIP or a new component |
| SDP, Stable Dependencies | Depend in the direction of stability. Instability I = Ce / (Ca + Ce) | A stable component (many dependents) depends on a volatile one |
| SAP, Stable Abstractions | A component is as abstract as it is stable. Abstractness A = abstract types / total types | Stable and concrete (zone of pain), or unstable and abstract (zone of uselessness) |

Main sequence: keep D = |A + I - 1| near 0. Measure with the build graph (Ca: incoming, Ce: outgoing). In hexagonal terms: the domain is stable and abstract enough; adapters are unstable and concrete; nothing stable depends on an adapter.

## Layouts per stack

Name modules after the bounded context and the ring. Prefer build modules for hard edges.

Kotlin or Java, Gradle (Maven: same modules as `<module>` entries):

```text
ordering/
  ordering-domain/          # entities, value objects, domain events, driven port interfaces; no framework
  ordering-application/     # use cases (driving ports + implementations); depends on domain
  ordering-adapter-web/     # controllers, request/response DTOs; depends on application
  ordering-adapter-persistence/  # JPA entities, mappers, repository adapters; depends on domain
  ordering-adapter-messaging/    # listeners, outbox relay
  ordering-bootstrap/       # Spring Boot main, configuration (configurator); depends on all
```

Single module variant: packages `ordering.domain`, `ordering.application`, `ordering.adapter.in.web`, `ordering.adapter.out.persistence`, enforced by ArchUnit or Konsist. Spring Modulith: one top-level package per module, `internal` sub-packages hidden.

TypeScript (Node):

```text
src/ordering/
  domain/            # order.ts, money.ts, events.ts; no imports from outside domain
  application/       # place-order.ts (use case), ports.ts (driven port interfaces)
  adapters/
    http/            # routes, schema validation (zod)
    persistence/     # prisma or sql repositories implementing ports
  index.ts           # public surface of the module
src/main.ts          # composition root
```

Go:

```text
internal/ordering/
  domain/            # types and rules; standard library only
  app/               # use cases; driven port interfaces defined here, at the consumer
  adapter/
    httpapi/         # net/http handlers
    postgres/        # implements app ports
cmd/ordering/main.go # wiring (configurator)
```

Go rule: define interfaces where they are used (consumer side), keep them small; `internal/` blocks imports from outside the module.

Python:

```text
src/ordering/
  domain/            # dataclasses, rules; no framework imports
  application/       # use cases; ports as typing.Protocol or abc.ABC
  adapters/
    api/             # FastAPI routers, pydantic schemas
    db/              # SQLAlchemy models, mappers, repositories
  bootstrap.py       # composition root
```

Rust (Cargo workspace; crate edges enforce the rule at compile time):

```text
Cargo.toml           # [workspace] members
crates/
  ordering-domain/   # no I/O dependencies; ports as traits
  ordering-app/      # use cases; depends on domain
  ordering-http/     # axum handlers; depends on app
  ordering-postgres/ # sqlx adapters implementing domain traits
  ordering-bin/      # main, wiring
```

## Testing per ring

| Ring | Test type | Doubles | Speed |
| --- | --- | --- | --- |
| Domain | Unit tests on behavior and invariants | None; plain values | Milliseconds |
| Application (use cases) | Unit tests through the driving port | Fakes for driven ports (in-memory repository, fixed clock) | Milliseconds |
| Driven adapters | Integration tests against real technology (Testcontainers, local broker) | None for the technology | Seconds |
| Driven ports | Contract tests: one shared suite run against the fake and the real adapter | The suite is the contract | Both |
| Driving adapters | Slice tests: HTTP or message in, port mocked or faked; check mapping, status codes, validation | Fake use case | Fast |
| Cross-service | Consumer-driven contract tests (Pact, Spring Cloud Contract) | Provider stub | Fast |
| Whole module | A few end-to-end tests through the configurator | None | Slow; keep few |

Rules:

- The fake and the real adapter pass the same contract suite. Otherwise the fast tests lie.
- Prefer fakes over mocks for driven ports (`engineering-principles` TST-DOUBLES). Mock only to verify a call that is the behavior (a sent notification).
- Test pyramid: most tests on domain and use cases (TST-PYRAMID).
- Architecture tests (below) run in the normal test command.

## Enforcement

| Stack | Tool | Rule to write |
| --- | --- | --- |
| Java, Kotlin | ArchUnit | `layeredArchitecture()` or `onionArchitecture()`; `noClasses().that().resideInAPackage("..domain..").should().dependOnClassesThat().resideInAnyPackage("org.springframework..", "jakarta.persistence..")`; `slices().should().beFreeOfCycles()` |
| Kotlin | Konsist | `Konsist.scopeFromProject().assertArchitecture { domain.dependsOnNothing(); application.dependsOn(domain) }` |
| Spring (Java, Kotlin) | Spring Modulith | `ApplicationModules.of(App::class.java).verify()`; module API in the top package, `internal` hidden |
| Java, Kotlin | Gradle or Maven modules | `implementation` edges only inward; no `api` leak of adapter types |
| TypeScript | dependency-cruiser | `forbidden` rule: `from: { path: "domain" }, to: { pathNot: "domain" }`; `no-circular` |
| TypeScript | ESLint | `no-restricted-imports`, or `eslint-plugin-boundaries` element types |
| Python | import-linter | `layers` contract `adapters > application > domain`; `forbidden` contract domain -> fastapi, sqlalchemy |
| Go | go-arch-lint | `.go-arch-lint.yml` components and `mayDependOn`; plus `internal/` visibility |
| Rust | Cargo workspace | Domain crate has no I/O dependencies in `Cargo.toml`; optional `cargo-deny` bans |

Run the check in CI and in the default test command. A rule that only runs on demand decays.

## Common mistakes

| Mistake | Signal | Fix |
| --- | --- | --- |
| Anemic domain model | Domain classes are data; use cases hold rules | Move rules to entities and value objects (`domain-driven-design` TACTICAL.md) |
| Leaking ORM entities | `@Entity` classes in domain; lazy-loading exceptions in use cases | Separate persistence model plus mapper in the adapter; or record the compromise |
| Port per table | `OrderRowRepository`, `OrderLineRowRepository` | One port per aggregate or per core need |
| Generic CRUD ports | `Repository<T, ID>` with every method exposed | Narrow ports with only the operations use cases call |
| Ports named after tech | `KafkaPublisher`, `S3Port` | Name by need: `PublishOrderEvents`, `StoreInvoices` |
| Transport types inward | `HttpServletRequest`, `ResponseEntity`, `Context` in use cases | Map in the driving adapter to a command |
| Use case calls use case | Chains of application services | Extract a domain service or a domain event |
| Validation only at the edge | Domain accepts invalid state when called from a job | Invariants in the domain; format checks at the edge |
| Configurator logic | `if (profile == "prod")` inside adapters | Choose adapters in the configurator; config from environment (`twelve-factor`) |
| Shared `common` module | Every module depends on it; it changes weekly | Split by closure (CCP); move code to its owner |
| Over-layering CRUD | Five mappers for a form | Use a thin layered module or vertical slice |
| Package-only boundaries | Rules in a README only | Add the enforcement rule above |
