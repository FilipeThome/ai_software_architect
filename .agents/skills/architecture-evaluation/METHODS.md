# Evaluation methods

Reference for [SKILL.md](SKILL.md). Read only the section the method needs.

## Vocabulary

| Term | Meaning | Example |
| --- | --- | --- |
| Architectural approach | A style, pattern, or tactic that answers a scenario | Read replicas for search latency |
| Sensitivity point | A decision that one quality attribute depends on strongly | Cache TTL sets both staleness and database load |
| Trade-off point | A sensitivity point for two or more attributes, in opposite directions | Synchronous replication: more durability, more write latency |
| Risk | A decision that may cause a scenario to fail | Single shared database across all services |
| Non-risk | A decision that is safe for the scenarios, with the reason | Stateless web tier behind a load balancer |
| Risk theme | A pattern across several risks; it shows a systemic weakness | "No back-pressure anywhere in the async paths" |

## ATAM

The Architecture Tradeoff Analysis Method (SEI). It finds where decisions trade one attribute against another, and the risks that follow.

### Phases and steps

| Phase | Step | Output |
| --- | --- | --- |
| 0 Partnership and preparation | Agree scope, participants, inputs | Evaluation plan |
| 1 Evaluation (architects, evaluators) | 1 Present the ATAM | Shared method |
| | 2 Present the business drivers | Goals, constraints, key attributes |
| | 3 Present the architecture | Views (C4 context, container, deployment) |
| | 4 Identify the architectural approaches | List of approaches |
| | 5 Generate the quality-attribute utility tree | Ranked scenarios (importance, difficulty) |
| | 6 Analyze the approaches against the top scenarios | Sensitivity points, trade-off points, risks, non-risks |
| 2 Evaluation (all stakeholders) | 7 Brainstorm and prioritize scenarios by vote | Stakeholder scenario list, compared with the tree |
| | 8 Analyze the approaches again with the new top scenarios | More points and risks |
| | 9 Present the results | Report |
| 3 Follow-up | Write the final report; track risks | Risk register, mitigation owners |

### Outputs

- The approaches, mapped to the scenarios they serve.
- The utility tree and the stakeholder scenarios, ranked.
- Sensitivity points and trade-off points.
- Risks and non-risks.
- Risk themes, each traced back to the business driver it threatens.

### Analysis template per scenario

```text
Scenario: QA-05: zone failure, 0 lost orders, 99.95%
Approach: active-active across 2 zones; outbox to broker; idempotent consumers
Sensitivity: broker replication factor: availability, durability
Trade-off: synchronous DB commit to 2 zones: durability (+) vs write latency (−)
Risk: R-03 broker cluster in one zone only: theme "single-zone infrastructure"
Non-risk: stateless API instances: any zone can serve
Reasoning: <why the approach meets or misses the measure>
```

## Lightweight ATAM

For one module or one change. Same outputs, a few hours, the team only.

1. Restate the business drivers in five lines.
2. Reuse the utility tree from the decision. Skip voting.
3. Analyze only the (H,H) and (H,M) scenarios.
4. Write sensitivity points, trade-off points, risks, and non-risks.
5. Name one risk theme or say none.
6. Convert each risk to a mitigation, a fitness function, or an accepted risk with an owner.

## Quality Attribute Workshop and mini-QAW

Use before ATAM when no scenarios exist. QAW (SEI) has eight steps: introduction, business mission, architectural plan, identify drivers, brainstorm scenarios, consolidate scenarios, prioritize scenarios, refine the top scenarios into six parts.

Mini-QAW is a short version:

1. Teach the quality-attribute taxonomy (use ISO/IEC 25010:2023 from `requirements-analysis`).
2. Brainstorm raw scenarios against the taxonomy, one sticky note each.
3. Group, merge, and dot-vote.
4. Refine the top scenarios into six parts with a response measure.
5. Build the utility tree.

An AI architect generates the raw scenarios per characteristic, then asks the user to vote on the top five.

## CBAM

The Cost Benefit Analysis Method (SEI). It ranks architectural strategies by return on investment. Run it after ATAM, on the risks and scenarios that remain.

1. Collate the scenarios. Keep the top third by priority.
2. Refine them. Write four response levels per scenario: worst, current, desired, best.
3. Prioritize the scenarios. Stakeholders split 100 votes. The weight is the vote share.
4. Assign utility (0 to 100) to each response level.
5. List the architectural strategies and the scenarios each affects.
6. Estimate the expected response level of each strategy per scenario. Read its utility from the curve.
7. Compute the benefit: `benefit(strategy) = Σ over scenarios (utility_expected − utility_current) × weight`.
8. Compute `ROI = benefit / cost`. Cost includes build, run, and operations.
9. Rank by ROI. Confirm against intuition. A surprise is a missing scenario or a wrong cost.

```text
Strategy S2 (read replicas): QA-03 utility 40 → 80, weight 0.4 → +16; QA-06 70 → 70, weight 0.2 → 0
benefit 16, cost 4 person-weeks + 1.5k/month → ROI rank 1
```

## Risk storming

A visual, collaborative technique (Simon Brown).

1. Draw the architecture at one C4 level (container level first).
2. Each participant marks risks alone, on the diagram, with a score: likelihood (1 to 3) × impact (1 to 3).
3. Merge the marks. Converging marks show agreement; divergence shows a knowledge gap.
4. Discuss the top risks. Decide: mitigate, accept, or investigate (spike).
5. Repeat at the component level for the top risks.

Prompt categories: availability, performance, scalability, security, data loss, third-party dependency, team skills, cost, delivery deadline.

## Pre-mortem

Gary Klein's technique against overconfidence.

1. State: "It is 12 months later. The system failed badly."
2. Each participant writes, alone, every reason it failed.
3. Read the reasons round-robin. Cluster them.
4. Rank the clusters by likelihood and impact.
5. Change the plan for the top three, or add a fitness function or an early warning signal.

An AI architect writes the failure stories from the viewpoint of each stakeholder: user, operator, security, finance, the team that inherits the code.

## Fitness functions

A fitness function is an objective check that an architectural characteristic still holds (Ford, Parsons, Kua).

| Dimension | Values | Meaning |
| --- | --- | --- |
| Scope | Atomic, holistic | One characteristic in one context, or several together in a shared context |
| Cadence | Triggered, continual | Runs on an event (commit, deploy), or monitors all the time in production |
| Result | Static, dynamic | Fixed pass value, or a value that depends on context (for example scale) |
| Execution | Automated, manual | Prefer automated; manual only for legal or exploratory checks |
| Origin | Intentional, emergent | Defined up front, or added when a new risk appears |
| Coverage | Domain-specific, general | Business rule (for example data residency), or a generic quality |
| Temporal | Time-boxed | "Remove this dependency by date X" |

### Examples per attribute

| Attribute | Fitness function | Type | Tool examples |
| --- | --- | --- | --- |
| Modularity | No import from `domain` to `infrastructure`; no cycles between modules | Atomic, triggered | ArchUnit, Konsist, Spring Modulith `verify()`, dependency-cruiser, import-linter, depguard, cargo-deny |
| Modularity | Module public surface only; no deep imports | Atomic, triggered | ESLint `no-restricted-imports`, Kotlin `internal`, Java modules |
| Coupling | Afferent and efferent coupling and instability within limits | Atomic, triggered | JDepend, SonarQube |
| Performance | p99 latency of the checkout scenario under load | Atomic, triggered | Gatling, k6, JMeter, Locust |
| Performance | Micro-benchmark regression under 5% | Atomic, triggered | JMH, criterion (Rust), `go test -bench`, pytest-benchmark |
| Performance | Production p99 against SLO; error-budget burn rate | Holistic, continual | Prometheus alerts, OpenTelemetry, cloud monitoring |
| Availability | Kill an instance or a zone; scenario still meets its measure | Holistic, continual | Chaos Monkey, AWS Fault Injection Service, Azure Chaos Studio, LitmusChaos, Gremlin |
| Availability | Synthetic transaction every minute | Holistic, continual | Synthetic monitoring, Blackbox exporter |
| Recoverability | Restore from backup into a fresh environment; RTO measured | Holistic, triggered (scheduled) | Pipeline job with restore scripts |
| Security | No known critical CVE in dependencies or images | Atomic, triggered | OWASP Dependency-Check, Dependabot, Trivy, Grype, `npm audit`, `cargo audit`, `govulncheck` |
| Security | No secret in the repository | Atomic, triggered | gitleaks, GitHub secret scanning |
| Security | Dynamic scan of the deployed API | Holistic, triggered | OWASP ZAP |
| Deployability | Lead time and deploy frequency; rollback time | Holistic, continual | DORA metrics from the pipeline |
| Compatibility | Consumer contracts pass before provider deploys | Atomic, triggered | Pact, Spring Cloud Contract, schema registry compatibility mode |
| Data | Migrations are backward compatible (expand before contract) | Atomic, triggered | Flyway or Liquibase checks in CI, schema diff |
| Frontend performance | Bundle size budget; Core Web Vitals | Atomic, triggered | size-limit, Lighthouse CI |
| Accessibility | WCAG 2.2 AA rules on key pages | Atomic, triggered | axe-core, Lighthouse |
| Cost | Monthly cost per active user under the ceiling | Holistic, continual | Cloud cost reports, Infracost on pull requests |
| Observability | Every service emits trace context and health endpoints | Atomic, triggered | OpenTelemetry tests, contract tests on `/health` |
| Compliance | Personal data stays in the allowed region | Domain-specific, continual | Policy as code (OPA, cloud policies) |

## Evolutionary architecture

An evolutionary architecture supports guided, incremental change across several dimensions (Ford, Parsons, Kua).

- Guided: fitness functions encode the target characteristics. A change that breaks one fails the build.
- Incremental: small changes, deployed through a pipeline; the architecture is a series of small decisions, not one big one.
- Multiple dimensions: technical, data, security, operational. Each dimension has its own fitness functions.
- Appropriate coupling: couple where the domain is cohesive; decouple at the quanta boundary.
- Architecture quantum: an independently deployable unit with high functional cohesion and its own quality attributes. Different quanta may have different characteristics.
- Last responsible moment: defer a decision until the cost of not deciding exceeds the cost of deciding.
- Make reversibility cheap: feature toggles, expand and contract, strangler fig (see `evolution-migration`).

## Architecture review checklist

The architecture-reviewer agent cites these IDs. Mark each check pass, fail (with evidence), or not applicable.

### Requirements and traceability

- **AR-01** Every business goal has a driver and a success measure.
- **AR-02** Every quality attribute in scope has a six-part scenario with a numeric measure.
- **AR-03** The ASRs are named and ranked in a utility tree.
- **AR-04** Each ASR is traced to the approach that answers it.
- **AR-05** Constraints are listed separately from requirements, each with a source.
- **AR-06** Assumptions and open questions have owners and the decisions they block.
- **AR-07** Estimates (QPS, storage, bandwidth, latency budget) show formulas and inputs.

### Style and structure

- **AR-08** The style choice names at most three ranked forces.
- **AR-09** Rejected alternatives are listed with the reason.
- **AR-10** The chosen style is the simplest that meets the top forces.
- **AR-11** Module or service boundaries follow business capabilities or bounded contexts.
- **AR-12** Each boundary has a public surface; internals are private.
- **AR-13** Dependencies point inward toward policy; the domain has no framework imports.
- **AR-14** No cycle exists between modules or services.
- **AR-15** The deploy units match the team ownership (Conway's law checked).

### Data

- **AR-16** Each piece of data has one owning module or service.
- **AR-17** No module reads another module's tables.
- **AR-18** The consistency model per invariant is stated (immediate or eventual, with the maximum delay).
- **AR-19** State changes that publish events use the outbox or an equivalent.
- **AR-20** Data growth, retention, archiving, and deletion are planned.
- **AR-21** Schema changes follow expand and contract; no breaking migration in one step.
- **AR-22** Backups exist and the restore is tested against RPO and RTO.

### Integration

- **AR-23** Every integration has a stated direction, contract, and version policy.
- **AR-24** Foreign models stop at an anti-corruption layer.
- **AR-25** Every message consumer is idempotent.
- **AR-26** Synchronous call chains on the critical path fit the latency budget.
- **AR-27** Contracts are tested (consumer-driven or schema compatibility).

### Reliability and performance

- **AR-28** Every remote call has a timeout and a bounded retry with backoff and jitter.
- **AR-29** Cascading failure is contained (circuit breaker, bulkhead, load shedding).
- **AR-30** No single point of failure exists for the availability target.
- **AR-31** Overload has a defined behavior (back-pressure, queue limits, 429).
- **AR-32** Capacity covers the peak estimate with headroom for one failure domain.
- **AR-33** Degraded modes are defined for non-critical dependencies.

### Security

- **AR-34** A threat model exists for every trust boundary that changes.
- **AR-35** Authentication and authorization are enforced at a defined layer, deny by default.
- **AR-36** Sensitive data is classified, encrypted in transit and at rest, and minimized.
- **AR-37** Secrets come from the environment or a vault, never from code or images.
- **AR-38** Tenant isolation is enforced in one place and tested.
- **AR-39** Audit logs record security-relevant actions without sensitive payloads.

### Operability

- **AR-40** Logs, metrics, and traces exist for every scenario on the critical path.
- **AR-41** SLOs and alerts exist for the availability and latency scenarios.
- **AR-42** Configuration is external; the same artifact runs in every environment.
- **AR-43** Deploy and rollback are automated; rollback is tested.
- **AR-44** Run cost is estimated against the budget constraint.

### Evolution and governance

- **AR-45** Each ASR has a fitness function, or the gap is named as a risk.
- **AR-46** One-way-door decisions have an ADR with alternatives and consequences.
- **AR-47** Migration steps each ship and each can roll back (see `evolution-migration`).
- **AR-48** Deliberate technical debt is classified, owned, and has a repayment trigger.
- **AR-49** New technology is checked against the technology radar and the paved road.
- **AR-50** C4 views (context, container) match the decision text.

### AI and ML

Apply only when the design contains a language model, an agent, or a trained model. Detail is in `ai-llm-systems` and `ml-systems`.

- **AR-51** The simpler rung was tried and its failure is recorded: a rule or single model call before a workflow, a workflow before an agent, one agent before several, a heuristic before a trained model.
- **AR-52** Each model-backed feature has an evaluation set with a pass threshold, run before every prompt, model, or data change.
- **AR-53** Untrusted content (user input, documents, web pages, tool results, memory) cannot trigger a privileged tool or reach private data and an external channel in one session without human approval.
- **AR-54** Cost and latency per request are estimated, and loops have step, token, and retry limits.
- **AR-55** A model or provider failure, a timeout, and a missing feature each have a defined fallback.
- **AR-56** Production quality is monitored: sampled grading or user feedback for language models; input, prediction, and performance drift for trained models, with a retraining or rollback trigger.
- **AR-57** Training and serving use one feature definition, and a trained model can be rebuilt from versioned code, data, and parameters.

## Technical debt

Ward Cunningham's metaphor: shipping code that does not match current understanding borrows time; the interest is the extra cost of every later change. Martin Fowler's quadrant classifies how the debt was taken:

| | Reckless | Prudent |
| --- | --- | --- |
| Deliberate | "No time for design." | "Ship now, and handle the consequences." |
| Inadvertent | "What is layering?" | "Now we know how we should have done it." |

- Prudent deliberate: acceptable. Record it with an owner and a repayment trigger (a date, a load level, a feature).
- Prudent inadvertent: normal learning. Refactor when the area changes next.
- Reckless deliberate: reject in review.
- Reckless inadvertent: a skills gap. Fix with pairing, guidance, and fitness functions.

Architectural debt costs more than code debt: it spreads across modules and teams. Rank it by interest (how often the area changes × the extra cost per change), not by size.

## Architecture decay signals

| Signal | Likely cause | Check |
| --- | --- | --- |
| One feature change touches many modules or services | Wrong boundaries; shotgun surgery | AR-11, AR-14 |
| Services that must deploy together | Distributed monolith | AR-15, AR-23 |
| Cross-module joins or shared tables appear | Data ownership broken | AR-16, AR-17 |
| Cycles in the dependency graph grow | Boundaries not enforced | AR-14, AR-45 |
| Lead time and change failure rate rise | Coupling, missing tests, risky deploys | AR-43 |
| p99 latency drifts up release by release | Unbudgeted hops or chatty calls | AR-26 |
| Hot spots: high churn and high complexity in the same files | God modules | Code-as-crime-scene analysis (Tornhill) |
| Workarounds and duplicate implementations of one capability | Platform gaps or missing ownership | AR-49 |
| Decision records no longer match the code | Governance gap | AR-46, AR-50 |
| On-call load grows; incidents repeat | Missing resilience or observability | AR-29, AR-40 |

Decay is gradual. Fitness functions turn these signals into failing builds before they become rewrites.
