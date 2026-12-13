---
name: data-architecture
description: Data architecture for the architect - data modeling (conceptual, logical, physical), storage selection by access pattern, CAP and PACELC, consistency models, transactions and isolation, partitioning, replication, caching, polyglot persistence, schema migration, change data capture, OLTP versus OLAP, warehouse, lake, lakehouse, data mesh, data contracts, lineage, governance, retention, privacy (GDPR, LGPD), and backup with RPO and RTO. Use when a requirement adds or changes a data store, a data model, a consistency rule, an analytics need, personal data, or a recovery target.
disable-model-invocation: true
---

# Data architecture

Data outlives code. A wrong store, key, or consistency rule costs more to undo than any other decision. Decide from access patterns and quality-attribute scenarios, not from fashion.

- [REFERENCE.md](REFERENCE.md): modeling levels, store selection table, CAP and PACELC, consistency and isolation tables, partitioning, replication, caching, migration, CDC, analytics platforms, data mesh, contracts, governance, privacy, backup.
- Pattern one-liners (outbox, CQRS, event sourcing, sharding, cache-aside, multi-tenancy) are in `.agents/skills/architecture-patterns/CATALOG.md`. This skill goes deeper; it does not repeat them.
- Personal data threats and controls: `.agents/skills/security-architecture/` and `.agents/skills/cybersecurity/`.

## When to use

- A new data store, a new aggregate, or a new owner of existing data.
- A requirement states freshness, consistency, latency on reads, data volume, or growth.
- Analytics, reporting, search, or machine learning needs data from operational stores.
- Personal or regulated data enters the system, or must leave it (erasure, export, residency).
- A recovery target (RPO, RTO) or retention period is stated or missing.

## Decision procedure

1. List the entities and their owner (one bounded context per entity). Draw the conceptual model.
2. For each owner, list the access patterns: query shape, key, filter, sort, read/write ratio, volume, growth per year, latency target, freshness target.
3. Classify each data element: public, internal, personal, sensitive. Name the law or contract and the retention period.
4. Decide consistency per invariant: which rule must hold in one transaction (strong), which can converge (eventual), and the maximum staleness a reader accepts.
5. Pick the store per owner from the REFERENCE.md selection table. Default to one relational database. Add a second store only for an access pattern the first cannot meet at the stated scale.
6. Pick the partition key from the dominant access pattern. Check hot keys and cross-partition queries.
7. Decide replication and the PACELC trade-off: what the system does on a partition, and latency versus consistency without one.
8. Add caching only for a measured or stated read-latency need. Name the invalidation rule.
9. Decide how data leaves the owner: API, event, CDC, or batch to the analytics platform. Name the data contract.
10. Set RPO, RTO, backup method, and restore test cadence. Set retention and erasure per data class.

## Rules

| Rule | Violation signal |
| --- | --- |
| One owner per data set; others read through its API, events, or a contract | Two services write the same table; a report joins another context's tables |
| Store chosen from access patterns, not the other way round | "We use MongoDB" with no query list; a document store used for many-to-many joins |
| Every invariant has a named transaction boundary | A rule spans two aggregates or two stores with no saga or outbox |
| Isolation level is chosen, not defaulted | Read-modify-write under READ COMMITTED with no lock or version check |
| Partition key matches the dominant query | Scatter-gather on every read; one tenant fills one shard |
| Every cache names its invalidation and TTL | Stale reads reported as bugs; no owner for eviction |
| Schema changes are backward compatible during rollout | A column rename in one release; old pods crash on the new schema |
| Personal data has purpose, retention, and erasure path | Personal fields copied to logs, lake, and caches with no deletion route |
| Backups are restored on a schedule | RPO stated but no restore test on record |

## Trade-offs and when not to use

- Polyglot persistence adds operations, skills, and consistency gaps. A single PostgreSQL with JSONB, full-text search, and an extension often covers document, search, time-series, and vector needs at moderate scale.
- Eventual consistency buys availability and latency; it costs user-visible anomalies and compensations. Do not choose it for money, stock, or authorization data without a reconciliation design.
- Sharding is a one-way door. Prefer vertical scaling, read replicas, and partitioned tables until a scenario rules them out.
- Data mesh needs domain teams able to run data products and a platform team. Do not adopt it for one team or one analytics consumer.
- A lakehouse is not needed for a few dashboards; a read replica or a small warehouse is enough.

## Anti-patterns

- Shared integration database across services.
- Dual write: update the database and publish a message without an outbox or CDC.
- Distributed transaction (two-phase commit) across services as the default.
- Entity-attribute-value tables to avoid modeling.
- Unbounded tables: no partition, archive, or retention plan.
- Cache as the system of record.
- Analytics queries against the OLTP primary.
- Personal data in event payloads that live forever on a log.

## Record in the decision

```text
Data owners: <entity> — <bounded context>; one line per entity
Access patterns: <query> — <rate, volume, latency, freshness>
Store: <store per owner> — <access pattern it serves>; Rejected: <store> — <why>
Consistency: <invariant> — strong | eventual (<max staleness>) — <mechanism: transaction, saga, outbox>
Isolation: <level> — <anomaly it prevents>
Partitioning: <key> — <why>; or "single node, ceiling <size or rate>"
Replication: <topology> — PACELC <PC/EC, PA/EL ...>
Cache: <pattern> — <TTL> — <invalidation>; or none
Data out: <API | event | CDC | batch> — <contract name and version>
Migration: <expand/contract steps>; or none
Classification: <data element> — <class> — <law> — <retention> — <erasure path>
Recovery: RPO <value>, RTO <value> — <backup method> — <restore test cadence>
```

## Sources

*Designing Data-Intensive Applications* (Kleppmann), *Database Internals* (Petrov), *Data Mesh* (Dehghani), *Fundamentals of Data Engineering* (Reis, Housley), *The Data Warehouse Toolkit* (Kimball, Ross), *Refactoring Databases* (Ambler, Sadalage), *NoSQL Distilled* (Sadalage, Fowler), Brewer's CAP theorem and Gilbert and Lynch's proof, Abadi's PACELC paper, Berenson et al. "A Critique of ANSI SQL Isolation Levels", Jepsen analyses (jepsen.io), Debezium documentation, Open Data Contract Standard (Bitol, Linux Foundation), OpenLineage, DAMA-DMBOK, GDPR (Regulation (EU) 2016/679), LGPD (Lei 13.709/2018).
