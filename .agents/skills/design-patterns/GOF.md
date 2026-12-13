# Gang of Four patterns

Each entry: intent in one line, use when, avoid when, and the idiom per stack. The idiom is usually lighter than the class diagram in the book; prefer it.

## Creational

### Abstract Factory
- Intent: create families of related objects without naming their concrete classes.
- Use: several products must stay consistent with each other (a UI theme, a cloud provider's clients).
- Avoid: one product, or one variant.
- Kotlin/Java: an interface with one method per product; one implementation per family, chosen by DI profile or configuration.
- React: a context that provides a family of components or clients (theme, design-system provider).

### Builder
- Intent: construct a complex object step by step and separate construction from representation.
- Use: many optional parameters, or a valid object needs staged assembly.
- Avoid: in Kotlin for plain data; named and default arguments already solve it.
- Kotlin: named and default arguments, `apply {}`, a type-safe DSL with `@DslMarker` for nested structures.
- Java: a static nested `Builder` or Lombok `@Builder`; records with a compact constructor for validation.
- React: props with defaults; a builder only for complex query or request objects.

### Factory Method
- Intent: let a subclass or a function decide which concrete type to create.
- Use: the creator knows when to create, not what.
- Avoid: one concrete type that will not change.
- Kotlin: a top-level function, a companion `operator fun invoke`, or `fun interface` factories.
- Java: static factory methods (`of`, `from`, `parse`) per *Effective Java*; Spring `@Bean` methods.
- React: a function that returns the right component or hook for a mode.

### Prototype
- Intent: create new objects by copying an existing one.
- Use: construction is expensive, or a configured template is cloned and tweaked.
- Avoid: `Cloneable` in Java; it is broken.
- Kotlin: `data class` `copy(...)`.
- Java: records with a `with`-style method, or a copy constructor.
- React: spread `{...state, field}` for immutable updates.

### Singleton
- Intent: one instance with a global access point.
- Use: almost never directly. A single-instance DI scope gives the benefit without the global.
- Avoid: mutable state, hidden dependencies, test isolation problems.
- Kotlin: `object` only for stateless helpers; otherwise a Spring bean (singleton scope is the default).
- Java: a Spring bean; if you must, an `enum` singleton.
- React: a module-level instance for a client (for example one query client), provided through context for testability.

## Structural

### Adapter
- Intent: make an incompatible interface fit the one the client expects.
- Use: integrating a library, a legacy module, or a partner API.
- Avoid: when you own both sides; change the interface instead.
- Kotlin/Java: a class implementing your port and delegating to the foreign client; Kotlin extension functions for small conversions.
- React: a mapper between the API DTO and the view model, at the data-fetching boundary.

### Bridge
- Intent: split an abstraction from its implementation so both vary independently.
- Use: two independent dimensions of variation (notification type × channel).
- Avoid: one dimension; then it is just Strategy.
- Kotlin/Java: the abstraction holds an interface reference to the implementor, injected by constructor.

### Composite
- Intent: treat individual objects and compositions the same way through one interface.
- Use: trees (menus, org charts, pricing rules, file systems).
- Avoid: flat lists.
- Kotlin: a sealed interface with `Leaf` and `Group` cases and recursive functions.
- Java: sealed interface plus records (Java 17+).
- React: the component tree itself; `children` composition.

### Decorator
- Intent: add responsibilities to an object dynamically without subclassing.
- Use: stacking cross-cutting behavior (caching, metrics, retry) around a port.
- Avoid: deep stacks that hide what runs.
- Kotlin: class delegation `class Cached(private val inner: Repo) : Repo by inner` overriding only what changes; higher-order functions.
- Java: a wrapper implementing the same interface; Spring AOP for broad concerns.
- React: prefer hooks and composition; higher-order components only for legacy code.

### Facade
- Intent: give a simple interface to a complex subsystem.
- Use: callers repeat the same multi-step choreography.
- Avoid: a facade that grows into a god object.
- Kotlin/Java: an application service exposing one use case.
- React: a custom hook (`useCheckout`) or an API module that hides several calls.

### Flyweight
- Intent: share fine-grained objects to save memory.
- Use: very many small immutable objects with shared intrinsic state.
- Avoid: until a profiler shows the memory cost.
- JVM: interning, caches of value objects, `Integer.valueOf` style caches.
- React: memoized components and stable references for large lists, plus virtualization.

### Proxy
- Intent: a stand-in that controls access to another object (lazy, remote, protection, caching).
- Use: lazy loading, access checks, remote stubs.
- Avoid: when a plain call is enough.
- JVM: Spring AOP and `@Transactional` are proxies (self-invocation bypasses them); Kotlin `by lazy`; Java dynamic proxies.
- React: `React.lazy` for code splitting.

## Behavioral

### Chain of Responsibility
- Intent: pass a request along handlers until one handles it.
- Use: filters, middleware, validation pipelines, approval rules.
- Avoid: when exactly one handler always applies; use a map lookup.
- JVM: servlet filters, Spring Security filter chain, an ordered `List<Handler>` bean.
- React: middleware in a store, router loaders.

### Command
- Intent: turn a request into an object so it can be queued, logged, undone, or retried.
- Use: undo, job queues, auditing, outbox messages.
- Avoid: wrapping every method call.
- Kotlin: `fun interface` or a lambda; a sealed `Command` hierarchy when commands are data.
- Java: records implementing a `Command` interface.
- React: reducer actions; `useReducer` dispatch.

### Interpreter
- Intent: represent a grammar and evaluate sentences in it.
- Use: a small, stable rule or filter language.
- Avoid: anything non-trivial; use a parser generator or an existing expression engine.
- Kotlin: sealed expression tree with recursive `eval`.

### Iterator
- Intent: traverse a collection without exposing its structure.
- Use: custom collections or lazy streams.
- Kotlin: `Iterable`, `Sequence`, `sequence { yield(...) }`, `Flow` for async.
- Java: `Iterable`, `Stream`, `Spliterator`.
- React: arrays and generators; pagination hooks for infinite lists.

### Mediator
- Intent: centralize complex communication between objects.
- Use: many components that would otherwise reference each other.
- Avoid: a mediator that holds the business logic of all participants.
- JVM: Spring application events, an orchestrating application service.
- React: lifting state to a common parent, or a store.

### Memento
- Intent: capture and restore an object's state without exposing internals.
- Use: undo, drafts, snapshots.
- Kotlin/Java: immutable state objects; keep a stack of previous values.
- React: history of immutable states in a reducer.

### Observer
- Intent: notify dependents automatically when a subject changes.
- Use: events, reactive UI, domain events.
- Avoid: hidden chains of observers that are hard to trace; always unsubscribe.
- Kotlin: `Flow`, `StateFlow`, `SharedFlow`.
- Java: Spring `ApplicationEventPublisher`, `@TransactionalEventListener`, Reactor.
- React: state and props re-rendering; `useSyncExternalStore` for external stores; effects with cleanup.

### State
- Intent: change behavior when internal state changes, as if the object changed class.
- Use: a lifecycle with rules per state (order: created, paid, shipped).
- Avoid: two states; an `if` is fine.
- Kotlin: sealed class per state, transitions return the next state; exhaustive `when`.
- Java: sealed interface plus records and pattern-matching `switch`; enum with behavior for small machines.
- React: `useReducer` with an explicit state union, or a state-machine library such as XState.

### Strategy
- Intent: a family of interchangeable algorithms selected at runtime.
- Use: pricing rules, payment providers, export formats.
- Avoid: one algorithm.
- Kotlin: function types `(Order) -> Money`, `fun interface`, or a map of strategies.
- Java: interface plus implementations; Spring injects `Map<String, Strategy>` keyed by bean name.
- React: pass a function prop or a render prop.

### Template Method
- Intent: fix the skeleton of an algorithm and let steps vary.
- Use: a stable sequence with variable steps.
- Avoid: inheritance hierarchies just for this; pass the steps as functions.
- Kotlin: a higher-order function taking the varying steps; `inline` with lambdas.
- Java: abstract class only when the base is stable; otherwise functional interfaces. Spring `JdbcTemplate` and `TransactionTemplate` use callbacks.
- React: a component that takes slots (`header`, `footer`) as props.

### Visitor
- Intent: add operations to a stable type hierarchy without changing its classes.
- Use: many operations over a closed set of types (AST, document model).
- Avoid: an open hierarchy that keeps gaining types.
- Kotlin: sealed hierarchy plus exhaustive `when`; the compiler finds every missing case.
- Java: sealed interfaces with pattern-matching `switch` (Java 21) replace the double-dispatch boilerplate.
- React: a renderer map from node type to component.
