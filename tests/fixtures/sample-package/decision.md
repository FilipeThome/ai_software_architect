# Architecture decision: Link shortener

```text
Decision: approved
Requirements: UC-1; UC-2; QA-1; C-1
Forces: 1 latency; 2 simplicity
Style: modular monolith with hexagonal modules — one small team, one deployable meets the latency target
Patterns: cache-aside on redirect — QA-1 latency
Rejected: microservices — one team and two use cases do not pay for distribution
Domain: Links context in one deployable
Data: Links owns the links table in PostgreSQL; read-your-writes
Integration: HTTPS REST; no async edges
Deployment: one container, single region
Twelve-factor: config in environment; stateless processes
Compliance: GDPR — click logs hold IP addresses of EU visitors; IP truncated before storage, 90-day retention, erasure by owner id; CCPA excluded — below its revenue and volume thresholds
Security: 1 threat; none open
Fitness: load test asserts p99 redirect under 50 ms at 200 rps
Risks: cache stampede on popular links — request coalescing
Diagrams: diagrams/context.mmd; diagrams/container.mmd
ADRs: adr/0001-record-architecture-decisions.md; adr/0002-modular-monolith.md
```
