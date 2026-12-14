---
description: Write or refresh the developer guidelines of an architecture package - principles, clean code, design patterns, twelve-factor, tests, secure coding, delivery, definition of done, and agent contract, per container and stack.
argument-hint: <package slug or path> [container]
---

Use the `guidelines-writer` subagent with `.agents/skills/developer-guidelines/SKILL.md`.

Input: $ARGUMENTS

1. The package must have an approved or proposed `decision.md`. If not, tell the user to run `/architect` first.
2. Write `guidelines.md`. When a container is named, refresh only its subsection and the sections it changes.
3. Run `python tools/archkit.py check <package>`, then ask whether to send the updated document to the published copy.
