---
description: Publish an architecture package — the arc42 document to Google Docs, Confluence, or Notion, and the diagrams to Lucidchart, draw.io, or Miro — after the user confirms.
argument-hint: <package slug or path> <google-docs|atlassian|notion> [lucid|drawio|miro]
---

Follow "Publish" in `.agents/skills/architect-workflow/SKILL.md`, `.agents/skills/architecture-documentation/SKILL.md` (Publishing), and `.agents/skills/architecture-diagrams/SKILL.md` (Connectors).

Input: $ARGUMENTS

1. Run `python tools/archkit.py check <package> --final`. Do not publish a package that fails.
2. Name the targets and what will be created, then wait for the user's yes.
3. Remove secrets and personal data. Create new private documents. Never share with other people unless the user names them.
4. Write every URL into `published:` in `arc42.md` and report them.
