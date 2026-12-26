# Error patterns

## Decisions

- Pattern: microservices, event sourcing, or CQRS chosen by default
- Rule: each needs a ranked force and a rejected simpler option in `decision.md`

- Pattern: an agent, a multi-agent design, retrieval, fine-tuning, a feature store, or a scale pattern (shuffle sharding, static stability, hedging) chosen by default
- Rule: each needs a ranked force, the rejected simpler rung with its measured failure, and for a model-backed feature an evaluation set with a threshold (AR-51, AR-52)

## Diagrams

- Pattern: names in diagrams differ from the glossary
- Rule: diagrammer uses only glossary terms from `domain.md`; the reviewer checks it

## Connectors

- Pattern: Google Workspace MCP servers reject sign-in without a registered OAuth client
- Rule: set `GOOGLE_OAUTH_CLIENT_ID` (and `MCP_CLIENT_SECRET`), register redirect `http://localhost:8765/callback`, then `archkit connect google-docs`

## Skills

- Pattern: a new skill attributed patterns to companies with no entry in Sources and restated rules owned by `microservices` and `cybersecurity`
- Rule: check every attribution against Sources and grep the existing skills for each rule before writing it

## Writing

- Pattern: a scripted punctuation change nearly put a semicolon inside record items, which `items()` splits, and turned `EU-US` into a false catalog ID
- Rule: before a bulk text change, list what `archkit` parses (`items`, `key_values`, `CATALOG_ID`), compare `catalog_ids()` before and after, and keep the fixture final check green
