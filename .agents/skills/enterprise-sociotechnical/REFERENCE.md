# Enterprise and sociotechnical reference

Reference for [SKILL.md](SKILL.md). Read only the section the step needs.

## TOGAF Architecture Development Method

TOGAF (The Open Group) is an enterprise architecture framework. The ADM is its iterative cycle. Requirements management sits at the center and feeds every phase.

| Phase | Purpose | Main outputs |
| --- | --- | --- |
| Preliminary | Set up the architecture capability: scope, principles, framework, tools | Architecture principles, governance model |
| A Architecture Vision | Agree scope, stakeholders, business goals, and the target in outline | Statement of architecture work, vision, stakeholder map |
| B Business Architecture | Describe baseline and target business: capabilities, value streams, processes, organization | Business architecture, gap analysis |
| C Information Systems Architectures | Data architecture and application architecture, baseline and target | Data and application models, gaps |
| D Technology Architecture | Platforms, infrastructure, technology services | Technology architecture, gaps |
| E Opportunities and Solutions | Group gaps into work packages; choose build, buy, reuse | Candidate roadmap, transition architectures |
| F Migration Planning | Order the work packages by value, risk, and dependency | Implementation and migration plan |
| G Implementation Governance | Check that projects conform to the architecture | Architecture contracts, compliance reviews |
| H Architecture Change Management | Monitor change in business and technology; decide when to start a new cycle | Change requests, updated architecture |

```mermaid
flowchart LR
  P[Preliminary] --> A[A Vision] --> B[B Business] --> C[C Information Systems] --> D[D Technology]
  D --> E[E Opportunities and Solutions] --> F[F Migration Planning] --> G[G Implementation Governance] --> H[H Change Management]
  H --> A
  R((Requirements management)) --- A & B & C & D & E & F & G & H
```

Use for an AI architect: map a product decision to phases B (capabilities), C (application and data), D (technology), and E/F (transitions, see `evolution-migration`). Do not run the full cycle for one product.

## ArchiMate

ArchiMate (The Open Group, version 3.2) is a modelling language for enterprise architecture. It shows how business, application, and technology relate. Use C4 for software structure; use ArchiMate when the layers must appear together.

### Layers and aspects

| Layer | Active structure (who) | Behavior (what it does) | Passive structure (what it acts on) |
| --- | --- | --- | --- |
| Strategy | Resource | Capability, value stream, course of action | none |
| Business | Business actor, role, collaboration, interface | Business process, function, interaction, event, service | Business object, contract, representation, product |
| Application | Application component, collaboration, interface | Application function, process, interaction, event, service | Data object |
| Technology | Node, device, system software, technology collaboration, interface, path, communication network | Technology function, process, interaction, event, service | Artifact |
| Physical | Equipment, facility, distribution network | (technology behavior elements) | Material |
| Implementation and migration | none | Work package, implementation event | Deliverable, plateau, gap |

Motivation elements: stakeholder, driver, assessment, goal, outcome, principle, requirement, constraint, meaning, value.

### Core relationships

| Group | Relationships |
| --- | --- |
| Structural | Composition, aggregation, assignment, realization |
| Dependency | Serving, access, influence, association |
| Dynamic | Triggering, flow |
| Other | Specialization, junction (and, or) |

Typical chain: a business process is served by an application service, realized by an application component, deployed as an artifact on a node. Plateaus and gaps model transitional architectures.

## Zachman framework

A classification schema, not a method. It checks that every view of the enterprise has been considered.

| Row (perspective) | What (data) | How (function) | Where (network) | Who (people) | When (time) | Why (motivation) |
| --- | --- | --- | --- | --- | --- | --- |
| Executive (scope, contextual) | | | | | | |
| Business management (business, conceptual) | | | | | | |
| Architect (system, logical) | | | | | | |
| Engineer (technology, physical) | | | | | | |
| Technician (component, detailed) | | | | | | |
| Enterprise (operations, instances) | | | | | | |

Use it as a completeness check: an empty cell in a row the decision touches is a question to ask.

## Business capability maps

A business capability is what the business does, independent of how, who, or which system. Capabilities are stable; processes and systems change.

- Name capabilities as nouns or noun phrases: "Order management", "Pricing", "Customer onboarding". Not verbs, not systems, not departments.
- Decompose in levels: L1 (about 10 to 20 for the enterprise), L2, L3. Stop where a team or system owns the capability.
- Each capability appears once. No overlap between siblings.
- Heat-map the capabilities: strategic importance, maturity, system coverage, investment.
- Map systems to capabilities: one capability realized by three systems is duplication; a core capability with no system is a gap.
- Capabilities are good candidates for bounded contexts and module boundaries (see `domain-driven-design`).

## Value streams

A value stream is the end-to-end sequence of stages that delivers value to a stakeholder, from trigger to outcome.

- Name it from the stakeholder's view: "Acquire product", "Resolve claim".
- Name a trigger (the stakeholder's request) and the value delivered.
- Split it into 4 to 8 stages. Each stage has an entry condition, an exit condition, and the capabilities it uses.
- Cross-map stages to capabilities. The capabilities used by many stages are platform candidates.
- Value stream mapping (lean) adds lead time and wait time per stage: the wait times show where architecture slows flow.

## Application portfolio: TIME model

Gartner's TIME model rates each application on business value (fit to the business) and technical quality (fit to the technology).

| | Low technical quality | High technical quality |
| --- | --- | --- |
| High business value | Migrate: modernize or replace (see `evolution-migration`) | Invest: extend and improve |
| Low business value | Eliminate: retire and consolidate | Tolerate: keep, minimal spend |

- Score each axis from evidence: usage, revenue, incidents, change cost, supportability, security posture, vendor status.
- Rerun the rating yearly or when a strategy changes.
- A new requirement that lands on a tolerate or eliminate system is a portfolio decision, not only a design decision. Raise it.

## Technology radar

Format from the Thoughtworks Technology Radar. Many organizations run their own.

| Ring | Meaning | Rule in a decision |
| --- | --- | --- |
| Adopt | Proven here; default choice | Use without extra justification |
| Trial | Worth using on a project that can handle the risk | Use with a named owner and an exit plan |
| Assess | Worth exploring | Spike only; not in production |
| Hold | Do not start new work with it | New use needs an ADR and approval |

Quadrants: techniques, tools, platforms, languages and frameworks. A blip moves one ring at a time with evidence from a real project.

## Architecture principles

Format from TOGAF. A principle without implications does not change any decision.

```text
Name: <short, memorable>
Statement: <one sentence, the rule>
Rationale: <business reason; link to a goal or driver>
Implications: <what teams must do or stop doing; cost; exceptions>
```

Example:

```text
Name: Data has one owner
Statement: Each business entity has exactly one system of record.
Rationale: Duplicate masters cause reconciliation cost and audit findings.
Implications: Other systems read through the owner's API or events. No direct table access. Copies are read-only caches with a stated staleness.
```

Keep 10 to 20 principles. Each must be testable in a review (it maps to `AR-nn` checks in `architecture-evaluation`).

## Governance

Governance makes decisions consistent without making them slow.

| Mechanism | What it is | Use for |
| --- | --- | --- |
| Architecture board | Senior architects who approve decisions with enterprise impact | One-way doors: new platforms, vendors, data stores, public APIs |
| Advice process | Anyone may decide after asking those affected and those with expertise; an advisory forum hears decisions | Most decisions; keeps authority with the team |
| Guardrails | Automated limits that stop unsafe choices (policy as code, fitness functions, budgets) | Security, compliance, cost, boundaries |
| Paved road (golden path) | A supported, documented, default way to build and run (templates, pipelines, platform) | Making the right choice the easy one |
| ADRs | Short records: context, decision, consequences | Every significant decision; the audit trail |
| Architecture contract | Agreement between the architecture function and a delivery team | Large programs (TOGAF phase G) |

- Guardrails over gates: automate the check, block only what is unsafe, let the rest flow.
- A paved road is optional but cheaper. Teams that leave it own the extra cost and record why.
- Review the decision, not the slides: the board reads the decision record and the `AR-nn` findings.

## Conway's law and the inverse Conway maneuver

Conway's law: organizations design systems whose structure copies their communication structure.

- Read it as a force. Team boundaries become system boundaries, whether planned or not.
- Inverse Conway maneuver: design the teams for the architecture you want. Align team boundaries to bounded contexts first; the system follows.
- Check: draw the team-to-component ownership matrix. Many teams per component means coordination cost. Many components per team means cognitive overload.
- A boundary that needs constant cross-team coordination is in the wrong place, or the teams are.

```mermaid
flowchart LR
  subgraph Teams
    T1[Checkout team] 
    T2[Catalog team]
    T3[Platform team]
  end
  subgraph System
    S1[Checkout service]
    S2[Catalog service]
    S3[Delivery platform]
  end
  T1 -- owns --> S1
  T2 -- owns --> S2
  T3 -- owns --> S3
  S1 -. X-as-a-Service .-> S3
  S2 -. X-as-a-Service .-> S3
```

## Team Topologies

From *Team Topologies* (Skelton, Pais). Optimize for fast flow and bounded cognitive load.

### Four team types

| Type | Purpose | Signal it is needed |
| --- | --- | --- |
| Stream-aligned | Delivers end to end for one stream of work (product, user journey, domain) | Default type; most teams |
| Platform | Provides internal services that reduce stream-aligned teams' cognitive load; runs the platform as a product | Several teams rebuild the same infrastructure |
| Enabling | Experts who help stream-aligned teams learn a capability, then step back | A skill gap slows several teams (testing, observability, security) |
| Complicated-subsystem | Owns a part that needs deep specialist knowledge | Math, video codecs, risk engines, ML models |

### Three interaction modes

| Mode | Meaning | Use when | Limit |
| --- | --- | --- | --- |
| Collaboration | Two teams work closely together | Discovering a new boundary or technology | Time-box it; costly in cognitive load |
| X-as-a-Service | One team consumes what another provides, with minimal collaboration | Boundary and contract are clear | Poor when the contract still changes often |
| Facilitating | One team helps another learn or remove obstacles | Enabling team support | Ends when the skill transfers |

### Cognitive load

| Type | Meaning | Action |
| --- | --- | --- |
| Intrinsic | Complexity of the problem itself | Training, pairing, good domain model |
| Extraneous | Complexity of the environment (tools, deployment, toil) | Remove it: platform, paved roads, automation |
| Germane | Effort on learning the domain that adds value | Make room for it |

- Assign each team domains that fit its load: one complex domain, or two or three simple ones.
- Fracture planes to split work: bounded context, regulatory compliance, change cadence, team location, risk, performance isolation, technology, user personas.
- Team API: what a team offers, its contracts, its preferred interaction modes, its on-call.

## Wardley mapping for build or buy

A Wardley map places the components of a value chain on two axes. Y: visibility to the user (top is visible, bottom is infrastructure). X: evolution.

| Stage | Characteristics | Sourcing |
| --- | --- | --- |
| Genesis | New, uncertain, rare, changes fast | Build in house; experiment; agile |
| Custom-built | Understood by a few; differentiating | Build; this is often the core domain |
| Product (and rental) | Several vendors; features compete | Buy or rent; configure, do not customize |
| Commodity (and utility) | Standard, cheap, expected | Consume as a utility or service; outsource |

```mermaid
flowchart TB
  U[User need: order groceries] --> A[Personalized recommendations<br/>Genesis/Custom: build]
  U --> B[Online shop<br/>Product: buy or configure]
  B --> C[Payments<br/>Product: buy]
  B --> D[Compute and storage<br/>Commodity: utility]
  A --> D
```

- Everything evolves from left to right over time. A component built in house today may be a commodity next year. Plan to replace it.
- Inertia: past investment resists moving to the commodity. Name it in the decision.
- Match the method to the stage: agile and in-house for genesis, lean for product, outsourcing and six-sigma style for commodity.
- Link to DDD: core subdomain is usually genesis or custom; generic subdomain is product or commodity.

## Cost of decisions

| Type | Description | Treatment |
| --- | --- | --- |
| One-way door (Type 1) | Irreversible or very costly to reverse: primary data store, public API contract, vendor lock-in, tenancy model, team structure | Slow down: ADR, alternatives, evaluation (`architecture-evaluation`), approval |
| Two-way door (Type 2) | Cheap to reverse: library behind a port, internal API, toggle-protected feature | Decide fast, at team level; record a short note |

- Make one-way doors two-way where possible: put the choice behind a port, use expand and contract, use toggles, avoid proprietary APIs in the domain.
- Last responsible moment: defer a one-way decision until not deciding costs more than deciding. Do not defer past it.
- Cost of delay: estimate what waiting costs per week. A high cost of delay justifies a reversible interim choice.
- Optionality has a price: an abstraction kept "just in case" costs complexity. Pay it only for decisions likely to change (YAGNI).
- Record the reversal cost in the ADR: effort, data migration, contract changes, and who is affected.
