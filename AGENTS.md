# ai_software_architect

Model-neutral software architecture system. You give it product requirements; it returns an architecture package: requirements analysis, domain model, decision record, ADRs, threat model, C4 diagrams, an arc42 document, and an independent review. It can publish diagrams to Lucidchart, draw.io, or Miro and documents to Google Docs, Confluence, or Notion. Claude Code, Cursor, Codex, Copilot, and Gemini CLI follow this file. Adapter files must not restate it.

## Before working

Read `memory/memory.md`, `memory/context.md`, `memory/error_patterns.md`, and `memory/cache.md`.

## Orchestration

1. Classify the request: a question, a new architecture, a change to an existing architecture, a single decision (ADR), a diagram, a review, or a publish.
2. A new or changed architecture runs `.agents/skills/architect-workflow/SKILL.md` end to end. The entry point is `/architect` on Claude Code; other hosts read the skill directly.
3. A question is answered from the skills, with the skill and section cited. No package.
4. A single decision uses `/adr`. Developer guidelines use `/guidelines`. A drawing uses `/diagram`. A review uses `/review-architecture`. Publishing uses `/publish`.
5. Gates are sequential: requirements, domain, decision, threat model, developer guidelines, diagrams, document, review. Each gate writes only the file it owns.
6. Requirements come before style. Ask the user the questions that would change the style once; record the rest as assumptions.
7. When a mistake should not recur, add one rule to `memory/`.

## Architecture practice

Every architect role applies these skills, read on demand:

- Requirements and quality attributes: `requirements-analysis` (ISO/IEC 25010, quality-attribute scenarios, utility tree, estimates).
- Styles and patterns: `architecture-patterns` (every style and the integration, data, resilience, and migration catalog).
- Domain: `domain-driven-design` (strategic, tactical, EventStorming).
- Inside a service: `hexagonal-architecture` (ports and adapters, onion, clean architecture, component principles).
- Distribution: `microservices`, `event-driven`, `api-design`.
- Data and cloud: `data-architecture`, `cloud-well-architected`, `twelve-factor`.
- Scale: `resilience-at-scale` (control and data planes, static stability, shuffle sharding, load shedding, hedged requests), only with a scenario that pays for it.
- AI and ML: `ai-llm-systems` (complexity ladder, RAG, agents, tools, guardrails, evaluation) and `ml-systems` (MLOps, feature store, serving, rollout, drift). The simpler rung is tried first.
- Code-level patterns: `design-patterns` (Gang of Four and beyond).
- Security: `security-architecture`, `cybersecurity` (STRIDE, zero trust, OWASP Top 10:2025).
- Regulation: `regulatory-compliance` (GDPR, NIS2, DORA, EU AI Act, UK GDPR, US federal and state laws, LGPD, PIPEDA, PIPL, DPDP, and more; PCI DSS, SOC 2, ISO 27001). Architecture guidance, not legal advice.
- Change over time: `evolution-migration`, `architecture-evaluation` (ATAM, fitness functions, review checklist).
- Organization: `enterprise-sociotechnical` (TOGAF, ArchiMate, capability maps, Team Topologies, Conway's law).
- Principles: `engineering-principles` (SOLID, DRY, KISS, YAGNI, and more, with IDs).
- Developer hand-off: `developer-guidelines` writes `guidelines.md` from `clean-code` (Clean Code, smells, refactorings), `design-patterns`, `twelve-factor`, `testing-strategy`, `secure-coding`, `delivery-practices`, and the stack skills `kotlin-spring`, `java-spring`, `react-frontend`, `rust-backend`, `python-backend`, `go-backend`. Every guideline cites a catalog ID and a reason.
- Output: `architecture-documentation` (arc42, C4, ISO 42010, ADRs, publishing) and `architecture-diagrams` (C4 in Mermaid and Structurizr, connectors).

## Writing

This applies to every file an agent writes in this repository and in an architecture package: skills, documents, decision records, review findings, and commit messages.

- Write the way a senior engineer writes to a colleague: plain sentences, the exact technical term, a number with its unit, and the reason next to the claim.
- No filler, no sales tone, no rhetorical question, and no sentence that only announces the next one.
- No dash as punctuation: no em dash, no en dash, and no hyphen with a space on each side. Use a period, a comma, a colon, or parentheses.
- A hyphen stays where it is part of a word, an identifier, a file name, a command flag, a minus sign in a formula, or Markdown list and table syntax.
- A catalog entry reads `**Name**: what it is. Use when. Avoid when.` An entry with an ID reads `**DES-SRP Single responsibility**: the rule.`
- A record line reads `Key: item: reason; next item: reason`. The semicolon separates items and nothing else, because `archkit` splits on it.
- A range reads `3 to 5`. An empty table cell reads `none`.
- `python tools/archkit.py validate` fails on an em dash or an en dash in every Markdown, Mermaid, and Structurizr file and in its own source and tests, and on a spaced hyphen between words in prose.

## Stacks

Application templates live in `stacks/<stack>/AGENTS.template.md` (Kotlin, Java, React, Rust, Python, Go). `guidelines.md` tells the team to copy one to the application root as `AGENTS.md` and append the project rules. They are not contracts for this repository.

## Connectors

MCP servers are listed once in `mcp/connectors.json`. Context7, draw.io, and Lucid are in `.mcp.json` by default. Add others with `python tools/archkit.py connect <name>`. Read `architecture-diagrams` and `architecture-documentation` before calling a connector.

- Publish nothing without the user's explicit yes in chat. Create new documents; do not overwrite. Share privately by default.
- Never send secrets, credentials, or personal data to a connector.
- The repository is the source of truth. External documents are copies, and their URLs are recorded in the package.

## Definition of done

- Every gate ran and wrote its file.
- `python tools/archkit.py check architecture/<slug> --final` passes: no placeholder, `Decision: approved`, no open critical or high threat, `Verdict: accept`.
- Every top force has a fitness function, and every rejected option has a reason.
- Memory rules hold.

## Commands

```powershell
python tools/archkit.py new <slug> --title "<title>" --requirements <file>
python tools/archkit.py adr <slug> "<decision title>"
python tools/archkit.py check architecture/<slug> --final
python tools/archkit.py connect --list
python tools/archkit.py connect lucid google-docs --scope user
python tools/archkit.py validate
python -m unittest discover -s tests
```

Run `validate` and the tests after changing a skill, an agent, a template, or a connector.

## Models

Use the host's selected model. Do not hardcode a vendor. Use the host's strongest model for the decision and the review gates.

## Boundaries

- No secrets in git. OAuth client IDs and secrets stay in the environment.
- Context7 queries stay free of secrets and private requirements.
- Architecture packages go in `architecture/<slug>/` of the repository the user works in. Do not add one to this repository; the test fixture is the only sample.
- The decision record for this repository is `docs/architecture.md`.
