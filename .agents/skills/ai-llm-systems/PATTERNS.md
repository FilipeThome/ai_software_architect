# AI and LLM system patterns in depth

Read only the sections the decision needs. Each line states what the pattern is, when to use it, and when to avoid it. "Published by" names an organization that documents the pattern in its own engineering material; it is evidence that the pattern is in production use, not a reason to adopt it.

## Complexity ladder

Climb only when the golden set fails on the rung below.

| Rung | What it is | Use when | Cost |
| --- | --- | --- | --- |
| 1. Single call | One prompt, optionally with retrieval and examples | The task fits one step | Lowest; easiest to test |
| 2. Workflow | Model calls on a path fixed in code | The steps are known in advance | Predictable latency and cost |
| 3. Single agent | One model chooses tools in a loop until a stop condition | The steps cannot be fixed in advance | Variable cost; needs step limits and a sandbox |
| 4. Multi-agent | Several agents with separate contexts and roles | The work is broad and separable, or contexts would overflow | Several times the tokens; coordination failures |

Published by Anthropic, OpenAI, Microsoft, and Google in near-identical form: use the lowest level of complexity that works.

## Retrieval

- **Naive retrieval-augmented generation (RAG)**: embed chunks, take the nearest k, put them in the prompt. Use as the first baseline and for a small corpus. Avoid for multi-hop questions, exact identifiers, or policy-critical answers.
- **Hybrid search with rerank**: keyword search (BM25) and vector search in parallel, rank fusion, then a reranker keeps the best few. Use as the default production retrieval, and whenever exact terms, codes, or names matter. Avoid when the latency budget has no room for the rerank hop. Published by Anthropic, Microsoft.
- **Contextual retrieval**: a model writes a short context for each chunk before it is embedded and indexed. Use when chunks lose their meaning outside the document. Avoid when ingestion cost is the limit; pair it with prompt caching. Published by Anthropic.
- **GraphRAG**: a model builds an entity graph and community summaries at indexing time; queries use the graph. Use for questions about themes across the whole corpus. Avoid for a small corpus or when indexing cost is not justified. Published by Microsoft Research.
- **Agentic retrieval**: an agent rewrites the query, chooses sources, and judges the retrieved context before answering. Use when one retrieval pass fails the golden set. Avoid when one pass already passes; every extra step costs latency. Published by Uber.
- **Just-in-time retrieval**: the agent explores with tools (file read, search, queries) instead of a prebuilt index. Use for fresh or navigable data such as code and tickets. Avoid for latency-critical lookups; a hybrid with an index is common. Published by Anthropic.
- **Structured retrieval (text to query)**: the model writes SQL or an API call and the system runs it. Use when the answer is in tables. Avoid without a read-only role, a row limit, and schema pruning. Published by Uber (QueryGPT).

### Indexing pipeline

1. Extract: keep layout, tables, and headings; plain text extraction of a PDF loses structure.
2. Chunk by document structure: sections for manuals, functions for code, rows or records for tables. One idea per chunk. One chunk size for every document type is a defect.
3. Enrich: title, source, date, owner, access control list, and optionally a generated context.
4. Index: keyword and vector. Prefer the vector capability of a database the platform already runs; move to a dedicated store on measured scale or filtering needs.
5. Refresh: define the trigger (event, schedule) and the accepted lag. Delete from the index when the source is deleted.

Rules: document permissions travel with the chunk and are enforced at query time, not by the prompt. Retrieval quality is evaluated on its own (recall and precision at k) before answer quality.

## Model access, cost, and latency

- **LLM gateway**: one internal endpoint for credentials, token quotas per team, load balancing, fallback, and telemetry. Use with more than one team or provider. Avoid for a single-application prototype. Published by Microsoft, AWS.
- **Fallback chain**: a second model or provider, then a degraded answer. Use for any user-facing feature. Test the fallback path regularly; an unexercised fallback fails when needed (see `resilience-at-scale`).
- **Prompt caching**: the provider caches a stable prompt prefix (tools, system prompt, documents). Use for long stable prefixes. Keep volatile content after the cached part.
- **Semantic cache**: return a stored answer when a new request is similar enough to an earlier one. Use for repetitive, non-personal questions. Avoid for personalized or tenant-specific answers; the cache key must include the tenant and the permissions.
- **Model router**: a classifier sends each request to the cheapest model expected to answer it well. Use for traffic of mixed difficulty. Avoid when one model is needed for consistent behavior.
- **Model cascade**: try the small model, check the result with a deterministic test, escalate on failure. Use when the check is cheap and reliable. Avoid when escalation is the common case.
- **Downsizing**: reach the quality target on the strongest model first, then move down while the golden set still passes. Published by OpenAI.
- **Batch interface**: asynchronous jobs at a lower price with a long completion window. Use for evaluations, backfills, and enrichment. Avoid on interactive paths.
- **Streaming**: send tokens as they are produced. Use for interactive text. Output guardrails must then work on partial text or hold the stream.
- **Budgets**: a token, cost, step, and retry limit per request and per tenant, enforced at the gateway.

## Interfaces and tools

- **Structured output**: the provider constrains decoding to a JSON Schema. Use for every output a program reads. Keep the schema inside the supported keyword subset.
- **Tool use (function calling)**: the model returns a typed call, the application runs it and returns the result. The application, not the model, holds the credentials and checks authorization.
- **Tool design**: a few task-shaped tools with clear names, typed parameters, and compact results. Avoid one tool per API endpoint; it floods the context and confuses selection. Published by Anthropic; Thoughtworks lists naive API-to-MCP conversion on Hold.
- **Model Context Protocol (MCP)**: an open protocol between a host and servers that expose tools, resources, and prompts; remote servers use OAuth. Use for tool integrations shared across applications and teams. Avoid exposing a human-oriented API unchanged; treat every third-party server as untrusted code and untrusted text.
- **Central tool server with per-task subsets**: one governed catalog, and each task receives only the tools it needs.
- **Code execution over tools**: the agent writes code against tool APIs and runs it in a sandbox, so intermediate data stays out of the context. Use with many tools or large intermediate results. Avoid without an isolated sandbox. Published by Anthropic.
- **Agent-to-agent protocol (A2A)**: emerging: agents publish a card and exchange tasks across team or vendor boundaries. Evaluate for cross-organization agents; inside one system a function call is simpler.

## Agent patterns

Workflows (path fixed in code):

- **Prompt chaining**: fixed steps, each a model call, with checks in code between them. For tasks that decompose cleanly.
- **Routing**: a classifier selects a specialized prompt, model, or toolset. For distinct request categories.
- **Parallelization**: fan out independent subtasks or the same task several times, then merge or vote. Watch token spikes and provider rate limits.
- **Evaluator-optimizer (reflection, maker-checker)**: one call generates, another criticizes, loop. Only with a clear criterion and an iteration cap.
- **Deterministic and agentic nodes**: fixed steps (fetch context, lint, test, open a pull request) in code, the open-ended step agentic.

Agents (path chosen by the model):

- **Tool loop (ReAct)**: one agent reasons, calls a tool, reads the result, repeats. For open-ended tasks in a sandbox with stop conditions.
- **Plan-and-execute**: the model writes a plan; code executes and tracks it; the model revises on failure. When progress must be visible and resumable.
- **Orchestrator-workers (supervisor, agents as tools)**: a lead agent plans at run time and delegates to workers with their own contexts. For broad, separable research or analysis. Avoid for tightly coupled subtasks; delegation prompts must carry the full brief. Published by Anthropic, OpenAI, Google.
- **Handoff (decentralized)**: control passes between peer agents by specialty. For triage flows. Guard against handoff loops. Published by OpenAI, Microsoft.
- **Specialized narrow agents with a human checkpoint**: each agent does one small step (classify intent, pick tables, generate the query) and a person confirms the risky choice. Published by Uber.
- **Blackboard**: agents read and write a shared task ledger; see the style in [STYLES.md](../architecture-patterns/STYLES.md).

## Context and memory

- **Context engineering**: choose on every call what enters the context: instructions, retrieved facts, tool results, history. The context is a budget; more text lowers accuracy and raises cost.
- **Compaction**: summarize older turns and drop raw tool output when the window fills.
- **Structured notes**: the agent keeps a progress file or task list outside the context and rereads it.
- **Sub-agent isolation**: a worker explores in its own context and returns only a summary.
- **Just-in-time instructions**: guidance returned with a tool result instead of a larger system prompt; it also keeps the cached prefix stable. Published by Shopify.
- **Short-term memory**: conversation or thread state, checkpointed per step.
- **Long-term memory**: facts kept across sessions in a store with retention and deletion rules. Every stored memory is untrusted input on the next read (memory poisoning), and may be personal data.

## Reliability

- **Durable execution**: the agent loop runs as a workflow whose steps are recorded and replayed after a crash; model and tool calls are retried activities. Use for long-running tasks and waits for people. See the workflow engine entry in CATALOG.md.
- **Checkpoint and resume**: state saved per step so a task continues after an interrupt.
- **Human in the loop**: approval before irreversible actions, escalation after a retry cap, and a person as the final fallback. The interrupted step may run again, so its side effects must be idempotent.
- **Step, time, and cost limits**: every loop ends on a limit with a defined answer.
- **Deterministic verification**: schema validation, tests, linters, and business rules check model output before it has an effect.

## Security

The threat catalogs are in [API_AND_AI.md](../cybersecurity/API_AND_AI.md). These are the architecture patterns that answer them.

- **Trust boundary on text**: mark every source the model reads that an attacker can influence: user input, documents, web pages, email, tool results, memory.
- **Lethal trifecta, Rule of Two**: a session holds at most two of: untrusted input, access to private data, and the ability to communicate or act externally. The third needs human approval. Published by Simon Willison, Meta. Necessary, not sufficient.
- **Dual model (privileged and quarantined)**: the model with tool access never reads untrusted text; a quarantined model reads it and returns only typed values. Use for agents that process external content and act.
- **Plan then execute, fixed plan**: the plan is made before untrusted content is read, so that content cannot add steps.
- **Layered guardrails**: input checks (injection, abuse, personal data), output checks (leaks, unsafe content, grounding), and tool-call checks; cheap checks first, a model-based check only for flagged cases. Published by OpenAI, DoorDash.
- **Least-privilege tools, sandbox, grounding**: the controls are listed with the OWASP entries in API_AND_AI.md; the architecture decides where they run: tools act with the calling user's permissions, generated code and browsing run in an isolated environment with an egress allowlist, and answers cite retrieved sources.

A filter alone does not stop prompt injection. The design must hold when the model is fully controlled by the attacker's text.

## Evaluation and operations

- **Golden set**: real cases with expected outcomes, started small and grown from production failures. Separate a regression suite (must stay green) from a capability suite (tracks progress). Published by Anthropic, Uber.
- **Graders**: code-based checks first (exact match, schema, tests), then a model-based judge, then people for calibration.
- **Calibrated judge**: a model grades outputs against a rubric, and its agreement with human labels is measured before it gates anything. Published by Shopify, DoorDash.
- **Simulated users**: scripted or model-driven conversations run before release.
- **Online evaluation**: sample production traces, grade them, track user feedback, and run A/B tests on prompt and model changes.
- **Evaluation gate**: a prompt, model, or tool change ships only when the offline suite passes.
- **Tracing**: one trace per request with a span per model and tool call, carrying tokens, latency, cost, and model version; OpenTelemetry generative AI conventions are still in development, so pin the version. General observability is in `cloud-well-architected`.
- **Prompt and configuration versioning**: prompts, tool definitions, and model identifiers are versioned and reviewed like code; delivery practice is in `delivery-practices`.
- **Model upgrade procedure**: a provider retires models; rerun the suite on the candidate before the date.

## Prompting, retrieval, or fine-tuning

| Need | First choice | Why |
| --- | --- | --- |
| Better instructions, format, or examples | Prompting with examples and structured output | Cheapest to change and to test |
| Knowledge the model lacks, or that changes | Retrieval | Facts stay in a store that can be updated, cited, and access-controlled |
| A consistent style, format, or narrow behavior at high volume | Fine-tuning | Shorter prompts and lower latency once behavior is stable |
| Lower cost at steady quality | Smaller model, caching, routing, batch | No training pipeline to own |

Evaluate before each step. Fine-tuning does not reliably add facts, and combining it with retrieval needs its own evaluation.

## Anti-patterns

| Anti-pattern | Signal | Fix |
| --- | --- | --- |
| Multi-agent by default | Several agents, no record of a failed simpler design | Start at rung 1; climb on measured failure |
| Agent where a workflow fits | The same path every run, with agent latency and cost | Fix the path in code |
| No golden set | Quality argued from examples | Collect 20 to 50 real cases first |
| Uncalibrated judge | A model grades outputs and nobody checked it against people | Measure agreement; adjust the rubric |
| One tool per endpoint | Dozens of tools; wrong tool chosen | A few task-shaped tools |
| Monolithic system prompt | Thousands of tokens of rules for every case | Route, or give instructions just in time |
| Filter-only injection defense | A classifier in front, full privileges behind | Remove one leg of the trifecta |
| Unbounded loop or retry | Cost spikes on a stuck task | Step, token, and retry limits |
| Keys in every service | No cost per team; no central fallback | Gateway |
| Fine-tuning for facts | Retraining when a document changes | Retrieval |
| Vector store first | Store chosen before the retrieval need is known | Decide the retrieval pattern, then the store |
| Prompt as access control | "Do not reveal other tenants' data" in the prompt | Enforce permissions at retrieval and in tools |
