---
title: "{{title}}"
package: "{{slug}}"
date: "{{date}}"
published: []
---

# {{title}}: architecture documentation

Template: arc42. Owner: documentation-writer. The repository is the source of truth; external copies are listed in `published`.

## 1. Introduction and goals

TODO(architect): summary, top goals from [requirements.md](requirements.md), top three quality goals, stakeholders.

## 2. Constraints

TODO(architect): link the `C-` items in [requirements.md](requirements.md).

## 3. Context and scope

TODO(architect): business and technical context. Diagram: [diagrams/context.mmd](diagrams/context.mmd).

## 4. Solution strategy

TODO(architect): style, decomposition, key technology, and how they meet the quality goals. Source: [decision.md](decision.md).

## 5. Building block view

TODO(architect): containers and their responsibilities. Diagram: [diagrams/container.mmd](diagrams/container.mmd).

## 6. Runtime view

TODO(architect): the most important scenarios as sequence or dynamic diagrams.

## 7. Deployment view

TODO(architect): environments, infrastructure, and the mapping of containers to it.

## 8. Crosscutting concepts

TODO(architect): domain model ([domain.md](domain.md)), security ([threat-model.md](threat-model.md)), persistence, observability, error handling, configuration. Developer guidelines: [guidelines.md](guidelines.md).

## 9. Architecture decisions

TODO(architect): list the ADRs in [adr/](adr/) with one line each.

## 10. Quality requirements

TODO(architect): quality tree and the `QA-` scenarios with their fitness functions.

## 11. Risks and technical debt

TODO(architect): from [decision.md](decision.md) and [review.md](review.md).

## 12. Glossary

See [domain.md](domain.md#glossary).
