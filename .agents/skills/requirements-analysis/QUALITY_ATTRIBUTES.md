# Quality attributes, estimation, and questions

Reference for [SKILL.md](SKILL.md). Read only the section the step needs.

## Scenario template

A quality-attribute scenario has six parts. A scenario with no number in the response measure is not finished.

| Part | Question | Example |
| --- | --- | --- |
| Source | Who or what causes the stimulus? | 5,000 concurrent shoppers |
| Stimulus | What happens? | Submit checkout |
| Artifact | Which part of the system receives it? | Order service and payment adapter |
| Environment | Under which conditions? | Black Friday peak, one availability zone down |
| Response | What must the system do? | Accept the order and confirm to the shopper |
| Response measure | How is success measured? | p99 under 400 ms; zero lost orders |

Write it as one line in the record:

```text
QA-03 performance: 5,000 shoppers / submit checkout / order service / peak, one AZ down / order accepted / p99 < 400 ms, 0 lost
```

Write at least one scenario for normal load, one for failure, and one for change. Use IDs (`QA-nn`) so ADRs and fitness functions can cite them.

## Worked examples per attribute

| Attribute | Source | Stimulus | Artifact | Environment | Response | Measure |
| --- | --- | --- | --- | --- | --- | --- |
| Performance (latency) | Mobile user | Search request | Catalog API | Normal load, 2,000 QPS | Results returned | p95 < 150 ms, p99 < 300 ms server side |
| Performance (throughput) | Payment network | Settlement file of 2 M rows | Batch importer | Nightly window | File processed | Done in < 45 min |
| Scalability | Marketing campaign | Traffic rises 10x in 5 min | Web tier and checkout | Peak season | Scale out | p99 stays < 500 ms; no manual action |
| Elasticity | Load drops after peak | QPS falls 80% | Compute fleet | Off-peak | Scale in | Capacity back to baseline in < 15 min |
| Availability | Cloud provider | One availability zone fails | Order service | Production, peak | Fail over | No order lost; < 1 min of errors; 99.95% monthly |
| Recoverability | Operator error | Table dropped | Primary database | Production | Restore | RPO ≤ 5 min, RTO ≤ 1 h |
| Fault tolerance | Payment provider | Responds in 30 s | Payment adapter | Normal load | Time out, degrade | Timeout at 2 s; order kept as pending; no thread exhaustion |
| Security (confidentiality) | External attacker | Requests another tenant's invoice by ID | Invoice API | Internet-facing | Deny and log | 0 cross-tenant reads; alert within 5 min |
| Security (integrity) | Insider | Edits a posted ledger entry | Ledger store | Production | Reject; keep history | 100% of changes append-only and audited |
| Security (authenticity) | Bot | Credential stuffing, 1,000 logins/min | Login endpoint | Internet-facing | Throttle and challenge | < 1% of attempts reach password check |
| Modifiability | Product owner | Add a new payment method | Payment module | Development time | Change made and deployed | ≤ 3 days; ≤ 1 module changed; no change to order module |
| Deployability | Developer | Merge to main | Any service | Working hours | Deploy to production | < 30 min lead time; rollback < 5 min; zero downtime |
| Testability | Developer | Change a pricing rule | Pricing domain | Local build | Unit tests run | Rule tested without DB or network; suite < 60 s |
| Observability | On-call engineer | p99 alert fires | Checkout flow | Production incident | Find the failing hop | Root cause hop identified in < 10 min from traces |
| Interoperability | Partner system | Sends order in partner format v2 | Integration adapter | Production | Translate and accept | 100% schema-valid messages accepted; invalid ones dead-lettered |
| Interaction capability | First-time user | Completes sign-up | Web UI | Mobile, 3G | Account created | 90% finish in < 2 min; WCAG 2.2 AA |
| Cost | Finance | Monthly bill review | Whole platform | 1 M monthly active users | Within budget | ≤ 0.02 per active user per month (in the budget currency) |
| Safety | Sensor fault | Reports out-of-range value | Control loop | Operation | Enter safe state | Safe state in < 100 ms; operator warned |

## ISO/IEC 25010:2023 product quality model

Nine characteristics. The 2023 revision renamed usability to interaction capability and portability to flexibility, added safety, and moved quality in use to ISO/IEC 25019:2023. Sweep every row once.

| Characteristic | Sub-characteristics | Probing question |
| --- | --- | --- |
| Functional suitability | Completeness, correctness, appropriateness | Which use case, if wrong, costs money or trust, and how is "correct" checked? |
| Performance efficiency | Time behaviour, resource utilization, capacity | What is the peak load, and which response must stay under which percentile at that load? |
| Compatibility | Co-existence, interoperability | Which systems must exchange data with this one, in which formats and versions? |
| Interaction capability | Appropriateness recognizability, learnability, operability, user error protection, user engagement, inclusivity, user assistance, self-descriptiveness | Who are the users, on which devices, and which accessibility level is required? |
| Reliability | Faultlessness, availability, fault tolerance, recoverability | How much downtime and data loss can the business accept (SLO, RPO, RTO)? |
| Security | Confidentiality, integrity, non-repudiation, accountability, authenticity, resistance | Which data is sensitive, who may see or change it, and which regulation applies? |
| Maintainability | Modularity, reusability, analysability, modifiability, testability | Which parts will change most often, and how fast must a change reach production? |
| Flexibility | Adaptability, scalability, installability, replaceability | Which environment, vendor, or load level may change in the next two years? |
| Safety | Operational constraint, risk identification, fail safe, hazard warning, safe integration | Can a failure harm a person, property, or the environment? If yes, what is the safe state? |

Quality in use (ISO/IEC 25019:2023): beneficialness, freedom from risk, acceptability. Use it for goals, not for scenarios.

## Utility tree

The utility tree turns "quality" into ranked, testable leaves. Root: utility. Level 1: attribute. Level 2: refinement. Leaf: one scenario with (importance, difficulty), each H, M, or L.

- Importance: business value if met. Ask the business stakeholder.
- Difficulty: technical risk to meet it. The architect rates it.
- (H,H) leaves are the ASRs that drive the style. Analyze them first.
- (H,L) leaves are must-haves that are easy. Check them; do not design around them.
- (L,H) leaves are traps. Question them before spending on them.

```mermaid
flowchart LR
  U[Utility] --> P[Performance]
  U --> A[Availability]
  U --> M[Modifiability]
  U --> S[Security]
  P --> P1[Checkout latency]
  P1 --> L1["QA-03 p99 under 400 ms at peak (H,H)"]
  A --> A1[Zone failure]
  A1 --> L2["QA-05 0 lost orders, 99.95% (H,H)"]
  A --> A2[Data recovery]
  A2 --> L3["QA-06 RPO 5 min, RTO 1 h (H,M)"]
  M --> M1[New payment method]
  M1 --> L4["QA-09 3 days, 1 module (M,M)"]
  S --> S1[Tenant isolation]
  S1 --> L5["QA-11 0 cross-tenant reads (H,M)"]
```

Write the tree as a table when Mermaid is not rendered:

| Attribute | Refinement | Scenario | Importance | Difficulty |
| --- | --- | --- | --- | --- |
| Performance | Checkout latency | QA-03 | H | H |
| Availability | Zone failure | QA-05 | H | H |

## Back-of-the-envelope estimation

Show the formula and the inputs. Round to one significant figure. Say which input is an assumption.

### Load

```text
avg QPS   = DAU × requests per user per day / 86,400
peak QPS  = avg QPS × peak factor          (2 to 3 for steady B2B, 5 to 10 for consumer or campaigns)
write QPS = peak QPS × write ratio
read:write ratio decides caching, replicas, and CQRS
```

Example: 10 M DAU × 20 requests / 86,400 ≈ 2,300 avg QPS. Peak factor 3 → ~7,000 QPS. Write ratio 10% → ~700 write QPS.

### Concurrency (Little's law)

```text
in-flight requests = arrival rate (QPS) × time in system (s)
instances          = in-flight requests / safe concurrency per instance
```

Example: 7,000 QPS × 0.2 s = 1,400 in flight. At 200 per instance, 7 instances, plus headroom for one zone loss (N+1 or 1.5x) → 11.

### Storage

```text
storage per year = new records per day × record size × 365 × replication factor
                   + indexes (≈ 0.3 to 1× data) + backups (× retained copies)
```

Example: 1 M orders per day × 2 KB × 365 ≈ 730 GB per year. Replication 3 → ~2.2 TB. Retention 7 years for audit → ~15 TB. This changes the store choice and the archiving plan.

### Bandwidth

```text
egress bytes/s = peak QPS × average response size
ingress bytes/s = write QPS × average request size
bits/s = bytes/s × 8
```

Example: 7,000 × 10 KB = 70 MB/s ≈ 560 Mbit/s egress. Large media goes to a CDN and object storage, not the API.

### Latency budget

Split the end-to-end target across hops. Sum the hops on the critical path. Keep 20 to 30% for queuing and variance.

```text
budget = client target − network to edge − reserve
hop budget = budget allocated per sequential call; parallel calls cost the slowest one
```

Example for p99 400 ms checkout: edge and TLS 50 ms, gateway 10 ms, order service 60 ms, inventory call 50 ms, payment call 150 ms, database 30 ms, reserve 50 ms. A payment provider at p99 300 ms breaks the budget: make payment asynchronous or confirm later.

Orders of magnitude (approximate, hardware varies):

| Operation | Order |
| --- | --- |
| Main memory reference | ~100 ns |
| Read 1 MB sequentially from memory | ~10 µs |
| SSD random read | ~100 µs |
| Round trip inside one data center | ~0.5 ms |
| Read 1 MB sequentially from SSD | ~1 ms |
| Disk seek (HDD) | ~10 ms |
| Round trip across a continent | ~50 to 100 ms |
| Round trip between continents | ~150 ms |

### Availability

```text
downtime per period = (1 − SLO) × period         (this is the error budget)
serial dependencies:   A = A1 × A2 × … × An
redundant replicas:    A = 1 − (1 − A1) × … × (1 − An)   (only if failures are independent)
```

| SLO | Downtime per year | Downtime per 30 days |
| --- | --- | --- |
| 99% | ~3.65 days | ~7.2 h |
| 99.9% | ~8.8 h | ~43 min |
| 99.95% | ~4.4 h | ~22 min |
| 99.99% | ~53 min | ~4.3 min |
| 99.999% | ~5.3 min | ~26 s |

Example: a service with three serial dependencies at 99.9% each has at most ~99.7%. A 99.95% target then needs redundancy, caching, or removing a dependency from the critical path.

## Clarifying questions

Ask when the answer is missing and would change the style, the data model, or the deployment unit. Otherwise, record an assumption. Group the questions in one message to the user.

### Business and scope

| Question | Changes the style when |
| --- | --- |
| What is the main business goal, and how is success measured? | The goal is time to market (favor a modular monolith) or scale (consider distribution later) |
| Is this a new product, an extension, or a replacement? | Replacement: strangler fig and transitional architectures (see `evolution-migration`) |
| Which capability is the differentiator? | It marks the core domain; build it, buy the rest (see `enterprise-sociotechnical`) |
| What is out of scope for the first release? | Out-of-scope features stop driving extension points (YAGNI) |

### Users and load

| Question | Changes the style when |
| --- | --- |
| How many users now and in 12 to 24 months? Daily active and peak concurrent? | Peak QPS passes what one scaled-up deployable serves |
| What is the shape of the load: steady, daily peak, campaign spikes? | Spikes of 10x or more: queue-based load leveling, serverless, or elastic scale-out |
| Which features carry most of the load? | Very uneven load: extract the hot feature |
| Where are the users? | Several regions with latency targets: multi-region, CDN, data residency |

### Data

| Question | Changes the style when |
| --- | --- |
| What is the data volume now and its growth per year? | Terabytes per year: partitioning, archiving, a different store |
| What is the read-to-write ratio? | Reads dominate or need another shape: CQRS, read replicas, caches |
| How long must data be kept, and can it be deleted on request? | Long retention plus erasure rights: data lifecycle and crypto-shredding design |
| Is history itself a product (audit replay, ledger)? | Yes: event sourcing or an append-only log |

### Consistency and integrity

| Question | Changes the style when |
| --- | --- |
| Which business rules must hold at every instant? | Strong invariants across features keep them in one module and one transaction |
| How stale may a read be? Seconds, minutes? | Staleness allowed: asynchronous events, eventual consistency |
| What happens when a step of a multi-step process fails? | Compensation needed: saga, workflow engine |

### Availability and recovery

| Question | Changes the style when |
| --- | --- |
| What is the availability target (SLO) and what does one hour of downtime cost? | 99.99% or more: redundancy across zones, cells, no single shared database |
| How much data may be lost (RPO) and how fast must service return (RTO)? | RPO near zero: synchronous replication; RTO minutes: hot standby |
| Which features may degrade while others keep working? | Degradation needed: bulkheads, fault isolation, separate deploy units |

### Latency

| Question | Changes the style when |
| --- | --- |
| Which interaction has a latency target, at which percentile and load? | A tight p99 across many hops: fewer hops, co-location, caching, async work |
| Must the user wait for the result, or is "accepted, done later" acceptable? | Accepted-later: asynchronous processing and status polling or push |

### Security and compliance

| Question | Changes the style when |
| --- | --- |
| Which personal, financial, or health data is stored? | Regulated data: isolation, encryption, audit, residency boundaries |
| Which regulations apply (GDPR, PCI DSS, HIPAA, SOX, sector rules; see `regulatory-compliance`)? | PCI scope: isolate card data in a minimal zone or use a tokenizing provider |
| Are there several tenants, and how strict is isolation? | Strict isolation: schema or database per tenant, or cells |
| Who authenticates users: own store, corporate IdP, social login? | External IdP: OIDC integration; no password storage |

### Integration

| Question | Changes the style when |
| --- | --- |
| Which systems must this integrate with, and who owns them? | Legacy or partner models: anti-corruption layer, messaging bridge |
| Synchronous or asynchronous contracts? Which formats and versions? | Many consumers of one fact: event-driven broker topology |
| Are third parties allowed to extend the product? | Yes: microkernel with a versioned plug-in contract |
| Does a feature need a language model or a trained model? Which real cases with expected outcomes, or labeled outcomes, exist to judge it? | Yes: start from the simplest rung in `ai-llm-systems` or the heuristic baseline in `ml-systems`; no cases or labels means collecting them comes first |

### Team and organization

| Question | Changes the style when |
| --- | --- |
| How many teams and engineers work on it now and in a year? | Several teams that must release independently: service-based or microservices |
| Which stacks and platforms do the teams already know and run? | The skills gap makes a new runtime a risk; prefer the known stack |
| Who operates it in production, and is there on-call? | No operations team: managed services, serverless, fewer moving parts |

### Operations and runtime

| Question | Changes the style when |
| --- | --- |
| Where does it run: cloud, on premises, edge, customer site? | On premises or edge: limited managed services, installability matters |
| Is there an existing platform (Kubernetes, PaaS, CI/CD)? | A paved road exists: use it instead of a new runtime |
| How often must it deploy? | Several times per day per team: independent deploy units |

### Budget and time

| Question | Changes the style when |
| --- | --- |
| What is the run-cost ceiling per month or per user? | Low ceiling: fewer services, scale-to-zero, shared infrastructure |
| What is the deadline for the first release? | Weeks: modular monolith, managed services, buy over build |

### Evolution

| Question | Changes the style when |
| --- | --- |
| Which parts are expected to change most often? | Hot spots of change get their own module and a stable port |
| Is a later split into services likely? | Yes: enforce module boundaries and data ownership now |
