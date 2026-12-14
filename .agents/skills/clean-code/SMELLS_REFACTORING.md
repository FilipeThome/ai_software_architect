# Smells and refactorings

A smell (`SM-`) is a signal that the design may hurt; it is not proof. A refactoring (`RF-`) changes structure without changing observable behavior. Cite the smell in a finding and the refactoring in the fix. Practices (`CC-`) are in [PRACTICES.md](PRACTICES.md); principles (`DES-`, `TST-`, `COL-`) are in [PRINCIPLES.md](../engineering-principles/PRINCIPLES.md).

## Code smells (Fowler and Beck)

The 24 smells of *Refactoring* (2nd edition, 2018), chapter 3.

| ID | Smell | Signal | Refactorings |
| --- | --- | --- | --- |
| SM-NAME | Mysterious Name | You cannot say what a function, variable, or type does from its name | RF-CHANGESIG, RF-RENAME |
| SM-DUP | Duplicated Code | The same expression or structure in two places that change together (DES-DRY) | RF-EXTRACTFN, RF-SLIDE, RF-PULLUP |
| SM-LONGFN | Long Function | Above the [thresholds](PRACTICES.md#measurable-thresholds); comments that label sections | RF-EXTRACTFN, RF-TEMPQUERY, RF-PARAMOBJ, RF-DECOMPOSE, RF-SPLITLOOP, RF-COMMAND |
| SM-LONGPARAM | Long Parameter List | More than three parameters; the same group passed together | RF-PARAMOBJ, RF-WHOLE, RF-PARAMQUERY, RF-FLAG, RF-COMBINECLASS |
| SM-GLOBAL | Global Data | Mutable data any code can read and write | RF-ENCVAR |
| SM-MUTABLE | Mutable Data | A value changed in several places; bugs from unexpected updates (DES-IMMUT) | RF-ENCVAR, RF-SPLITVAR, RF-SEPQUERY, RF-REMOVESETTER, RF-DERIVED, RF-VALUE |
| SM-DIVERGENT | Divergent Change | One module changes for several unrelated reasons (DES-SRP) | RF-SPLITPHASE, RF-MOVEFN, RF-EXTRACTCLASS |
| SM-SHOTGUN | Shotgun Surgery | One change edits many modules (DES-COH) | RF-MOVEFN, RF-MOVEFIELD, RF-COMBINECLASS, RF-SPLITPHASE, RF-INLINEFN, RF-INLINECLASS |
| SM-ENVY | Feature Envy | A function uses another module's data more than its own (DES-GRASP Information Expert) | RF-MOVEFN, RF-EXTRACTFN |
| SM-CLUMPS | Data Clumps | The same fields or parameters always travel together | RF-EXTRACTCLASS, RF-PARAMOBJ, RF-WHOLE |
| SM-PRIMITIVE | Primitive Obsession | Strings and numbers for money, ids, emails, ranges, codes (DES-ILLEGAL) | RF-PRIMOBJ, RF-SUBCLASSES, RF-POLY, RF-EXTRACTCLASS |
| SM-SWITCH | Repeated Switches | The same `switch`/`when` on a type in several places (DES-OCP) | RF-POLY |
| SM-LOOPS | Loops | A loop whose intent a pipeline would state | RF-PIPELINE |
| SM-LAZY | Lazy Element | A function or class that adds a name and nothing else | RF-INLINEFN, RF-INLINECLASS, RF-COLLAPSE |
| SM-SPECULATIVE | Speculative Generality | Hooks, parameters, or abstract types no caller uses (DES-YAGNI) | RF-COLLAPSE, RF-INLINEFN, RF-INLINECLASS, RF-CHANGESIG, RF-DEAD |
| SM-TEMPFIELD | Temporary Field | A field set only in some cases | RF-EXTRACTCLASS, RF-MOVEFN, RF-SPECIAL |
| SM-CHAINS | Message Chains | `a.b().c().d()` navigation (DES-LOD) | RF-HIDEDELEGATE, RF-EXTRACTFN, RF-MOVEFN |
| SM-MIDDLEMAN | Middle Man | Most methods of a class only delegate | RF-REMOVEMIDDLE, RF-INLINEFN, RF-DELEGATE |
| SM-INSIDER | Insider Trading | Two modules exchange internal data (DES-HIDE) | RF-MOVEFN, RF-MOVEFIELD, RF-HIDEDELEGATE, RF-DELEGATE |
| SM-LARGECLASS | Large Class | Too many fields, methods, or lines; prefixes that group fields | RF-EXTRACTCLASS, RF-EXTRACTSUPER, RF-SUBCLASSES |
| SM-ALTCLASSES | Alternative Classes with Different Interfaces | Two classes do the same job with different signatures | RF-CHANGESIG, RF-MOVEFN, RF-EXTRACTSUPER |
| SM-DATACLASS | Data Class | Fields and accessors only, while behavior on them lives elsewhere. Not a smell for a boundary DTO (CC-OBJ-DTO) | RF-ENCRECORD, RF-REMOVESETTER, RF-MOVEFN, RF-SPLITPHASE |
| SM-REFUSED | Refused Bequest | A subclass ignores or rejects what it inherits (DES-LSP) | RF-PUSHDOWN, RF-DELEGATE |
| SM-COMMENTS | Comments | A comment that explains what confusing code does (CC-CMT-WHY) | RF-EXTRACTFN, RF-CHANGESIG, RF-ASSERT |

## Clean Code heuristics (Martin, ch. 17)

Martin's codes (C1, G5, N7, and so on) stay as cross-references. Heuristics that duplicate a Fowler smell point to it.

- **SM-CC-COMMENT — Comment heuristics (C1–C5)**: inappropriate information, obsolete comment, redundant comment, poorly written comment, commented-out code. Fix: delete, rewrite, or replace with code (CC-CMT-WHY, CC-CMT-DEAD).
- **SM-CC-ENV — Environment heuristics (E1–E2)**: the build needs more than one step; the tests need more than one step. Fix: one command for each, in the repository and in CI.
- **SM-CC-FN — Function heuristics (F1–F4)**: too many arguments, output arguments, flag arguments, dead function. Fix: CC-FN-ARGS, CC-FN-OUT, RF-FLAG, RF-DEAD.
- **SM-CC-NAME — Name heuristics (N1–N7)**: names not descriptive, at the wrong level of abstraction, non-standard, ambiguous, too short for a long scope, encoded, or hiding side effects. Fix: CC-NAME-*, RF-RENAME.
- **SM-CC-TEST — Test heuristics (T1–T9)**: insufficient tests, no coverage tool, trivial tests skipped, ignored test as an open question, boundaries untested, bugs not tested exhaustively nearby, failure patterns not read, coverage patterns not read, slow tests. Fix: `testing-strategy`, TST-FIRST.
- **SM-CC-ABSTRACT — Abstraction heuristics (G6, G7, G34)**: code at the wrong level of abstraction; a base class that depends on its derivatives; a function that descends more than one level. Fix: CC-FN-LEVEL, RF-PULLUP, RF-PUSHDOWN, RF-EXTRACTFN.
- **SM-CC-CLUTTER — Clutter heuristics (G9, G12, G25)**: dead code, unused variables and empty constructors, magic numbers. Fix: RF-DEAD, RF-MAGIC.
- **SM-CC-INTENT — Obscured intent (G16, G19, G20, G28, G29)**: dense expressions, no explanatory variables, function names that do not say what they do, unencapsulated or negative conditionals. Fix: RF-EXTRACTVAR, RF-DECOMPOSE, RF-CHANGESIG.
- **SM-CC-COUPLING — Coupling heuristics (G13, G14, G17, G18, G22, G31, G36)**: artificial coupling, feature envy, misplaced responsibility, inappropriate static, logical dependencies not made physical, hidden temporal coupling, transitive navigation. Fix: RF-MOVEFN, RF-EXTRACTCLASS, RF-HIDEDELEGATE; make the order of calls explicit through return values.
- **SM-CC-CONVENTION — Convention heuristics (G11, G24, G27, G32)**: inconsistency, standard conventions not followed, convention used where structure would enforce, arbitrary structure. Fix: CC-FMT-TOOL, the stack style guide, types over naming conventions.
- **SM-CC-BOUNDARY — Boundary and safety heuristics (G3, G4, G26, G33)**: incorrect behavior at boundaries, overridden safeties (disabled warnings, skipped tests), imprecision (floating point for money, unhandled concurrency), unencapsulated boundary conditions. Fix: boundary tests, RF-EXTRACTVAR for `level + 1`, restore the safety.
- **SM-CC-CONFIG — Configurable data buried (G35)**: a default or a constant deep inside low-level code. Fix: move it to the top level or to configuration (`twelve-factor`).
- **SM-CC-POLY — If/else chains over polymorphism (G23)**: see SM-SWITCH.
- **SM-CC-JAVA — Java heuristics (J1–J3)**: long import lists, inherited constants, constants instead of enums. Fix: enums and sealed types; the stack formatter decides imports.

## Test smells

From *xUnit Test Patterns* (Meszaros) and "Refactoring Test Code" (van Deursen, Moonen, van den Bergh, Kok, 2001).

| ID | Smell | Signal | Fix |
| --- | --- | --- | --- |
| SM-T-OBSCURE | Obscure Test | You cannot see cause and effect in the test | Arrange, Act, Assert (TST-AAA); test data builders; RF-EXTRACTFN for setup |
| SM-T-MYSTERY | Mystery Guest | The test depends on an external file, row, or fixture you cannot see | Inline the data or build it in the test |
| SM-T-GENERAL | General Fixture | A shared setup larger than any one test needs | Per-test minimal fixtures |
| SM-T-EAGER | Eager Test | One test checks several behaviors | Split into one behavior per test |
| SM-T-ROULETTE | Assertion Roulette | Several assertions with no message; a failure does not say which | One concept per test; assertion messages |
| SM-T-CONDITIONAL | Conditional Test Logic | `if` or loops inside a test | Parameterized tests; separate tests |
| SM-T-DUP | Test Code Duplication | The same setup or assertion copied across tests | Helpers, builders, custom assertions |
| SM-T-PRODLOGIC | Test Logic in Production | Production code checks whether it runs in a test | Seams (RF-LEG-SEAM); dependency injection |
| SM-T-FRAGILE | Fragile Test | Tests break on refactoring that keeps behavior | Test through the public surface (TST-BEHAV); fewer mocks (TST-DOUBLES) |
| SM-T-ERRATIC | Erratic Test | Passes and fails without a code change | Control time, randomness, order, and concurrency (TST-DET) |
| SM-T-SLOW | Slow Tests | The suite is too slow to run before every commit | Push tests down the pyramid (TST-PYRAMID); fakes at boundaries |
| SM-T-MANUAL | Manual Intervention | A person must act or look for the test to pass | Self-validating tests (TST-FIRST) |

## Refactoring catalog (Fowler)

Names follow the online catalog at refactoring.com, which tracks the 2nd edition. Each row: when to use it.

### Basic

| ID | Refactoring | Use when |
| --- | --- | --- |
| RF-EXTRACTFN | Extract Function | A fragment needs a name that states its intent |
| RF-INLINEFN | Inline Function | The body is as clear as the name, or before re-extracting differently |
| RF-EXTRACTVAR | Extract Variable | A complex expression needs a name |
| RF-INLINEVAR | Inline Variable | The name says no more than the expression |
| RF-CHANGESIG | Change Function Declaration | A function's name or parameters do not match its job (rename, add or remove a parameter) |
| RF-ENCVAR | Encapsulate Variable | Widely used data needs one access point before you change it |
| RF-RENAME | Rename Variable, Rename Field | A name does not reveal intent (CC-NAME-INTENT) |
| RF-PARAMOBJ | Introduce Parameter Object | Parameters travel together |
| RF-COMBINECLASS | Combine Functions into Class | Several functions work on the same data |
| RF-COMBINETRANSFORM | Combine Functions into Transform | Several functions derive values from the same read-only record |
| RF-SPLITPHASE | Split Phase | Code does two sequential things, for example parse then compute |

### Encapsulation and moving features

| ID | Refactoring | Use when |
| --- | --- | --- |
| RF-ENCRECORD | Encapsulate Record | A mutable record is shared widely |
| RF-ENCCOLL | Encapsulate Collection | Callers can change a collection the owner must control |
| RF-PRIMOBJ | Replace Primitive with Object | A primitive carries domain rules (SM-PRIMITIVE) |
| RF-TEMPQUERY | Replace Temp with Query | A temporary holds a value other functions need |
| RF-EXTRACTCLASS | Extract Class | A class does two jobs |
| RF-INLINECLASS | Inline Class | A class no longer does enough |
| RF-HIDEDELEGATE | Hide Delegate | Callers navigate through an object to its collaborator |
| RF-REMOVEMIDDLE | Remove Middle Man | A class only forwards |
| RF-SUBALG | Substitute Algorithm | A clearer algorithm gives the same result |
| RF-MOVEFN | Move Function | A function uses another module's data more than its own |
| RF-MOVEFIELD | Move Field | A field is used more by another type |
| RF-SLIDE | Slide Statements | Related statements are apart |
| RF-SPLITLOOP | Split Loop | One loop does two things |
| RF-PIPELINE | Replace Loop with Pipeline | `map`, `filter`, iterators, or streams state the intent |
| RF-DEAD | Remove Dead Code | Code is never called |

### Organizing data and simplifying conditionals

| ID | Refactoring | Use when |
| --- | --- | --- |
| RF-SPLITVAR | Split Variable | One variable is assigned for two purposes |
| RF-DERIVED | Replace Derived Variable with Query | A stored value can be computed |
| RF-VALUE | Change Reference to Value | An object can be immutable and compared by value |
| RF-MAGIC | Replace Magic Literal | A literal has a meaning a name would state |
| RF-DECOMPOSE | Decompose Conditional | A condition or its branches are hard to read |
| RF-CONSOLIDATE | Consolidate Conditional Expression | Several checks give the same result |
| RF-GUARD | Replace Nested Conditional with Guard Clauses | Special cases hide the normal path |
| RF-POLY | Replace Conditional with Polymorphism | A type switch repeats (SM-SWITCH); in Kotlin, Java 21, and Rust, a sealed type or enum with exhaustive matching can also serve |
| RF-SPECIAL | Introduce Special Case | Many callers check for the same special value, such as null |
| RF-ASSERT | Introduce Assertion | Code assumes a condition it does not state (CC-PP-ASSERT) |

### APIs and inheritance

| ID | Refactoring | Use when |
| --- | --- | --- |
| RF-SEPQUERY | Separate Query from Modifier | A function returns a value and changes state (DES-CQS) |
| RF-PARAMETERIZE | Parameterize Function | Functions differ only by a literal |
| RF-FLAG | Remove Flag Argument | A boolean selects behavior (CC-FN-FLAG) |
| RF-WHOLE | Preserve Whole Object | Several values come from one object |
| RF-PARAMQUERY | Replace Parameter with Query | The callee can get the value itself |
| RF-QUERYPARAM | Replace Query with Parameter | A function reaches for global or unwanted state; makes it pure |
| RF-REMOVESETTER | Remove Setting Method | A field must not change after construction |
| RF-FACTORY | Replace Constructor with Factory Function | Construction needs a name or a choice of type |
| RF-COMMAND | Replace Function with Command | A complex function needs its own state and steps |
| RF-ERRCODE | Replace Error Code with Exception | Callers ignore codes (or use a result type: CC-ERR-TYPE) |
| RF-PRECHECK | Replace Exception with Precheck | The caller can test the condition first |
| RF-PULLUP | Pull Up Method, Pull Up Field | Subclasses duplicate a member |
| RF-PUSHDOWN | Push Down Method, Push Down Field | Only one subclass uses a member |
| RF-SUBCLASSES | Replace Type Code with Subclasses | A type code drives behavior |
| RF-EXTRACTSUPER | Extract Superclass | Two classes share features (prefer RF-DELEGATE when the relation is not is-a) |
| RF-COLLAPSE | Collapse Hierarchy | A subclass adds nothing |
| RF-DELEGATE | Replace Subclass with Delegate, Replace Superclass with Delegate | Inheritance is used to share code (DES-COMP) |

## Safe-refactoring workflow

- **RF-FLOW — Refactor under green tests in small steps**:
  1. Run the tests. All pass. No tests: write characterization tests first (RF-LEG-CHAR).
  2. Name the smell (SM-) you remove and the refactoring (RF-) you apply.
  3. Take one small step. Prefer the IDE's automated refactoring.
  4. Run the tests after each step. Red: revert the step; do not debug forward.
  5. Commit on green. Keep refactoring commits apart from behavior changes (COL-SEPARATE).
  6. Stop when the change you came for is easy.
- **RF-PREP — Preparatory refactoring**: "make the change easy, then make the easy change" (Kent Beck). Fowler names it preparatory refactoring (*Refactoring*, ch. 2). Refactor before the feature, in its own commit.
- **RF-TIDY — Tidy first, when it pays**: small tidyings (guard clauses, dead code, explaining variables, reading order) go before a change only when they make the change cheaper (Beck, *Tidy First?*).

## Legacy code (Feathers)

Legacy code is code without tests. The change algorithm: identify change points, find test points, break dependencies, write tests, then make the change and refactor.

- **RF-LEG-SEAM — Seams**: a seam is a place where you can change behavior without editing that place; its enabling point selects the behavior. Prefer object seams (an interface or an overridable method set at construction) over link and preprocessing seams.
- **RF-LEG-CHAR — Characterization tests**: tests that record what the code does now, not what it should do. Write them before any change; keep them until behavior tests replace them. Approval or golden-master tests are a form of this.
- **RF-LEG-SPROUT — Sprout Method, Sprout Class**: write new behavior as a new, tested function or class, and call it from the legacy code.
- **RF-LEG-WRAP — Wrap Method, Wrap Class**: rename the old function, add a new function with the old name that calls the old one plus the new behavior. Wrap Class is the Decorator form (`design-patterns`).
- **RF-LEG-BREAK — Dependency-breaking techniques**: Extract Interface, Parameterize Constructor, Subclass and Override Method, Extract and Override Call, Introduce Instance Delegator, Encapsulate Global References. Use the smallest one that gets the code into a test harness.
- **RF-LEG-SCRATCH — Scratch refactoring**: refactor freely to learn the code, then throw the changes away.

## Mikado method

- **RF-MIKADO — Mikado method** (Ellnestam, Brolund): for a change too large for one step.
  1. Write the goal at the root of a graph.
  2. Try the goal directly, without planning.
  3. When something breaks, write each missing prerequisite as a child node.
  4. Revert all changes.
  5. Repeat for each prerequisite.
  6. When a leaf succeeds with tests green, commit it and tick it off. Work from leaves to the root.
- Use it with `evolution-migration` for strangler-style migrations: each leaf is a small, releasable commit.

## Sources

- *Refactoring: Improving the Design of Existing Code* (2nd edition 2018), Martin Fowler, with Kent Beck; online catalog at [refactoring.com/catalog](https://refactoring.com/catalog/).
- *Clean Code* (2008), Robert C. Martin, ch. 17 "Smells and Heuristics".
- *xUnit Test Patterns: Refactoring Test Code* (2007), Gerard Meszaros.
- Arie van Deursen, Leon Moonen, Alex van den Bergh, Gerard Kok, "Refactoring Test Code" (XP 2001).
- *Working Effectively with Legacy Code* (2004), Michael Feathers.
- *The Mikado Method* (2014), Ola Ellnestam and Daniel Brolund, [mikadomethod.info](https://mikadomethod.info/).
- *Tidy First?* (2023), Kent Beck.
- *Refactoring to Patterns* (2004), Joshua Kerievsky.
