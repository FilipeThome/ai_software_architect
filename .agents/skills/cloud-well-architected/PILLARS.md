# Cloud well-architected pillars

Read only the sections the decision needs. Mark each checklist line: met, not applicable, or risk (with owner).

## 1. Framework mapping

| Unified pillar | AWS Well-Architected | Azure Well-Architected | Google Cloud Well-Architected |
| --- | --- | --- | --- |
| Operational excellence | Operational excellence | Operational excellence | Operational excellence |
| Security | Security | Security | Security, privacy, and compliance |
| Reliability | Reliability | Reliability | Reliability |
| Performance efficiency | Performance efficiency | Performance efficiency | Performance optimization |
| Cost optimization (FinOps) | Cost optimization | Cost optimization | Cost optimization |
| Sustainability | Sustainability | (covered by Azure sustainability guidance, not a pillar) | Sustainability |

AWS has six pillars and lenses (serverless, SaaS, machine learning, and others). Azure has five pillars, workload guidance, and service guides. Google Cloud renamed its Architecture Framework to the Well-Architected Framework and adds cross-pillar perspectives (for example AI and ML). Use the provider's own review tool when the workload runs there (AWS Well-Architected Tool, Azure Well-Architected Review).

## 2. Operational excellence

- [ ] Every environment is created from code; no console-only resources.
- [ ] Deploys are automated, small, frequent, and reversible (rollback or roll forward under 15 minutes).
- [ ] Progressive delivery: canary or blue/green with automatic rollback on SLO regression.
- [ ] Feature flags separate deploy from release.
- [ ] Runbooks exist for every page-worthy alert; on-call rotation is named.
- [ ] Incidents get blameless reviews with tracked actions.
- [ ] Health endpoints: liveness and readiness are distinct.
- [ ] Configuration lives outside the artifact (`twelve-factor`).
- [ ] Game days or chaos experiments run on a schedule for tier 0 and 1.
- [ ] DORA metrics (change lead time, deployment frequency, failed deployment recovery time, change fail rate, deployment rework rate) are measured; see `DEL-DORA` in `.agents/skills/delivery-practices/PRACTICES.md`.

## 3. Security

- [ ] Identity per workload; no long-lived access keys in code or CI.
- [ ] Least-privilege IAM; permission boundaries or organization policies (SCPs, Azure Policy, GCP organization policies).
- [ ] Separate accounts, subscriptions, or projects per environment and blast radius.
- [ ] Network segmentation; private endpoints for managed services; no public database.
- [ ] Encryption at rest with managed keys; TLS 1.2+ in transit; customer-managed keys where policy requires.
- [ ] Secrets in a secret manager with rotation.
- [ ] Central, tamper-evident audit logs (CloudTrail, Azure Activity Log, Cloud Audit Logs) retained per policy.
- [ ] Posture management and threat detection enabled (Security Hub, Defender for Cloud, Security Command Center).
- [ ] Image and IaC scanning in CI; signed artifacts.
- [ ] Detail: `.agents/skills/security-architecture/`.

## 4. Reliability

- [ ] SLI, SLO, and error budget per user journey (section 8).
- [ ] Topology availability computed (section 9) and meets the SLO.
- [ ] No single point of failure in the critical path, including DNS, NAT, identity, secrets, and CI.
- [ ] Spread across at least two availability zones for tier 0 and 1.
- [ ] Timeouts, bounded retries with jitter, circuit breakers, bulkheads on every dependency.
- [ ] Load leveling with queues for bursty or slow work.
- [ ] Graceful degradation defined per dependency.
- [ ] Quotas and service limits checked against peak, with headroom.
- [ ] Backups automated and restore-tested; DR strategy matches RPO and RTO (section 10).
- [ ] Dependencies' SLAs known; the composite cannot exceed them without redundancy.

## 5. Performance efficiency

- [ ] Latency target as a percentile (p95, p99) per journey.
- [ ] Load test at expected peak and at 2x; soak test for leaks.
- [ ] Compute and storage types chosen by measured profile (CPU, memory, I/O, network bound).
- [ ] Caching and CDN for static and cacheable content.
- [ ] Data placed near users or compute; cross-region calls out of the hot path.
- [ ] Autoscaling on the metric that tracks load (queue depth, concurrency, request rate).
- [ ] Connection pooling and limits sized against the database maximum.
- [ ] Performance regressions caught in CI (benchmark or budget fitness function).

## 6. Cost optimization and FinOps

- [ ] Cost allocation tags or labels on every resource: owner, environment, cost center, workload.
- [ ] Budgets and anomaly alerts per account and workload.
- [ ] Rightsizing reviewed monthly from utilization data.
- [ ] Commitments (savings plans, reserved instances, committed use discounts) cover the steady baseline only.
- [ ] Spot or preemptible capacity for interruptible, stateless, or batch work.
- [ ] Non-production scales to zero or shuts down out of hours.
- [ ] Storage lifecycle tiers and retention; orphaned volumes and snapshots removed.
- [ ] Data transfer costs modeled (egress, cross-zone, NAT, inter-region).
- [ ] Unit economics tracked: cost per request, per tenant, per order.
- [ ] FinOps phases (FinOps Foundation): inform, optimize, operate.

## 7. Sustainability

- [ ] Region choice considers grid carbon intensity when latency and residency allow.
- [ ] Utilization maximized: right-size, consolidate, scale to zero.
- [ ] Managed and serverless services preferred where they raise shared utilization.
- [ ] Batch work is time-shifted or location-shifted to lower-carbon windows when deadlines allow.
- [ ] Data retention minimized; cold tiers for rarely read data.
- [ ] Efficient instance families (for example ARM-based) evaluated.
- [ ] Carbon reported with the provider tool (AWS Customer Carbon Footprint Tool, Azure Emissions Impact Dashboard, Google Cloud Carbon Footprint) or the Software Carbon Intensity specification.

## 8. SLI, SLO, SLA, and error budgets

| Term | Meaning | Owner |
| --- | --- | --- |
| SLI | A measured ratio of good events to valid events (for example requests under 300 ms and not 5xx, divided by all requests) | Engineering |
| SLO | Target for an SLI over a window (99.9% over 30 days) | Engineering and product |
| SLA | Contract with a penalty; looser than the SLO | Business and legal |
| Error budget | 1 minus SLO; the allowed unreliability in the window | Shared |

Rules:

- Measure SLIs where the user is: load balancer, edge, or synthetic probes, not only inside the service.
- Choose SLI types per journey: availability, latency, freshness, correctness, throughput, durability.
- Error budget policy: when spent, freeze feature releases for that service and fund reliability work.
- Alert on burn rate with multiple windows (for example 2% of a 30-day budget spent in 1 hour pages; 5% in 6 hours pages; 10% in 3 days tickets), per *The Site Reliability Workbook*.

Budget for a 30-day window:

| SLO | Error budget per 30 days | Per year |
| --- | --- | --- |
| 99% | 7.2 h | 3.65 days |
| 99.5% | 3.6 h | 1.83 days |
| 99.9% | 43.2 min | 8.76 h |
| 99.95% | 21.6 min | 4.38 h |
| 99.99% | 4.32 min | 52.6 min |
| 99.999% | 25.9 s | 5.26 min |

## 9. Availability math

- **Serial** (all must work): `A = A1 × A2 × ... × An`. Two 99.9% components in series give 99.8%.
- **Parallel** (any one suffices, independent failures): `A = 1 − (1 − A1) × (1 − A2) × ...`. Two 99% replicas give 99.99%.
- Parallel math assumes independent failure. Shared zone, region, deployment, config, or dependency breaks the assumption; count the shared part in series.
- Failover is not instant: subtract detection plus switch time from the parallel gain.

```mermaid
flowchart LR
  U[User] --> LB[Load balancer 99.99%]
  LB --> A1[App zone A 99.9%]
  LB --> A2[App zone B 99.9%]
  A1 --> DB[(Database multi-AZ 99.95%)]
  A2 --> DB
```

Example above: app pair `1 − 0.001²` ≈ 99.9999%; total ≈ 0.9999 × 0.999999 × 0.9995 ≈ 99.94%. The database dominates; improve it first.

## 10. Topology and disaster recovery

| Topology | Protects against | Cost | Note |
| --- | --- | --- | --- |
| Single zone | Instance failure | Low | Tier 2 and 3 only |
| Multi-zone, one region | Zone failure | Moderate | Default for tier 0 and 1 |
| Multi-region active-passive | Region failure | High | Standby region takes traffic on failover |
| Multi-region active-active | Region failure, latency | Highest | Needs data conflict handling and global routing |
| Cells | Blast radius of bad deploys, poison requests, noisy tenants | Moderate to high | Section 14 |

DR strategies (AWS DR whitepaper terms; typical values, confirm by test):

| Strategy | Standby state | RPO | RTO |
| --- | --- | --- | --- |
| Backup and restore | Backups only in the recovery region | Hours | Hours to a day |
| Pilot light | Data replicated; core services provisioned but off or minimal | Minutes | Tens of minutes to hours |
| Warm standby | Full stack running at reduced capacity | Seconds to minutes | Minutes |
| Multi-site active-active | Full stack serving traffic in every site | Near zero | Near zero |

Rules: failover and failback are rehearsed; recovery region has quota and capacity; DNS TTLs and health checks support the RTO; the runbook names who decides to fail over.

## 11. Scalability

| Approach | Use when | Limit |
| --- | --- | --- |
| Vertical (bigger instance) | Stateful single node, quick win | Largest instance; downtime to resize on some services |
| Horizontal (more instances) | Stateless services, partitionable data | Shared state, coordination, database connections |
| Functional split | Different parts scale differently | More deployables |
| Data partitioning | One store hits its ceiling | See `data-architecture` |

Rules:

- Keep compute stateless: sessions in a store or token, files in object storage, caches rebuildable.
- Autoscale on a leading metric; set min for warm capacity, max for downstream protection.
- Put a queue in front of slow or bursty work (queue-based load leveling); scale consumers on queue depth or age.
- Back-pressure and load shedding before collapse; return 429 or 503 with `Retry-After`.
- Pre-warm or schedule capacity for known peaks.

## 12. Observability

| Signal | Answers | Notes |
| --- | --- | --- |
| Logs | What happened in this event | Structured JSON, trace id, no secrets or personal data |
| Metrics | How much, how often, trend | Low-cardinality labels; RED for services, USE for resources |
| Traces | Where time went across services | Context propagation (W3C Trace Context) |
| Profiles | Which code consumes CPU and memory | Continuous profiling for hot services |

- Golden signals (Google SRE): latency, traffic, errors, saturation.
- RED (Wilkie): rate, errors, duration per endpoint. USE (Gregg): utilization, saturation, errors per resource.
- Instrument with OpenTelemetry SDKs and the OpenTelemetry Collector; export to any backend to avoid lock-in.
- Sample traces by tail sampling when volume is high; keep all error traces.
- Dashboards per SLO; alerts per SLO burn rate and saturation, each with a runbook link.

## 13. Deployment and infrastructure as code

| Tool | Model | Fits |
| --- | --- | --- |
| Terraform / OpenTofu | Declarative HCL, provider plugins, state file | Multi-cloud, large provider ecosystem; OpenTofu is the open-source fork under the Linux Foundation |
| Pulumi | General-purpose languages, state backend | Teams that want loops, types, and tests in a familiar language |
| AWS CDK | TypeScript, Python, Java, Go, C# synthesized to CloudFormation | AWS-only shops |
| Bicep | Declarative DSL compiled to ARM | Azure-only shops |
| Crossplane | Kubernetes custom resources for cloud resources | Platform teams already on Kubernetes |

Rules:

- Remote state with locking and encryption; state never in git.
- Plan in CI on every pull request; apply from the pipeline only.
- Drift detection scheduled; drift is an incident.
- Modules versioned; environments differ by variables, not by copies.
- Policy as code on plans (OPA/Conftest, Sentinel, Checkov).
- GitOps (OpenGitOps principles): desired state declared, versioned and immutable, pulled automatically, continuously reconciled (Argo CD, Flux).

## 14. Compute selection

| Option | Fits | Avoid when | Operations load |
| --- | --- | --- | --- |
| Functions (Lambda, Azure Functions, Cloud Run functions) | Event-driven, spiky, short tasks; glue | Long-running, steady high load, low-latency with cold-start limits, heavy local state | Lowest |
| Managed containers (Cloud Run, Azure Container Apps, ECS on Fargate, App Runner) | HTTP services and workers with steady or bursty load; scale to zero | Need for custom networking, daemons, or Kubernetes operators | Low |
| Kubernetes (EKS, AKS, GKE, self-managed) | Many services, platform team, portability, operators, service mesh | One team, few services, no platform skills | High |
| VMs (EC2, Azure VMs, Compute Engine) | Legacy, licensed, or OS-level software; special hardware | Stateless web services that fit containers | Medium to high |
| Platform as a service (App Service, Elastic Beanstalk, App Engine) | Standard web apps with minimal ops | Custom runtime needs | Low |

Decide by: workload shape (request, event, batch, long-running), latency tolerance (cold start), state, team skills, portability need, and cost at the expected utilization. Functions are cheap at low or spiky utilization; containers or VMs win at high steady utilization.

## 15. Cost modeling

1. List each component with its pricing unit (instance-hour, request, GB-month, GB transferred, IOPS, license).
2. Estimate units at baseline, at peak, and at 12-month growth.
3. Add hidden costs: cross-zone and egress transfer, NAT processing, log ingestion and retention, observability per host, support plan, backups and snapshots.
4. Compare options with the provider calculator (AWS Pricing Calculator, Azure Pricing Calculator, Google Cloud Pricing Calculator).
5. Compute unit cost (per request, per tenant) and the cost of one hour of downtime; use both to justify redundancy.
6. Record the top three cost drivers and their owner.

## 16. Cell-based architecture

A cell is a complete, independent copy of the workload serving a subset of customers. A thin routing layer maps each customer (partition key) to one cell.

```mermaid
flowchart TB
  R[Cell router] --> C1[Cell 1: app + data]
  R --> C2[Cell 2: app + data]
  R --> C3[Cell 3: app + data]
```

- Bounds the blast radius of a bad deploy, a poison request, or a noisy tenant to one cell.
- Deploy cell by cell (wave rollout); cell size is fixed and tested; scale by adding cells.
- Keep the router minimal and highly available; it is the shared part.
- Cross-cell queries and migration of a customer between cells need explicit design.
- Use for tier 0 workloads with many tenants or customers; not for a single small service.

## 17. Cloud design patterns pointer

For long-form descriptions of ambassador, anti-corruption layer, cache-aside, circuit breaker, compensating transaction, competing consumers, deployment stamps, gateway patterns, geode, health endpoint monitoring, queue-based load leveling, retry, sharding, throttling, valet key, and the rest, read the Azure Architecture Center "Cloud design patterns" catalog. The one-line catalog in this repository is `.agents/skills/architecture-patterns/CATALOG.md`.
