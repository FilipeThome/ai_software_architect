---
name: architecture-evaluation
description: Evaluation of a proposed or existing architecture against its quality-attribute scenarios - ATAM (steps, sensitivity points, trade-off points, risks, non-risks, risk themes), CBAM for cost-benefit ranking, lightweight ATAM and mini-QAW, risk storming, pre-mortem, architecture fitness functions (atomic or holistic, triggered or continual) per quality attribute and tool, evolutionary architecture, a review checklist of AR-nn checks, the review verdict shape, technical-debt classification (Fowler's quadrant), and architecture decay signals. Use when the architect has a candidate decision to test, when the architecture-reviewer agent reviews a decision record, when two candidates must be ranked, or when an existing system shows decay.
disable-model-invocation: true
---

# Architecture evaluation

A decision is a hypothesis until it is tested against the scenarios. Evaluate before code, and keep evaluating with fitness functions after.

Inputs come from `requirements-analysis`: scenarios, utility tree, ASRs. Candidate styles come from [STYLES.md](../architecture-patterns/STYLES.md). This skill tests them.

- [METHODS.md](METHODS.md): ATAM, CBAM, lightweight ATAM, mini-QAW, risk storming, pre-mortem, fitness functions per attribute and tool, evolutionary architecture, the full `AR-nn` checklist, technical debt, and decay signals.

## When to use

- A decision record is ready and needs review before implementation.
- Two or three candidate styles survive the shortlist and must be ranked.
- A change touches an (H,H) leaf of the utility tree.
- An existing system misses its scenarios, or shows decay signals.
- The architecture-reviewer agent runs its gate.

## Choose the method

| Situation | Method | Effort |
| --- | --- | --- |
| New system, large or regulated, several stakeholders | Full ATAM | Days |
| Decision for one module or one change | Lightweight ATAM | Hours |
| Requirements are weak; no scenarios yet | Mini-QAW, then lightweight ATAM | Hours |
| Several strategies compete for one budget | CBAM after ATAM | Hours |
| Diagram exists; risks unknown | Risk storming | One session |
| Plan looks fine; nobody sees the failure | Pre-mortem | One session |
| Decision is approved | Fitness functions | Continuous |

An AI architect simulates the workshops from the written inputs. It plays each stakeholder role in turn, then marks every output that needs confirmation from a person as an assumption.

## Decision procedure

1. Collect inputs: business drivers, the utility tree, the decision record, and C4 context and container views.
2. Pick the method with the table above.
3. For each (H,H) and (H,M) scenario, trace the scenario through the architecture. Name the approach (style, pattern, tactic) that answers it.
4. Record sensitivity points, trade-off points, risks, and non-risks per scenario. Group risks into risk themes.
5. Run the `AR-nn` checklist in [METHODS.md](METHODS.md#architecture-review-checklist).
6. For every risk that stays, name the mitigation or the fitness function that will detect it.
7. Classify any debt the decision takes on with Fowler's quadrant. Deliberate debt needs a repayment trigger.
8. Write the verdict.

## Rules

| Rule | Violation signal |
| --- | --- |
| Evaluate against scenarios, not opinions | A finding with no `QAS-nn` or `AR-nn` |
| Every risk has an owner and a mitigation or an acceptance | A risk list with no next step |
| Every trade-off point names both attributes | "Adds latency" without the attribute it buys |
| Every ASR has a fitness function or a named gap | An approved decision with no `Fitness` line |
| A finding cites the check ID and the evidence | "Looks too complex" |
| Deliberate debt has a trigger to repay | "We will fix it later" with no condition |
| The reviewer does not redesign | The review proposes a new style instead of a finding |

## Trade-offs and when not to use

- Full ATAM costs days of stakeholder time. Use it for systems where a wrong style costs months.
- A small fix inside one boundary needs only the checklist rows it touches.
- Fitness functions cost build time and maintenance. Write them for ASRs, not for every preference.
- CBAM numbers are judgment. Use them to rank, not to claim precision.

## Anti-patterns

- **Review theater**: a meeting with no scenarios, no findings, and approval at the end.
- **Checklist only**: every box ticked, no scenario traced.
- **Late evaluation**: review after the code exists, when changes cost the most.
- **Risk without theme**: fifty risks and no pattern named.
- **Fitness function as test of code style**: checks that do not protect an ASR.
- **Unbounded debt**: debt accepted without a trigger, owner, or limit.

## Verdict shape

```text
Verdict: accept | changes required
Method: <ATAM | lightweight ATAM | mini-QAW | risk storming | pre-mortem | checklist>
Scenarios traced: <QAS-ids>
Findings:
- AR-07 high — <evidence in the record or diagram> — <required change>
- AR-21 medium — <evidence> — <required change>
Sensitivity points: <decision> — <attribute it affects>
Trade-off points: <decision> — <attribute gained> vs <attribute lost>
Risks: <risk> — <theme> — <owner> — <mitigation | accepted>
Non-risks: <decision> — <why safe>
Debt: <item> — <quadrant> — <repayment trigger>
```

Severity: high blocks acceptance; medium blocks unless accepted with an owner; low is advice. Any high finding makes the verdict `changes required`.

## Record in the decision

Add these lines to the decision record after the `architecture-patterns` lines:

```text
Evaluation: <method> — <date> — <verdict>
Sensitivity: <decision> — <attribute>
Trade-offs: <decision> — <gained> vs <lost> — accepted because <driver>
Risks: <risk> — <theme> — <owner> — <mitigation | accepted>
Non-risks: <decision> — <why>
Fitness: <QAS-id> — <function> — <atomic | holistic> — <triggered | continual> — <tool>
Debt: <item> — <reckless | prudent> <deliberate | inadvertent> — <trigger to repay>
```

## Sources

*Evaluating Software Architectures: Methods and Case Studies* (Paul Clements, Rick Kazman, Mark Klein); *Software Architecture in Practice*, 4th edition (Bass, Clements, Kazman); ATAM, CBAM, and Quality Attribute Workshop technical reports (Software Engineering Institute, Carnegie Mellon University); "Mini-QAW" (Will Chaparro, Michael Keeling, Ipek Ozkaya); *Design It!* (Michael Keeling); risk storming (Simon Brown, riskstorming.com, *Software Architecture for Developers*); "Performing a Project Premortem" (Gary Klein, *Harvard Business Review*, 2007); *Building Evolutionary Architectures*, 2nd edition (Neal Ford, Rebecca Parsons, Patrick Kua, Pramod Sadalage); *Fundamentals of Software Architecture* (Mark Richards, Neal Ford); "Technical Debt Quadrant" (Martin Fowler, martinfowler.com); "Technical debt" (Ward Cunningham, OOPSLA 1992 experience report); *Your Code as a Crime Scene* (Adam Tornhill).
