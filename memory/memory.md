# Memory

## Rules learned

- Rule: requirements before style; a style or pattern with no named force is rejected.
- Rule: never publish to Lucid, draw.io, Miro, Google Docs, Confluence, or Notion without the user's explicit yes in chat; create new private documents.
- Rule: the repository package is the source of truth; external documents are copies whose URLs go into `published:` in `arc42.md`.
- Rule: after changing a skill, agent, template, or connector, run `python tools/archkit.py validate` and `python -m unittest discover -s tests`.
- Rule: a skill may write "Published by <organization>" only when that organization's document is in the skill's Sources line; a fact another skill owns is linked, not restated.
- Rule: prose reads like a senior engineer wrote it, technical and plain, with no dash as punctuation (em dash, en dash, spaced hyphen); the full rule and the catalog and record formats are in the Writing section of `AGENTS.md`, and `archkit validate` enforces it.
