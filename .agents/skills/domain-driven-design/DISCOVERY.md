# Discovery

Discovery turns requirements into events, language, boundaries, and aggregates. Humans run these workshops with sticky notes. An AI architect simulates them from written requirements, then shows the result to the user to confirm.

Simulation rules:

- Quote the requirement line behind every event, command, and policy. No source line: mark it as an assumption.
- Every gap or conflict becomes a hot spot. Never resolve a hot spot silently.
- Show the output as text tables or Mermaid. Ask the user only the hot-spot questions that change a boundary or an invariant.
- Stop at the level the change needs. A small change in a known context skips Big Picture.

## Which technique

| Technique | Answers | Use when | Output |
| --- | --- | --- | --- |
| EventStorming Big Picture | What happens across the business; where boundaries are | New product, new module, unclear scope | Event timeline, pivotal events, candidate contexts, hot spots |
| EventStorming Process Level | How one process runs, step by step | One context or flow needs design | Commands, policies, read models, external systems per event |
| EventStorming Design Level | Which aggregate decides | Core context before code | Aggregates, invariants, events per command |
| Domain Storytelling | Who does what with what, in order | Actors and work objects are unclear; legacy as-is processes | Numbered pictographic stories, as-is and to-be |
| Example Mapping | Which rules and edge cases a story has | One user story before implementation | Rules, examples, questions per story |
| Event Modeling | How screens, commands, events, and views connect over time | Information-system design, CQRS or event-sourced flows | Blueprint with swimlanes and slices |

## EventStorming

### Sticky colors (Brandolini notation)

| Color | Element | Grammar | Example |
| --- | --- | --- | --- |
| Orange | Domain event | Past tense, business fact | `Order Placed` |
| Blue | Command | Imperative, intent | `Place Order` |
| Small yellow | Actor / user | Role | `Customer` |
| Large pale yellow | Aggregate (Design Level; some teams call it "system" or "constraint") | Noun | `Order` |
| Lilac / purple | Policy | "Whenever <event>, then <command>" | `Whenever Payment Captured, then Ship Order` |
| Pink (large) | External system | Name | `Payment Gateway` |
| Green | Read model / information | What the actor sees to decide | `Cart Summary` |
| Red / hot pink (rotated) | Hot spot | Question, conflict, risk | `What if stock runs out after payment?` |
| Pale green / white | Opportunity, value | Note | `Upsell here` |

### Grammar

```mermaid
flowchart LR
    RM[Read model] --> A[Actor]
    A --> C[Command]
    ES[External system] --> C
    C --> AG[Aggregate / system]
    AG --> E[Domain event]
    E --> P[Policy]
    P --> C2[Next command]
    E --> RM2[Read model]
```

Read it as: an actor, informed by a read model, issues a command to an aggregate, which emits an event; a policy reacts to the event with the next command.

### Big Picture: simulated steps

1. **Chaotic exploration.** Read every requirement. Extract every business fact as a past-tense event. One event per state change the business cares about. Ignore technical events (`Row Inserted`, `Cache Refreshed`).
2. **Enforce the timeline.** Order events left to right. Parallel flows go in separate lanes.
3. **Pivotal events.** Mark events after which responsibility, language, or actors change (`Order Placed`, `Shipment Dispatched`). Draw vertical lines there.
4. **People and systems.** Add actors and external systems to each event.
5. **Hot spots.** Add a hot spot for each missing rule, contradiction, vague word ("quickly", "usually"), or unknown actor.
6. **Problems and opportunities.** Note where the requirements state pain or value.
7. **Name the areas.** Group events between pivotal lines. Name each group by the language used there. These are candidate bounded contexts.

Output table:

```text
| # | Event | Actor | External system | Source line | Area | Hot spot |
| 1 | Cart Created | Customer | - | R3 | Shopping | - |
| 2 | Order Placed | Customer | - | R4 | Ordering | Can a guest place an order? |
| 3 | Payment Captured | - | Payment Gateway | R7 | Payments | Partial capture? |
```

### Process Level: simulated steps

For one area at a time:

1. For each event, find the trigger: a command from an actor, a policy, an external system, or time (`End Of Day Reached`).
2. For each command, add the read model the actor needs to decide.
3. For each automatic reaction, write a policy as "Whenever X, then Y". Ask: is there a human in the loop? Is there a delay?
4. Walk the flow left to right. Every event must have a cause. Every command must produce an event or a failure event (`Payment Refused`).
5. Add failure and compensation paths. Unhappy paths are where most rules hide.
6. Mark hot spots where a policy is unclear or a read model has no source.

### Design Level: simulated steps

For core areas only:

1. Group commands and events by the data that must be consistent when the command runs.
2. Name the aggregate (large yellow) between each command and its events.
3. Write the invariants the aggregate checks before emitting the event.
4. Apply the sizing procedure in [TACTICAL.md](TACTICAL.md#sizing-procedure). Split aggregates where the business accepts delay.
5. Check that each command changes one aggregate. If not, split with a policy between them.

```text
| Command | Aggregate | Invariants checked | Events on success | Events on failure |
| Place Order | Order | has lines; total <= credit limit | Order Placed | Order Rejected |
| Reserve Stock | StockItem | available >= requested | Stock Reserved | Stock Shortage |
```

## Domain Storytelling

A domain expert tells a concrete story; the modeller draws it as numbered sentences: actor, activity, work object, other actor.

Notation: actor (person, group, system) icon; work object (document, thing, information) icon; activity as an arrow with a verb; a sequence number on each activity; annotations for variations.

Simulated steps:

1. Pick one concrete scenario from the requirements. Use real names and values ("Ana orders 3 books").
2. Write it as numbered sentences: `1. Customer sends order to Shop.` `2. Shop checks stock in Warehouse system.`
3. Keep the scope fine-grained (one scenario) and the point in time explicit: as-is (today) or to-be (target).
4. Draw a boundary around activities that use the same language and actors; these are candidate contexts.
5. Write a second story for the main variation. Do not draw branches; a new story is cheaper.

```mermaid
flowchart LR
    C((Customer)) -- "1 sends order" --> S[Shop]
    S -- "2 checks stock of books" --> W[Warehouse system]
    S -- "3 sends invoice" --> C
    C -- "4 pays invoice" --> B[Bank]
```

Use it to confirm actors and work objects before EventStorming, or with stakeholders who think in steps, not events.

## Example Mapping

One story at a time, about 25 minutes per story in a workshop.

| Card | Color | Content |
| --- | --- | --- |
| Story | Yellow | The user story |
| Rule | Blue | An acceptance criterion or business rule |
| Example | Green | A concrete case that illustrates one rule ("Friends" episodes: "The one where...") |
| Question | Red | An unknown that blocks the rule |

Simulated steps:

1. Write the story.
2. Extract each rule from the acceptance criteria and domain text.
3. Under each rule, write at least one passing and one failing example with concrete values.
4. Turn every ambiguity into a question.
5. Read the map: many rules means split the story; many questions means not ready; no examples means the rule is not understood.

Rules found here become invariants in [TACTICAL.md](TACTICAL.md#invariants). Examples become acceptance tests.

## Event Modeling

A blueprint on a timeline with horizontal swimlanes: UI or wireframes at the top, commands (blue) and read models (green) in the middle, events (orange) at the bottom grouped by stream or context.

Four patterns build every model:

| Pattern | Shape |
| --- | --- |
| Command | UI -> command -> event(s) |
| View | event(s) -> read model -> UI |
| Automation | event -> read model (todo list) -> processor -> command -> event |
| Translation | external event -> processor -> command -> internal event |

Simulated steps:

1. Brainstorm events (as in Big Picture).
2. Arrange them as a plot over time.
3. Add a screen or API for each actor step.
4. Connect commands into events and events into read models.
5. Check completeness: every field shown on a screen traces back to an event that carried it. Missing source: a missing event.
6. Cut vertical slices: one command or one view per slice. Each slice is an independent unit of work and a natural Given-When-Then test.
7. Group events by swimlane; swimlanes are candidate contexts or streams.

Use it when the design will use CQRS or event sourcing, or when the team needs slice-sized work items.

## From storming output to design

| Storming output | Becomes |
| --- | --- |
| Area between pivotal events | Candidate bounded context ([STRATEGIC.md](STRATEGIC.md#bounded-contexts)) |
| Words used in one area | Ubiquitous language glossary for that context |
| Event that crosses an area boundary | Integration event in the published language |
| Policy across areas | Event subscriber, saga, or process manager |
| Policy inside one area | Domain event handler or a step in the use case |
| Command | Application service method (use case, inbound port) |
| Large yellow with invariants | Aggregate root |
| Read model | Query or projection; candidate for CQRS when many |
| External system | Driven port plus adapter; ACL when its model differs |
| Hot spot | Question to the user, or an assumption in the decision |
| Actor | Role for authorization; input to the threat model |
| Time-triggered event | Scheduler as a driving adapter |

Procedure:

1. Draft contexts from areas. Merge areas that share most language and one owner. Split an area where one noun has two meanings.
2. Check each context against the canvas fields. Drop contexts with no business decisions into a neighbour or mark them supporting.
3. For every cross-area arrow, pick a context-map pattern.
4. Run Design Level only on core contexts. Derive aggregates and invariants.
5. Walk one end-to-end scenario through the result. Every step must land in exactly one context and one aggregate.
6. List hot spots with owners. Bring the blocking ones to the user before the decision is final.

## Discovery anti-patterns

- Technical events (`Record Saved`) on the board: they hide the business fact.
- Starting with aggregates: boundaries follow from events, not the reverse.
- Resolving hot spots by guess: record them; ask.
- One giant flow: split by pivotal events.
- CRUD verbs (`Update Customer`): ask what the business calls the change (`Address Corrected`, `Customer Relocated`).
- Skipping unhappy paths: failure events carry most of the rules.
