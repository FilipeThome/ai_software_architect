# Developer guidelines: Link shortener

## Containers

| Container | Stack | Stack skill | Internal structure |
| --- | --- | --- | --- |
| Links API | Kotlin, Spring Boot | `kotlin-spring` | Hexagonal: domain, application, adapters |

## Principles

| ID | Applies to | Reason (force, ASR, or risk) |
| --- | --- | --- |
| ARC-DEP | Links API | Keep the domain testable without Spring (simplicity) |
| DES-SRP | Links API | Redirect and creation change for different reasons |

## Patterns

| Pattern | Catalog | Where | Force it answers |
| --- | --- | --- | --- |
| Cache-aside | architecture-patterns | Redirect adapter | QA-1 latency |

Do not add without a new force: message broker, CQRS.

## Clean code

Detekt default rules; ktlint formatting.

## Twelve-factor

| Factor | Rule for this project |
| --- | --- |
| TF-03 Config | Environment variables only, read in one config module |

## Testing

TST-PYRAMID: domain unit tests without Spring; one slice test per adapter.

## Security

SEC-LP: the database user has no DDL rights. Deny-list check on create (T-1).

## Compliance in code

IP addresses truncated before storage.

## Delivery

COL-SMALL: small pull requests to trunk.

## Definition of done

- Tests green; p99 load test under 50 ms

## Review checklist

- ARC-DEP holds: domain imports no Spring type

## Agent contract

Copy `stacks/kotlin/AGENTS.template.md` to the application root as `AGENTS.md`.
