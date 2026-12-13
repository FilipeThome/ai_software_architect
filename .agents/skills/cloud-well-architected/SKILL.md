---
name: cloud-well-architected
description: Cloud architecture quality for the architect - AWS Well-Architected (six pillars), Azure Well-Architected Framework (five pillars), and Google Cloud Well-Architected Framework mapped into one checklist per pillar (operational excellence, security, reliability, performance efficiency, cost optimization and FinOps, sustainability), plus reliability engineering (SLI, SLO, SLA, error budgets, availability math, multi-zone and multi-region, disaster recovery strategies with RPO and RTO), scalability, observability with OpenTelemetry, deployment and infrastructure as code, compute selection (serverless, containers, Kubernetes, VMs), cost modeling, and cell-based architecture. Use when a decision places a workload in the cloud, states an availability, latency, scale, recovery, or cost target, or picks a compute or deployment model.
disable-model-invocation: true
---

# Cloud well-architected

A cloud design is a set of trade-offs between six pillars. Name the targets first, then pick the cheapest design that meets them. "Highly available" with no number is not a requirement.

- [PILLARS.md](PILLARS.md): framework mapping, one checklist per pillar, SLO and availability math, DR strategies, scalability, observability, IaC and GitOps, compute selection table, cost model, cell-based architecture.
- Style and pattern one-liners (cell-based, deployment stamps, geodes, throttling, health endpoint monitoring) are in `.agents/skills/architecture-patterns/`. The Azure Architecture Center cloud design patterns catalog is the long-form source.
- Security pillar detail: `.agents/skills/security-architecture/`. Data recovery and storage: `.agents/skills/data-architecture/`. Config, logs, and disposability: `.agents/skills/twelve-factor/`.

## When to use

- A workload is new to the cloud, moves between providers, or adds a region.
- A requirement states availability, latency, throughput, recovery, or a budget.
- The decision picks compute (functions, containers, Kubernetes, VMs), a deployment model, or an IaC tool.
- An incident or cost report shows a pillar is failing.

## Decision procedure

1. Write the targets as numbers: SLO per user journey, RPO and RTO, peak load and growth, latency percentile, monthly budget, residency, carbon or region constraints.
2. Classify the workload criticality: tier 0 (revenue or safety), tier 1 (business), tier 2 (internal), tier 3 (batch, best effort). Tier sets the default targets.
3. Compute the availability of the proposed topology with the serial and parallel formulas. Add redundancy only where the math misses the SLO.
4. Pick the DR strategy whose RPO and RTO meet the targets at the lowest cost.
5. Pick compute from the selection table by workload shape, team skills, and operations budget.
6. Run each pillar checklist in PILLARS.md. Mark each line met, not applicable, or risk.
7. Model monthly cost at baseline and at peak. Compare against the budget and against the cost of downtime.
8. Name the observability signals that prove each SLO and the alert that fires on budget burn.
9. Record the trade-offs between pillars that the decision accepts.

## Rules

| Rule | Violation signal |
| --- | --- |
| Every user journey has an SLI and an SLO | Availability stated for "the system"; no measurement point |
| Topology meets the SLO by calculation | 99.99% promised on a single-zone database |
| SLA is looser than the SLO | Internal SLO equals the contractual SLA; no margin |
| Error budget policy exists | Releases continue while the budget is spent |
| Stateless compute; state in managed stores | Sessions in instance memory; sticky sessions required to work |
| Infrastructure is code, reviewed, and drift-checked | Console changes; environments differ by hand |
| Recovery is tested | DR plan exists only as a document |
| Cost is tagged, owned, and budgeted | No cost allocation tags; nobody owns the bill |
| Every alert is actionable and tied to an SLO or saturation | Alert floods on CPU; pages for non-user-facing events |
| Scale-out has a limit and a shed policy | Autoscaling with no max; downstream database overwhelmed |

## Trade-offs and when not to use

- Each added nine costs roughly an order of magnitude in effort and spend. Tier 2 and 3 workloads rarely justify multi-region.
- Multi-region active-active needs conflict handling in data (see `data-architecture`). Prefer active-passive unless the RTO is near zero or latency demands local writes.
- Kubernetes buys portability and control; it costs a platform team. Prefer managed containers or functions without one.
- Multi-cloud for resilience doubles skills and tooling. Use it only for a stated regulatory or commercial force.
- Sustainability and cost usually align (fewer idle resources); latency and reliability usually cost both.

## Anti-patterns

- Lift and shift with no change, then expecting cloud elasticity.
- Single point of failure hidden in a shared dependency (one NAT, one DNS zone, one secrets vault region).
- Retry storms: client retries with no backoff, jitter, or budget during a partial outage.
- Autoscaling on CPU for an I/O-bound or queue-driven workload.
- Snowflake environments and long-lived manual servers.
- Logs without trace ids; metrics with unbounded label cardinality.
- Over-provisioning "for safety" with no load test.
- DR region with no capacity reservation or quota.

## Record in the decision

```text
Criticality: tier <0-3> — <why>
SLO: <journey> — <SLI definition> — <target over window>; SLA <value or none>
Error budget policy: <what happens when spent>
Availability math: <components and result>
Topology: single-zone | multi-zone | multi-region active-passive | multi-region active-active | cells
DR: backup and restore | pilot light | warm standby | multi-site — RPO <value>, RTO <value> — test cadence
Compute: <functions | managed containers | Kubernetes | VMs> — <why>; Rejected: <option> — <why>
Scaling: <axis> — <trigger metric> — <min/max> — <shed or queue policy>
Observability: <signals per SLO> — OpenTelemetry <yes/no> — burn-rate alert
IaC: <tool> — <state backend> — GitOps <yes/no>
Cost: baseline <amount/month>, peak <amount/month> — <budget> — <top cost driver>
Pillar risks: <pillar> — <line not met> — <accepted by, or mitigation>
```

## Sources

AWS Well-Architected Framework and its lenses (aws.amazon.com/architecture/well-architected), AWS whitepaper "Disaster Recovery of Workloads on AWS", Microsoft Azure Well-Architected Framework and Azure Architecture Center cloud design patterns (learn.microsoft.com), Google Cloud Well-Architected Framework (cloud.google.com/architecture/framework), *Site Reliability Engineering* and *The Site Reliability Workbook* (Google), *Implementing Service Level Objectives* (Hidalgo), OpenTelemetry documentation (opentelemetry.io), FinOps Foundation framework (finops.org), Green Software Foundation Software Carbon Intensity specification, *Release It!* (Nygard), AWS "Reducing the Scope of Impact with Cell-Based Architecture" whitepaper, OpenGitOps principles (CNCF).
