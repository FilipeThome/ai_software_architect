---
name: requirements-analysis
description: Intake of product requirements (PRD, user stories, epics) into the inputs an architecture decision rests on - business goals and drivers, stakeholders and concerns, functional use cases, six-part quality-attribute scenarios, the ISO/IEC 25010:2023 quality model, constraints, assumptions and open questions, architecturally significant requirements (ASR), a utility tree ranked by importance and difficulty, back-of-the-envelope estimation (QPS, storage, bandwidth, latency budget), and the clarifying questions whose answers change the style. Use when the architect receives a PRD, user stories, an epic, or a one-line request, before any style or pattern is chosen.
disable-model-invocation: true
---

# Requirements analysis

The architecture answers the requirements. Requirements that are vague produce a style that is a guess. Analyze first, then choose.

Step 0 of [architecture-patterns](../architecture-patterns/SKILL.md#how-the-architect-decides) names this work. This skill gives the procedure and the depth. The candidate styles per signal are in [STYLES.md](../architecture-patterns/STYLES.md#requirement-signals).

- [QUALITY_ATTRIBUTES.md](QUALITY_ATTRIBUTES.md): scenario template and worked examples per attribute, ISO/IEC 25010:2023 with a probing question per characteristic, utility tree, estimation formulas, and the clarifying-question bank.

## When to use

- A PRD, an epic, user stories, or a free-text request arrives.
- A requirement says "fast", "scalable", "secure", or "highly available" with no number.
- The request touches a new module, a public API, persistence, security, or more than one stack.
- An evaluation (see `architecture-evaluation`) needs a utility tree.

## Decision procedure

1. Extract business goals. For each goal, write the driver (revenue, cost, risk, compliance, time to market) and how success is measured.
2. List stakeholders and their concerns. Include operators, security, support, and finance, not only users.
3. Extract functional use cases. One line each: actor, goal, main flow, key business rule. Mark the use cases that cross a boundary.
4. Write quality-attribute scenarios in six parts. Use the template in [QUALITY_ATTRIBUTES.md](QUALITY_ATTRIBUTES.md#scenario-template). Every scenario has a number in the response measure.
5. Sweep the ISO/IEC 25010:2023 model. Ask the probing question for each characteristic. Add a scenario or record "not relevant" with the reason.
6. List constraints: technical, organizational, regulatory, budget, time. A constraint is fixed. Do not trade it.
7. List assumptions and open questions. Each has an owner and the decision it blocks.
8. Estimate. Compute peak QPS, storage growth, bandwidth, and the latency budget with the formulas in [QUALITY_ATTRIBUTES.md](QUALITY_ATTRIBUTES.md#back-of-the-envelope-estimation). Round to one significant figure.
9. Identify the ASRs. Build the utility tree. Rank each leaf (importance, difficulty). The (H,H) leaves drive the style.
10. Ask. When an answer in the question bank would change the style, ask the user before step 1 of `architecture-patterns`. Otherwise, record an assumption and continue.

## Architecturally significant requirements

A requirement is an ASR when at least one is true:

- It has a high business value and a high technical risk (H,H in the utility tree).
- It forces a choice between styles, data models, or deployment units.
- It is hard or expensive to change later (a one-way door).
- It crosses a trust boundary, a team boundary, or a regulatory boundary.
- It sets a number that the current design cannot meet.

## Rules

| Rule | Violation signal |
| --- | --- |
| Every quality attribute has a scenario with a measurable response | "The system must be fast"; "high availability" with no nines |
| Every scenario names its environment | A latency target with no load level; an availability target with no failure mode |
| Constraints and requirements are separate lists | "Must use Kafka" listed as a requirement with no force behind it |
| Every assumption has an owner and a blocked decision | "Assume low traffic" with no source |
| Estimates show the formula and the inputs | A storage number with no record size or retention |
| At most five (H,H) leaves | Every leaf ranked high; no trade-off is possible |
| The style follows the ASRs, not the reverse | Requirements rewritten to justify a style already chosen |
| Missing data that changes the style is asked, not guessed | A microservices decision on an unknown team count |

## Trade-offs and when not to use

- A small fix inside an existing boundary needs no utility tree. Write one scenario only if the fix changes a measured response.
- Do not run all 25010 characteristics in depth for every change. Sweep them in one pass; go deep only where the answer is not "not relevant".
- Estimates are orders of magnitude. Do not spend time on the third digit. Load-test when the estimate is within 2x of a limit.
- Asking costs the user's time. Ask only the questions whose answers change the style, the data model, or the deployment unit.

## Anti-patterns

- **Adjective requirements**: "scalable", "robust", "user-friendly" with no measure.
- **Solution as requirement**: the PRD names a technology without a force.
- **Happy-path only**: no scenario for failure, overload, attack, or change.
- **Average as target**: the target is a mean, so p99 is never checked.
- **Gold-plated nines**: 99.999% asked where the business tolerates hours of downtime.
- **Silent assumption**: traffic, data size, or team size guessed and not written down.
- **Stakeholder blind spot**: operators, auditors, and finance never consulted.

## Record in the decision

Add these lines to the decision record above the `architecture-patterns` lines:

```text
Goals: <business goal> — <driver> — <success measure>; one line each
Stakeholders: <role> — <concern>
Use cases: <UC-id> <actor> — <goal> — <crosses boundary: yes | no>
Scenarios: <QAS-id> <attribute> — <source> / <stimulus> / <artifact> / <environment> / <response> / <measure>
Constraints: <type: technical | organizational | regulatory | budget | time> — <constraint> — <source>
Estimates: peak QPS <n> — storage <n>/year — bandwidth <n> — latency budget <n> ms (formula inputs in the record)
ASRs: <QAS-id> — (<importance>,<difficulty>) — <why significant>
Assumptions: <assumption> — <owner> — <decision it blocks>
Open questions: <question> — <answer that would change the style>
```

A decision with no `Scenarios` line, or with a scenario that has no measure, is `changes required`.

## Sources

*Software Architecture in Practice*, 4th edition (Len Bass, Paul Clements, Rick Kazman) for quality-attribute scenarios, tactics, and ASRs; ISO/IEC 25010:2023 *Product quality model* and ISO/IEC 25019:2023 *Quality-in-use model* (iso.org); *Quality Attribute Workshops* and ATAM technical reports (Software Engineering Institute, Carnegie Mellon University); *Just Enough Software Architecture* (George Fairbanks); *Design It!* (Michael Keeling); *Software Requirements*, 3rd edition (Karl Wiegers, Joy Beatty); *Designing Data-Intensive Applications* (Martin Kleppmann); *System Design Interview* (Alex Xu); *Site Reliability Engineering* (Google, sre.google); "Latency numbers every programmer should know" (Jeff Dean, Peter Norvig).
