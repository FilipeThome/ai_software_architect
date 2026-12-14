---
name: testing-strategy
description: Test strategy for each container of an architecture - portfolio models (Cohn's test pyramid, Dodds' testing trophy, Spotify's honeycomb, Google's small/medium/large sizes), a procedure that picks test types from quality attributes and risk, the test-first workflow (Beck's red-green-refactor, Uncle Bob's Three Laws of TDD, outside-in London vs classicist Chicago/Detroit TDD, Feathers' characterization tests), test types from unit to contract, performance, security, chaos, canary, and synthetic monitoring, techniques (property-based, mutation, approval, golden files, builders, Testcontainers), Meszaros test doubles, BDD and Specification by Example, coverage guidance, flaky-test quarantine, test data privacy, and per-stack tools for Kotlin, Java, TypeScript/React, Python, Go, and Rust, with TST- IDs. Use when the architect writes the testing lines of guidelines.md, sets a test portfolio for a container, maps quality-attribute scenarios to tests, or reviews a test suite.
disable-model-invocation: true
---

# Testing strategy

A test strategy is part of the architecture. It decides which risks each container proves before release and which it watches in production.

- [PRACTICES.md](PRACTICES.md): every `TST-` entry, the model chooser, the quality-attribute to test type map, pipeline placement, the double chooser, the review checklist, and the per-stack tool tables.
- Base rules stay in [PRINCIPLES.md](../engineering-principles/PRINCIPLES.md#testing): TST-PYRAMID, TST-FIRST, TST-AAA, TST-BEHAV, TST-BEYONCE, TST-DOUBLES, TST-DET. Cite them; do not redefine them.
- Contract testing between services: [microservices PATTERNS.md](../microservices/PATTERNS.md#contract-tests).
- Architecture rules as tests: [fitness functions](../architecture-evaluation/METHODS.md#fitness-functions).

## When to use

- The architect writes `guidelines.md` for an architecture package and needs the testing lines per container.
- A quality-attribute scenario needs a test that proves its response measure.
- A new container, a new integration, or a new trust boundary appears.
- A suite is slow, flaky, or shaped like an ice-cream cone.
- Legacy code must change and has no tests.

## Procedure: pick a portfolio per container

1. List the containers from the C4 container view. Do one pass per container.
2. Find where the risk is: domain rules, UI interaction, own I/O, interfaces to other teams, or runtime behavior under load and failure.
3. Pick the model with the chooser in [PRACTICES.md](PRACTICES.md#choose-the-model): TST-PYRAMID, TST-TROPHY, or TST-HONEYCOMB. Add TST-SIZES limits when CI time or flakiness matters.
4. For each `QA-nn` of the container, pick the test type from the [attribute map](PRACTICES.md#quality-attribute-to-test-type). Write the response measure into the test as its pass threshold.
5. For each interface the container exposes or consumes across a team boundary, require TST-CONTRACT.
6. For each adapter, require TST-INTEG against the real technology with TST-CONTAINERS.
7. For each trust boundary, require TST-SEC; add TST-FUZZ for parsers of untrusted input.
8. Choose the TDD school per module: TST-OUTSIDEIN for application services and ports, TST-CLASSIC for domain logic.
9. Place each test type in a pipeline stage with the [placement table](PRACTICES.md#pipeline-placement).
10. Pick tools from the [per-stack table](PRACTICES.md#10-per-stack-tools). Prefer what the team already runs (ARC-BORING).
11. Set gates: TST-DIFFCOV on changed lines, TST-MUT on domain modules, TST-FLAKY quarantine policy. No project-wide coverage number as a gate (TST-COV).
12. Write the lines in `guidelines.md` (format below).

## Test-first workflow for developers

1. **Red**: write one small test for the next behavior. Run it. See it fail for the expected reason (TST-TDD).
2. **Green**: write the least code that passes it. Obey the Three Laws (TST-3LAWS).
3. **Refactor**: remove duplication and improve names with all tests green. Commit refactoring apart from behavior (COL-SEPARATE).
4. Repeat. Each cycle takes minutes, not hours.

Choose the direction:

| Module | School | First test |
| --- | --- | --- |
| Use case, application service, controller | Outside-in, London, mockist (TST-OUTSIDEIN) | Acceptance test at the edge (TST-ATDD), then mock the roles it needs |
| Aggregate, policy, calculation, parser | Classicist, Chicago, Detroit (TST-CLASSIC) | State-based test of the smallest rule |
| Legacy code with no tests | Characterization first (TST-CHAR) | Test that pins current output at a seam |

Write characterization tests before every change to untested code, before a refactor of code you do not understand (COL-CHESTERTON), and before a library or framework upgrade.

## Rules

| Rule | Violation signal |
| --- | --- |
| Each container has one named portfolio model | `guidelines.md` with no `Testing:` line for a container |
| Each `QA-nn` maps to a test or a fitness function | A latency or availability measure with no test that checks it |
| Interfaces between teams use contracts, not shared end-to-end suites | A cross-team change caught only in staging |
| Each adapter is tested against the real technology | An in-memory database standing in for the production engine |
| Tests fail first, then pass | A new test that never ran red |
| Doubles replace only what the team owns or cannot run | Mocks of SDK clients, ORM sessions, or value objects |
| Coverage is read, not targeted | A coverage gate with no review of uncovered code |
| Flaky tests are quarantined with an owner and a deadline | Retries in the gating suite; `@Disabled` with no ticket |
| Test data is synthetic | Production personal data in a fixture or a test database |

## Anti-patterns

- **Ice-cream cone**: many end-to-end and manual tests, few integration or unit tests. Slow feedback and flaky gates. Fix: push each check down to the smallest test that proves it.
- **Testing implementation details**: tests on private methods, internal state, call order, or CSS classes. Every refactor breaks them. Fix: TST-BEHAV.
- **Mocking what you don't own**: mocks of third-party APIs that encode a guess of their behavior. Fix: TST-OWN, a port, a fake, and an adapter integration test.
- **Flaky tests ignored**: red builds re-run until green; teams stop trusting the suite. Fix: TST-FLAKY.
- **Coverage as a target**: a percentage gate turns into tests without assertions. When a measure becomes a target, it ceases to be a good measure (Goodhart's law, in Marilyn Strathern's wording). Fix: TST-COV, TST-DIFFCOV, TST-MUT.
- **Integrated test suites across teams**: one environment, every service, nobody owns the failures. Fix: TST-CONTRACT plus a few TST-E2E journeys.
- **Gherkin as UI script**: steps that click and type. Fix: TST-BDD in domain language.

## Use in guidelines.md

Write one block per container. Cite IDs; do not paste rules.

```text
Testing (<container>): <TST-PYRAMID | TST-TROPHY | TST-HONEYCOMB> ; sizes TST-SIZES ; base TST-FIRST TST-AAA TST-BEHAV TST-DET TST-BEYONCE
Workflow: TST-TDD TST-3LAWS ; <TST-OUTSIDEIN for application layer> ; <TST-CLASSIC for domain> ; TST-CHAR before legacy changes
Types: TST-UNIT TST-INTEG TST-CONTRACT <TST-COMPONENT | TST-API | TST-UI | TST-A11Y | TST-VISUAL | TST-E2E>
Scenarios: <QA-nn> — <TST-PERF | TST-CHAOS | TST-SEC | ...> — threshold <response measure> — stage <PR | nightly | release | production>
Doubles: TST-DOUBLES TST-OWN ; fakes for <ports>
Techniques: <TST-PROP for invariants> ; <TST-MUT on domain> ; <TST-SNAP | TST-GOLDEN> ; TST-PARAM ; TST-BUILDER ; TST-CONTAINERS
Gates: TST-DIFFCOV ; TST-COV (no project-wide gate) ; TST-FLAKY quarantine <owner, expiry>
Data: TST-DATA TST-DATAOWN TST-SECRETS
Tools: unit <..> ; doubles <..> ; property <..> ; mutation <..> ; contract <..> ; containers <..> ; e2e <..> ; perf <..>
Production: <TST-CANARY> ; <TST-SYNTH> ; <TST-CHAOS>
```

Example for a Kotlin order service:

```text
Testing (order-service): TST-HONEYCOMB ; sizes TST-SIZES ; base TST-FIRST TST-AAA TST-BEHAV TST-DET TST-BEYONCE
Workflow: TST-TDD TST-3LAWS ; TST-OUTSIDEIN for use cases ; TST-CLASSIC for pricing domain
Types: TST-UNIT TST-COMPONENT TST-INTEG TST-CONTRACT TST-API
Scenarios: QA-03 — TST-PERF load — p99 < 300 ms at 200 req/s — nightly
Tools: unit JUnit 6 + Kotest ; doubles MockK ; property Kotest ; mutation PIT + Arcmutate ; contract Pact JVM ; containers Testcontainers ; perf k6
```

## Sources

See [PRACTICES.md](PRACTICES.md#sources). Main works: Kent Beck, *Test-Driven Development: By Example* (2002); Robert C. Martin, "The Cycles of TDD" (2014); Steve Freeman and Nat Pryce, *Growing Object-Oriented Software, Guided by Tests* (2009); Michael Feathers, *Working Effectively with Legacy Code* (2004); Gerard Meszaros, *xUnit Test Patterns* (2007); Mike Cohn, *Succeeding with Agile* (2009); *Software Engineering at Google* (2020), ch. 11; Google Testing Blog, "Code Coverage Best Practices" (2020) and "Flaky Tests at Google and How We Mitigate Them" (2016); Kent C. Dodds, "The Testing Trophy and Testing Classifications"; Spotify Engineering, "Testing of Microservices" (2018); Principles of Chaos Engineering (principlesofchaos.org); Gojko Adzic, *Specification by Example* (2011); Marilyn Strathern, "'Improving ratings': audit in the British University system" (*European Review*, 1997).
