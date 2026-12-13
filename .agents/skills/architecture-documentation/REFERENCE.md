# Architecture documentation reference

Read only the sections the task needs.

## ISO/IEC/IEEE 42010

The standard for architecture descriptions (AD). The 2022 edition calls the described thing the "entity of interest" (a system, a system of systems, an enterprise, a product line).

| Term | Meaning | Where in the package |
| --- | --- | --- |
| Stakeholder | Person, team, or organization with an interest in the entity | `requirements.md` stakeholder table; arc42 section 1.3 |
| Concern | An interest of a stakeholder (cost, latency, data protection, operability) | One column of the stakeholder table |
| Viewpoint | Conventions for one kind of view: concerns framed, model kinds, notation, analysis methods | C4 levels, deployment, runtime, data, security |
| View | The application of a viewpoint to this entity | Each diagram plus its explanatory text |
| Model kind / model | The notation and the instance inside a view | Mermaid C4, Structurizr DSL, sequence, ER |
| Correspondence | A rule that links elements across views | Same identifiers in Structurizr and Mermaid; container names reused in deployment |
| Rationale | Why the architecture is what it is | `decision.md` and ADRs |

Checks:

- Every stakeholder has at least one concern. Every concern is framed by at least one viewpoint.
- Every view names its viewpoint (for example "C4 container view").
- Inconsistencies between views are recorded, not hidden.

## 4+1 view model (Kruchten)

| View | Concern | Audience | Typical notation |
| --- | --- | --- | --- |
| Logical | Functionality: key abstractions and their relations | Analysts, developers | Class, component, C4 component |
| Process | Concurrency, distribution, performance, availability | Integrators, operators | Sequence, activity, C4 dynamic |
| Development (implementation) | Module organization, build, reuse | Developers, build owners | Package, module dependency |
| Physical (deployment) | Mapping software to infrastructure | Operators, SRE | Deployment, C4 deployment |
| Scenarios (+1) | Use cases that tie the views together and validate them | All | Use case, sequence |

Use scenarios to validate: walk each top scenario through every view. A scenario that cannot be traced is a gap.

## Views and Beyond (SEI)

Three viewtypes, each with styles:

- Module viewtype: decomposition, uses, generalization, layered, aspects, data model. Answers "what are the units of implementation?"
- Component-and-connector (C&C) viewtype: pipe-and-filter, client-server, peer-to-peer, publish-subscribe, shared-data, service-oriented. Answers "what are the runtime elements and how do they interact?"
- Allocation viewtype: deployment, install, work assignment. Answers "where does software map to hardware, files, and teams?"

View template (use for every view):

1. Primary presentation: the diagram or table.
2. Element catalog: elements, relations, interfaces, behavior.
3. Context diagram: what is in scope of this view.
4. Variability guide: what can change and how.
5. Rationale: why this design.

"Beyond views": documentation roadmap, how a view is documented, system overview, mapping between views, rationale, glossary. arc42 sections 1, 9, and 12 cover most of it.

## arc42: the 12 sections

| # | Section | What goes in | Primary reader |
| --- | --- | --- | --- |
| 1 | Introduction and Goals | Requirements overview (short, link `requirements.md`); top 3 to 5 quality goals; stakeholder table with role, concern, expectation | Everyone, sponsors |
| 2 | Architecture Constraints | Technical, organizational, regulatory, and convention constraints the team cannot change | Architects, developers |
| 3 | Context and Scope | Business context (partners, data in and out) and technical context (channels, protocols); C4 system context diagram | Everyone, integrating teams |
| 4 | Solution Strategy | The few fundamental decisions: style, technology, decomposition, approach per quality goal; link ADRs | Architects, leads |
| 5 | Building Block View | Static decomposition: level 1 whitebox of the system (C4 container), level 2 for important containers (C4 component); each block: responsibility, interfaces, location | Developers |
| 6 | Runtime View | The important scenarios as sequences or C4 dynamic: main use case, startup, error and failover | Developers, operators |
| 7 | Deployment View | Infrastructure, environments, nodes, mapping of containers to nodes; C4 deployment | Operators, SRE |
| 8 | Cross-cutting Concepts | Domain model, persistence, security, error handling, logging, observability, configuration, i18n, testability | Developers, security |
| 9 | Architecture Decisions | Index of ADRs with status; link, do not copy | Everyone, auditors |
| 10 | Quality Requirements | Quality tree (attribute to scenario) and quality scenarios: source, stimulus, environment, artifact, response, measure | Architects, testers, product |
| 11 | Risks and Technical Debts | Known risks and debts, each with probability, impact, mitigation, owner | Management, architects |
| 12 | Glossary | Domain and technical terms, acronyms, one definition each | Everyone |

### arc42 quality checklist

- [ ] Section 1 names 3 to 5 quality goals, ranked, each traceable to section 10.
- [ ] Stakeholders appear as roles, each with a concern and an expectation.
- [ ] Section 2 lists only real constraints, each with a source (law, contract, platform, team).
- [ ] Section 3 shows every external system and actor, with the data and protocol of each flow.
- [ ] Section 4 links each fundamental decision to an ADR and to a quality goal.
- [ ] Section 5 starts at the whole system and refines only the blocks that need it.
- [ ] Every building block has one responsibility sentence and its interfaces.
- [ ] Section 6 covers the main scenario and at least one failure scenario.
- [ ] Section 7 maps every container to a node in every environment that differs.
- [ ] Section 8 states the security concept (authentication, authorization, secrets, data protection).
- [ ] Section 9 lists every ADR with its current status.
- [ ] Every quality scenario in section 10 has a measurable response.
- [ ] Every risk in section 11 has an owner and a mitigation or an accepted reason.
- [ ] Every term used with a specific meaning is in section 12.
- [ ] Empty sections say "Not applicable: <reason>".
- [ ] Every diagram has a title, a legend, and is referenced from the text.
- [ ] No secrets, credentials, or personal data.
- [ ] Front matter has owner, status, last reviewed date, and `published:`.

## C4 model

Core levels. Each zooms into one element of the level above.

| Level | Shows | Elements | Audience |
| --- | --- | --- | --- |
| 1 System context | The system, its users, and the systems it depends on | Person, software system | Everyone, non-technical |
| 2 Container | Deployable or runnable units and data stores inside the system | Web app, API, worker, database, queue, file store | Technical staff |
| 3 Component | Components inside one container | Controllers, services, repositories, adapters | Developers of that container |
| 4 Code | Classes or tables of one component | UML class, ER | Generate from code; draw only when needed |

Supplementary diagrams:

- System landscape: all systems of the organization and their relations. Use when the context crosses several teams.
- Dynamic: a numbered sequence of interactions for one scenario, at context, container, or component level.
- Deployment: containers mapped to deployment nodes (cloud regions, clusters, VMs, devices) per environment.

Rules: a "container" is a runtime unit, not a Docker container. Every element shows name, type, technology (from level 2), and one-sentence responsibility. Every relationship shows intent and, from level 2, protocol.

## Architecture Decision Records

Write an ADR when a decision:

- is hard or costly to reverse (style, persistence, public API, framework, cloud provider);
- changes a quality attribute or a constraint;
- has a credible alternative someone will ask about later;
- crosses a team or a boundary.

Do not write an ADR for a choice the code review covers (a local variable name, a private helper).

### Nygard format

```markdown
# NNNN. <Short decision title, imperative>

Status: Proposed | Accepted | Deprecated | Superseded by NNNN

## Context
<Forces: requirements, constraints, quality goals. Neutral; no decision yet.>

## Decision
<"We will ..." Active voice, one decision.>

## Consequences
<What becomes easier and harder. Positive, negative, and neutral.>
```

### MADR 4 format

```markdown
---
status: proposed | rejected | accepted | deprecated | superseded by ADR-NNNN
date: YYYY-MM-DD
decision-makers: <roles>
consulted: <roles>
informed: <roles>
---

# <Short title of solved problem and solution>

## Context and Problem Statement
## Decision Drivers
* <driver, for example a quality goal or a constraint>
## Considered Options
* <option 1>
* <option 2>
## Decision Outcome
Chosen option: "<option 1>", because <justification>.
### Consequences
* Good, because <...>
* Bad, because <...>
### Confirmation
<How compliance is checked: review, fitness function, test.>
## Pros and Cons of the Options
### <option 1>
* Good, because <...>
* Neutral, because <...>
* Bad, because <...>
## More Information
```

### Y-statement

One sentence for `decision.md`, the ADR index, or a short ADR:

> In the context of <use case or component>, facing <concern>, we decided for <option> and neglected <other options>, to achieve <quality or benefit>, accepting <downside>, because <rationale>.

### Status and lifecycle

| Status | Meaning | Allowed change |
| --- | --- | --- |
| Proposed | Under review in a pull request | Any edit |
| Accepted | In force | Typos and links only |
| Rejected | Considered and refused (MADR) | None |
| Deprecated | No longer applies, nothing replaces it | Status line only |
| Superseded by NNNN | Replaced by a newer ADR | Status line only |

To change an accepted decision: write a new ADR, set its context to the reason for change, link "Supersedes NNNN". In the old ADR change only the status to "Superseded by NNNN". Update the arc42 section 9 index in the same pull request.

## Docs-as-code

- Markdown, Mermaid, and Structurizr DSL live in the repository next to the code they describe.
- Changes go through pull requests. The owners of the affected boundary review. Use CODEOWNERS when the repository has it.
- Each document has front matter: `owner` (team or role), `status`, `last_reviewed`.
- Lint in CI where the repository already does: Markdown lint, link check, `mmdc` render, Structurizr DSL parse.
- Generate, do not draw, what the code already knows (dependency graphs, ER from schema).
- Review the package when an ADR is accepted, a boundary moves, or at least once per quarter.

## Writing style

- ASD-STE100 spirit: short sentences, one instruction or fact per sentence, active voice, present tense, approved terms only.
- Write each section for its reader (arc42 table above). Explain business terms for developers and technical terms for sponsors.
- Lead with the conclusion. Put detail after.
- Use tables for comparisons and lists of elements. Use prose for rationale.
- Every diagram: a title, a legend for shapes, colors, and line styles, and one sentence in the text that says what to look at.
- Name things the same in text, diagrams, code, and the glossary.
- State uncertainty as an open question or a risk, with an owner.
- No marketing words ("seamless", "robust", "best-in-class"). No unmeasured adjectives.

## Publishing details

### Heading mapping (arc42 Markdown to online document)

| Markdown | Google Docs | Confluence | Notion |
| --- | --- | --- | --- |
| Front matter | Provenance note at top, not rendered as YAML | Page properties or info panel | Page properties |
| `# <title>` | Document title | Page title | Page title |
| `## N. <section>` | Heading 1 | Heading 1 | Heading 1 |
| `### N.M <subsection>` | Heading 2 | Heading 2 | Heading 2 |
| `####` | Heading 3 | Heading 3 | Heading 3 |
| Table | Table | Table | Table or database (table is simpler) |
| Mermaid block | Rendered PNG plus link to source file | Mermaid macro if installed, else PNG | Native Mermaid code block, or PNG |
| ADRs | Appendix: Heading 1 "Architecture Decision Records", one Heading 2 per ADR | Child pages, one per ADR | Sub-pages, one per ADR |
| Relative links | Absolute links to the repository | Absolute links | Absolute links |

Provenance note text: "Generated from `architecture/<slug>/arc42.md` at commit `<sha>`. The repository is the source of truth. Edit there, not here."

### Front matter `published:`

```yaml
published:
  - target: google-docs        # google-docs | confluence | notion | lucid | drawio | miro | mermaid-chart
    url: <url returned by the tool>
    commit: <sha published>
    date: YYYY-MM-DD
    sharing: private           # private | named people or group
```

Append an entry; do not delete old ones. When the URL is the same document republished, update `commit` and `date`.

### Per target

- Google Docs: create the document with the Drive or Docs create tool the server lists. If the servers list no create tool, ask the user for an empty document they own and its URL. Write content with `update_doc`. Insert rendered diagrams as images. Verify with `read_doc`. Do not change sharing beyond the owner unless the user names who.
- Google Drive: upload the `.docx` export when the user wants a file, not a live document. Put it in the folder the user names.
- Confluence (Atlassian MCP): list accessible sites and spaces; ask the user which space. Create a page (for example `createConfluencePage`; confirm the name in the tool list) under the parent the user names. Create ADR child pages. Leave page restrictions as the space default unless the user asks otherwise; tell the user what the default is if the tool shows it.
- Notion: search for the parent page the user names. Create the page with the create tool the server lists (for example `notion-create-pages`). Create ADR sub-pages. Do not move the page to a public or shared workspace without the user's request.

### Before every publish

- [ ] User said yes in chat for this target.
- [ ] Secrets scan clean; personal names replaced by roles.
- [ ] Diagrams rendered from the committed source.
- [ ] New document, or the user named the document to replace.
- [ ] Sharing is private or limited to people the user named.
- [ ] URL written back to `published:` and committed.
