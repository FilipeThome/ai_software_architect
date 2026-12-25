@AGENTS.md

## Commands

| Command | Does |
| --- | --- |
| `/architect <requirements>` | Full pipeline: requirements to approved architecture package |
| `/adr <package> <decision>` | One MADR decision record |
| `/guidelines <package> [container]` | Developer guidelines: principles, patterns, tests, security, delivery per container |
| `/diagram <package> [lucid\|drawio\|miro]` | C4 and other diagrams, optional push to a diagram tool |
| `/review-architecture <target>` | Independent review with verdict |
| `/publish <package> <targets>` | Publish document and diagrams after your yes |

## Skills

Discovered from `.agents/skills/`. This index is name and when, not the procedure.

| Name | When |
| --- | --- |
| `architect-workflow` | `/architect`, any request for an architecture or system design |
| `requirements-analysis` | Product requirements in; quality attributes, scenarios, estimates |
| `architecture-patterns` | Choosing a style and patterns from ranked forces |
| `domain-driven-design` | Subdomains, bounded contexts, context maps, aggregates, EventStorming |
| `hexagonal-architecture` | Inside a service: ports and adapters, onion, clean architecture |
| `microservices` | Service decomposition, data ownership, sagas, resilience |
| `event-driven` | Events, brokers, outbox, event sourcing, CQRS, streaming |
| `api-design` | REST, gRPC, GraphQL, async APIs, versioning, contracts |
| `data-architecture` | Storage choice, consistency, caching, analytics, privacy |
| `cloud-well-architected` | AWS, Azure, Google Cloud frameworks, SLOs, DR, cost |
| `resilience-at-scale` | Overload, blast radius, tail latency: static stability, shuffle sharding, load shedding, hedging |
| `ai-llm-systems` | LLM features: RAG, agents, tools and MCP, guardrails, evaluation, cost |
| `ml-systems` | Trained models: MLOps, feature store, serving, rollout, drift monitoring |
| `twelve-factor` | Every deployable service or frontend |
| `design-patterns` | Gang of Four and later code-level patterns |
| `security-architecture` | Threat model, zero trust, identity, authorization, compliance |
| `cybersecurity` | OWASP Top 10:2025, API, LLM, and Agentic lists |
| `regulatory-compliance` | Privacy, security, and AI laws by jurisdiction (EU, UK, US federal and state, Brazil, Canada, APAC, MEA) and sector standards, mapped to architecture controls |
| `evolution-migration` | Strangler fig, branch by abstraction, legacy modernization |
| `architecture-evaluation` | ATAM, fitness functions, review checklist, verdict |
| `enterprise-sociotechnical` | TOGAF, ArchiMate, capability maps, Team Topologies, Conway |
| `engineering-principles` | SOLID, DRY, KISS, YAGNI, and more, with IDs findings cite |
| `developer-guidelines` | Turn the approved architecture into guidelines.md for developers |
| `clean-code` | Clean Code, Simple Design, Object Calisthenics, smells, refactorings (CC-, SM-, RF-) |
| `testing-strategy` | Test portfolio, TDD, BDD, test doubles, contract, mutation, property-based (TST-) |
| `secure-coding` | ASVS level, Proactive Controls, CWE Top 25, secure coding by area (SCD-) |
| `delivery-practices` | Trunk-based, Conventional Commits, SemVer, CI/CD, DORA, observability (DEL-) |
| `kotlin-spring` | Kotlin, Gradle Kotlin DSL, coroutines, Spring Kotlin |
| `java-spring` | Java, Maven or Gradle, Spring Java |
| `react-frontend` | React, TypeScript, hooks, frontend state |
| `rust-backend` | Rust, Cargo, Tokio, axum, serde |
| `python-backend` | Python, FastAPI, Django, asyncio |
| `go-backend` | Go, net/http, gRPC, goroutines |
| `architecture-documentation` | arc42, C4, ISO 42010, ADRs, publishing to Google Docs, Confluence, Notion |
| `architecture-diagrams` | C4 in Mermaid and Structurizr; Lucid, draw.io, Miro connectors |

## Subagents

One gate each, in `.claude/agents/`. The main session orchestrates; subagents do not call each other.

| Gate | Agent |
| --- | --- |
| Requirements | `requirements-analyst` |
| Domain model | `domain-modeler` |
| Decision and ADRs | `solution-architect` |
| Threat model | `security-architect` |
| Developer guidelines | `guidelines-writer` |
| Diagrams | `diagrammer` |
| Architecture document | `documentation-writer` |
| Review | `architecture-reviewer` |

MCP servers for this repo are in `.mcp.json`; the full list is `mcp/connectors.json`.
