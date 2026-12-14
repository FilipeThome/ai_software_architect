# Clean-code practices catalog

Each entry: **ID — name**: the rule. *Apply:* what to do. *Violation:* the signal a reviewer cites. IDs use the prefix `CC-`. Principles that already have an ID in [PRINCIPLES.md](../engineering-principles/PRINCIPLES.md) (`DES-`, `ARC-`, `TST-`, `COL-`) are linked, not repeated. Smells (`SM-`) and refactorings (`RF-`) are in [SMELLS_REFACTORING.md](SMELLS_REFACTORING.md).

## Clean Code (Martin)

Chapter order of *Clean Code* (1st edition, 2008). The 2nd edition (2025) keeps these rules and adds more languages.

### Meaningful names (ch. 2)

- **CC-NAME-INTENT — Reveal intent**: a name says why it exists, what it does, and how to use it. *Violation:* `d`, `data2`, `flag`, `tmpList`; a name that needs a comment.
- **CC-NAME-DISTINCT — Make meaningful distinctions**: two names differ in meaning, not in spelling or noise words. *Violation:* `ProductInfo` and `ProductData`; `a1`, `a2`; `theOrder` beside `order`.
- **CC-NAME-SEARCH — Pronounceable and searchable**: a reader can say the name and grep it. *Violation:* `genymdhms`; a single-letter name or bare literal outside a short loop.
- **CC-NAME-ENCODE — No encodings**: no type or scope prefixes. *Violation:* Hungarian notation, `m_` members, `IService` where the stack style does not use `I`.
- **CC-NAME-PART — Parts of speech**: types are nouns, functions are verbs, booleans read as predicates (`isActive`, `hasAccess`). *Violation:* class `Process`, function `data()`.
- **CC-NAME-ONE — One word per concept**: one term per idea across the codebase, taken from the domain glossary (`domain-driven-design`). *Violation:* `fetch`, `get`, and `retrieve` for the same operation.
- **CC-NAME-SCOPE — Length follows scope**: short names for tiny scopes, descriptive names for wide scopes. *Violation:* `i` as a field; `indexOfCurrentCustomerInLoop` in a two-line lambda.

### Functions (ch. 3)

- **CC-FN-SMALL — Small**: a function fits in a screen and reads top to bottom. Thresholds are in [Metrics](#measurable-thresholds). *Violation:* scrolling to see one function.
- **CC-FN-ONE — Do one thing**: you cannot extract another function with a name that is not a restatement. *Violation:* sections separated by blank lines or comments inside one function.
- **CC-FN-LEVEL — One level of abstraction (stepdown rule)**: statements in a function sit at one level; each function leads to the next level below. *Violation:* a policy call next to string parsing.
- **CC-FN-ARGS — Few arguments**: zero is best, one or two are good, three need a reason, more need a parameter object (RF-PARAMOBJ). *Violation:* five positional parameters of the same type.
- **CC-FN-FLAG — No flag arguments**: a boolean argument means the function does two things. *Apply:* split it (RF-FLAG). *Violation:* `render(true)`.
- **CC-FN-OUT — No output arguments**: return a value or change the receiver. *Violation:* a parameter the function fills in.
- **CC-FN-SIDE — No hidden side effects**: the name states every effect. Pair with DES-CQS and DES-POLA. *Violation:* `checkPassword` that also starts a session.
- **CC-FN-SWITCH — One switch per type decision**: a `switch`/`when` on a type lives once, behind a factory or a sealed type. *Violation:* the same type switch in several functions (SM-SWITCH).

### Comments (ch. 4)

- **CC-CMT-WHY — Explain why, not what**: a comment records intent, a constraint, or a consequence the code cannot show. *Apply:* first try a better name or an extracted function. *Violation:* a comment that restates the next line.
- **CC-CMT-DEAD — No commented-out code**: version control keeps history. *Violation:* any commented-out block.
- **CC-CMT-API — Document public contracts**: KDoc, Javadoc, TSDoc, docstrings, Go doc comments, and rustdoc on exported API. *Violation:* an exported function with an unstated precondition or error.
- **CC-CMT-TRUE — Keep comments true**: a comment that is wrong is worse than none. *Violation:* a comment that contradicts the code it sits on.

### Formatting (ch. 5)

- **CC-FMT-TOOL — The formatter decides**: run the stack formatter in the build and in CI. See [Formatters and linters](#formatters-and-linters). *Violation:* a diff with layout-only churn; a style debate in review.
- **CC-FMT-NEWS — Newspaper order**: high-level first, details below; a caller sits above its callee. *Violation:* helpers before the public entry point.
- **CC-FMT-CLOSE — Vertical closeness**: related code stays together; declare a variable near its first use. *Violation:* a local declared 40 lines before use.

### Objects and data structures (ch. 6)

- **CC-OBJ-ASYM — Objects hide data, data structures expose it**: choose one per type. Objects ease new types; data structures ease new functions. *Violation:* a hybrid with public fields and business methods.
- **CC-OBJ-DTO — DTOs carry data across boundaries**: records, data classes, structs, and TypedDicts at the edge, with no behavior. Domain types keep behavior (DES-TDA). *Violation:* an anemic domain model; a DTO with business logic.
- Law of Demeter: DES-LOD.

### Error handling (ch. 7)

- **CC-ERR-TYPE — Errors are values or exceptions, never codes**: expected failures are typed results (sealed `Result`, Rust `Result`, Go `error`); unexpected failures are exceptions or panics translated once at the boundary. *Violation:* `-1` or `null` as a failure signal.
- **CC-ERR-CTX — Give context**: an error says what failed, with which input, and why. *Apply:* wrap with cause (`%w` in Go, `?` with context in Rust, `raise ... from` in Python). *Violation:* `throw Exception("error")`.
- **CC-ERR-CALLER — Define errors by the caller's needs**: one error type per way the caller must react. *Violation:* callers catching five vendor exceptions to do one thing.
- **CC-ERR-NULL — Do not return or pass null for failure**: use an empty collection, an `Option`, or a special case (RF-SPECIAL). *Violation:* a null check after every call.
- **CC-ERR-FIRST — Write the failure path first**: start with a test for the error case (`testing-strategy`).
- Fail fast: DES-FAIL. Never swallow: see the stack sections of [LANGUAGE_HAZARDS.md](LANGUAGE_HAZARDS.md).

### Boundaries (ch. 8)

- **CC-BND-WRAP — Wrap third-party APIs**: callers use your interface; the vendor type stays in one adapter. Ports belong to `hexagonal-architecture`. *Violation:* a vendor SDK type in a domain signature.
- **CC-BND-LEARN — Learning tests**: pin the behavior of a library you depend on with small tests; rerun them on upgrade. *Violation:* a library upgrade that breaks production, not tests.

### Unit tests (ch. 9)

- **CC-TST-TDD — Three laws of TDD**: no production code without a failing test; only enough test to fail; only enough code to pass. Workflow: `testing-strategy`.
- **CC-TST-CLEAN — Tests are production code**: same naming, same refactoring, one concept per test. Pair with TST-FIRST, TST-AAA, TST-BEHAV. *Violation:* copy-pasted setup across 20 tests (SM-T-DUP).

### Classes (ch. 10)

- **CC-CLS-SMALL — Small, measured in responsibilities**: you can describe the class in about 25 words without "and", "or", "but", "if". DES-SRP. *Violation:* a `Manager`, `Processor`, or `Helper` class.
- **CC-CLS-COHESION — Cohesive**: most methods use most fields. When a subset of fields serves a subset of methods, extract a class (RF-EXTRACTCLASS). DES-COH.
- **CC-CLS-CHANGE — Organize for change**: new behavior arrives as a new type, not as an edit to many (DES-OCP, DES-DIP).

### Systems (ch. 11)

- **CC-SYS-BUILD — Separate construction from use**: wiring lives in the composition root (`hexagonal-architecture` configurator). *Violation:* `new` of a collaborator inside business logic; a service locator.

### Emergence (ch. 12)

- Kent Beck's rules of simple design, below (CC-SD-*).

### Concurrency (ch. 13)

- **CC-CON-SRP — Keep concurrency code apart**: thread, coroutine, goroutine, and task management live apart from business logic. *Violation:* locks inside domain methods.
- **CC-CON-SHARE — Limit shared data**: share nothing by default; pass copies or immutable values (DES-IMMUT); use channels or actors over shared memory. *Violation:* a mutable static or global read by workers.
- **CC-CON-LIB — Use the platform's primitives**: `java.util.concurrent`, Kotlin structured concurrency, `asyncio` task groups, Go `context` and `errgroup`, Tokio tasks and channels. *Violation:* hand-rolled locks or thread pools.
- **CC-CON-SMALL — Keep critical sections small**: hold a lock for the least code; never across I/O or `.await`. *Violation:* a network call inside `synchronized`.
- **CC-CON-STOP — Design shutdown**: every worker has cancellation and a bounded lifetime. *Violation:* a fire-and-forget task; `GlobalScope`.
- **CC-CON-TEST — Test concurrency on purpose**: race detectors (`go test -race`), stress runs, and deterministic schedulers. TST-DET. *Violation:* a "flaky" test closed as noise.

## Four rules of simple design (Beck)

In priority order (Fowler, *BeckDesignRules*). Martin's ch. 12 states the same four rules.

- **CC-SD-TESTS — Passes the tests**: the code works and proves it.
- **CC-SD-INTENT — Reveals intention**: a reader sees what the code is for.
- **CC-SD-DRY — No duplication**: DES-DRY.
- **CC-SD-FEW — Fewest elements**: remove any class, function, or abstraction the first three rules do not need. DES-YAGNI.

## Object Calisthenics (Jeff Bay)

Nine rules from *The ThoughtWorks Anthology* (2008). Bay presents them as an exercise: apply them strictly on a small project to learn object design. In production code, treat them as signals, not gates.

- **CC-OC-INDENT — One level of indentation per method**. *Violation:* a loop inside a loop inside an `if`.
- **CC-OC-ELSE — No `else`**: use guard clauses (RF-GUARD), polymorphism, or early return.
- **CC-OC-WRAP — Wrap primitives and strings that carry meaning**: `Money`, `Email`, `OrderId`. DES-ILLEGAL, RF-PRIMOBJ.
- **CC-OC-COLL — First-class collections**: a class that holds a collection holds nothing else.
- **CC-OC-DOT — One dot per line**: DES-LOD. Fluent builders and streams are exempt.
- **CC-OC-ABBR — Do not abbreviate**: a long name signals a class with too many duties.
- **CC-OC-SMALL — Keep entities small**: Bay's numbers are 50 lines per class and 10 files per package.
- **CC-OC-FIELDS — At most two instance variables per class**: forces decomposition. DTOs and records are exempt.
- **CC-OC-NOGET — No getters, setters, or properties for behavior decisions**: DES-TDA. DTOs at the boundary are exempt.

## The Pragmatic Programmer (Thomas, Hunt)

DRY is DES-DRY. Orthogonality is DES-ORTH. Reversibility is ARC-REV.

- **CC-PP-WINDOW — Do not live with broken windows**: fix a bad design, a wrong decision, or poor code when you see it, or board it up with a ticket and a `TODO` with an owner. COL-SCOUT. *Violation:* a known defect left with no record.
- **CC-PP-TRACER — Tracer bullets**: build a thin end-to-end path through every layer first, then fill it in. *Apply:* the first slice of a new container. *Violation:* a layer finished in full before any request runs end to end.
- **CC-PP-PROTO — Prototypes are thrown away**: a prototype answers one question; it does not ship. *Violation:* spike code merged as production.
- **CC-PP-DBC — Design by contract**: state each routine's preconditions, postconditions, and class invariants, and check them (`require`/`check`, `assert`, constructors that validate). DES-PARSE.
- **CC-PP-CRASH — Crash early**: a dead program does less damage than a crippled one. DES-FAIL. *Violation:* a `catch` that logs and continues in an unknown state.
- **CC-PP-ASSERT — Assert the impossible**: when you think "this cannot happen", add a check. Do not use assertions for input validation or for checks that production builds can disable.
- **CC-PP-FINISH — Finish what you start**: the routine that allocates a resource releases it (`use`, try-with-resources, `with`, `defer`, `Drop`). *Violation:* a resource closed in a different function from where it opened.
- **CC-PP-COINCIDENCE — Do not program by coincidence**: know why the code works; test assumptions. *Violation:* a fix that "works now" with no explanation.
- **CC-PP-STEPS — Take small steps**: get feedback after each step; do not outrun your headlights. COL-SMALL.

## Code Complete (McConnell)

- **CC-CCM-COMPLEX — Manage complexity first**: McConnell calls this software's primary technical imperative. Every other rule here serves it.
- **CC-CCM-BARRICADE — Barricade**: validate and clean data at the barricade (the adapters); inside it, code assumes clean data and uses assertions. DES-PARSE, ARC-ROBUST, SEC-TRUST.
- **CC-CCM-DEFENSE — Defensive programming with a budget**: error handling for conditions you expect; assertions for conditions that must never occur. Keep debugging aids out of production paths. *Violation:* defensive checks repeated in every layer.
- **CC-CCM-ROUTINE — Routine quality**: create a routine to reduce complexity, hide information, avoid duplication, or name an operation. Aim for functional cohesion: the routine does one operation. *Violation:* a routine named `doStuff` or `handle`.
- **CC-CCM-VAR — Variables**: one purpose per variable; minimize scope, span, and live time; initialize at declaration. *Violation:* a reused `temp`.
- **CC-CCM-PPP — Pseudocode programming process**: write the routine as comments in plain language, refine, then fill in code beneath them.
- **CC-CCM-TABLE — Table-driven methods**: replace a chain of conditionals over data with a lookup table.

## A Philosophy of Software Design (Ousterhout)

- **CC-POS-DEEP — Deep modules**: a simple interface over a large implementation. Interface cost must be small compared to the function it gives. *Violation:* a shallow class whose interface is as complex as its body; a chain of pass-through methods.
- **CC-POS-LEAK — No information leakage**: one design decision lives in one module. DES-HIDE. *Violation:* two modules that both know a file format; temporal decomposition (read, modify, write in three classes that share one format).
- **CC-POS-PULL — Pull complexity downward**: the module absorbs complexity so its callers do not. *Violation:* configuration parameters that push a decision to every caller.
- **CC-POS-GENERAL — Somewhat general-purpose interfaces**: the interface serves today's need and is general enough for the next one, without speculative features (DES-YAGNI).
- **CC-POS-NOERR — Define errors out of existence**: design the API so the error cannot happen (deleting a missing key succeeds; a substring of an out-of-range span is empty). Mask, aggregate, or crash for the rest. *Violation:* exceptions every caller must handle the same way.
- **CC-POS-STRATEGIC — Strategic over tactical programming**: the goal is a good design that also works, not working code at any cost. Ousterhout suggests spending about 10–20% of development time on design investment. *Violation:* "tactical tornado" changes that pile up complexity.
- **CC-POS-TWICE — Design it twice**: sketch two or more designs for an important interface and compare them before choosing.
- **CC-POS-OBVIOUS — Code should be obvious**: a reader understands it quickly without much thought. Comments describe what the code cannot (CC-CMT-WHY).

## Tensions

| Tension | Resolution |
| --- | --- |
| CC-FN-SMALL (Martin) vs CC-POS-DEEP (Ousterhout) | Extract a function when it gives a name to a concept. Do not split a function into shallow fragments that a reader must join again. |
| CC-CMT-WHY (Martin) vs CC-POS-OBVIOUS (Ousterhout) | Both reject comments that repeat code. Interface comments on deep modules are required (CC-CMT-API). |
| CC-OC-NOGET, CC-OC-FIELDS vs DTOs and records | Calisthenics applies to domain objects. Boundary DTOs are data structures (CC-OBJ-DTO). |
| Tool thresholds vs data tables | A long pure mapping or a lookup table is exempt from length limits; suppress with a comment that says why. |
| CC-PP-CRASH vs ARC-FAIL | Crash the unit of work on a broken invariant; the process or the platform degrades gracefully. |

## Measurable thresholds

Book guidance sets direction; tools enforce. Values below are tool defaults as documented on 2026-12-14. A gate default is this repository's rule; an architect can change it in `guidelines.md`.

| Metric | Book guidance | Tool defaults | Gate default |
| --- | --- | --- | --- |
| Function length | Martin: functions should hardly ever be 20 lines (*Clean Code* ch. 3). NIST SP 500-235 notes 60 lines (one printed page) as a common limit. | detekt `LongMethod` 60 lines; Checkstyle `MethodLength` 150; ESLint `max-lines-per-function` 50; golangci-lint `funlen` 60 lines, 40 statements; Ruff `PLR0915` 50 statements; Clippy `too_many_lines` 100; Sonar `kotlin:S138` 100 | Review above 30 lines; block above 60 unless a data table |
| Parameters | Martin: 0 ideal, 1–2 good, 3 avoid, more needs special justification | ESLint `max-params` 3; Ruff `PLR0913` 5; detekt `LongParameterList` 5 (function), 6 (constructor); Checkstyle `ParameterNumber` 7; Sonar `S107` 7; Clippy `too_many_arguments` 7 | Review above 3; block above 5 (parameter object or split). Injected constructor above 6: too many responsibilities |
| Cyclomatic complexity | McCabe; NIST SP 500-235 (Watson, McCabe, 1996): limit 10, exceptions up to 15 with a documented reason | Checkstyle `CyclomaticComplexity` 10; Ruff `C901` 10; golangci-lint `cyclop` 10, `gocyclo` 30 (maintainers recommend 10–20); detekt `CyclomaticComplexMethod` 14; ESLint `complexity` 20 | Review above 10; block above 15 |
| Cognitive complexity | SonarSource *Cognitive Complexity* white paper (G. Ann Campbell) | Sonar `S3776` 15 (most languages; 25 for C++); detekt `CognitiveComplexMethod` 15 (inactive by default); Clippy `cognitive-complexity-threshold` 25; golangci-lint `gocognit` 30 (maintainers recommend 10–20) | Review above 10; block above 15 |
| Nesting depth | Bay: one level of indentation (exercise) | detekt `NestedBlockDepth` 4; golangci-lint `nestif` 5 | Review above 2; block above 3 |
| Class size | Martin: measured in responsibilities; Bay: 50 lines (exercise) | detekt `LargeClass` 600 lines | One reason to change (DES-SRP) |

## Naming conventions per stack

| Stack | Types | Functions and variables | Constants | Packages or modules | Stack-specific rules | Official guide |
| --- | --- | --- | --- | --- | --- | --- |
| Kotlin | `UpperCamelCase` | `lowerCamelCase` | `SCREAMING_SNAKE_CASE` for `const val` and deeply immutable top-level values | lowercase, no underscores | Backing property `_items`; backticked test names allowed in tests | [Kotlin coding conventions](https://kotlinlang.org/docs/coding-conventions.html) |
| Java | `UpperCamelCase` | `lowerCamelCase` | `UPPER_SNAKE_CASE` | all lowercase, no underscores | Column limit 100; type variables `T` or `RequestT` | [Google Java Style Guide](https://google.github.io/styleguide/javaguide.html) |
| TypeScript and React | `UpperCamelCase` for classes, interfaces, types, enums, components | `lowerCamelCase` | `CONSTANT_CASE` for module-level constants and enum values | per project | Components start upper-case (JSX treats lower-case as HTML); hooks start with `use`; handler props `onX` | [Google TypeScript Style Guide](https://google.github.io/styleguide/tsguide.html), [Rules of React](https://react.dev/reference/rules) |
| Python | `CapWords`; exceptions end in `Error` | `lower_case_with_underscores` | `UPPER_CASE` | short, lowercase | `_internal` prefix; 79-character lines in PEP 8 | [PEP 8](https://peps.python.org/pep-0008/) |
| Go | `MixedCaps`; exported names start upper-case | `mixedCaps`, no underscores | `MixedCaps` like any name | short, lowercase, single word | Getter `Owner()`, not `GetOwner()`; one-method interfaces end in `-er`; initialisms keep one case (`URL`, `ID`) | [Effective Go](https://go.dev/doc/effective_go), [Go Code Review Comments](https://go.dev/wiki/CodeReviewComments) |
| Rust | `UpperCamelCase` for types, traits, enum variants | `snake_case` | `SCREAMING_SNAKE_CASE` for `const` and `static` | `snake_case` | Conversions `as_`/`to_`/`into_`; getters without `get_`; `iter`/`iter_mut`/`into_iter` | [Rust API Guidelines](https://rust-lang.github.io/api-guidelines/naming.html), [Rust Style Guide](https://doc.rust-lang.org/style-guide/) |

## Formatters and linters

Run the formatter and the linter in the build and in CI; a finding fails the build. Configure thresholds from [Measurable thresholds](#measurable-thresholds) in the tool's file, not in review comments.

| Stack | Formatter | Linters and static analysis | Type strictness |
| --- | --- | --- | --- |
| Kotlin | [ktlint](https://github.com/pinterest/ktlint), often through [Spotless](https://github.com/diffplug/spotless) | [detekt](https://detekt.dev/), compiler warnings as errors | Non-null types; no `!!` on outside values |
| Java | [google-java-format](https://github.com/google/google-java-format) through Spotless | [Checkstyle](https://checkstyle.org/), [PMD](https://pmd.github.io/), [SpotBugs](https://spotbugs.github.io/), [Error Prone](https://errorprone.info/) | `-Werror` on `javac` lint warnings |
| TypeScript and React | [Prettier](https://prettier.io/) | [ESLint](https://eslint.org/) with [typescript-eslint](https://typescript-eslint.io/) and [eslint-plugin-react-hooks](https://react.dev/reference/eslint-plugin-react-hooks); [Biome](https://biomejs.dev/) as a single-tool option | `"strict": true` in `tsconfig.json` |
| Python | [Ruff formatter](https://docs.astral.sh/ruff/formatter/) or [Black](https://black.readthedocs.io/) | [Ruff](https://docs.astral.sh/ruff/) | [mypy](https://mypy-lang.org/) or Pyright in strict mode |
| Go | [gofmt](https://pkg.go.dev/cmd/gofmt) or `goimports` | [go vet](https://pkg.go.dev/cmd/vet), [Staticcheck](https://staticcheck.dev/), [golangci-lint](https://golangci-lint.run/) | `go test -race` in CI |
| Rust | [rustfmt](https://github.com/rust-lang/rustfmt) (`cargo fmt --check`) | [Clippy](https://doc.rust-lang.org/clippy/) (`cargo clippy -- -D warnings`) | `#![deny(unsafe_code)]` where no `unsafe` is needed |

Cross-stack quality gates: SonarQube or SonarQube Cloud ([metric definitions](https://docs.sonarsource.com/sonarqube-server/latest/user-guide/code-metrics/metrics-definition/)). Architecture rules (ArchUnit, Konsist, dependency-cruiser, import-linter) are in `hexagonal-architecture`.

## Sources

- *Clean Code* (2008; 2nd edition 2025), Robert C. Martin.
- Kent Beck's rules of simple design as stated by Martin Fowler, "BeckDesignRules", [martinfowler.com/bliki/BeckDesignRules.html](https://martinfowler.com/bliki/BeckDesignRules.html).
- Jeff Bay, "Object Calisthenics", in *The ThoughtWorks Anthology* (2008).
- *The Pragmatic Programmer*, 20th Anniversary Edition (2019), David Thomas and Andrew Hunt.
- *Code Complete* (2nd edition 2004), Steve McConnell.
- *A Philosophy of Software Design* (2nd edition 2021), John Ousterhout.
- Arthur H. Watson, Thomas J. McCabe, *Structured Testing: A Testing Methodology Using the Cyclomatic Complexity Metric*, NIST SP 500-235 (1996), [nist.gov](https://www.nist.gov/publications/structured-testing-testing-methodology-using-cyclomatic-complexity-metric).
- G. Ann Campbell, *Cognitive Complexity* (SonarSource), [sonarsource.com/docs/CognitiveComplexity.pdf](https://www.sonarsource.com/docs/CognitiveComplexity.pdf).
- Tool documentation: [detekt complexity rules](https://detekt.dev/docs/rules/complexity), [Checkstyle](https://checkstyle.org/), [ESLint rules](https://eslint.org/docs/latest/rules/), [Ruff settings](https://docs.astral.sh/ruff/settings/), [golangci-lint reference config](https://golangci-lint.run/), [Clippy lint configuration](https://doc.rust-lang.org/clippy/lint_configuration.html), SonarQube rules S107, S138, S3776.
- Style guides linked in the naming table.
