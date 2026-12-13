---
name: enterprise-sociotechnical
description: Enterprise and sociotechnical architecture for the architect - TOGAF ADM phases, ArchiMate layers and core elements, the Zachman framework, business capability maps, value streams, application portfolio rationalization (TIME model), technology radar, architecture principles (statement, rationale, implications), governance (architecture board, guardrails over gates, paved roads), Conway's law and the inverse Conway maneuver, Team Topologies (four team types, three interaction modes, cognitive load), Wardley mapping for build or buy, and the cost of decisions (one-way and two-way doors). Use when a decision crosses teams or systems, when boundaries must match team ownership, when choosing build, buy, or outsource, when a technology is new to the organization, or when requirements mention portfolio, governance, or several teams.
disable-model-invocation: true
---

# Enterprise and sociotechnical architecture

Systems mirror the organizations that build them. A boundary that no team owns decays. A decision that ignores the portfolio duplicates it.

Style choices are in [STYLES.md](../architecture-patterns/STYLES.md). This skill places them in the enterprise: capabilities, portfolio, teams, governance, and the cost of being wrong.

- [REFERENCE.md](REFERENCE.md): TOGAF ADM, ArchiMate, Zachman, capability maps, value streams, TIME, technology radar, principles format, governance, Team Topologies, Wardley mapping, and decision reversibility.

## When to use

- The change crosses team, system, or organizational boundaries.
- Service or module boundaries are being cut (check them against team ownership).
- A build, buy, or outsource choice appears.
- A technology, vendor, or platform is new to the organization.
- The requirements name several teams, a portfolio, compliance governance, or an enterprise standard.

## Decision procedure

1. Map the capabilities. Place the change on the business capability map. Mark capabilities that already have a system (see the portfolio).
2. Trace the value stream. Name the stages the change serves and the stakeholder who receives the value.
3. Check the portfolio. For every system the change touches, read its TIME disposition. Do not invest in a system marked migrate or eliminate.
4. Classify each component on a Wardley map: genesis, custom, product, commodity. Build genesis and custom core; buy product; use commodity as a utility.
5. Check the technology radar. Adopt: use. Trial: use with a named owner. Assess: spike only. Hold: do not start new work.
6. Check the architecture principles and guardrails. Name each one the decision follows or breaks; a break needs an ADR.
7. Match boundaries to teams. Apply Conway's law: each bounded context or service has one owning stream-aligned team. Estimate cognitive load per team.
8. Choose team interaction modes for each dependency: collaboration (time-boxed), X-as-a-Service, or facilitating.
9. Classify each decision as a one-way or two-way door. One-way doors get an ADR, an evaluation, and approval. Two-way doors get a short note and go.

## Rules

| Rule | Violation signal |
| --- | --- |
| One owning team per bounded context, service, or data store | A service with "shared ownership" or no on-call |
| Boundaries match team boundaries, or the team design changes with them | One team owns parts of five services; five teams change one service |
| A team's cognitive load fits the team | A stream-aligned team runs its own platform, data pipeline, and three domains |
| Commodity is bought or consumed as a utility | Custom auth, custom queue, or custom logging stack with no differentiator |
| Investment follows the portfolio disposition | New features added to a system marked eliminate |
| Principles are stated with rationale and implications | "Cloud first" with no implication for this decision |
| Governance uses guardrails and paved roads, gates only for one-way doors | Every change waits for a board meeting |
| Reversible decisions are made fast; irreversible ones slow | A two-week review for a library choice; a database vendor picked in a chat |

## Trade-offs and when not to use

- Full TOGAF or Zachman is for enterprise programs. A product team needs only capabilities, principles, and the decision record.
- ArchiMate costs modelling time. Use C4 for software views; ArchiMate when business, application, and technology layers must be shown together.
- The inverse Conway maneuver changes teams. The architect proposes it; leadership decides. Record it as an assumption until approved.
- Wardley maps are a reasoning aid, not data. Mark evolution stages as judgment.
- Paved roads constrain choice. Allow a documented exit when a force requires it.

## Anti-patterns

- **Ivory tower**: architects decide, teams discover the decision in production.
- **Gate bureaucracy**: approval boards for two-way doors; teams route around them.
- **Conway ignored**: service boundaries drawn on a whiteboard with no team mapping.
- **Shared everything team**: a "core" team that every change depends on.
- **Not invented here**: building a commodity the market sells as a utility.
- **Portfolio blindness**: a third CRM bought because nobody checked the first two.
- **Radar as decoration**: radar published, never used in a decision.
- **Platform as mandate**: a platform team that does not treat its platform as a product.

## Record in the decision

Add these lines to the decision record next to the `architecture-patterns` lines:

```text
Capabilities: <capability> — <level> — <system that realizes it>
Value stream: <stream> — stages <list> — stage this change serves
Portfolio: <system> — <tolerate | invest | migrate | eliminate> — <effect on this change>
Sourcing: <component> — <genesis | custom | product | commodity> — <build | buy | outsource | utility>
Radar: <technology> — <adopt | trial | assess | hold> — <owner when trial>
Principles: <principle> — <followed | broken> — <ADR when broken>
Teams: <context or service> — owner <team> — <stream-aligned | platform | enabling | complicated-subsystem>
Interactions: <team> -> <team> — <collaboration (until date) | X-as-a-Service | facilitating>
Cognitive load: <team> — <low | fits | over> — <mitigation>
Door: <decision> — <one-way | two-way> — <review needed>
```

A decision that adds a service or a bounded context without a `Teams` line is `changes required`.

## Sources

*The TOGAF Standard*, 10th Edition (The Open Group, opengroup.org); *ArchiMate 3.2 Specification* (The Open Group); "A Framework for Information Systems Architecture" (John Zachman, *IBM Systems Journal*, 1987) and zachman.com; *Business Architecture Guild BIZBOK Guide* (businessarchitectureguild.org); Gartner TIME model for application portfolio rationalization; Thoughtworks Technology Radar (thoughtworks.com/radar); *Team Topologies* (Matthew Skelton, Manuel Pais); "How Do Committees Invent?" (Melvin Conway, *Datamation*, 1968); *Wardley Maps* (Simon Wardley, learnwardleymapping.com); Amazon 2015 letter to shareholders (Jeff Bezos) for one-way and two-way doors; *Lean Software Development* (Mary and Tom Poppendieck) for the last responsible moment; *Facilitating Software Architecture* (Andrew Harmel-Law) for the advice process; *The Software Architect Elevator* (Gregor Hohpe); the paved road (Netflix Technology Blog); Spotify golden paths (Spotify Engineering blog); *Accelerate* (Forsgren, Humble, Kim).
