# Strategic design

Strategic design decides where the boundaries are, how they relate, and where the effort goes. Do it before any tactical model.

## Subdomains

A subdomain is a part of the business problem. It exists whether or not software exists. A bounded context is a part of the solution. Aim for one context per subdomain; accept more when language splits inside a subdomain.

| Type | What it is | Signals in requirements | Strategy | Internal style |
| --- | --- | --- | --- | --- |
| Core | Why the business wins; hard to copy | "Our advantage", custom pricing, matching, scoring, routing, risk rules that change often | Build in-house with the best people; deep model | Rich domain model, aggregates, hexagonal |
| Supporting | Needed, specific to the business, no advantage | Back-office workflows, internal catalogs, specific reports | Build simply, or outsource | Transaction script, layered, CRUD |
| Generic | Solved problem, same for everyone | Identity, email, invoicing PDF, payments gateway, search | Buy, use SaaS or open source | Adapter behind a port |

Rules:

- Classify by business value, not by technical difficulty. Hard does not mean core.
- Re-classify when the business changes. A supporting area can become core.
- Do not build a generic subdomain. Violation signal: a custom auth server, a custom message broker, a custom PDF engine.
- A core subdomain with a CRUD design is under-designed. A generic one with aggregates is over-designed.

## Core Domain Chart

The DDD Crew Core Domain Chart plots each subdomain on two axes:

- X: model complexity (how hard the rules are).
- Y: business differentiation (how much it sets the business apart).

```mermaid
quadrantChart
    title Core Domain Chart
    x-axis Low model complexity --> High model complexity
    y-axis Low differentiation --> High differentiation
    quadrant-1 Core - invest
    quadrant-2 Core - simple, watch for copycats
    quadrant-3 Generic or supporting - buy or keep simple
    quadrant-4 Supporting - complex, question it, buy if possible
    Pricing: [0.8, 0.85]
    Catalog: [0.3, 0.3]
    Identity: [0.4, 0.1]
```

Procedure: score each subdomain 0 to 1 on both axes from the requirements. Write one sentence of evidence per score. High complexity with low differentiation is a warning: buy, or simplify the rules with the business.

## Ubiquitous language

- One glossary per bounded context. A term has one meaning inside its context.
- The same term in code, tests, API, and conversation. Code renames when the language changes.
- Prefer verbs from the domain for operations: `order.cancel(reason)`, not `order.setStatus(CANCELLED)`.
- Record synonyms and forbidden words. Example: "Client" forbidden in Sales; use "Customer".

Violation signals: translation tables in people's heads; tests named after tables; a term with "type" or "kind" flags that select different behavior.

## Bounded contexts

A bounded context is the boundary inside which one model and one language are consistent. It is a linguistic boundary first, then an ownership boundary, then a deployment candidate.

Heuristics to find boundaries:

1. **Language change**: the same noun with different attributes or rules ("Product" in Catalog vs in Shipping).
2. **Pivotal events**: an event after which a different group takes over (`OrderPlaced`, `PaymentCaptured`).
3. **Different actors**: different roles or departments act.
4. **Different rate of change**: rules that change weekly vs yearly.
5. **Data ownership**: who decides the truth for a value.
6. **Team ownership**: one team per context (Conway's law; see `engineering-principles` ARC-CONWAY).
7. **Different consistency needs**: strict invariants vs reporting that tolerates delay.

Rules:

- A context has one owning team. A team may own several contexts.
- A context owns its persistence. Violation: shared schema, cross-context joins.
- Context is not microservice. Start as a module in a modular monolith; deploy separately only when a force demands it.
- Size: big enough that common use cases stay inside one context; small enough that one team understands it.

## Context map

A context map shows every context and every relationship. Each relationship has a direction: upstream (U) affects downstream (D). Name one pattern per relationship.

| Pattern | What it is | Use when | Avoid when |
| --- | --- | --- | --- |
| Partnership | Two teams plan and release together; succeed or fail together | Two contexts change together for a shared goal and teams talk daily | Teams are in different organizations or time zones |
| Shared kernel | A small shared model (code, schema) owned jointly | Tiny, stable concepts two teams must keep identical (money, units) | It grows; every change needs both teams; more than two teams |
| Customer/supplier | Upstream plans for downstream needs; downstream has a voice | Upstream team is willing to prioritize downstream requests | Upstream ignores downstream; then conformist or ACL |
| Conformist | Downstream adopts the upstream model as is | Upstream model is good enough and translation costs more than it saves | Upstream model would corrupt a core domain |
| Anti-corruption layer (ACL) | Downstream translates the upstream model into its own | Legacy, partner, or poor upstream model meets a core context | Upstream model already matches your language |
| Open host service (OHS) | Upstream offers a protocol for all consumers | Many downstream consumers | One consumer; a direct contract is simpler |
| Published language (PL) | Documented exchange format (schema, standard) | Paired with OHS; industry standards (iCal, ISO 20022, FHIR) | Internal one-off integration |
| Separate ways | No integration; duplicate or do it by hand | Integration costs more than its value | The business needs the data in real time |
| Big ball of mud | Mark an area with no clear model | Describe legacy honestly; put an ACL in front | Never as a target |

```mermaid
flowchart LR
    Sales["Sales (core)"] -- "U: OHS/PL, D: ACL" --> Billing["Billing (supporting)"]
    Identity["Identity (generic, SaaS)"] -- "D: conformist" --> Sales
    Legacy["Legacy ERP (mud)"] -- "D: ACL" --> Fulfilment["Fulfilment (core)"]
    Sales -- "partnership" --- Fulfilment
```

Procedure for each relationship:

1. Who is upstream? The side whose model changes force the other side to change.
2. Can downstream influence upstream? Yes: customer/supplier or partnership. No: conformist or ACL.
3. Is the downstream context core? Yes and the upstream model differs: ACL. Never conformist.
4. Does upstream serve many consumers? Yes: OHS with PL; version it additively.
5. Is the integration worth it? No: separate ways.

Team relationships from *Team Topologies* map well: collaboration ~ partnership, X-as-a-service ~ OHS, facilitating has no context pattern.

## Bounded Context Canvas

Fill one canvas per context (DDD Crew, version 5 fields, condensed). Keep it in the decision record or in `docs/`.

```text
Name: <context>
Purpose: <one sentence, business terms>
Strategic classification: core | supporting | generic; revenue | engagement | compliance | cost; product | commodity
Domain roles: <e.g. specification, execution, analysis, gateway, draft, approver>
Inbound communication: <collaborator> — <command | query | event> — <message name>
Outbound communication: <collaborator> — <command | query | event> — <message name>
Ubiquitous language: <term> — <meaning>
Business decisions: <rule or policy the context enforces>
Assumptions: <what is not verified>
Verification metrics: <how we know the boundary is right: change coupling, chattiness>
Open questions: <hot spots>
```

Violation signals in a canvas: inbound and outbound lists longer than the language list (a pass-through context); no business decisions (CRUD; reclassify as supporting); the same message in and out with no decision between (a proxy, merge it).

## Distillation

Distillation separates the core from everything else so the team sees where to invest.

- **Domain vision statement**: one page. What the core domain is, the value it brings, why it differs. Write it before the model. Template:

```text
<Product> lets <actor> <achieve outcome> by <core capability>.
Unlike <alternative>, it <differentiator>.
The core model covers <concepts>. It excludes <concepts handled elsewhere>.
```

- **Highlighted core**: mark the core elements in the model, or keep a short document that lists them. Reviewers check changes to them harder.
- **Generic subdomain extraction**: move generic parts out into modules or libraries with their own neutral names.
- **Cohesive mechanisms**: move complex algorithms (graph traversal, rules engine) behind an intention-revealing interface. The core states what; the mechanism does how.
- **Segregated core**: refactor so the core sits in its own module with minimal dependencies.
- **Abstract core**: when several modules share core concepts, put the abstractions in one module; implementations stay in theirs.

Rule: the core module depends on nothing but the language standard library and its own abstractions (see `hexagonal-architecture`).

## Large-scale structure

When many contexts exist, add one organizing structure:

- **Responsibility layers**: operations, capability, decision support, policy. Higher layers depend on lower.
- **Evolving order**: let the structure change with understanding; do not freeze it early.
- **System metaphor**: a shared picture when it helps; drop it when it misleads.

## Strategic anti-patterns

| Anti-pattern | Signal | Fix |
| --- | --- | --- |
| Entity service | Services named after nouns (`CustomerService`) that every use case calls | Cut by capability and language; move behavior to owning context |
| Distributed monolith | Contexts deploy separately but must release together | Merge them, or fix the context map |
| Shared database | Two contexts write the same table | One owner; others read through a port or events |
| Conformist core | Core context uses partner DTOs | ACL at the edge |
| Context per entity | Dozens of contexts, each with one aggregate | Merge by language and team |
| Technical contexts | "Persistence context", "API context" | Contexts are business boundaries; tech is layers inside |

## Output checklist

- Every subdomain has a type and one sentence of evidence.
- Every context has a canvas, an owner, and a data list.
- Every arrow on the context map has a direction and one pattern.
- Every core context has a vision statement line.
- Every hot spot is a question with an owner.
