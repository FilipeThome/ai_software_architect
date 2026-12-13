---
description: Independent architecture review of an existing package, design document, or repository, with ATAM-style trade-offs and the review checklist.
argument-hint: <package slug or path | design doc link | repository path>
---

Use the `architecture-reviewer` subagent with `.agents/skills/architecture-evaluation/SKILL.md`.

Input: $ARGUMENTS

- For a package, review it and write `review.md`.
- For a design document or a repository, scaffold a package with `python tools/archkit.py new`, record what exists in `requirements.source.md`, and write the review there. Do not change the reviewed system.
- Reply with the verdict, the high findings, and the gate that owns each.
