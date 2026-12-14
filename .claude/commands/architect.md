---
description: Call the software architect. Pass product requirements as text, a file path, or a Google Doc / Confluence / Notion link; get an architecture package with decision, ADRs, threat model, developer guidelines, C4 diagrams, arc42 doc, and review.
argument-hint: <requirements text | path | doc link> [--slug name] [--autonomous]
---

Run `.agents/skills/architect-workflow/SKILL.md` on these product requirements:

$ARGUMENTS

1. Read `AGENTS.md` and `memory/`. If the input is a link, read it with the matching connector (Google Docs, Drive, Confluence, Notion). If that connector is not connected, ask the user to paste the text or run `python tools/archkit.py connect <name>`.
2. Pick a slug (or use `--slug`). Save the input to a scratch file and run `python tools/archkit.py new <slug> --title "<title>" --requirements <file>`.
3. Run gates 2 to 11 with the subagents `requirements-analyst`, `domain-modeler`, `solution-architect`, `security-architect`, `guidelines-writer`, `diagrammer`, `documentation-writer`, and `architecture-reviewer`, one at a time. Pass each the package path.
4. Ask the user the requirements-analyst's questions once, in one message, unless `--autonomous` was given. Unanswered questions become assumptions.
5. Loop on `changes required` at most three times. Then `python tools/archkit.py check architecture/<slug> --final` must pass.
6. Reply as the skill says, and end by asking whether to publish the diagrams (Lucid, draw.io, Miro) and the document (Google Docs, Confluence, Notion). Publish nothing without a yes.
