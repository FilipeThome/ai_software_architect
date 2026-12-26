---
name: developer-guidelines
description: Turns the approved architecture into developer guidelines (guidelines.md in the architecture package) that tell each team, per container and stack, which principles (SOLID, DRY, KISS, YAGNI, Law of Demeter...), clean-code rules, Gang of Four and other design patterns, twelve-factor (and beyond) factors, test portfolio, secure-coding controls (OWASP ASVS level, Proactive Controls), delivery practices (trunk-based, Conventional Commits, SemVer, CI/CD), and definition of done to apply, each with the catalog ID, where it applies, and the force or threat that requires it. Use in the guidelines gate of /architect, for /guidelines, and when a developer asks how to implement an approved architecture.
disable-model-invocation: true
---

# Developer guidelines

The architecture tells developers what to build. The guidelines tell them how to build it so the architecture stays true. They are the hand-off from the architect to the teams, and they go into the published document.

A guideline cites a catalog ID and says where it applies and why. A guideline without a reason is noise; a reason without an ID cannot be reviewed.

## Catalogs

Read only what the containers need.

| Concern | Skill | IDs |
| --- | --- | --- |
| Principles (SOLID, DRY, KISS, YAGNI, LoD, CQS, GRASP, CUPID...) | `engineering-principles` | `DES-`, `ARC-`, `TST-`, `SEC-`, `COL-` |
| Clean code, smells, refactorings | `clean-code` | `CC-`, `SM-`, `RF-` |
| Design patterns (Gang of Four and beyond) | `design-patterns` | pattern names |
| Architecture and integration patterns | `architecture-patterns`, `microservices`, `event-driven`, `resilience-at-scale`, `ai-llm-systems`, `ml-systems` | pattern names |
| Inside a service | `hexagonal-architecture` | layout per stack |
| Twelve-factor and beyond | `twelve-factor` | `TF-` |
| Tests | `testing-strategy` | `TST-` |
| Secure coding | `secure-coding`, `cybersecurity` | `SCD-`, ASVS level |
| Delivery and operations | `delivery-practices` | `DEL-` |
| Language and framework | `kotlin-spring`, `java-spring`, `react-frontend`, `rust-backend`, `python-backend`, `go-backend` | stack rules |
| Agent contract for the application repo | `stacks/<stack>/AGENTS.template.md` | none |

## Procedure

1. Read `decision.md`, the ADRs, `domain.md`, `threat-model.md`, and the regulatory scope in `requirements.md`.
2. List the containers from `decision.md` `Domain:` and `Deployment:`. Give each its stack. A stack with no skill here gets the closest skill and an explicit note.
3. Per container, pick the guidelines the forces, ASRs, and threats require:
   - **Structure**: the internal layout from `hexagonal-architecture` (or a thin layered module for plain CRUD) and the dependency rule (`ARC-DEP`).
   - **Principles**: at most eight `DES-` and `ARC-` IDs that matter most for this container, each tied to a force, an ASR, or a risk.
   - **Patterns**: each Gang of Four or architecture pattern the design needs, with the place it goes (module, class role) and the force. Name the patterns the team must not add without a new force.
   - **Clean code**: the `CC-` rules and measurable thresholds, the formatter and linter, and the `SM-` smells reviewers block.
   - **Twelve-factor**: the `TF-` factors that apply to each deployable, with the concrete rule for this project (for example "config: only environment variables, read in one config module").
   - **Testing**: the test portfolio for the container, the `TST-` IDs, the boundary of each test type, and the tools from the stack skill.
   - **Security**: the ASVS level, the `SCD-` controls, and one line per open-or-mitigated threat from `threat-model.md` that code must carry.
   - **Compliance**: the code-level controls from `decision.md` `Compliance:` (for example erasure path, consent check, residency of logs).
   - **Delivery**: branching, commit convention, versioning, pipeline stages, deployment strategy, observability, from `delivery-practices`.
4. Write the shared sections once (principles and delivery that apply to every container), then one subsection per container with only its differences.
5. Write the definition of done and the review checklist from the chosen IDs.
6. Write the agent contract: which `stacks/<stack>/AGENTS.template.md` to copy into the application repository, plus the project rules to append to it.
7. Run `python tools/archkit.py check <package>`. Every cited ID must exist in the catalogs.

## Rules

| Rule | Violation signal |
| --- | --- |
| Every guideline cites an ID or a named pattern, and a reason | A bullet that says "write clean code" or "follow best practices" |
| Choose, do not copy the catalog | All SOLID letters and every GoF pattern listed for a CRUD service |
| A pattern answers a force (`architecture-patterns`) | "Use Strategy" with no varying behavior named |
| Guidelines never contradict the decision or an ADR | A guideline that allows a shared database the decision rejected |
| Threat mitigations that live in code appear in Security | A mitigated threat whose control no guideline names |
| Thresholds are numbers with a tool that checks them | "Keep functions short" with no limit and no linter rule |
| The stack stays the stack | Guidelines that port a Kotlin service to another language |
| One fact in one place | Guidelines restating the decision instead of linking it |

## Anti-patterns

- **The style guide dump**: pages of generic rules nobody can check. Cite IDs, keep the per-container list short.
- **Pattern bingo**: patterns chosen to look complete. Each needs a force and a location.
- **Gold-plated thresholds**: limits stricter than the linter the team already uses. Start from the tool default, then tighten with a reason.
- **Security as an appendix**: controls listed once, far from the container that must carry them.

## In the package

`guidelines.md` is owned by the `guidelines-writer` subagent. The template is [templates/guidelines.md](../architect-workflow/templates/guidelines.md). `arc42.md` section 8 links it, and the published document includes it as the developer guide.

## Sources

*Clean Code* and *Clean Architecture* (Martin), *Design Patterns* (Gamma, Helm, Johnson, Vlissides), *Refactoring* (Fowler), *The Pragmatic Programmer* (Hunt, Thomas), *Test-Driven Development: By Example* (Beck), *Continuous Delivery* (Humble, Farley), *Accelerate* (Forsgren, Humble, Kim), The Twelve-Factor App (12factor.net) and *Beyond the Twelve-Factor App* (Hoffman), OWASP ASVS and Top 10 Proactive Controls. Each catalog skill lists its own sources.
