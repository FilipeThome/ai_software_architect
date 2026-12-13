# Error patterns

## Decisions

- Pattern: microservices, event sourcing, or CQRS chosen by default
- Rule: each needs a ranked force and a rejected simpler option in `decision.md`

## Diagrams

- Pattern: names in diagrams differ from the glossary
- Rule: diagrammer uses only glossary terms from `domain.md`; the reviewer checks it

## Connectors

- Pattern: Google Workspace MCP servers reject sign-in without a registered OAuth client
- Rule: set `GOOGLE_OAUTH_CLIENT_ID` (and `MCP_CLIENT_SECRET`), register redirect `http://localhost:8765/callback`, then `archkit connect google-docs`
