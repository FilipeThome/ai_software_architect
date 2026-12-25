# Resilience-at-scale patterns in depth

Read only the sections the decision needs. Each line: what it is — use when — avoid when. "Published by" names an organization that documents the pattern in its own engineering material.

Per-call mechanisms (timeout, retry with backoff and jitter, circuit breaker, bulkhead, rate limiting) are in the resilience table of [PATTERNS.md](../microservices/PATTERNS.md). Cells and topology are in [PILLARS.md](../cloud-well-architected/PILLARS.md).

## Planes

- **Control plane and data plane separation** — the data plane serves requests; the control plane creates, configures, and places resources — use for any platform or multi-tenant service — the data plane is simpler, larger, and held to the higher availability target; the control plane is never on the request path. Published by AWS.
- **Static stability** — the system keeps working in its current state when a dependency fails; it does not need to change anything to survive — use for zone-failure tolerance and for control-plane outages — costs pre-provisioned capacity; avoid where idle headroom is unaffordable and the target allows a slower recovery. Published by AWS.
- **Last known good configuration** — each node caches its configuration and serves on it when the source is unreachable — pair with a maximum age and an alert.
- **Smaller service in control** — a small control plane does not accept calls from a huge fleet; it pushes, or the fleet polls at a fixed rate through an intermediate store — use where a restart of the fleet would otherwise overload the control plane. Published by AWS.
- **Constant work** — the system does the same amount of work whether nothing or everything changed, for example pushing the full configuration every few seconds — use for control planes, health checking, and configuration distribution — avoid when the full work is too costly to repeat; it trades waste for the absence of load spikes during events. Published by AWS.

## Capacity and isolation

- **Shuffle sharding** — each tenant is assigned a small random subset of workers; two tenants rarely share the whole subset, so a tenant that overloads or poisons its workers harms few others — use for multi-tenant fleets with noisy or poison requests — avoid with a small fleet or few tenants, where combinations are too few. Published by AWS.
- **Cell** — defined in section 16 of PILLARS.md — use when a deployment or dependency failure must be contained.
- **Workload isolation by class** — separate pools for interactive and batch traffic, or for critical and best-effort tenants.
- **Pre-provisioned failover capacity** — every zone or cell runs with enough spare capacity to absorb the loss of one — the alternative, scaling during the event, depends on a control plane that is itself under stress.
- **Capacity by load test** — the limit of a service is measured past its breaking point, not estimated; the shedding threshold is set from that measurement.

## Overload

- **Prioritized load shedding** — the per-service rule is in the microservices resilience table; at fleet scale each request carries a class set once at the edge (critical, normal, bulk, best-effort) and the lowest class is rejected first — use where request classes differ in value — avoid when all traffic is equal; a plain rate limit is enough. Published by AWS, Netflix.
- **Admission control at the edge** — reject before expensive work starts; the response contract is in PILLARS.md.
- **Adaptive concurrency limit** — the limit of in-flight requests follows measured latency, in the manner of TCP congestion control, with no hand tuning — use with autoscaling and changing backends — avoid on low-traffic services with noisy latency. Published by Netflix.
- **Retry budget, single retry layer, deadline propagation** — the rules are in the microservices resilience table; at fleet scale they live in the shared client library or the mesh, not in each service, and a server can tell clients to stop retrying. Published by Google.
- **Client-side throttling** — a client that sees mostly rejections fails locally without sending. Published by Google.
- **Request criticality** — a label set at the edge and propagated, read by every shedding decision. Published by Google.
- **Bounded queues** — every queue has a size and a rule for when it is full; newest-first service can keep fresh requests alive under overload.
- **Cheap rejection** — rejecting costs far less than serving; otherwise shedding itself overloads the service.
- **Slow start after recovery** — a recovered node or dependency receives traffic gradually; caches and connection pools are warm before full load.

## Tail latency

- **Hedged request** — after a short delay (for example the p95 latency), send the same request to a second replica and take the first answer — use for idempotent reads that fan out, where the slowest backend sets the response time — avoid for writes, and cap the extra load at a few percent. Published by Google ("The Tail at Scale").
- **Tied request** — send to two replicas at once, each told about the other; the one that starts first cancels the other.
- **Good-enough response** — return when most shards have answered rather than wait for the last — only where a partial result is valid.
- **Canary request** — send a new kind of request to one backend before fanning it out to all, so a poison request kills one server and not the fleet.
- **Outlier ejection** — remove a replica that is much slower or more error-prone than its peers from rotation for a time.

## Degradation and failover

- **Graceful degradation** — serve a cheaper, lower-quality answer before failing: cached data, fewer results, a default — use for search, feeds, and recommendations — avoid where a partial answer is a wrong answer, as in payments and balances. Published by Google.
- **Avoid fallback; prefer failover** — a fallback is a different code path that runs only during failure, so it is the least tested code at the worst moment — prefer the same code path against another replica, zone, or cell; or run both paths all the time; or push the needed data ahead of time. Published by AWS.
- **Exercised degraded mode** — where a degraded mode exists, a share of traffic or a scheduled test uses it continuously.
- **Hard and soft dependencies** — each dependency of the critical path is classified; a soft dependency has a timeout, a default, and a test that proves the request succeeds without it.
- **Health checks that do not share fate** — a health check that fails when a shared dependency fails removes every node at once; fail open when all nodes look unhealthy.
- **Regional evacuation** — shift traffic away from a failing region as a routine, rehearsed operation.

## Flow control

- **Backpressure** — the consumer signals how much it can take, so buffers stay bounded from end to end — use in streaming and asynchronous pipelines — a blocking call or an unbounded buffer anywhere in the chain defeats it. The code-level entry is in [BEYOND_GOF.md](../design-patterns/BEYOND_GOF.md). Published as Reactive Streams.
- **Load leveling with a bounded queue** — a queue absorbs a burst only if it has a size limit, a consumer scaling signal, and a maximum age for messages.
- **Drop, sample, or summarize** — when a consumer cannot keep up, the pipeline states which data may be lost.

## Verification

- **Chaos experiment** — the practice and its steps are `TST-CHAOS` in `testing-strategy` — use once observability and rollback exist. Published by Netflix.
- **Game day** — a planned exercise of a failure and its runbook with the people who would respond.
- **Load test to failure** — find the breaking point and confirm that shedding holds throughput near the maximum past it.
- **Deterministic simulation testing** — the whole system runs single-threaded against a simulated clock, network, and disk from one random seed, so any failure replays exactly — use for databases, consensus, ledgers, and other systems where correctness depends on ordering under faults — must be designed in; avoid as a retrofit. Published by FoundationDB, TigerBeetle.
- **Continuous failover test** — the failover path runs on a schedule in production, so it is known to work.

## Anti-patterns

| Anti-pattern | Signal | Fix |
| --- | --- | --- |
| Control plane on the request path | Request handling calls the configuration or placement service | Cache last known good state; push configuration |
| Autoscaling as the failure plan | Losing a zone needs new instances to start | Pre-provision the capacity |
| Untested fallback | A code path that runs only in incidents | Failover on the same path, or exercise it always |
| Retries at every layer | Load multiplies during a brownout | One layer, with a budget |
| Unbounded queue | Latency grows without limit; memory exhaustion | Bound it and shed |
| Shedding without priorities | Critical and best-effort requests fail alike | Criticality label at the edge |
| Shared-fate health check | All nodes leave rotation together | Check only the node; fail open |
| Hedged writes | Duplicate side effects | Hedge idempotent reads only |
| Big-bang configuration push | One bad value reaches every node at once | Staged rollout per cell with automatic rollback |
| Thundering herd on recovery | A restarted dependency is knocked over again | Jitter, slow start, client-side throttling |
| Chaos without a hypothesis | Faults injected with no measure of success | Steady-state metric and a blast-radius limit first |
