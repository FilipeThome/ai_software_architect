# Tactical design

Tactical patterns shape the model inside one bounded context. Use them in core contexts. Supporting and generic contexts usually need less.

The architect names aggregates, invariants, events, and consistency. The implementer picks the code shape (see `design-patterns`).

## Building blocks at a glance

```mermaid
flowchart TB
    AS[Application service] -->|loads / saves| R[Repository port]
    AS -->|calls| AR[Aggregate root]
    AS -->|calls| DS[Domain service]
    R -->|returns| AR
    AR --> E[Entity]
    AR --> VO[Value object]
    E --> VO
    AR -->|records| DE[Domain event]
    F[Factory] -->|creates valid| AR
    SP[Specification] -->|evaluates| AR
```

## Entity

- Has identity that stays the same while attributes change.
- Equality is by identity only.
- Exposes behavior named in the language, not setters.
- Guards its own invariants in every method.
- Generate identity early (UUID, ULID, or a domain key), not by the database, when events or other aggregates need it before save.

Violation signals: public setters; `equals` over all fields; a `status` field changed from outside; identity assigned by ORM after save while events already need it.

## Value object

- Immutable. Compared by all attributes. No identity.
- Validates in its constructor or factory; an invalid instance cannot exist (`engineering-principles` DES-ILLEGAL, DES-PARSE).
- Carries behavior: `Money.add`, `DateRange.overlaps`, `Email.domain`.
- Replace primitives: `OrderId`, `Quantity`, `Percentage`, `Currency`.

```kotlin
@JvmInline value class Quantity(val value: Int) {
    init { require(value > 0) { "quantity must be positive" } }
    operator fun plus(other: Quantity) = Quantity(value + other.value)
}
```

Violation signals: `String email`, `BigDecimal amount` with a separate `String currency`; validation repeated in several services (primitive obsession).

Prefer value objects over entities. Model as entity only when identity matters over time.

## Aggregate

An aggregate is a consistency boundary: a root entity plus the entities and value objects that must stay consistent together. Outside code holds a reference only to the root.

### Vernon's four rules

| Rule | Meaning | Violation signal |
| --- | --- | --- |
| 1. Model true invariants in consistency boundaries | Put inside only what must be consistent at commit | Objects inside that no invariant connects |
| 2. Design small aggregates | Root plus minimal value objects; most aggregates have one entity | Loading hundreds of children to add one; lock contention |
| 3. Reference other aggregates by identity | Hold `CustomerId`, not `Customer` | Navigating from one root into another root's internals |
| 4. Use eventual consistency outside the boundary | Other aggregates update in later transactions via events | One transaction saves two roots |

Exception test for rule 4: ask "Whose job is it to make this consistent?" If the user performing the action owns the rule, transactional consistency may be justified. If another user or the system owns it, use eventual consistency.

### Sizing procedure

1. List the invariants from the requirements as sentences: "An order total never exceeds the credit limit."
2. For each invariant, list the data it reads at commit time.
3. Group data that one invariant needs together. Each group is a candidate aggregate.
4. Split any group where the business accepts a delay. Ask: "Is it acceptable if this is true N seconds later?"
5. Check concurrency: two users editing different parts of one aggregate cause conflicts. Split if that is common.
6. Check size: a collection that grows without bound (order lines in a year-long contract, comments on a post) must not be inside. Make it its own aggregate referencing the root by id.
7. Pick the root: the entity whose identity outside code uses.

### Rules

- Change one aggregate per transaction. Exceptions need a recorded reason.
- Only the root is reachable from outside. Children are changed through root methods.
- The root enforces every invariant before returning.
- Use optimistic concurrency (a version field) on the root.
- Delete as a unit. Children have no life without the root.
- No repository for children.

```kotlin
class Order private constructor(val id: OrderId, private val lines: MutableList<OrderLine>, private var status: OrderStatus) {
    fun addLine(product: ProductId, qty: Quantity, price: Money) {
        check(status == OrderStatus.DRAFT) { "only draft orders change" }
        lines += OrderLine(product, qty, price)
        check(total() <= MAX_TOTAL) { "order total limit" }
    }
}
```

## Invariants

- An invariant is a rule that must hold after every transaction. Write each one as a sentence in the decision.
- Classify: immediate (inside one aggregate) or eventual (across aggregates, with a stated delay).
- Enforce immediate invariants in the aggregate, never in controllers, validators, or database triggers only.
- Input validation (format, presence) is not an invariant. It belongs at the edge or in value objects.
- Set-based invariants ("email unique across users") do not fit one aggregate. Options: a unique index plus a mapped error; a dedicated aggregate for the set (`UsernameRegistry`); or detect and compensate. Record which.

## Domain events

- A fact that already happened, named in past tense in the language: `OrderPlaced`, `PaymentRefused`.
- Immutable. Carries the aggregate id, the occurrence time, and the data consumers need.
- Recorded by the aggregate during a method call; published after the transaction commits.
- Inside a context: in-process dispatch is fine. Across contexts: an integration event in the published language, via the transactional outbox (CATALOG.md).
- Separate domain events (internal model) from integration events (public contract). Translate at the boundary.
- Consumers are idempotent.

Violation signals: `UpdateOrderEvent`, `SendEmailEvent` (commands in disguise); events published before commit; internal entity serialized as a public event.

## Eventual consistency between aggregates

```mermaid
sequenceDiagram
    participant UC as PlaceOrder use case
    participant O as Order aggregate
    participant OB as Outbox
    participant H as Reserve-stock handler
    participant S as Stock aggregate
    UC->>O: place()
    O-->>UC: OrderPlaced recorded
    UC->>OB: save Order + OrderPlaced (one transaction)
    OB-->>H: OrderPlaced (at least once)
    H->>S: reserve(orderId, lines)
    S-->>H: StockReserved or StockShortage
```

Rules:

- Each step is its own transaction on one aggregate.
- State the maximum acceptable delay and the failure path (retry, compensation, human task).
- A multi-step business process gets a process manager or saga with explicit states (CATALOG.md).
- Model the intermediate states in the language: `PendingStock`, `Confirmed`, `Rejected`.

## Repository

- One repository per aggregate root. The interface (port) lives in the domain or application layer; the implementation in an adapter.
- Collection semantics: `byId`, `save`, `remove`. Add query methods only for use cases that load aggregates to change them.
- Returns whole aggregates, never partial ones.
- Read-only screens may bypass repositories with a query service or read model (CQRS-lite).
- No ORM types in the interface. No `findByStatusAndCreatedAtBetween` sprawl; use a specification or a read model.

Violation signals: a repository per table; `OrderLineRepository`; repositories returning DTOs for commands; generic `Repository<T>` with every CRUD method exposed.

## Domain service

- A stateless operation in the language that does not belong to one entity or value object: `TransferService.transfer(from, to, amount)`, `PricingPolicy.priceFor(cart)`.
- Takes and returns domain types. No transport, no persistence calls unless through a domain port.
- Use sparingly. Violation signal: domain services holding most rules while entities hold none (anemic model).

## Application service

- One method per use case. Loads aggregates, calls domain behavior, saves, publishes.
- Owns the transaction, authorization check, and idempotency key.
- Contains no business rules. Violation signal: `if` on domain state inside it.
- Takes commands (simple DTOs), returns ids or results, not entities.

## Factory

- Creates an aggregate in a valid state when construction is complex or needs other information.
- Forms: a static method on the root (`Order.place(...)`), a factory class, or a factory method on another aggregate (`Customer.openAccount(...)`).
- Reconstitution from storage is a separate path that does not re-run creation rules or raise creation events.

## Specification

- A named, composable predicate: `isSatisfiedBy(candidate)`, with `and`, `or`, `not`.
- Uses: validation ("order is shippable"), selection (query criteria), and creation to order.
- Use when the same rule appears in a check and in a query, or when rules combine in many ways.
- Avoid for a single `if` used once (`engineering-principles` DES-YAGNI).

## Modules

- Group by domain concept, not by pattern. `ordering/`, `pricing/`, not `entities/`, `services/`, `repositories/`.
- Module names are in the language.
- Low coupling between modules; high cohesion inside. Enforce with the checks in `hexagonal-architecture` REFERENCE.md.

## Tactical anti-patterns

| Anti-pattern | Signal | Fix |
| --- | --- | --- |
| Anemic model | Getters, setters, rules in services | Move rules to methods on entities and value objects |
| God aggregate | One root for the whole context | Re-run sizing; split by invariant |
| Leaking children | Outside code holds `OrderLine` | Return value copies; change through the root |
| Lazy-loading as design | Navigation across roots works only via ORM proxies | Reference by id; load in the use case |
| Persistence-shaped model | Entities mirror tables; join tables as entities | Map in the adapter; model the language |
| Transaction spanning roots | Two `save` calls in one commit | Domain event plus a second transaction |
| Primitive obsession | `String` ids, `double` money | Value objects |
| Event storm of CRUD | `OrderUpdated` with the full object | Name the business fact that happened |

## Output checklist for one core context

- Aggregates with root, members, and the invariants each enforces.
- Each invariant marked immediate or eventual with a delay.
- Domain events with producer and consumers; integration events separated.
- Repository per root; read models named where queries bypass them.
- Set-based invariants with the chosen enforcement.
