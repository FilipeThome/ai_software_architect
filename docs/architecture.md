# Architecture

Status: accepted for ai_software_architect.

This repository is an architecture practice for AI agents. It is not an application, and it holds no architecture package except the test fixture.

## Decisions

1. `AGENTS.md` is the only full contract. `CLAUDE.md`, `.github/copilot-instructions.md`, `.cursor/rules/architect.mdc`, and `.gemini/settings.json` route to it.
2. The architect is a pipeline of single-purpose gates (requirements, domain, decision, threat model, diagrams, document, review), not one large prompt. Each gate owns one file of the package, so a review finding goes back to exactly one owner. Rejected: one "architect" agent that writes everything, because no independent review is possible and a fix rewrites unrelated sections.
3. The output is a package of Markdown, Mermaid, and Structurizr files in the user's repository. Diagrams-as-code and docs-as-code keep the design reviewable in pull requests. External tools receive copies. Rejected: Lucid or Google Docs as the source of truth, because they cannot be diffed or checked in CI.
4. Knowledge lives in Agent Skills under `.agents/skills/`, one topic per skill, with long catalogs in sibling reference files read on demand. Five skills (`architecture-patterns`, `design-patterns`, `twelve-factor`, `engineering-principles`, `cybersecurity`) are copied from `ai_autonomous_development`, so both repositories cite the same IDs.
5. Tooling is one Python standard-library script, `tools/archkit.py`. Rejected: PowerShell and Bash twins as in `ai_autonomous_development`, because two implementations of the same checks drift; Python runs on every host and CI runner.
6. `archkit check` turns the definition of done into code: required files, no `TODO(architect)` placeholder, the decision lines, at most three forces, ADR numbering and sections, Mermaid diagram types, quality-attribute scenarios, open critical or high threats, and the review verdict.
7. MCP connectors are listed once in `mcp/connectors.json`. Context7, draw.io (local, diagram data stays in the URL fragment), and Lucid (OAuth) are on by default in `.mcp.json`, `.cursor/mcp.json`, and `.vscode/mcp.json`; `archkit validate` fails when those drift from the list. Google Workspace, Miro, Atlassian, and Notion need an account or an OAuth client, so they are added per user with `archkit connect`. Versions of stdio servers are pinned.
8. Publishing is a separate, user-approved step. Connectors create new private documents and never receive secrets or personal data.
9. Hosts: Claude Code gets subagents and slash commands. Other hosts run the same skill sequentially in one session.

## Standards this follows

- [AGENTS.md](https://agents.md/) and [Agent Skills](https://agentskills.io/specification)
- [arc42](https://arc42.org/), [C4 model](https://c4model.com/), ISO/IEC/IEEE 42010, [ADR](https://adr.github.io/) in MADR format
- Model Context Protocol connectors: Lucid, draw.io, Miro, Google Workspace, Atlassian, Notion
