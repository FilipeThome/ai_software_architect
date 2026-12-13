---
description: Draw or update high-level architecture diagrams (C4, sequence, deployment, data flow) as Mermaid and Structurizr, and optionally push them to Lucidchart, draw.io, or Miro.
argument-hint: <package slug or path, or a system description> [lucid|drawio|miro]
---

Use the `diagrammer` subagent with `.agents/skills/architecture-diagrams/SKILL.md`.

Input: $ARGUMENTS

1. With a package: read `decision.md` and `domain.md`, then update `diagrams/`. Without one: draw from the description into `architecture/<slug>/diagrams/` after scaffolding with `python tools/archkit.py new`.
2. If a tool was named, confirm with the user before creating the external document. Create a new private document, then record its URL in `decision.md` `Diagrams:`.
3. If the tool is not connected, print `python tools/archkit.py connect <tool>` and stop that step.
