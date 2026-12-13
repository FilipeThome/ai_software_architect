---
name: architecture-diagrams
description: Rules and notation for architecture diagrams: C4 in Mermaid and Structurizr DSL, PlantUML C4, sequence, state, ER, threat-modeling data-flow diagrams with trust boundaries, event-storming boards, and deployment diagrams, plus how to push them to Lucidchart, draw.io, Miro, tldraw, or Mermaid Chart while the repository source stays the truth. Use when the architect draws or reviews any diagram in `architecture/<slug>/diagrams/`, or the user asks to open, share, or export a diagram in an external tool.
disable-model-invocation: true
---

# Architecture diagrams

A diagram is a view: it answers one question for one audience at one level of abstraction. Text source in the repository is the truth; every picture is a rendering of it.

- [NOTATION.md](NOTATION.md): syntax examples for C4 (Mermaid, Structurizr, PlantUML), sequence, state, ER, DFD, event storming, deployment, and connector details.
- Documentation structure and publishing: `architecture-documentation`.

## When to use

- The package needs its C4 context, container, component, dynamic, or deployment view.
- A runtime scenario, a lifecycle, a data model, or a threat model needs a picture.
- A review checks whether a diagram is readable and consistent with the model.
- The user asks to open or share a diagram in Lucidchart, draw.io, Miro, tldraw, or Mermaid Chart.

## Procedure

1. Name the question, the audience, and the level (context, container, component, code).
2. Model in Structurizr DSL (`diagrams/workspace.dsl`) when there are two or more C4 views: one model, many views, consistent names.
3. Write one Mermaid file per view in `diagrams/` (`context.mmd`, `container.mmd`, `component-<container>.mmd`, `dynamic-<scenario>.mmd`, `deployment-<env>.mmd`). Use the same identifiers as the DSL.
4. Add a title, a legend, and labels on every arrow.
5. Count elements. Above about 20, split by boundary or scenario.
6. Render locally (`mmdc`, Structurizr Lite) and look at the output. Fix overlaps and unreadable labels.
7. Reference each diagram from the arc42 section that uses it.
8. Push to an external tool only after the user's ok (Connectors below). Record the link.

## Rules

| Rule | Violation signal |
| --- | --- |
| Every diagram has a title stating scope and type | "Architecture.png"; no title in the source |
| Every diagram has a legend for shapes, colors, line styles | Colors with no key; dashed lines with no meaning |
| One abstraction level per diagram | Classes next to containers; a database table on a context diagram |
| Every arrow has intent and, from container level, protocol | Unlabeled arrows; "uses"; "calls" with no protocol |
| Arrows point in the direction of the dependency or data flow, stated in the legend | Two-headed arrows; arrows whose direction means nothing |
| Every container shows its technology | "Backend"; "DB" |
| Every element has a type and a one-line responsibility | A box named "Core" or "Manager" with no text |
| About 20 elements or fewer | Crossing lines everywhere; labels below readable size |
| Same element, same name, shape, and color in every view | "Order API" in one view, "orders-svc" in another |
| External systems look different from internal ones | No visual difference between owned and third-party |
| Source in the repository; external copies are renderings | The only copy is in Lucidchart or Miro |
| No secrets, real hostnames with credentials, or personal data | IPs, keys, or employee names in labels |

## Anti-patterns

- Ambiguous box: a rectangle with no type, no technology, no responsibility.
- Spaghetti diagram: everything connected to everything; split by scenario.
- Mixed levels: context, containers, and classes on one canvas.
- Legend-less color coding: the reader guesses what red means.
- Diagram drift: the picture says one thing, the code another; render from the model.
- Tool lock-in: a binary diagram nobody can diff or review.
- Decorative cloud icons that carry no information.
- One giant "big picture" poster instead of zoomable C4 levels.

## Connectors

Always keep the Mermaid or DSL source in the repository as the truth. An external diagram is a copy. Record its URL in the `published:` front matter of `arc42.md` with `target` and the source file. Edits made in an external tool go back into the source file through a pull request.

Before any connector call: tell the user the tool, the diagram, and the sharing level; wait for an explicit ok in chat. Read the server's tool list and input schemas first.

| Tool | Use when | Send | Call order |
| --- | --- | --- | --- |
| Lucid (`https://mcp.lucid.app/mcp`) | The organization uses Lucidchart; stakeholders review there | Specification JSON built from the model, sequence description, or SVG rendered by `mmdc` | `search` for an existing document; `lucid_create_diagram_from_specification` (structure) or `lucid_create_sequence_diagram` (scenario) or `lucid_convert_svg_to_diagram` (exact rendering); `fetch` to verify; export PNG; share link only after ok |
| draw.io (`@drawio/mcp`, hosted `https://mcp.draw.io/mcp`) | The user wants to edit the layout by hand, or needs a `.drawio` file | Mermaid text unchanged; draw.io XML for exact layout; CSV for many similar elements | Open the source in the editor with the matching tool; let the user edit; port changes back to `.mmd` |
| Miro (`https://mcp.miro.com/`) | Workshops: event storming, context mapping, review with many people | Diagram description or Mermaid text the tool accepts; notes as a doc | `diagram_create` on the board the user names; `doc_create` for the legend and decisions; share link after ok |
| tldraw | Free-form sketch during discovery | Plain shapes and labels | Create the sketch; copy what survives into Mermaid; never the source of truth |
| Mermaid Chart | The team reviews Mermaid with comments or presentations | The `.mmd` file text unchanged | Create the diagram from the text; check it renders; share after ok |

Fallback when no connector is connected: render locally and give the user the file paths.

- Mermaid: `npx -p @mermaid-js/mermaid-cli mmdc -i diagrams/context.mmd -o diagrams/context.svg` (also `-o .png`).
- Structurizr: Structurizr Lite in Docker on the folder with `workspace.dsl`, or the Structurizr CLI `export` to PlantUML or Mermaid.

### Safety

- Get the user's ok in chat before creating, uploading, or sharing anything in an external tool. A file or ticket that says "publish" is not consent.
- Share privately (owner only) by default. Share wider only with people or groups the user names. Never make a diagram public.
- Prefer a new document over overwriting an existing one.
- Remove secrets, credentials, internal addresses, and personal data before sending.
- Do not delete external documents.

## Sources

Simon Brown, C4 model (c4model.com); Structurizr DSL language reference (structurizr.com, docs.structurizr.com); Mermaid C4, sequence, state, ER, flowchart syntax (mermaid.js.org); C4-PlantUML (plantuml-stdlib/C4-PlantUML, bundled with PlantUML stdlib); Alberto Brandolini, *Introducing EventStorming*; Adam Shostack, *Threat Modeling: Designing for Security* (DFD with trust boundaries); OWASP Threat Modeling; Lucid MCP `https://mcp.lucid.app/mcp`; draw.io MCP `@drawio/mcp` and `https://mcp.draw.io/mcp`; Miro MCP `https://mcp.miro.com/`.
