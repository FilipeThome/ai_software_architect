# Cache

Stable facts that save a repository scan.

- Entry point: `.agents/skills/architect-workflow/SKILL.md`; templates in its `templates/`.
- Tool: `tools/archkit.py` (new, adr, check, connect, validate); tests in `tests/test_archkit.py`; fixture in `tests/fixtures/sample-package/`.
- Catalog IDs: `archkit.catalog_ids()` reads every bold, heading, or first-cell `ABC-XYZ` ID under `.agents/skills/`; `guidelines.md` may cite only those.
- Connector list: `mcp/connectors.json`; defaults mirrored in `.mcp.json`, `.cursor/mcp.json`, `.vscode/mcp.json`.
