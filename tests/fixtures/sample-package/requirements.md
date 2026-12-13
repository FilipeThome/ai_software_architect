# Requirements: Link shortener

## Business goals

| ID | Goal | Measure of success |
| --- | --- | --- |
| G-1 | Shareable short links | 1,000 links per day |

## Functional scope

| ID | Use case | Actor | Notes |
| --- | --- | --- | --- |
| UC-1 | Create short link | Owner | |
| UC-2 | Redirect | Visitor | |

## Quality-attribute scenarios

| ID | Attribute | Source | Stimulus | Artifact | Environment | Response | Measure |
| --- | --- | --- | --- | --- | --- | --- | --- |
| QA-1 | Performance | Visitor | Opens short link | Redirect API | Peak, 200 rps | Redirect | p99 under 50 ms |

## Constraints

| ID | Type | Constraint |
| --- | --- | --- |
| C-1 | Team | One team of three |

## Assumptions

| ID | Assumption | Would change |
| --- | --- | --- |
| A-1 | Single region is enough | Deployment |

## Architecturally significant requirements

- QA-1, C-1
