# ai_software_architect

English | [Português (Brasil)](README.pt-BR.md)

An AI software architect you call with product requirements. It analyzes them, models the domain, chooses the architecture from ranked quality attributes, records the decisions, threat-models the design, draws C4 diagrams, writes an arc42 document, reviews its own output with an independent reviewer, and can publish the diagrams to Lucidchart, draw.io, or Miro and the document to Google Docs, Confluence, or Notion.

It is the architecture-focused sibling of `ai_autonomous_development`: same model-neutral contract (`AGENTS.md`), same Agent Skills layout, same gate discipline, specialized for architects.

## Quick start

1. Open this repository, or copy `AGENTS.md`, `CLAUDE.md`, `.agents/`, `.claude/`, `tools/`, `mcp/`, and `.mcp.json` into your project.
2. In Claude Code, run `/architect <product requirements, a file path, or a Google Docs link>`.
3. The architect creates `architecture/<slug>/` with requirements, a domain model (DDD), the decision, ADRs, a threat model, C4 diagrams, an arc42 document, and a review with a verdict.
4. At the end it asks whether to publish to Lucidchart, draw.io, Miro, Google Docs, Confluence, or Notion. Nothing is published without your yes.
5. Add more tools with `python tools/archkit.py connect lucid google-docs`.

## What you get

```text
architecture/<slug>/
  requirements.source.md   your input, unchanged
  requirements.md          goals, stakeholders, use cases, quality-attribute scenarios, utility tree, estimates
  domain.md                subdomains, bounded contexts, context map, aggregates, events, glossary
  decision.md              Decision, Forces, Style, Patterns, Rejected, Data, Integration, Fitness, Risks...
  adr/NNNN-*.md            one MADR record per significant decision
  threat-model.md          data flow with trust boundaries, STRIDE / LINDDUN threats
  guidelines.md            developer hand-off: principles, patterns, clean code, twelve-factor, tests,
                           secure coding, delivery, definition of done, per container, with catalog IDs
  diagrams/*.mmd           C4 context, container, and more, in Mermaid
  diagrams/workspace.dsl   the same model in Structurizr DSL
  arc42.md                 the architecture document, 12 arc42 sections
  review.md                Verdict: accept | changes required, with findings citing AR-nn checks
```

## The pipeline

```mermaid
flowchart LR
  in[/Product requirements/] --> ra[requirements-analyst]
  ra -->|questions once| user((You))
  ra --> dm[domain-modeler]
  dm --> sa[solution-architect]
  sa --> sec[security-architect]
  sec -->|critical or high open| sa
  sec --> gw[guidelines-writer]
  gw --> dg[diagrammer]
  dg --> dw[documentation-writer]
  dw --> rv[architecture-reviewer]
  rv -->|changes required, max 3 loops| sa
  rv --> chk{archkit check --final}
  chk --> pub[/Publish on your yes: Lucid, draw.io, Miro, Google Docs, Confluence, Notion/]
```

Each gate is a Claude Code subagent in `.claude/agents/` and owns one file. Other hosts (Cursor, Codex, Copilot, Gemini CLI) run the same skill, `.agents/skills/architect-workflow/SKILL.md`, in one session.

## Developer guidelines

The architect does not stop at boxes and arrows. Gate 6 writes `guidelines.md`, the hand-off to the teams that build the system. For each container and stack it names the principles, design patterns, clean-code rules, twelve-factor factors, test portfolio, secure-coding controls, and delivery practices to apply. Each line cites a catalog ID (for example `DES-SRP`, `TF-03`, `TST-...`, `SCD-...`, `DEL-...`) or a named pattern, says where it applies, and gives the force, requirement, or threat that needs it. `archkit check` rejects an ID that no catalog defines. The published document includes the guidelines, and their agent contract tells the team which `stacks/` template to copy into the application repository as `AGENTS.md`.

## Commands (Claude Code)

| Command | Does |
| --- | --- |
| `/architect <requirements> [--slug s] [--autonomous]` | Full pipeline |
| `/adr <package> <decision>` | One decision record |
| `/guidelines <package> [container]` | Developer guidelines for one package or container |
| `/diagram <package> [lucid\|drawio\|miro]` | Diagrams, optional push |
| `/review-architecture <package \| doc \| repo>` | Independent review |
| `/publish <package> <targets>` | Publish after confirmation |

## Knowledge

Every skill states when to use it, the decision procedure, rules with violation signals, trade-offs, anti-patterns, the lines it adds to the decision, and its sources.

| Area | Skills |
| --- | --- |
| Requirements | `requirements-analysis`: ISO/IEC 25010, six-part quality-attribute scenarios, utility tree, ASRs, estimates, clarifying questions |
| Styles | `architecture-patterns`: layered, hexagonal, onion, clean, modular monolith, microservices, service-based, SOA, event-driven, space-based, microkernel, pipeline, serverless, cell-based, micro-frontends |
| Domain | `domain-driven-design`: strategic (subdomains, contexts, context maps), tactical (aggregates, events), EventStorming, Domain Storytelling, Event Modeling |
| Inside a service | `hexagonal-architecture`: ports and adapters, onion, clean architecture, component principles, enforcement per stack |
| Distribution | `microservices`, `event-driven` (outbox, sagas, event sourcing, CQRS, brokers, CloudEvents, AsyncAPI), `api-design` (REST, gRPC, GraphQL, versioning, RFC 9457) |
| Data and cloud | `data-architecture` (CAP/PACELC, storage choice, caching, mesh, privacy), `cloud-well-architected` (AWS, Azure, Google Cloud frameworks, SLOs, DR, FinOps), `twelve-factor` |
| Scale | `resilience-at-scale`: control and data planes, static stability, constant work, shuffle sharding, prioritized load shedding, adaptive concurrency, hedged requests, retry budgets, deterministic simulation testing |
| AI and ML | `ai-llm-systems` (complexity ladder, RAG variants, LLM gateway, agent patterns, tools and MCP, prompt-injection boundaries, evaluation), `ml-systems` (MLOps maturity, feature store, serving modes, shadow and A/B rollout, two-stage ranking, drift monitoring) |
| Code patterns | `design-patterns`: all 23 Gang of Four and later patterns |
| Security | `security-architecture` (zero trust, STRIDE, LINDDUN, identity, ReBAC, tenancy, supply chain), `cybersecurity` (OWASP Top 10:2025, API, LLM, Agentic) |
| Regulation | `regulatory-compliance`: EU (GDPR, NIS2, DORA, AI Act, Data Act, CRA), UK, US federal and state laws (HIPAA, GLBA, COPPA, CCPA/CPRA, and more), Canada, LGPD and Latin America, APAC (PIPL, DPDP, APPI), Middle East and Africa; PCI DSS, SOC 2, ISO 27001/27701/42001; obligation-to-control matrix |
| Change and quality | `evolution-migration` (strangler fig, branch by abstraction, 7 Rs), `architecture-evaluation` (ATAM, CBAM, fitness functions, AR-01..AR-57 checklist) |
| Organization | `enterprise-sociotechnical`: TOGAF ADM, ArchiMate, capability maps, Team Topologies, Conway's law, Wardley maps |
| Principles | `engineering-principles`: SOLID, DRY, KISS, YAGNI, Law of Demeter, GRASP, CUPID, and more, with IDs |
| Developer hand-off | `developer-guidelines` writes `guidelines.md` from `clean-code` (Clean Code, Four Rules of Simple Design, Object Calisthenics, code smells, refactorings), `design-patterns`, `twelve-factor` (and beyond), `testing-strategy` (TDD, BDD, test portfolio, contract, mutation, property-based), `secure-coding` (OWASP ASVS, Proactive Controls, CWE Top 25), `delivery-practices` (trunk-based, Conventional Commits, SemVer, CI/CD, DORA, observability) |
| Stacks | `kotlin-spring`, `java-spring`, `react-frontend`, `rust-backend`, `python-backend`, `go-backend`, plus `stacks/<stack>/AGENTS.template.md` for the application repository |
| Output | `architecture-documentation` (arc42, C4, ISO 42010, ADRs, publishing), `architecture-diagrams` (C4 in Mermaid, Structurizr, PlantUML; connectors) |

## Connectors

All connectors are listed once in [mcp/connectors.json](mcp/connectors.json).

| Connector | Use | Default |
| --- | --- | --- |
| `drawio` | Open Mermaid, C4, CSV, or draw.io XML in the draw.io editor (local, data stays in the URL fragment) | yes |
| `lucid` | Create, search, export, and share Lucidchart diagrams (OAuth) | yes |
| `context7` | Current docs for frameworks and cloud services | yes |
| `lucid-readonly`, `drawio-hosted`, `miro` | Read-only Lucid, inline draw.io, Miro boards | no |
| `google-docs`, `google-drive`, `google-slides`, `google-sheets` | Read PRDs, write the architecture doc, review decks, cost sheets | no |
| `atlassian`, `notion` | Confluence pages, Jira links, Notion pages | no |

```powershell
python tools/archkit.py connect --list
```

```powershell
python tools/archkit.py connect lucid miro atlassian notion --scope user
```

Google Workspace servers need an OAuth client from your Google Cloud project (enable the Docs, Drive, Slides, or Sheets API and its MCP service; redirect URI `http://localhost:8765/callback`). Set `GOOGLE_OAUTH_CLIENT_ID` and `MCP_CLIENT_SECRET` in your environment, then:

```powershell
python tools/archkit.py connect google-docs google-drive --scope user
```

Then run `/mcp` in Claude Code to sign in. In the Claude desktop or web app you can also add Lucid, Miro, Notion, Atlassian, and Google Docs from the connector directory instead.

Safety: nothing is published without your yes in chat; new documents are private; secrets and personal data are removed first; the repository stays the source of truth.

## Tooling

```powershell
python tools/archkit.py new checkout --title "Checkout" --requirements prd.md
```

```powershell
python tools/archkit.py adr checkout "Use an outbox for order events"
```

```powershell
python tools/archkit.py check architecture/checkout --final
```

```powershell
python tools/archkit.py validate
```

```powershell
python -m unittest discover -s tests
```

`check` fails on any `TODO(architect)` placeholder, a missing decision line, more than three forces, ADR numbering gaps or missing sections, unknown Mermaid diagram types, no quality-attribute scenario, and, with `--final`, a decision that is not approved, an open critical or high threat, or a review that did not accept.

## Repository layout

```text
AGENTS.md                     the contract every host follows
CLAUDE.md                     Claude Code router: commands, skills, subagents
.agents/skills/               knowledge and procedures (Agent Skills)
.claude/agents/               one subagent per gate
.claude/commands/             /architect, /adr, /diagram, /review-architecture, /publish
mcp/connectors.json           every MCP connector, once
.mcp.json, .cursor/, .vscode/ default connectors per host
stacks/                       AGENTS.md templates for application repositories
tools/archkit.py              scaffold, check, connect, validate (Python stdlib)
tests/                        unit tests and the one sample package
memory/                       rules learned
docs/architecture.md          decisions about this repository
```

Requires Python 3.10+ and, for the stdio connectors, Node.js (`npx`).
