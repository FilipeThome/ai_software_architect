---
name: architect-workflow
description: The "call the architect" pipeline. Turns product requirements (a PRD, user stories, a ticket, or free text) into an architecture package in architecture/<slug>/ — requirements analysis, domain model, decision record, ADRs, threat model, C4 diagrams, arc42 document, and an independent review — then optionally publishes diagrams to Lucidchart, draw.io, or Miro and the document to Google Docs, Confluence, or Notion. Use when the user runs /architect, asks for an architecture, a solution design, a system design, a technical design document, or an architecture review of product requirements.
disable-model-invocation: true
---

# Architect workflow

The orchestrator (the main session) runs the gates in order. Each gate is one subagent in `.claude/agents/`. On hosts without subagents, the session plays each role in turn and reads the same skills.

Gates are sequential. A gate reads what the previous gates wrote. No gate rewrites another gate's file, except the solution architect after a review loop.

## Inputs

- Product requirements: text in the message, a file path, a Google Doc (read it with the Google Docs connector when connected), a Confluence or Notion page, or a ticket.
- Optional: the existing system (a repository path, an existing package, diagrams in Lucid or draw.io).
- Optional: constraints the user states (cloud, language, budget, deadline, compliance, team size).

Never invent a constraint. Write it as an assumption with `A-<n>` and keep going.

## Package

```text
architecture/<slug>/
  requirements.source.md   raw input, unchanged
  requirements.md          requirements-analyst
  domain.md                domain-modeler
  decision.md              solution-architect
  adr/NNNN-<title>.md      solution-architect
  threat-model.md          security-architect
  guidelines.md            guidelines-writer (developer hand-off)
  diagrams/context.mmd     diagrammer (C4 level 1)
  diagrams/container.mmd   diagrammer (C4 level 2)
  diagrams/*.mmd           diagrammer (component, dynamic, deployment, as needed)
  diagrams/workspace.dsl   diagrammer (Structurizr model of the same views)
  arc42.md                 documentation-writer
  review.md                architecture-reviewer
```

Scaffold it with `python tools/archkit.py new <slug> --title "<title>" --requirements <file>`. Templates are in [templates/](templates/). Every placeholder is marked `TODO(architect)`; `archkit check` fails while one is left.

## Gates

1. **Intake** (orchestrator). Pick a kebab-case slug. Scaffold the package. Save the raw input in `requirements.source.md`.
2. **Requirements** (`requirements-analyst`). Fill `requirements.md` with `requirements-analysis`. Return `Questions:` that would change the style.
   - Ask the user those questions once, in one message. If the user asked for an autonomous run, or does not answer, record each as an assumption and continue.
3. **Domain** (`domain-modeler`). Fill `domain.md` with `domain-driven-design`: subdomains, bounded contexts, context map, aggregates, domain events, glossary.
4. **Decision** (`solution-architect`). Fill `decision.md` and write the ADRs with `architecture-patterns` and the specialist skills the forces call for. Write one ADR per significant decision (style, decomposition, data ownership, integration, deployment). `Security:` stays `pending threat model`.
5. **Threat model** (`security-architect`). Fill `threat-model.md` with `security-architecture` on the decision's data flow. An open critical or high threat sends the work back to gate 4 with the mitigation required.
6. **Guidelines** (`guidelines-writer`). Fill `guidelines.md` with `developer-guidelines`: per container and stack, the principles, clean-code rules, design patterns, twelve-factor factors, tests, secure-coding controls, delivery practices, definition of done, and agent contract, each with its catalog ID and reason.
7. **Diagrams** (`diagrammer`). Write the C4 views with `architecture-diagrams`. Source stays in the repo. Do not push to an external tool in this gate.
8. **Document** (`documentation-writer`). Fill `arc42.md` with `architecture-documentation`. It links the other files instead of copying them; section 8 links `guidelines.md`.
9. **Review** (`architecture-reviewer`). Run `architecture-evaluation` against the whole package, guidelines included. Write `review.md` with `Verdict: accept | changes required` and findings that cite check IDs.
10. **Loop.** On `changes required`, send each finding to the gate that owns the file, then rerun the gates after it. Stop after three loops and report the open findings to the user.
11. **Gate check** (orchestrator). Run `python tools/archkit.py check architecture/<slug> --final`. It must pass.
12. **Publish** (orchestrator, only on the user's explicit yes). See "Publish" below. The published document includes the developer guidelines.

## Ownership

| File | Owner | Skills |
| --- | --- | --- |
| `requirements.md` | requirements-analyst | `requirements-analysis`, `regulatory-compliance` (applicability) |
| `domain.md` | domain-modeler | `domain-driven-design` |
| `decision.md`, `adr/` | solution-architect | `architecture-patterns`, `hexagonal-architecture`, `microservices`, `event-driven`, `api-design`, `data-architecture`, `cloud-well-architected`, `resilience-at-scale`, `ai-llm-systems`, `ml-systems`, `twelve-factor`, `design-patterns`, `evolution-migration`, `enterprise-sociotechnical`, `engineering-principles`, `regulatory-compliance` |
| `threat-model.md` | security-architect | `security-architecture`, `cybersecurity`, `regulatory-compliance` (controls) |
| `guidelines.md` | guidelines-writer | `developer-guidelines`, `engineering-principles`, `clean-code`, `design-patterns`, `twelve-factor`, `testing-strategy`, `secure-coding`, `delivery-practices`, pattern names from `resilience-at-scale`, `ai-llm-systems`, `ml-systems`, stack skills (`kotlin-spring`, `java-spring`, `react-frontend`, `rust-backend`, `python-backend`, `go-backend`) |
| `diagrams/` | diagrammer | `architecture-diagrams` |
| `arc42.md` | documentation-writer | `architecture-documentation` |
| `review.md` | architecture-reviewer | `architecture-evaluation` |

## Rules

- Requirements before style. A style with no named force behind it is a defect (`architecture-patterns`).
- At most three ranked forces. Every rejected option has a reason.
- The simplest style that meets the top forces wins. Microservices, event sourcing, CQRS, a broker, an agent or multi-agent design, retrieval, fine-tuning, a feature store, and a pattern from `resilience-at-scale` each need a named force and a rejected simpler option.
- Every quality-attribute scenario has a measure, and every top force has a fitness function in `decision.md`.
- Every regime in scope in `requirements.md` has its controls in `decision.md` `Compliance:` and its threats in `threat-model.md`. A regime considered and excluded has a reason. This is architecture guidance; legal sign-off stays with the user's counsel.
- Every guideline cites a catalog ID or a named pattern and a reason; `archkit check` rejects an ID no catalog defines.
- Every term in the diagrams and the document is in the glossary in `domain.md`.
- One fact lives in one file. Other files link to it.
- Diagrams and documents in external tools are copies. The repository is the source of truth.

## Publish

Publish only when the user says yes in chat, and only to the tools they name. Read `architecture-diagrams` (Connectors) and `architecture-documentation` (Publishing) first.

1. Check what is connected: the host's MCP list, or `python tools/archkit.py connect --list`. If a tool is missing, give the user the `connect` command and stop that step.
2. Diagrams: send the Mermaid or Structurizr source to Lucid, draw.io, or Miro. Create new documents; do not overwrite.
3. Document: create one Google Doc (or Confluence or Notion page) from `arc42.md`. Keep headings. Keep links to diagrams.
4. Share privately by default. Never share with others unless the user names them.
5. Write every external URL into the `published:` front matter of `arc42.md` and into `decision.md` `Diagrams:`.
6. Report what was created and where.

Never publish secrets, credentials, or personal data. Remove them first and say so.

## Reply to the user

When the gates finish, reply with: the slug and path, the `Decision`, `Style`, and `Forces` lines, the top three risks, open questions and assumptions, the review verdict, and the publish offer as one closing question.
