# Data architecture reference

Read only the sections the decision needs. One-line pattern entries live in `.agents/skills/architecture-patterns/CATALOG.md`; this file gives the detail behind them.

## 1. Modeling levels

| Level | Content | Audience | Output |
| --- | --- | --- | --- |
| Conceptual | Entities, relationships, owners, business terms | Product, domain experts | Entity map per bounded context, glossary |
| Logical | Attributes, keys, cardinality, normal form or aggregate shape, invariants | Architect, engineers | ER diagram or aggregate diagram, independent of the store |
| Physical | Tables or collections, types, indexes, partitions, constraints, storage options | Engineers, DBA | DDL or schema files, index plan, partition plan |

Rules:

- Model the conceptual level per bounded context. The same word in two contexts is two entities.
- Normalize the logical model to third normal form for write-heavy OLTP. Denormalize in the physical model only for a named query.
- For document and key-value stores, model from queries: one aggregate per document, sized and bounded.
- For analytics, model dimensions and facts (star schema) or wide denormalized tables; do not copy the OLTP model.

```mermaid
erDiagram
  CUSTOMER ||--o{ ORDER : places
  ORDER ||--|{ ORDER_LINE : contains
  PRODUCT ||--o{ ORDER_LINE : "is ordered in"
```

## 2. Storage selection by access pattern

| Store type | Fits access pattern | Does not fit | Examples |
| --- | --- | --- | --- |
| Relational | Ad hoc queries, joins, multi-row transactions, constraints, reporting on moderate volume | Extreme write fan-out, schemaless blobs, global multi-writer at low latency | PostgreSQL, MySQL, SQL Server, Oracle; distributed SQL: CockroachDB, YugabyteDB, Spanner |
| Document | Read and write of one aggregate by id, flexible nested shape, per-document atomicity | Many-to-many joins, cross-document transactions as the norm | MongoDB, Couchbase, Cosmos DB, Firestore |
| Key-value | Get and put by key at very low latency, sessions, counters, idempotency keys, rate limits | Queries by value, range scans on secondary attributes | Redis, Valkey, DynamoDB, etcd (config), Memcached (cache only) |
| Wide-column | Very high write rate, time-ordered rows per partition key, known query set | Ad hoc queries, joins, strong multi-row transactions | Cassandra, ScyllaDB, HBase, Bigtable |
| Graph | Traversals of variable depth: relationships, recommendations, fraud rings, permissions | Bulk aggregation, simple CRUD | Neo4j, Amazon Neptune, JanusGraph |
| Time-series | Append-heavy measurements, range queries by time, downsampling, retention per age | Random updates, relational joins | TimescaleDB, InfluxDB, Prometheus (metrics), QuestDB |
| Search | Full-text, relevance ranking, faceting, fuzzy match, log search | System of record, transactions | Elasticsearch, OpenSearch, Solr, Meilisearch |
| Object | Large immutable blobs, files, backups, lake storage, static assets | Low-latency small updates, queries inside objects (without an engine) | Amazon S3, Azure Blob Storage, Google Cloud Storage, MinIO |
| Vector | Nearest-neighbor similarity on embeddings (semantic search, retrieval for LLMs) | Exact filters as the main query, system of record | pgvector, Qdrant, Weaviate, Milvus, OpenSearch k-NN |
| Columnar analytical | Scans and aggregations over many rows and few columns | Point updates, OLTP | BigQuery, Snowflake, Redshift, ClickHouse, DuckDB |

Selection rules:

- Start with relational unless an access pattern above rules it out at the stated scale.
- A search, vector, or cache store is a derived store. Feed it from the owner by CDC or events; rebuild it from the owner.
- Check managed-service limits (item size, partition throughput, connection count) against the access-pattern volumes.

## 3. CAP and PACELC

- **CAP** (Brewer; Gilbert and Lynch): during a network partition, a replicated store chooses consistency (refuse some requests) or availability (answer, maybe stale). Without a partition, CAP says nothing.
- **PACELC** (Abadi): if Partition, choose Availability or Consistency; Else, choose Latency or Consistency. It names the everyday trade-off.

| Class | Behavior | Examples (default configuration) |
| --- | --- | --- |
| PC/EC | Consistent always; pays latency | Spanner, CockroachDB, single-primary relational with synchronous replica |
| PA/EL | Available and fast; eventual | Cassandra and DynamoDB at low consistency levels, Riak |
| PA/EC | Available on partition, consistent otherwise | Some tunable stores at quorum settings |
| PC/EL | Consistent on partition, low latency otherwise | Single-primary with asynchronous replicas read from the primary only |

Record the class per store and the tunable settings (quorum `R + W > N`) that produce it.

## 4. Consistency models

| Model | Guarantee | Use for |
| --- | --- | --- |
| Linearizable (strong) | Every read sees the latest committed write, in real-time order | Balances, stock, leader election, uniqueness |
| Sequential | One global order all clients agree on, not tied to real time | Replicated logs |
| Causal | Causally related writes seen in order by all | Comments and replies, collaborative edits |
| Read-your-writes | A client sees its own writes | Profile edits, settings pages |
| Monotonic reads | A client never sees older data after newer | Paginated feeds across replicas |
| Bounded staleness | Reads lag by at most a stated time or version count | Dashboards, catalogs |
| Eventual | Replicas converge when writes stop | Counters, analytics, search indexes, caches |

Rules: state the model per read path. Session guarantees (read-your-writes, monotonic) are cheap fixes for most "eventual" complaints: route the session to the primary or carry a version token.

## 5. Transactions and isolation

| Isolation level | Prevents | Still allows |
| --- | --- | --- |
| Read uncommitted | Nothing useful | Dirty reads |
| Read committed | Dirty reads, dirty writes | Non-repeatable reads, lost updates, write skew |
| Repeatable read / snapshot isolation | Non-repeatable reads, most lost updates (engine-dependent) | Write skew, phantoms in some engines |
| Serializable (SSI or two-phase locking) | All anomalies above | Higher abort rate, lower throughput |

Defaults: PostgreSQL, Oracle, and SQL Server default to read committed; MySQL InnoDB to repeatable read. Check the engine, not the standard name.

Rules:

- Read-modify-write needs one of: optimistic version check, `SELECT ... FOR UPDATE`, an atomic update statement, or serializable isolation.
- Write skew (two rows checked, one written, for example on-call rota) needs serializable or a materialized conflict row.
- Keep transactions short. No remote call inside a database transaction.
- Across services, use a saga with compensations and the outbox. Two-phase commit (XA) only inside one trust and operations domain, and only when the participants support it.
- Make every external write idempotent with a key stored in the same transaction.

## 6. Partitioning and sharding

| Strategy | Strength | Risk |
| --- | --- | --- |
| Range by key | Efficient range scans | Hot spot on the newest range (time keys) |
| Hash of key | Even spread | Range queries scatter to all shards |
| Composite (hash prefix + sort key) | Even spread plus ordered rows per entity | Query must know the prefix |
| Directory / lookup | Flexible placement, tenant moves | Lookup service is a dependency and a hot path |
| Geographic | Residency and latency | Cross-region queries, uneven load |
| Per tenant | Isolation, noisy neighbor control | Many small shards, uneven tenant sizes |

Rules:

- Choose the key from the dominant query. A query without the key is a scatter-gather; budget its latency.
- Plan rebalancing before launch: fixed many-partitions, dynamic split, or consistent hashing.
- Detect hot keys: a celebrity user, a large tenant, the current hour. Split them with a suffix or isolate them.
- Prefer native table partitioning (by time for retention) before application sharding.

## 7. Replication and read replicas

| Topology | Write path | Read path | Trade-off |
| --- | --- | --- | --- |
| Single leader, synchronous follower | Leader waits for one follower | Leader or follower | No data loss on failover; higher write latency |
| Single leader, asynchronous followers | Leader only | Replicas, stale by replication lag | Low latency; RPO equals the lag |
| Multi-leader | Any leader, per region | Local | Write conflicts need resolution (last-writer-wins loses data; CRDTs or merge rules) |
| Leaderless quorum | Any replica, `W` acks | `R` replicas, read repair | Tunable; needs `R + W > N` for overlap |
| Consensus (Raft, Paxos) | Majority of replicas | Leader or lease reads | Linearizable; majority must be reachable |

Read replica rules: route only reads that accept the lag; monitor lag as an SLI; send read-your-writes paths to the leader; do not run analytics on the replica that serves failover.

## 8. Caching strategies

| Strategy | Read | Write | Use when | Risk |
| --- | --- | --- | --- | --- |
| Cache-aside | App reads cache, on miss loads store and fills cache | App writes store, then deletes cache key | Default for read-heavy data | Race: stale fill after delete; use short TTL or versioned keys |
| Read-through | Cache loads from store on miss | none | Cache library owns loading | Cache becomes a dependency on the read path |
| Write-through | none | Write goes through cache to store synchronously | Reads right after writes must hit | Write latency; caches data never read |
| Write-behind (write-back) | none | Cache acknowledges, flushes to store later | Absorb write bursts (counters) | Data loss on cache failure; ordering |
| Refresh-ahead | Cache refreshes hot keys before expiry | none | Predictable hot keys | Wasted refreshes |

Invalidation:

- TTL as the backstop on every key, even with explicit invalidation.
- Delete on write (not update) to avoid ordering races; or event-driven invalidation from CDC.
- Versioned keys (`product:42:v17`) make stale entries unreachable.

Stampede (thundering herd) controls: request coalescing (single flight), lock per key while loading, probabilistic early expiration, jittered TTLs, serve stale while revalidating.

Layers: client or CDN, edge, application in-process, distributed cache, database buffer. Each layer multiplies staleness; state the total.

## 9. Polyglot persistence

Use one store per distinct access pattern only when the default store fails a stated scenario. For each extra store record: owner, how it is fed (it is usually derived), rebuild procedure, backup, team that runs it, and cost. Prefer a managed service for each extra store.

## 10. Schema migration: expand and contract

```mermaid
flowchart LR
  A[Expand: add new column or table, nullable] --> B[Dual write or backfill]
  B --> C[Switch readers to new shape]
  C --> D[Stop writing old shape]
  D --> E[Contract: drop old column]
```

Rules:

- Each step ships alone and is backward compatible with the previous and next application version.
- Backfill in batches with throttling; never in one transaction on a large table.
- Use a migration tool with versioned scripts in the repository (Flyway, Liquibase, Alembic, golang-migrate, sqlx, Atlas).
- Check that index creation and constraint addition are online for the engine (`CREATE INDEX CONCURRENTLY`, `NOT VALID` then `VALIDATE`).
- Events and APIs follow the same rule: additive changes, versioned contracts, a schema registry with a compatibility mode.

## 11. Change data capture

- Log-based CDC reads the database write-ahead log or binlog (Debezium, cloud DMS, native logical replication). It captures every committed change without dual writes.
- Polling CDC queries a timestamp or version column; it misses deletes and intermediate states.
- Uses: relay the outbox, feed search and cache, feed the warehouse, migrate between stores, strangle a legacy database.
- Rules: treat the CDC stream as a public contract or wrap it in an outbox event so table changes do not break consumers; plan the initial snapshot; handle schema change events; secure the replication slot and its retention.

## 12. OLTP versus OLAP and analytics platforms

| Concern | OLTP | OLAP |
| --- | --- | --- |
| Query | Many short reads and writes by key | Few long scans and aggregations |
| Model | Normalized or aggregate | Star schema, wide tables |
| Storage | Row-oriented | Column-oriented, compressed |
| Freshness | Now | Minutes to a day, or streaming |

| Platform | What it is | Fits | Avoid when |
| --- | --- | --- | --- |
| Data warehouse | Curated, schema-on-write, SQL, columnar | Governed BI and finance reporting | Raw semi-structured data, ML on files |
| Data lake | Raw files in object storage, schema-on-read | Cheap retention of raw data, ML | No governance: it becomes a swamp |
| Lakehouse | Lake files plus an open table format with ACID, schema, time travel (Delta Lake, Apache Iceberg, Apache Hudi) | One platform for BI and ML over open formats | A few dashboards; small data |
| Streaming analytics | Continuous queries on events (Flink, Kafka Streams, Spark Structured Streaming) | Seconds-level freshness | Daily reporting |

Pipelines: prefer ELT (load raw, transform in the platform with versioned SQL such as dbt). Medallion layers: bronze (raw), silver (cleaned, conformed), gold (business aggregates).

## 13. Data mesh

Four principles (Dehghani):

1. **Domain-oriented ownership**: the domain that produces the data owns its analytical data.
2. **Data as a product**: each data product is discoverable, addressable, trustworthy, self-describing, interoperable, and secure, with an owner and SLOs.
3. **Self-serve data platform**: a platform team provides storage, pipelines, catalog, and access as a product.
4. **Federated computational governance**: global rules (identity, classification, interoperability) are set jointly and enforced automatically by the platform.

Adopt only when several domain teams produce analytical data and a central data team is the bottleneck.

## 14. Data contracts

A data contract is a versioned agreement between producer and consumers: schema, semantics, owner, SLOs (freshness, completeness), quality checks, classification, and change policy. Express it as a file in the repository (Open Data Contract Standard, Avro, Protobuf, JSON Schema, AsyncAPI). Enforce it in CI on the producer and at ingestion. A breaking change needs a new major version and a deprecation window.

## 15. Lineage and governance

- Lineage: record which job read which dataset and wrote which dataset (OpenLineage with Marquez, or the platform catalog). Needed for impact analysis, erasure, and audit.
- Catalog: every dataset has an owner, description, classification, and retention (DataHub, OpenMetadata, Unity Catalog, cloud catalogs).
- Quality: tests on freshness, volume, schema, nulls, uniqueness, referential integrity (dbt tests, Great Expectations, Soda).
- Access: grant by role and classification, column masking and row filters for personal data, audit every access to sensitive data.

## 16. Retention

- Set retention per data class from law, contract, and purpose; the shortest that meets them.
- Implement it: time partitions dropped on schedule, object storage lifecycle rules, log index lifecycle, TTL on keys.
- Retention covers copies: replicas, caches, search indexes, lake, backups, logs, and third parties.
- Legal hold overrides deletion for named records; record who set it.

## 17. Privacy by design (GDPR, LGPD)

| Principle | Architectural control |
| --- | --- |
| Lawful basis and purpose limitation | Record the basis and purpose per data element; separate stores or tags by purpose |
| Data minimization | Collect only fields a use case needs; do not copy personal data to events, logs, or analytics by default |
| Storage limitation | Retention per class, enforced by the platform |
| Accuracy and rectification | One owner per personal field; corrections propagate by events |
| Right to erasure | An erasure workflow that reaches every copy found by lineage; crypto-shredding (per-subject key deleted) for immutable logs and backups |
| Right of access and portability | Export by subject id across owners |
| Residency and transfers | Region-pinned storage and processing; record transfer mechanisms for cross-border flows |
| Pseudonymization | Replace identifiers with tokens; keep the mapping in a separate, restricted store |
| Records of processing and impact assessment | Data protection impact assessment for high-risk processing; LGPD calls it a data protection impact report (RIPD) |

Other jurisdictions (US federal and state laws, UK, Canada, China, India, and more), their deadlines, and the full obligation-to-control matrix are in `.agents/skills/regulatory-compliance/`. LGPD mirrors GDPR on these controls and adds the national authority (ANPD) and its own legal bases. Treat both as requirements, not options, when their subjects are in scope.

## 18. Backup, RPO, and RTO

- **RPO** (recovery point objective): maximum data loss, as time. **RTO** (recovery time objective): maximum time to restore service.

| Method | Typical RPO | Typical RTO | Notes |
| --- | --- | --- | --- |
| Nightly full backup | Up to 24 h | Hours | Cheapest |
| Full plus incremental and log shipping (point-in-time recovery) | Minutes | Hours | Default for relational OLTP |
| Asynchronous replica in another zone or region | Seconds | Minutes | Replicates deletes and corruption too |
| Synchronous replica | Zero | Minutes | Latency cost; same-region usually |
| Immutable, isolated backup copy | Per schedule | Hours | Ransomware and operator-error defense |

Rules:

- Follow 3-2-1: three copies, two media, one off-site; add one immutable or air-gapped copy.
- Replication is not backup; it copies mistakes.
- Restore tests on a schedule, timed against the RTO, with the result recorded.
- Backups inherit the classification, encryption, and residency of the source.
- Derived stores (search, cache, warehouse) may skip backup only if a tested rebuild fits the RTO.
