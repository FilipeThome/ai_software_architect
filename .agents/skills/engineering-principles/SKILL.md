---
name: engineering-principles
description: The engineering principles every role follows - SOLID, DRY, KISS, YAGNI, separation of concerns, Law of Demeter, tell don't ask, CQS, GRASP, CUPID, fail fast, least astonishment, immutability, architecture, testing, security, and collaboration principles - with an ID per principle, the role that applies it, the violation signal a reviewer cites, and how to resolve tensions between them. Use in every gate - architecture, implementation, tests, security, review.
disable-model-invocation: true
---

# Engineering principles

Principles are how the team decides when no rule says what to do. Every gate applies the ones for its role and cites them by ID. The catalog is [PRINCIPLES.md](PRINCIPLES.md); read only the sections your role needs.

Detail lives in the specialist skills; this skill does not repeat it:

- SOLID, Clean Architecture, and component principles in depth: `.agents/skills/hexagonal-architecture/SKILL.md`
- Patterns: `.agents/skills/design-patterns/SKILL.md` and `.agents/skills/architecture-patterns/SKILL.md`
- Deployables: `.agents/skills/twelve-factor/SKILL.md`; security controls: `.agents/skills/cybersecurity/SKILL.md`

## Who applies what

| Role | Sections of PRINCIPLES.md | What it produces |
| --- | --- | --- |
| Architect | Architecture, Security, Design (module level) | Names the principles that drove the decision in `Forces`, and the ones it traded away in `Rejected` |
| Implementers | Design, Testing, Collaboration | Code that holds the Design principles; a tension it resolved goes in the final reply as `Principle: <ID> over <ID> — <why>` |
| Test engineer | Testing | Tests that hold the Testing principles; flags a test that breaks them |
| Security engineer | Security | Cites the principle (`SEC-*`) next to the OWASP id in each finding |
| Review analyst and reviewer | All | Every finding names the principle ID it breaks |
| Integrator | Collaboration | Rejects a slice that mixed refactor and behavior change, or grew past its plan |

## Finding format

```text
path:line — <severity> — <ID> <principle> — <violation signal seen> — <required change>
```

Example: `OrderService.kt:42 — major — DES-LOD Law of Demeter — order.customer.address.city chain — move the lookup behind Order.shippingCity()`.

A principle is not a style preference. Cite one only with the violation signal from the catalog; "could be cleaner" is not a finding.

## When principles pull in different directions

Apply this order. A higher item wins over a lower one, and the loser is recorded, not ignored.

1. **Correct and secure** — behavior the user asked for, tests that prove it, no weakened control (`SEC-*`, `TST-*`).
2. **Simple and clear** — `DES-KISS`, `DES-POLA`, `DES-EXPL`. The next reader understands it without the author.
3. **No speculation** — `DES-YAGNI` over `DES-OCP` until a second real variant exists.
4. **No harmful duplication** — `DES-DRY` after the rule of three, and only inside one bounded context. Duplication across contexts is often the right coupling trade.
5. **Flexible** — `DES-OCP`, `DES-DIP`, patterns. Pay for flexibility only where change is known to come.

The common tensions and their resolutions are in the last section of PRINCIPLES.md.

## Sources

*Clean Code*, *Clean Architecture*, and *Agile Software Development* (Robert C. Martin); *The Pragmatic Programmer* (Hunt, Thomas); *Applying UML and Patterns* (Larman, for GRASP); Dan North's CUPID properties; Parnas, "On the Criteria To Be Used in Decomposing Systems into Modules"; Meyer, *Object-Oriented Software Construction* (CQS); *A Philosophy of Software Design* (Ousterhout); *Release It!* (Nygard); Deutsch's fallacies of distributed computing; Google's engineering practices for code review; *Accelerate* (Forsgren, Humble, Kim).
