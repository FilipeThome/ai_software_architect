---
name: event-driven
description: Deep guidance for event-driven architecture - Fowler's four kinds (event notification, event-carried state transfer, event sourcing, CQRS), broker and mediator topologies, commands vs events vs queries, event design with envelopes, CloudEvents, schema evolution, registries, and AsyncAPI, delivery semantics, ordering and partition keys, idempotency, dead-letter queues, outbox, inbox, and CDC, sagas and process managers, event sourcing details, stream processing, a broker comparison, and anti-patterns. Use when requirements contain asynchronous reactions, integration through messages, audit or replay needs, high-throughput streams, or when the architect must choose a broker or an event schema strategy.
disable-model-invocation: true
---

# Event-driven architecture

An event is an immutable fact that something happened. Event-driven design decouples producers from consumers in time and knowledge, and pays with eventual consistency, duplicates, ordering limits, and harder debugging. The style entry is in [STYLES.md](../architecture-patterns/STYLES.md#event-driven); the one-line patterns are in [CATALOG.md](../architecture-patterns/CATALOG.md). This skill goes deeper.

- [PATTERNS.md](PATTERNS.md): four kinds, topologies, message types, event design, schemas, delivery, ordering, failures, outbox and CDC, sagas, event sourcing, stream processing, broker comparison, anti-patterns.

## When to use

- Several independent consumers react to one business fact.
- The producer must not wait for, or fail because of, consumers.
- Bursty load must be leveled, or work runs longer than a request.
- History, audit, or replay is a requirement.
- Data must flow continuously into read models, search, analytics, or other services.

## Decision procedure

1. List the business facts in the use cases. Name each in past tense. Separate commands (intent) from events (fact) and queries (question).
2. For each fact, choose the kind: notification, event-carried state transfer, or event sourcing. Add CQRS only where read and write shapes diverge.
3. Choose the topology per flow: broker (choreography) for independent reactions, mediator (orchestration) for a workflow with steps, errors, and visible state.
4. Pick the partition key from the ordering requirement. Order is per key, never global.
5. Set delivery semantics per consumer. Default: at-least-once delivery plus idempotent consumer.
6. Design the envelope and schema. Choose format and compatibility mode. Publish the contract in AsyncAPI.
7. Make publishing atomic with state: outbox or CDC. Never dual write.
8. Define failure handling: retry policy, dead-letter queue, poison message alert, replay procedure.
9. Choose the broker with the comparison table. Prefer the one the platform already runs.

```mermaid
flowchart LR
  P[Producer service] -->|state + outbox, one transaction| DB[(Service DB)]
  DB -->|relay or CDC| B[[Broker topic, partitioned by key]]
  B --> C1[Consumer A, inbox dedup]
  B --> C2[Consumer B, read model]
  C1 -->|after N failures| DLQ[[Dead-letter queue]]
```

## Rules

| Rule | Violation signal |
| --- | --- |
| Events are past-tense facts; commands are imperative and have one receiver | `CreateInvoiceEvent`; an event that expects a specific reply |
| State change and publish are atomic (outbox or CDC) | Code that saves, then calls `send()`; lost or phantom events after a crash |
| Every consumer is idempotent | Duplicate side effects after redelivery or rebalance |
| Ordering is defined per partition key | Consumers assume global order; parallelism breaks correctness |
| Every schema has a compatibility mode enforced in CI or a registry | A producer deploy breaks a consumer |
| Every event carries id, type, source, time, and a correlation id | Incidents cannot link events to requests |
| Every consumer has a bounded retry and a dead-letter path | One poison message stalls a partition |
| Events carry no secrets; personal data is minimized | Credentials or full card data in a topic |

## Trade-offs and when not to use

- Not when the caller needs an immediate, consistent answer. Use a synchronous call.
- Not for a short, linear sequence inside one service. Use a method call or an in-process domain event.
- Not as a way to avoid deciding data ownership.
- Event sourcing only when history is the product. It is a persistence choice for one bounded context, not a system style.
- Cost: eventual consistency visible to users, duplicate handling, schema governance, broker operations, harder tracing and testing.

## Anti-patterns

Event soup, commands disguised as events, the god event, CRUD events with no business meaning, dual writes, consumers sharing a group across services, event sourcing everywhere, using the broker as a database, synchronous request-reply over a queue without need. Detail and fixes are in PATTERNS.md.

## Record in the decision

```text
Facts: <EventName> — <producer> — <consumers>; one line per event
Kind: <event> — <notification | state transfer | event sourced>; CQRS <where and why | none>
Topology: <flow> — <broker choreography | mediator orchestration (engine)>
Ordering: <topic> partitioned by <key> — <why this key>
Delivery: <at-least-once + idempotent consumer | effectively-once (mechanism)>
Schema: <Avro | Protobuf | JSON Schema>, registry <name>, compatibility <BACKWARD | FULL | ...>, envelope <CloudEvents | custom>
Contract: AsyncAPI document at <path>
Publishing: <outbox polling | outbox CDC (Debezium) | event store append>
Failures: retries <n, backoff>, DLQ <name>, replay <procedure>
Broker: <choice> — <why>; rejected <others> — <why not>
Retention: <topic> — <duration or compacted>; personal data <none | crypto-shredding>
Rejected: <sync call | other kind | other topology> — <why not now>
```

## Sources

"What do you mean by Event-Driven?" and "CQRS" (Martin Fowler, martinfowler.com); *Enterprise Integration Patterns* (Hohpe, Woolf); *Designing Data-Intensive Applications* (Martin Kleppmann); *Building Event-Driven Microservices* (Adam Bellemare); *Microservices Patterns* (Chris Richardson); *Versioning in an Event Sourced System* (Greg Young); *Implementing Domain-Driven Design* (Vaughn Vernon); *Fundamentals of Software Architecture* (Richards, Ford); CloudEvents specification (cloudevents.io, CNCF); AsyncAPI specification (asyncapi.com); Apache Kafka documentation (kafka.apache.org); Debezium documentation (debezium.io); Apache Flink documentation (flink.apache.org); vendor documentation for RabbitMQ, Apache Pulsar, AWS SNS, SQS, and EventBridge, Azure Service Bus and Event Grid, and Google Cloud Pub/Sub.
