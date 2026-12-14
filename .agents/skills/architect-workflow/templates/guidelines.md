# Developer guidelines: {{title}}

Package: `{{slug}}` · Owner: guidelines-writer · Procedure: `.agents/skills/developer-guidelines/SKILL.md`

How to build the architecture in [decision.md](decision.md) so it stays true. Every guideline cites a catalog ID or a named pattern and the reason. IDs resolve in `.agents/skills/` of ai_software_architect.

## Containers

| Container | Stack | Stack skill | Internal structure |
| --- | --- | --- | --- |
| TODO(architect) | | | |

## Principles

| ID | Applies to | Reason (force, ASR, or risk) |
| --- | --- | --- |
| TODO(architect) | | |

## Patterns

| Pattern | Catalog | Where | Force it answers |
| --- | --- | --- | --- |
| TODO(architect) | | | |

Do not add without a new force: TODO(architect)

## Clean code

TODO(architect): `CC-` rules, thresholds with the tool that checks them, formatter and linter per stack, `SM-` smells that block a review.

## Twelve-factor

| Factor | Rule for this project |
| --- | --- |
| TODO(architect) | |

## Testing

TODO(architect): portfolio per container, `TST-` IDs, the boundary of each test type, tools, and what runs in the pipeline.

## Security

TODO(architect): ASVS level per container, `SCD-` controls, and one line per threat from [threat-model.md](threat-model.md) whose control lives in code.

## Compliance in code

TODO(architect): code-level controls from `decision.md` `Compliance:`, or none with the reason.

## Delivery

TODO(architect): branching, commits, versioning, pipeline stages, deployment strategy, observability, with `DEL-` IDs.

## Per container

### TODO(architect) container name

Only what differs from the shared sections above.

## Definition of done

- TODO(architect)

## Review checklist

- TODO(architect): checks a reviewer runs, each citing an ID

## Agent contract

TODO(architect): copy `stacks/<stack>/AGENTS.template.md` to the application root as `AGENTS.md`, then append these project rules:

```text
TODO(architect)
```
