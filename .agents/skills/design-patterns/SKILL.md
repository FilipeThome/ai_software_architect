---
name: design-patterns
description: Catalog of code design patterns - all 23 Gang of Four patterns plus object wiring, behavioral, code-organization, enterprise, functional, concurrency, error-handling, testing, and React patterns - with Kotlin, Java, and React idioms and anti-patterns. The implementer decides which pattern, if any, fits the force in front of it. Use when writing or refactoring code in any implement gate, when a reviewer flags duplication or rigid code, and when the architect names a pattern for a module.
disable-model-invocation: true
---

# Design patterns

A pattern is a named solution to a recurring force in code. The implementer owns the choice. This skill lists the options and their costs; it does not pick for the change.

- [GOF.md](GOF.md): the 23 Gang of Four patterns (creational, structural, behavioral), each with Kotlin, Java, and React idioms.
- [BEYOND_GOF.md](BEYOND_GOF.md): object wiring (dependency injection, lazy, pools), behavioral and code-organization patterns, enterprise, functional, concurrency, error-handling, testing, and React patterns, plus anti-patterns.

Read only the entries the change needs.

## How the implementer decides

1. Write the simplest code that passes the failing test.
2. Name the force that hurts now: a conditional that keeps growing, duplicated construction, an incompatible interface, a cross-cutting concern, a change that ripples through many files. No force, no pattern.
3. Look the force up in the table below and read the candidates.
4. Prefer the language feature over the classic class diagram. In Kotlin and modern Java, many GoF patterns are a function type, a sealed hierarchy, a data class `copy`, or delegation.
5. Apply the pattern as a refactoring under green tests. Pin behavior first.
6. Name the pattern in the code only where the name helps the reader (`PaymentStrategy`, `OrderFactory`); do not suffix everything.

## Force to pattern

| Force | Candidates |
| --- | --- |
| A `when`/`switch` on a type or mode keeps growing | Strategy, State, sealed hierarchy with exhaustive `when` (Visitor) |
| Object creation is complex or has many optional parts | Builder (named and default arguments in Kotlin), Factory Method, Static factory |
| Callers must not know the concrete class | Factory Method, Abstract Factory, dependency injection |
| A third-party or legacy interface does not fit | Adapter, Anti-corruption layer |
| Add behavior around a call (logging, caching, retry, auth) | Decorator, Proxy, Spring AOP, higher-order function |
| A subsystem is hard to use | Facade |
| Tree of parts treated like one part | Composite |
| Many objects must react to a change | Observer, domain event, Kotlin `Flow`, React subscription |
| Undo, queue, schedule, or log an action | Command |
| Steps of an algorithm vary, the skeleton does not | Template Method, higher-order function |
| Behavior changes with internal state | State, state machine |
| A request may be handled by one of several handlers | Chain of Responsibility, filter chain, middleware |
| Many objects talk to each other in a tangle | Mediator |
| Absence handled everywhere with `if (x == null)` | Null Object, Option/nullable type, Special Case |
| Errors as control flow scattered across layers | Result type, sealed error hierarchy, exceptions at the boundary |
| Duplicate business predicate in queries and validation | Specification |

## Rules

- Composition over inheritance. Inherit only for a true is-a with a stable base; never to reuse code.
- Program to an interface the client owns, not to a concrete class.
- One pattern solves one force. Two stacked patterns need two named forces.
- A Singleton with mutable state is a defect. Use dependency injection with a single-instance scope; Kotlin `object` only for stateless helpers.
- Do not add a pattern for a future that has not arrived. Speculative generality is an anti-pattern.
- Remove a pattern when its force is gone.

## In the implement gate

When the change introduces a pattern, add one line to the final reply:

```text
Pattern: <name> — <force it removed> — <file>
```

The reviewer rejects a pattern with no force, a Singleton with mutable state, and inheritance used only to share code.

## Sources

*Design Patterns: Elements of Reusable Object-Oriented Software* (Gamma, Helm, Johnson, Vlissides — the Gang of Four), *Head First Design Patterns* (Freeman, Robson), *Refactoring to Patterns* (Kerievsky), *Refactoring* (Fowler), *Patterns of Enterprise Application Architecture* (Fowler), *Effective Java* (Bloch), *Effective Kotlin* (Moskała), *Functional Programming in Kotlin* (Vermeulen, Bjarnason, Chiusano), *Java Concurrency in Practice* (Goetz), patterns.dev for React.
