---
description: Write one Architecture Decision Record (MADR) in an architecture package for a decision the user describes.
argument-hint: <package slug or path> <decision to record>
---

Read `.agents/skills/architecture-documentation/SKILL.md` (ADR section) and `.agents/skills/architecture-patterns/SKILL.md`.

Input: $ARGUMENTS

1. Run `python tools/archkit.py adr <package> "<short title>"` to create the next numbered ADR.
2. Fill it: context with requirement IDs and forces, at least two options with pros and cons, the decision, and consequences with a fitness function.
3. If it supersedes an ADR, set the old one to `Status: superseded by NNNN` and change nothing else in it.
4. Add the file to `ADRs:` in `decision.md`. Run `python tools/archkit.py check <package>`.
