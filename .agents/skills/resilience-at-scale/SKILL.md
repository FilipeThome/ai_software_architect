---
name: resilience-at-scale
description: Deep guidance for keeping a large multi-tenant service available under overload and partial failure - control plane and data plane separation, static stability, constant work, shuffle sharding, failover in place of rarely used fallback, prioritized load shedding, adaptive concurrency limits, hedged and tied requests, retry budgets and cascading-failure control, graceful degradation, backpressure, chaos experiments, and deterministic simulation testing. Use when requirements contain an availability target of 99.95 percent or more, many tenants on shared capacity, deep call chains, tail-latency targets on fan-out reads, a control plane that configures a large fleet, or when a failure review shows overload, retry storms, or one tenant harming others.
disable-model-invocation: true
---

# Resilience at scale

Timeouts, retries, circuit breakers, and bulkheads protect one call. At scale the failures that matter are different: overload that feeds itself, one tenant that harms the rest, a recovery path that has never run, and a control system that fails together with the thing it controls. These patterns come from operators of very large fleets and they cost capacity and engineering time. Use them when a requirement pays for them.

- [PATTERNS.md](PATTERNS.md): planes, capacity and isolation, overload, tail latency, degradation, flow control, verification, anti-patterns.

This skill does not repeat what other files own. Per-call mechanisms (timeout, retry and retry budget, circuit breaker, bulkhead, rate limit, load shedding by priority) are in [CATALOG.md](../architecture-patterns/CATALOG.md) and the resilience table of [PATTERNS.md](../microservices/PATTERNS.md). Cells, topology, disaster recovery, and availability math are in [PILLARS.md](../cloud-well-architected/PILLARS.md). The chaos test practice is `TST-CHAOS` in `testing-strategy`.

## When to use

- An availability scenario of 99.95 percent or more, or a stated limit on blast radius.
- Many tenants share capacity and one tenant's load or bad request can reach others.
- Call chains are several services deep, so retries and slowness multiply.
- A tail-latency scenario (p99 or p99.9) on requests that fan out to many backends.
- A control plane pushes configuration or placement to a large fleet.

## Decision procedure

1. Start from the availability and latency scenarios in `requirements.md`. No scenario, no pattern from this skill.
2. Draw the dependency graph of the critical path. Mark each dependency as hard (the request fails without it) or soft (a reduced answer is acceptable).
3. Separate the data plane (serves requests) from the control plane (changes configuration). Make the data plane keep working on its last known state when the control plane is down.
4. Decide the isolation unit: cell, shard, or shuffle shard. Size it from the accepted blast radius.
5. Provision for failure in advance. Capacity needed after losing a zone or cell is already running, not requested during the event.
6. Define overload behavior per request class: what is shed first, at which signal, with which response.
7. Bound amplification: one retry layer, a retry budget, deadlines propagated through the chain, and no hedging of writes.
8. For each soft dependency define the degraded answer and exercise that path continuously.
9. Choose verification: load tests past the limit, fault injection in production with a small blast radius, and simulation for systems whose correctness depends on ordering and failure timing.

```mermaid
flowchart LR
  CP[Control plane: small, changes state] -. pushes config at a constant rate .-> DP
  subgraph DP[Data plane: serves on last known config]
    LB[Admission: priority shedding, adaptive limit] --> W1[Shuffle shard A]
    LB --> W2[Shuffle shard B]
  end
  W1 -->|deadline, retry budget| D1[Hard dependency]
  W1 -->|same call every time, not a fallback| D2[Soft dependency: degraded answer]
```

## Rules

| Rule | Violation signal |
| --- | --- |
| The data plane does not need the control plane to serve | A configuration service outage stops request handling |
| Recovery uses capacity that is already running | Autoscaling is the plan for losing a zone |
| The failure path runs all the time, or is tested continuously | A fallback that first ran during the incident, and failed |
| Excess load is rejected early and by priority | Under overload every request is slow and none completes |
| Retries happen at one layer and inside a budget | A short outage becomes a long one through retry storms |
| Deadlines propagate; work for an expired request stops | Servers finish requests whose callers have gone |
| One tenant cannot exhaust shared capacity | A single customer's traffic or poison request degrades all |
| Hedged requests are idempotent reads with a cap on extra load | Duplicate writes; hedging doubles load during an incident |
| Work per interval does not grow with the size of a change or of an event | A large configuration change or a regional event overloads the control plane |
| Each pattern names the scenario that pays for it | Shuffle sharding on a service with three tenants |

## Trade-offs and when not to use

- Not for a small service with a modest availability target. Timeouts, bounded retries, a circuit breaker, and health checks are enough.
- Static stability costs idle capacity. Constant work costs wasted work. Both buy predictability.
- Shuffle sharding needs a fleet large enough for many distinct combinations and a routing layer that knows the tenant.
- Hedging trades extra load for tail latency. It makes correlated slowness worse.
- Adaptive limits need steady traffic to measure. On a low-traffic service the signal is noise.
- Chaos experiments need observability and fast rollback first. Without them they are outages.
- Deterministic simulation must be designed in from the start. Retrofitting it into a system with uncontrolled clocks, threads, and I/O is rarely practical.

## Anti-patterns

Control plane on the request path, autoscaling as the failure plan, an untested fallback, retries at every layer, unbounded queues, shedding without priorities, health checks that fail with a shared dependency, hedging writes, a big-bang configuration push, chaos without a hypothesis. Detail and fixes are in PATTERNS.md.

## Record in the decision

```text
Scenario: <QA-n> — availability <target>, blast radius <max share of tenants or requests>, tail latency <p99 target>
Planes: data plane <components> serves on <last known state, how long>; control plane <components>, <push | poll> at <rate>
Isolation: <cell | shard | shuffle shard (n workers of m)> — blast radius <value> — routing by <key>
Static stability: capacity after losing <zone | cell | region> is <pre-provisioned share>; no dependency on <scaling, DNS change, control plane> during failover
Overload: classes <critical, normal, best-effort>; shed at <signal and threshold>; response <429 or 503 with Retry-After>; limit <static | adaptive>
Amplification: retries at <layer> only, budget <share of requests>; deadline propagated via <header>; hedging <none | reads after delay, cap>
Degradation: <soft dependency> — degraded answer <what> — exercised <always | by test, how often>
Flow control: queues bounded at <size>; backpressure <mechanism>
Verification: load test to <multiple of peak>; fault injection <scope, cadence>; simulation <none | scope>
Cost: extra capacity <amount>; rejected <simpler option> — <why it misses the scenario>
```

## Sources

The Amazon Builders' Library (aws.amazon.com/builders-library): "Static stability using Availability Zones", "Avoiding fallback in distributed systems", "Avoiding overload in distributed systems by putting the smaller service in control", "Reliability, constant work, and a good cup of coffee", "Using load shedding to avoid overload", "Workload isolation using shuffle-sharding", "Timeouts, retries, and backoff with jitter"; *Site Reliability Engineering* (Google, sre.google), chapters "Handling Overload" and "Addressing Cascading Failures"; "The Tail at Scale" (Dean, Barroso, Communications of the ACM, 2013); "Performance Under Load" on adaptive concurrency limits (Netflix Technology Blog); Reactive Streams specification (reactive-streams.org); Principles of Chaos Engineering and *Chaos Engineering* (Rosenthal, Jones); deterministic simulation testing documentation (FoundationDB, TigerBeetle, Antithesis); *Release It!* (Michael Nygard).
