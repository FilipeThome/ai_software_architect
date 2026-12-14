# Principles catalog

Each entry: **ID — name**: the rule. *Apply:* what to do. *Violation:* the signal a reviewer cites. Stack notes where the idiom differs.

## Where the other catalogs are

Cite these IDs from their own skills. Do not copy their entries here.

- `.agents/skills/clean-code/`: CC- (clean code), SM- (code smells), RF- (refactorings).
- `.agents/skills/testing-strategy/`: more TST- IDs.
- `.agents/skills/delivery-practices/`: DEL- IDs.
- `.agents/skills/secure-coding/`: SCD- IDs.
- `.agents/skills/design-patterns/`: the pattern catalog; each pattern needs a named force.
- `.agents/skills/twelve-factor/`: TF-01 to TF-12, TF-API, TF-TELEMETRY, TF-AUTH for deployables.

## Design

### SOLID (detail in `hexagonal-architecture`)

- **DES-SRP — Single Responsibility**: a module has one reason to change, one actor it serves. *Apply:* split when two stakeholders would ask for different changes. *Violation:* a class whose methods change for unrelated business reasons; a component that fetches, transforms, and renders.
- **DES-OCP — Open/Closed**: add behavior by adding code, not by editing stable code. *Apply:* sealed hierarchies, injected strategies, extension functions — once a second variant is real. *Violation:* a `when`/`switch` on type edited in several places for each new case.
- **DES-LSP — Liskov Substitution**: a subtype keeps every promise of its base. *Violation:* an override that throws `UnsupportedOperationException`, narrows input, or weakens output.
- **DES-ISP — Interface Segregation**: clients depend only on what they call. *Apply:* small, client-owned ports. *Violation:* an implementation stubbing methods it does not need; a component receiving a whole store as a prop.
- **DES-DIP — Dependency Inversion**: policy owns the abstraction; detail implements it. *Violation:* a domain type importing Spring, JPA, HTTP, or `fetch`.

### Simplicity

- **DES-KISS — Keep it simple**: the simplest design that meets the requirement. *Apply:* plain functions and data before frameworks and indirection. *Violation:* an abstraction with one implementation and no test seam need; configuration for a value that never varies.
- **DES-YAGNI — You aren't gonna need it**: build for the requirement in front of you. *Violation:* parameters, flags, extension points, or generic types no caller uses.
- **DES-DRY — Don't repeat yourself**: every piece of knowledge has one authoritative home. *Apply:* extract on the third occurrence (rule of three), and only when the copies change for the same reason. *Violation:* the same business rule in two places that must change together. Not a violation: similar-looking code in two bounded contexts that evolves separately.
- **DES-SSOT — Single source of truth**: one owner per fact (config value, enum of states, schema). *Violation:* a constant redefined in frontend and backend without generation from one contract.
- **DES-POLA — Least astonishment**: code behaves the way its name and signature promise. *Violation:* `getX()` that writes; a function that mutates its argument; a default that surprises.
- **DES-EXPL — Explicit over implicit**: dependencies, side effects, and failure modes are visible in the signature. *Violation:* hidden global state, service locators, magic strings resolved at runtime.
- **DES-PREOPT — No premature optimization** (Knuth, *Structured Programming with go to Statements*, 1974): do not trade clarity for speed before a measurement finds the critical path; do optimize that critical few percent. *Apply:* state the target as a quality-attribute scenario, profile, optimize the hot spot, keep the clear version as the test oracle. *Violation:* a cache, a manual pool, or a bit trick with no target and no benchmark. Not a violation: the right algorithm, data access pattern, or number of remote calls chosen at design time.
- **DES-KERNIGHAN — Kernighan's law** (Kernighan and Plauger, *The Elements of Programming Style*): debugging is twice as hard as writing the code, so code written as cleverly as possible is too clever to debug. *Apply:* write the obvious version; name intermediate values. *Violation:* dense one-liners, operator tricks, or metaprogramming where a plain loop or function works.
- **DES-CONV — Convention over configuration** (Heinemeier Hansson, Ruby on Rails): follow the framework's and the codebase's conventions; configure only where the project really differs. *Apply:* default layout, naming, and auto-configuration (Spring Boot, Rails, Next.js routes, Cargo and Go module layouts); record each deviation and its reason. *Violation:* configuration that restates a default; a custom project layout with no named force.
- **DES-WORSE — Worse is better** (Gabriel, *Lisp: Good News, Bad News, How to Win Big*, 1989): a simple implementation that ships and then improves often wins over a complete design that does not ship; order: simplicity, correctness, consistency, completeness. *Apply:* deliver the simple, correct core first; extend it under feedback. *Violation:* a release blocked on edge cases no requirement names. Limit: see the tensions table for public contracts.

### Structure

- **DES-SOC — Separation of concerns**: each part addresses one concern (domain, persistence, transport, presentation). *Violation:* SQL in a controller; business rules in a React component.
- **DES-COH — High cohesion, low coupling**: things that change together live together; modules know as little about each other as possible. *Violation:* shotgun surgery (one change touches many modules); feature envy.
- **DES-HIDE — Information hiding**: modules hide decisions likely to change behind a stable interface (Parnas). *Apply:* `internal`, package-private, a feature `index.ts`. *Violation:* callers depending on another module's internal types or tables.
- **DES-COMP — Composition over inheritance**: build behavior from parts. *Violation:* inheritance used to share code; more than one level of implementation inheritance.
- **DES-LOD — Law of Demeter**: talk to collaborators, not to their collaborators. *Violation:* `a.b().c().d()` navigation through domain objects. Not a violation: fluent builders, streams, and DTO mapping.
- **DES-TDA — Tell, don't ask**: tell an object what to do instead of pulling its state to decide for it. *Violation:* `if (order.status == PAID) order.status = SHIPPED` outside `Order`.
- **DES-CQS — Command-query separation**: a function changes state or returns a value, not both. *Violation:* a query with a side effect; a command whose return value callers depend on for logic (an id or a result type is fine).
- **DES-ORTH — Orthogonality**: changing one thing does not break unrelated things. *Violation:* a config flag that changes behavior in several unrelated modules.
- **DES-ITF — Program to an interface, not an implementation** (Gamma, Helm, Johnson, Vlissides, *Design Patterns*, 1994): declare variables, parameters, and return types as the narrowest abstraction the caller needs. *Apply:* `List` and `Map` over `ArrayList` and `HashMap`; a port at each boundary; consumer-defined interfaces in Go; trait bounds in Rust; structural types or protocols in TypeScript and Python. *Violation:* a signature that exposes a concrete class or a vendor client type across a boundary; domain code that constructs an infrastructure class.
- **DES-VARY — Encapsulate what varies** (*Design Patterns*, 1994): find the part likely to change and put it behind a stable interface, apart from the part that stays the same (DES-HIDE, DES-OCP). *Apply:* isolate pricing rules, providers, or formats behind a strategy or a port once the variation is real (DES-YAGNI). *Violation:* the volatile part spread through stable code, so each new variant edits many files.
- **DES-IOC — Hollywood principle, inversion of control** ("don't call us, we'll call you"; Sweet, Mesa, 1985; *Design Patterns*, 1994): the framework or the caller drives the flow and calls your code; your code does not find or build its own collaborators. *Apply:* constructor injection, callbacks, event handlers, template methods. *Violation:* a component that creates or looks up its own dependencies; code that pulls beans from the container at runtime.
- **DES-SLAP — Single level of abstraction** (Beck, *Composed Method*, *Smalltalk Best Practice Patterns*; named by Ford, *The Productive Programmer*): every statement in a function is at the same level of abstraction. *Apply:* extract lower-level steps into well-named functions, so the top function reads as an outline. *Violation:* a use case that mixes business steps with SQL strings, byte parsing, or HTTP headers.
- **DES-UNIX — Unix philosophy** (McIlroy, *Bell System Technical Journal*, 1978): make each program do one thing well; expect its output to become the input of another, unknown program. *Apply:* small tools and functions with plain, documented input and output, composed by pipes, calls, or streams (the *U* in DES-CUPID). *Violation:* a tool that grows feature flags instead of a second composable tool; output that only a human can parse.

### Correctness by construction

- **DES-ILLEGAL — Make illegal states unrepresentable**: model the domain so invalid combinations do not compile. *Apply:* sealed types, value objects, non-null types, enums over strings. *Violation:* two booleans that must never both be true; a `status` string.
- **DES-PARSE — Parse, don't validate**: turn unchecked input into a typed value once at the boundary; pass the typed value inward. *Violation:* the same validation repeated deep inside the domain.
- **DES-FAIL — Fail fast**: detect a broken precondition at the earliest point and stop loudly. *Apply:* `require`/`check` in Kotlin, `Objects.requireNonNull` in Java. *Violation:* returning a default that hides a bug; swallowing an exception.
- **DES-IMMUT — Immutability by default**: values do not change after creation. *Violation:* a mutable collection or `var` shared across functions without need; mutable state shared across threads or coroutines.
- **DES-IDEM — Idempotency**: repeating an operation has the same effect as doing it once. *Apply:* idempotency keys, upserts, natural keys. *Violation:* a retried request that creates a duplicate.
- **DES-DBC — Design by contract** (Meyer, Eiffel, 1986): each routine states the preconditions its caller guarantees and the postconditions it guarantees; each class states the invariant every public routine keeps. *Apply:* `require` and `check` in Kotlin, assertions and validated constructors in Java, Python, Go, and Rust; document the contract on every public API; an override may weaken a precondition and strengthen a postcondition, never the reverse (DES-LSP). *Violation:* a precondition callers find only in production; a public method that can return with the invariant broken.

### Two complementary lenses

- **DES-GRASP — GRASP** (Larman): assign each responsibility to the class with the information to fulfil it (*Information Expert*); the creator is the class that aggregates or closely uses what it creates (*Creator*); a use-case controller receives system events (*Controller*); plus *Low Coupling*, *High Cohesion*, *Polymorphism*, *Pure Fabrication*, *Indirection*, and *Protected Variations*. *Violation:* behavior placed far from the data it needs.
- **DES-CUPID — CUPID** (North): code that is *Composable* (small surface, few dependencies), follows the *Unix philosophy* (does one thing well), is *Predictable* (deterministic, observable), *Idiomatic* (feels native to the language and the codebase), and *Domain-based* (names and structure from the problem domain). *Violation:* Java-style getters and builders in Kotlin; a module named for a framework layer instead of a business capability.

## Architecture

- **ARC-DEP — Dependency rule**: source dependencies point inward toward policy (`hexagonal-architecture`). *Violation:* domain imports infrastructure.
- **ARC-ACYC — Acyclic, stable dependencies**: no cycles between modules; depend toward stability; stable modules are abstract (ADP, SDP, SAP). *Violation:* a module cycle in Gradle, Maven, or TypeScript imports.
- **ARC-OWN — One owner per data**: only the owning module or service writes its data. *Violation:* two services writing the same table.
- **ARC-CONWAY — Conway's law**: the system mirrors the communication structure of the teams. *Apply:* draw boundaries the owning teams can sustain. *Violation:* a service owned by three teams.
- **ARC-GALL — Gall's law**: a complex system that works evolved from a simple system that worked. *Apply:* start with a modular monolith; extract later. *Violation:* microservices on day one with no forces named.
- **ARC-REV — Reversible decisions, last responsible moment**: decide late when undoing is cheap; decide early and carefully when it is not. *Apply:* record irreversible decisions as ADRs. *Violation:* an irreversible choice (public API, data model, vendor lock-in) without a decision record.
- **ARC-NET — Fallacies of distributed computing**: the network is not reliable, latency is not zero, bandwidth is not infinite, the network is not secure, topology changes, there is more than one administrator, transport cost is not zero, the network is not homogeneous. *Violation:* a remote call without timeout, retry policy, or failure handling.
- **ARC-CAP — Consistency trade-offs (CAP, PACELC)**: under partition choose consistency or availability; otherwise trade latency for consistency. *Apply:* state the choice per data set. *Violation:* assuming strong consistency across services.
- **ARC-HYRUM — Hyrum's law**: with enough users, every observable behavior becomes a dependency. *Apply:* version APIs, change them additively, deprecate before removing. *Violation:* a breaking change to a published contract without a version.
- **ARC-ROBUST — Robustness at the edges, strictness at trust boundaries**: tolerant readers for compatible data evolution, strict validation for untrusted input. *Violation:* leniently accepting malformed input from outside the trust boundary.
- **ARC-FAIL — Design for failure**: assume dependencies fail; degrade gracefully. *Apply:* timeouts, circuit breakers, bulkheads, fallbacks (`architecture-patterns`). *Violation:* one dependency failure cascades through the system.
- **ARC-OBS — Observable by default**: logs, metrics, and traces with correlation ids from the first release. *Violation:* a new flow nobody can see in production.
- **ARC-BORING — Choose boring technology**: prefer proven tools the team already runs; spend novelty only where it buys a named advantage. *Violation:* a new datastore or framework without a force in the decision.
- **ARC-EVOL — Evolutionary architecture**: guard important properties with fitness functions so the architecture can change safely. *Violation:* a boundary rule written only in a document.
- **ARC-AMDAHL — Amdahl's law** (Amdahl, AFIPS, 1967): the serial fraction *s* of the work limits the speedup from more processors or instances to at most 1/*s*. *Apply:* find and measure the serial part (a lock, a single writer, a hot database row, a coordinator) before adding threads or replicas. *Violation:* scaling out replicas while every request serializes on one lock or row.
- **ARC-LITTLE — Little's law** (Little, *Operations Research*, 1961): in a stable system, the average number of items in the system equals the arrival rate times the average time in the system (L = λW). *Apply:* size thread pools, connection pools, concurrency limits, and queues from the target throughput and latency. *Violation:* a pool or queue size with no throughput and latency figure behind it; an unbounded queue that hides rising latency.
- **ARC-REACTIVE — Reactive Manifesto** (Bonér, Farley, Kuhn, Thompson, v2.0, 2014): a reactive system is *responsive*, *resilient* (replication, containment, isolation, delegation), *elastic* (resources follow load), and *message-driven* (asynchronous messages, back-pressure). *Apply:* only where a quality-attribute scenario needs it; bounded queues with back-pressure; failure contained per component (`event-driven`). *Violation:* a system called reactive because it uses a reactive library while it blocks threads and buffers without limit.

## Testing

- **TST-PYRAMID — Test pyramid**: many fast unit tests, fewer integration tests, few end-to-end tests. *Violation:* behavior covered only by slow end-to-end tests.
- **TST-FIRST — F.I.R.S.T.**: fast, independent, repeatable, self-validating, timely. *Violation:* a test that depends on order, wall clock, network, or another test's data.
- **TST-AAA — Arrange, Act, Assert**: one behavior per test, three visible phases. *Violation:* a test asserting several unrelated behaviors.
- **TST-BEHAV — Test behavior, not implementation**: assert through the public surface. *Violation:* tests on private methods, internal state, or CSS classes; mocks of the class under test.
- **TST-BEYONCE — If you liked it, you should have put a test on it**: behavior without a test may change silently. *Violation:* a bug fix without a regression test that failed first.
- **TST-DOUBLES — Mock what you own carefully, fake at boundaries**: prefer fakes for your own ports; mock only what you cannot run. *Violation:* deep mock chains that restate the implementation.
- **TST-DET — Deterministic tests**: control time, randomness, and concurrency. *Violation:* `Thread.sleep` or real clocks in assertions; flaky retries.

## Security (detail in `cybersecurity`)

- **SEC-LP — Least privilege**: each identity, service, and token has the minimum permission it needs. *Violation:* a service using an admin credential; a broad OAuth scope.
- **SEC-DID — Defense in depth**: independent layers, so one failure is not a breach. *Violation:* authorization only in the UI or only at the gateway.
- **SEC-DEFAULT — Secure by default, fail closed**: the safe setting is the default; errors deny. *Violation:* an exception path that grants access; debug enabled by default.
- **SEC-TRUST — Never trust input**: everything crossing a trust boundary is validated, encoded, and bounded. *Violation:* user input reaching SQL, a shell, a template, or a URL fetch unchecked.
- **SEC-MIN — Minimize attack surface and data**: expose and store only what is needed. *Violation:* an unused endpoint left exposed; personal data kept without a purpose.
- **SEC-SECRET — Secrets out of code**: secrets come from the environment or a secret manager. *Violation:* a credential in the repo, an image, a bundle, or a log.
- **SEC-PRIV — Privacy by design**: personal data is classified, minimized, and protected from the design onward.

## Collaboration and delivery

- **COL-SMALL — Small batches**: small, focused changes merged often. *Violation:* a pull request mixing unrelated changes or too large to review in one sitting.
- **COL-SEPARATE — Separate refactoring from behavior change**: never in the same commit. *Violation:* a commit that renames, restructures, and changes logic at once.
- **COL-SCOUT — Boy Scout rule**: leave the code you touch a little cleaner, inside your slice.
- **COL-CHESTERTON — Chesterton's fence**: understand why something exists before removing it. *Apply:* read history, tests, and callers first. *Violation:* deleting a check without knowing what it guarded.
- **COL-HEALTH — Review for code health**: approve a change that improves the overall health of the code even if it is not perfect; block one that degrades it. Review design, functionality, complexity, tests, naming, comments, and documentation, in that order of weight.
- **COL-LABEL — Labeled review comments**: mark each comment as `issue`, `suggestion`, `question`, `nitpick`, or `praise` so the author knows what blocks.
- **COL-BLAMELESS — Blameless learning**: incidents produce a rule in `memory/`, not blame.
- **COL-BROOKS — Brooks's law** (Brooks, *The Mythical Man-Month*, 1975): adding people to a late software project makes it later (ramp-up time, communication overhead, tasks that do not divide). *Apply:* cut scope or move the date; add people early and onto separable slices. *Violation:* a recovery plan that only adds engineers to a late, tightly coupled work stream.
- **COL-LINUS — Linus's law** (Raymond, *The Cathedral and the Bazaar*, 1997): given enough eyeballs, all bugs are shallow. *Apply:* make changes reviewable (small diffs, readable code, reproducible builds); ask reviewers who know the area. *Violation:* shared or security-critical code merged without review. Limit: a few qualified reviewers find more than many casual ones.
- **COL-GOODHART — Goodhart's law** (Goodhart, 1975; wording by Strathern, 1997): when a measure becomes a target, it ceases to be a good measure. *Apply:* name the outcome each metric stands for; read counter-balancing metrics together (the four DORA metrics; coverage with mutation score). *Violation:* a coverage gate met by tests without assertions; story points inflated to meet a velocity target.

## Tensions and resolutions

| Tension | Resolution |
| --- | --- |
| DES-DRY vs DES-COH / bounded contexts | Remove duplication inside one context after the rule of three. Across contexts, duplication that evolves separately is cheaper than shared coupling. |
| DES-YAGNI vs DES-OCP | Write the simple version. Open the code for extension when the second real variant arrives, as a refactoring under green tests. |
| DES-KISS vs patterns | A pattern needs a named force (`design-patterns`). Without one, the plain code wins. |
| DES-LOD vs fluent APIs | Builders, streams, and DTO mapping are not navigation through domain objects; they do not break the law. |
| ARC-ROBUST vs SEC-TRUST | Tolerant reading applies to compatible evolution of trusted data. At a trust boundary, strict validation wins. |
| DES-FAIL vs ARC-FAIL | Fail fast inside a process on broken invariants; degrade gracefully across processes on dependency failure. |
| COL-SCOUT vs COL-SEPARATE | Clean up in a separate commit, inside your slice, before or after the behavior change. |
| ARC-GALL vs scale requirements | Start simple unless a stated quality-attribute scenario rules it out; the architect records which one. |
| DES-PREOPT vs ARC-AMDAHL / ARC-LITTLE | Design-time choices (algorithm, data access, number of remote calls, pool sizes from a stated target) are not premature. Micro-optimization waits for a profile. |
| DES-CONV vs DES-EXPL | Follow documented framework conventions for wiring and layout. Domain rules, side effects, and every deviation from convention stay explicit. |
| DES-ITF vs DES-KISS | Use existing narrow types (collection interfaces, standard traits) freely. A new interface needs a boundary, a test seam, or a second real variant. |
| DES-WORSE vs ARC-HYRUM / ARC-REV | Keep the implementation simple behind a stable interface. Spend design effort on public contracts and irreversible decisions. |
| DES-DBC vs SEC-TRUST | Inside a trust boundary, the caller owns the precondition and the callee asserts it. At a trust boundary, the callee validates and parses every input (DES-PARSE). |
