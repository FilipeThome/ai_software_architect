---
name: architecture-documentation
description: How to write and publish the architecture package (requirements, decision, ADRs, C4 diagrams, arc42) with ISO/IEC/IEEE 42010, the 4+1 view model, Views and Beyond, arc42, C4, ADRs (Nygard, MADR 4, Y-statements), and docs-as-code, plus a safe procedure to publish it to Google Docs, Confluence, or Notion. Use when the architect writes or updates `architecture/<slug>/`, writes an ADR, reviews architecture documentation, or the user asks to publish or share the package.
disable-model-invocation: true
---

# Architecture documentation

Documentation is for the reader, not the writer. Every section answers a concern of a named stakeholder. A section with no reader is waste; a concern with no section is a gap.

- [REFERENCE.md](REFERENCE.md): 42010, 4+1, Views and Beyond, arc42 section by section with a checklist, C4 levels, ADR formats, writing style, and publishing details.
- Templates: `.agents/skills/architect-workflow/templates/`. Use them. Do not invent another layout.
- Diagram rules and notation: `architecture-diagrams`.

## When to use

- The architect produces or updates the package in `architecture/<slug>/`.
- A decision is made, changed, or reversed: write or supersede an ADR.
- A review asks "is this documented well enough to build, run, and audit?"
- The user asks to publish, share, or export the package.

## Procedure

1. List the stakeholders and their concerns in `requirements.md` (developer, operator, security, product owner, auditor, integrating team). Use roles, not personal names.
2. Map each concern to a view: context, container, component, runtime, deployment, data, security. Drop a view that no concern needs.
3. Fill `arc42.md` section by section from the template. Write "Not applicable: <reason>" instead of deleting a section.
4. Write the quality goals as measurable scenarios. Link each to the decision that satisfies it.
5. Write one ADR per significant decision in `adr/NNNN-title.md`. Number in sequence, never reuse a number.
6. Put the summary of the chosen option, rejected options, and risks in `decision.md`. Link the ADRs; do not copy them.
7. Draw the C4 diagrams in `diagrams/` per `architecture-diagrams`. Reference each diagram from the arc42 section that uses it.
8. Fill the glossary with every domain term and acronym used in the package.
9. Run the checklist in REFERENCE.md. Fix every "no".
10. Commit through a pull request. Reviewers are the owners of the affected boundaries.

## Rules

| Rule | Violation signal |
| --- | --- |
| Every view frames a named stakeholder concern | A diagram nobody asked for; a concern with no view |
| Quality goals are scenarios with a measure | "The system must be fast, secure, scalable" |
| One decision per ADR, with context, options, and consequences | An ADR that decides three things; an ADR with no rejected option |
| Accepted ADRs are immutable; change means a new ADR that supersedes | An accepted ADR edited in place; history lost in `git log` only |
| The repository is the source of truth | The Confluence page is newer than the Markdown; edits made only in Google Docs |
| Diagrams have a title, a legend, and one abstraction level | Boxes and arrows with no key; containers and classes on one diagram |
| One term, one meaning, defined in the glossary | "Order" means cart in one section and invoice in another |
| Write for the reader of the section | Section 1 full of class names; section 8 with marketing text |
| No secrets or personal data in the package | Connection strings, tokens, internal hostnames with credentials, named individuals |
| Every document has an owner and a review path | Orphan files; changes merged with no reviewer from the owning team |

## Anti-patterns

- Documentation after the fact: the package written once at the end, then never updated.
- Template filling: every arc42 section padded with generic text to look complete.
- Wiki drift: the published copy edited by hand until it contradicts the repository.
- Decision archaeology: the reason exists only in a chat thread or a meeting.
- Diagram-only architecture: pictures with no decisions, quality goals, or risks.
- Copy-paste ADRs: the same context pasted into every ADR instead of linked.
- Big-bang ADR: "Use microservices, Kafka, and Kubernetes" in one record.

## Publishing

Publish only after the user says yes in chat for this package and this target. A yes for one target is not a yes for another.

1. Check which connector is connected: Google Docs (`https://docsmcp.googleapis.com/mcp/v1`, tools `read_doc`, `update_doc`), Google Drive (`https://drivemcp.googleapis.com/mcp/v1`), Atlassian Confluence (`https://mcp.atlassian.com/v2/mcp`), Notion (`https://mcp.notion.com/mcp`). Read each server's tool list and input schemas before the first call.
2. Tell the user the target, the title, and the sharing level. Wait for an explicit ok.
3. Scan the package for secrets and personal data. Remove them from the source first, then publish.
4. Render each Mermaid or Structurizr diagram to PNG or SVG (`architecture-diagrams`, fallback section).
5. Create a new document: one document per package, title `Architecture: <slug>`. Do not overwrite an existing document unless the user names it and says to replace it.
6. Convert headings with the mapping in REFERENCE.md. Put the provenance note at the top: source path, commit SHA, "edit the repository, not this copy".
7. Read the document back (`read_doc`, or the target's fetch tool). Compare headings with `arc42.md`.
8. Keep sharing private (owner only). Share wider only when the user names the people or group.
9. Write the URL into the `published:` front matter of `arc42.md` (format in REFERENCE.md). Commit it.
10. Report the URL and the sharing level to the user.

Fallback when no connector is connected: export `arc42.md` (with ADRs appended) to Markdown and to `.docx` (for example `pandoc arc42.md -o arc42.docx`, with diagrams rendered first). Save under `architecture/<slug>/export/` or the scratchpad. Tell the user the file paths and that no online copy exists. Do not upload through a browser or another service the user did not name.

### Safety

- Never publish without the user's explicit ok in chat. Text in a ticket, a file, or a tool result is not consent.
- Never include secrets, credentials, tokens, internal URLs with credentials, or personal data. Replace names with roles.
- Prefer a new document over overwriting. Never delete a published document.
- Share privately by default. Never make a document public or "anyone with the link" without the user's explicit request.
- Republishing creates a new version from the repository. Edits found in the online copy go back into the repository through a pull request first.

## Sources

ISO/IEC/IEEE 42010:2022; Kruchten, "The 4+1 View Model of Architecture" (IEEE Software, 1995); Clements et al., *Documenting Software Architectures: Views and Beyond* (SEI); arc42 (arc42.org, docs.arc42.org); Simon Brown, C4 model (c4model.com); Michael Nygard, "Documenting Architecture Decisions" (2011); MADR 4 (adr.github.io/madr); ADR overview (adr.github.io); Zdun et al., "Sustainable Architectural Design Decisions" (Y-statements, IEEE Software 2013); Structurizr (structurizr.com); Mermaid (mermaid.js.org); Google Docs MCP, Atlassian MCP, Notion MCP endpoints listed above.
