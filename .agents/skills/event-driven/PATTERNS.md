# Event-driven patterns in depth

Each section adds depth to the one-line entries in [CATALOG.md](../architecture-patterns/CATALOG.md). Read only the sections the decision needs.

## Fowler's four kinds

"Event-driven" names four different patterns. Name the one you mean.

| Kind | What | Serves | Costs | Use when |
| --- | --- | --- | --- | --- |
| Event notification | Thin event: id, type, key. Consumers call back for detail | Low coupling of payload; small messages | Callback load on the source; source must be up; logical flow hard to see | Consumers need different detail, or data is sensitive |
| Event-carried state transfer | The event carries the state consumers need | Consumers work when the source is down; fewer calls | Larger messages; copies of data; eventual consistency; schema coupling | Consumers keep a local replica or read model |
| Event sourcing | The event log is the source of truth; state is a fold of events | Full history, audit, temporal queries, replay | Upcasting, snapshots, projections, erasure, learning curve | History is the product (ledger, compliance, workflow state) |
| CQRS | Separate write model and read models | Read shapes and scale independent of writes | Two models, sync lag, more code | Reads dominate or need shapes the write model cannot serve |

CQRS does not require event sourcing. Event sourcing almost always needs CQRS for queries.

## Topologies

| Aspect | Broker (choreography) | Mediator (orchestration) |
| --- | --- | --- |
| Control flow | Emergent; each consumer decides | Explicit; a mediator sends commands |
| Coupling | Producers do not know consumers | Mediator knows the steps |
| Error handling | Spread across consumers | Central, with compensations |
| Visibility of state | Needs tracing to reconstruct | In the mediator's store |
| Scalability | High | Mediator can be a bottleneck |
| Fits | Independent reactions to a fact | Multi-step workflows, timeouts, human steps |

Mixing is normal: choreography between bounded contexts, orchestration inside one context's workflow.

## Commands, events, queries

| Type | Tense | Receivers | Can be rejected | Example |
| --- | --- | --- | --- | --- |
| Command | Imperative | Exactly one | Yes | `ReserveStock` |
| Event | Past | Zero to many | No, it already happened | `StockReserved` |
| Query | Question | Exactly one, returns data | No side effects | `GetAvailableStock` |

- A command over a queue is fine. Name it as a command and send it point to point.
- An event that only one known consumer handles, and that expects a reply, is a command in disguise.

## Event design

### Naming

- `<Aggregate><PastTenseVerb>`: `OrderPlaced`, `PaymentCaptured`, `ShipmentDispatched`.
- Use the ubiquitous language of the producing context. Avoid `Updated` and `Changed` without the business reason (`AddressCorrected`, not `CustomerUpdated`).
- Topic names: `<domain>.<context>.<event-or-entity>.<version>`, lower case, stable. Record the convention once.

### Envelope

Every event carries metadata separate from the payload.

| Field | Purpose |
| --- | --- |
| `id` | Unique event id; the deduplication key |
| `type` | Event type, versioned (`com.example.order.placed.v1`) |
| `source` | Producing service or context |
| `time` | When the fact happened (event time) |
| `subject` | The entity id; often the partition key |
| `correlationid`, `causationid` | Link to the originating request and the triggering message |
| `traceparent` | W3C Trace Context for distributed tracing |
| `dataschema` | Reference to the schema version |
| `data` | The payload |

### CloudEvents

- CNCF specification for a common envelope. Required attributes: `id`, `source`, `specversion`, `type`. Optional: `datacontenttype`, `dataschema`, `subject`, `time`. Extensions add fields such as `traceparent` (distributed tracing extension) and `partitionkey`.
- Protocol bindings exist for HTTP, Kafka, AMQP, MQTT, NATS, and others, in binary mode (attributes in headers) or structured mode (whole envelope in the body).
- Use it for cross-team or cross-organization events. Azure Event Grid and Knative support it natively.

### Schema format

| Format | Strengths | Weaknesses | Fits |
| --- | --- | --- | --- |
| Avro | Compact binary, schema resolution rules, strong registry support | Schema needed to read; JSON tooling weaker | Kafka-centric data platforms |
| Protobuf | Compact, fast, codegen for many languages, shared with gRPC | Field numbers must be managed; `oneof` evolution rules | Polyglot services already on gRPC |
| JSON Schema | Human-readable, web-friendly, no codegen needed | Larger messages, looser validation, evolution rules depend on `additionalProperties` | Public webhooks, low volume, browser consumers |

### Schema evolution and registry

- Run a schema registry (Confluent Schema Registry, Apicurio, AWS Glue Schema Registry, Azure Schema Registry) or check compatibility in CI.
- Compatibility modes:
  - **BACKWARD**: new schema reads old data. Upgrade consumers first. Default for most topics.
  - **FORWARD**: old schema reads new data. Upgrade producers first.
  - **FULL**: both. Safest for many independent consumers.
  - **\*_TRANSITIVE**: check against all earlier versions, not only the last. Use for replayable topics.
- Safe changes: add an optional field with a default; add a new event type.
- Breaking changes: remove or rename a field, change a type, change meaning. Publish a new event type or topic version and run both until consumers migrate.
- Avro: new fields need defaults. Protobuf: never reuse a field number; mark removed numbers and names `reserved`. JSON Schema: decide open or closed content model before the first release.

### AsyncAPI

- AsyncAPI describes channels, operations, messages, schemas, and bindings for Kafka, AMQP, MQTT, WebSockets, and others. Version 3 separates channels from operations.
- Write it before implementation. Generate docs and code from it. Lint it in CI.
- One document per producing service, owned by the producer.

## Delivery semantics

| Semantics | How | Risk | Use for |
| --- | --- | --- | --- |
| At-most-once | Acknowledge before processing | Loss on crash | Metrics, telemetry where loss is acceptable |
| At-least-once | Acknowledge after processing | Duplicates | Default for business events |
| Effectively-once | At-least-once plus idempotent processing, or broker transactions | Complexity; scope is limited | Money, inventory, any non-idempotent effect |

- End-to-end exactly-once across external side effects does not exist. Kafka transactions give exactly-once for read-process-write inside Kafka only. Effects outside the broker need idempotency.
- Duplicates come from producer retries, consumer crashes before ack, rebalances, and relays that republish.

## Ordering and partitioning

- Brokers order within a partition, queue, session, or message group, never globally at scale.
- Choose the partition key from the invariant: the aggregate id for entity lifecycle events (`orderId`).
- Hot keys overload one partition. Check key distribution against expected volume.
- Changing the partition count remaps keys in Kafka. Plan the count for growth, or migrate through a new topic.
- Consumers must tolerate out-of-order events across keys. Use a version or sequence number per aggregate to detect gaps and stale events.
- Parallelism equals partitions per consumer group. More consumers than partitions sit idle.

## Idempotency and deduplication

- **Inbox table**: store the event id with the handler's change in one transaction. Skip ids already present. Prune by retention.
- **Natural idempotency**: upsert by business key; conditional update `WHERE version = ?`; set-based operations.
- **Broker deduplication**: SQS FIFO, Azure Service Bus duplicate detection, and Kafka idempotent producers reduce duplicates in a window. They do not replace consumer idempotency.
- Deduplication windows are finite. A replay outside the window needs the inbox.

## Failures, retries, and dead letters

```mermaid
flowchart LR
  M[Message] --> H{Handler}
  H -- ok --> ACK[Ack]
  H -- transient error --> R[Retry with backoff, bounded]
  R --> H
  H -- permanent error or retries exhausted --> DLQ[[Dead-letter queue]]
  DLQ --> AL[Alert and inspect]
  AL --> RP[Fix, then replay]
```

- Classify errors: transient (timeout, 503, lock) retries; permanent (validation, unknown type) goes straight to the DLQ.
- In ordered partitions, a blocking retry stalls the key. Use retry topics with delays, or park the key, when throughput matters more than strict order. Record which.
- A poison message is one that fails every time. Detect by delivery count. Do not retry forever.
- The DLQ message keeps the original payload, headers, error, attempt count, and timestamp.
- Every DLQ has an owner, an alert, and a documented replay procedure.

## Outbox, inbox, and CDC

- **Dual write** (save to the database, then publish) loses or duplicates events on a crash between the two. Never do it.
- **Transactional outbox**: insert the event row in the same transaction as the state change.
- **Relay options**:
  - Polling publisher: simple; adds latency and database load; order by a sequence column.
  - Transaction log tailing (CDC): Debezium reads the database log (PostgreSQL WAL, MySQL binlog) and publishes. Debezium has an outbox event router for outbox tables.
- CDC on domain tables (not an outbox) leaks the internal schema as a contract. Use it for read models and migrations inside one owner, not as a public event stream.
- The relay is at-least-once. Consumers deduplicate.

## Sagas and process managers

- **Saga**: a business transaction as a sequence of local transactions with compensations. Orchestration and choreography compared in `microservices` PATTERNS.md.
- **Process manager**: a stateful component that receives events, keeps state, and decides the next command. Use when routing depends on state and history, not a fixed sequence.
- **Workflow engine** (Temporal, Camunda, AWS Step Functions, Azure Durable Functions): durable timers, retries, and history for long-running processes. Choose one when there are timeouts, human steps, or many branches.
- Every step and compensation is idempotent. Saga state is persisted. Timeouts are explicit.

## Event sourcing

- **Event store**: append-only per stream (aggregate). Optimistic concurrency on the expected stream version.
- **Snapshots**: periodic state captures to speed rebuilds. A snapshot is a cache; the events stay the truth.
- **Projections**: read models built from the log. They are disposable and rebuilt by replay. Track the position each projection has processed.
- **Upcasting**: transform old event versions to the current shape at read time. Never edit stored events.
- **Versioning**: weak schema (tolerant reader), upcasters, or copy-transform to a new stream, in that order of preference.
- **GDPR and erasure**: keep personal data out of events where possible (reference by id). When it must be inside, encrypt it with a per-subject key and delete the key on erasure (crypto-shredding). Record the approach with legal sign-off.
- **Wrong when**: CRUD domain, no need for history, team new to the pattern on a deadline.
- Tools: EventStoreDB (Kurrent), Axon, Marten, or a relational table with a stream id and version.

## Stream processing

- **Streams and tables**: a stream is an unbounded sequence of events; a table is the latest value per key. Kafka Streams names them `KStream` and `KTable`.
- **Time**: event time (when it happened) vs processing time (when seen). Use event time for business results.
- **Watermarks**: the processor's estimate that no older events will come. Late events beyond the allowed lateness are dropped or routed aside.
- **Windows**:

| Window | Shape | Example |
| --- | --- | --- |
| Tumbling | Fixed size, no overlap | Orders per minute |
| Hopping | Fixed size, overlapping by an advance interval | 5-minute average every minute |
| Sliding | Defined by the time difference between events | Two events from one card within 10 seconds |
| Session | Activity separated by an inactivity gap | User session analytics |

- **State**: local state stores backed by a changelog (Kafka Streams) or checkpoints (Flink) for recovery.
- **Joins**: stream-stream joins need a window; stream-table joins enrich events with the latest table value.
- Choose Kafka Streams for a library inside a service on Kafka. Choose Flink for large jobs, complex event time, many sources, or SQL-on-streams.

## Choosing a broker

| Broker | Model | Ordering | Replay | Delivery | DLQ | Strengths | Watch out |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Apache Kafka | Partitioned, replicated log; consumer groups | Per partition | Yes, by retention or compaction | At-least-once; exactly-once within Kafka with transactions | Application-level or Kafka Connect | Throughput, replay, stream processing, ecosystem | Operations, partition planning, no per-message routing |
| RabbitMQ | Exchanges route to queues (direct, topic, fanout, headers); also streams | Per queue with one active consumer | Streams only | At-least-once with acks and publisher confirms | Dead-letter exchanges | Flexible routing, task queues, priorities, low latency | Classic queues not built for replay or very high fan-out retention |
| Apache Pulsar | Topics on BookKeeper segments; exclusive, shared, failover, key-shared subscriptions | Per partition or per key | Yes, with tiered storage | At-least-once; transactions available | Built in | Multi-tenancy, geo-replication, queue and stream in one | Smaller ecosystem, more components to run |
| AWS SNS + SQS | SNS topics fan out to SQS queues | SQS FIFO per message group id; standard queues best-effort | No, after deletion | At-least-once; FIFO deduplication window | Redrive policy | Fully managed, simple, scales | Message size and retention limits; FIFO throughput limits |
| AWS EventBridge | Event bus with content-based rules | Not guaranteed | Archive and replay | At-least-once | Per-target DLQ | SaaS and AWS integration, schema registry, routing rules | Latency higher than queues; not for high-volume streams |
| Azure Service Bus | Queues and topics with subscriptions and filters | Sessions give FIFO per session id | No | At-least-once; peek-lock; duplicate detection | Built in per entity | Enterprise messaging, transactions, scheduled messages | Throughput below log brokers |
| Azure Event Grid | Push-based event routing to handlers | Not guaranteed | No | At-least-once with retries | Dead-letter to storage | CloudEvents native, reactive routing of platform events | Not a stream; use Event Hubs for Kafka-like streams |
| Google Cloud Pub/Sub | Global topics and subscriptions, push or pull | Optional ordering keys | Seek to a time or snapshot within retention | At-least-once; exactly-once option for pull subscriptions | Dead-letter topics | Global, serverless, no partitions to manage | Ordering keys reduce throughput per key |

Selection rules:

- Replay, streams, high throughput: Kafka, Pulsar, or a managed Kafka (Confluent Cloud, Amazon MSK, Azure Event Hubs Kafka endpoint).
- Task queues, routing, request work distribution: RabbitMQ, SQS, Azure Service Bus.
- Platform and SaaS event routing: EventBridge, Event Grid.
- Prefer the broker the platform team already runs. A second broker is a `Risk` line.

## Anti-patterns

| Anti-pattern | Signal | Fix |
| --- | --- | --- |
| Event soup | No one can say which events drive a flow; cycles between services | Catalog events in AsyncAPI; use orchestration for workflows; trace correlation ids |
| Command disguised as event | `SendEmailRequested` consumed by one service that must reply | Name it a command; send point to point |
| God event | One `EntityChanged` event with every field, for every change | Business-specific events with focused payloads |
| CRUD events | `RowInserted`, `RowUpdated` from table triggers or raw CDC as public contracts | Domain events from the outbox; CDC only inside the owner |
| Dual write | Save then publish in application code | Outbox or CDC |
| Shared consumer group across services | Two services split one topic's messages unpredictably | One consumer group per consuming service |
| Event sourcing everywhere | Every service event-sourced by policy | Event sourcing per bounded context, only where history is the product |
| Broker as database | Querying topics for current state; infinite retention as primary store without design | Materialize into a store; compacted topics only with a clear design |
| Unbounded retries | Consumer lag grows; one message blocks a partition | Bounded retries, retry topics, DLQ |
| Request-reply over queues by default | Temporary reply queues everywhere, timeouts tuned by hand | Use sync calls for queries; async for facts and long work |
| Leaking internals | Events expose internal enums, table names, or ORM shapes | Publish a stable, translated contract |
