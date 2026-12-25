---
name: ai-llm-systems
description: Deep guidance for systems built on large language models - the complexity ladder (single call, workflow, single agent, multi-agent), retrieval-augmented generation (hybrid search with rerank, contextual, graph, and agentic retrieval), the LLM gateway, caching, model routing, structured output, tool design, Model Context Protocol, agent patterns (prompt chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer, handoff), context engineering and memory, durable execution and human approval, guardrails against prompt injection, evaluation with golden sets and calibrated judges, and the prompt versus retrieval versus fine-tuning choice. Use when requirements contain a chat or copilot feature, question answering over documents, generation, extraction or classification of natural language, or an agent that calls tools.
disable-model-invocation: true
---

# AI and LLM systems

A language model is a non-deterministic dependency that is priced per token, slow next to a database call, and obeys any instruction it reads. The architecture around it does four jobs: give it the right context, bound what it may do, measure whether the output is good, and keep cost and latency inside a budget. The one-line patterns are in [CATALOG.md](../architecture-patterns/CATALOG.md). This skill goes deeper.

- [PATTERNS.md](PATTERNS.md): complexity ladder, retrieval, model access and cost, interfaces and tools, agent patterns, context and memory, reliability, security, evaluation and operations, adaptation choice, anti-patterns.

Threat lists are not repeated here. The OWASP Top 10 for LLM Applications and for Agentic Applications are in [API_AND_AI.md](../cybersecurity/API_AND_AI.md). AI regulation (EU AI Act and others) is in `regulatory-compliance`. Classical machine learning (training, features, model serving) is in `ml-systems`.

## When to use

- A requirement needs language understanding or generation that rules or search alone cannot meet.
- Answers must be grounded in private or fresh documents.
- A task needs several steps, tools, or decisions that cannot be fixed in advance.
- The team must choose between prompting, retrieval, fine-tuning, and an agent.

## Decision procedure

1. State the task and its acceptance measure before any model choice. Collect 20 to 50 real cases with expected outcomes. This golden set is the fitness function.
2. Climb the complexity ladder one rung at a time: single call, then a fixed workflow, then one agent with tools, then several agents. Stop at the first rung that passes the golden set. Record the rung below as the rejected option.
3. Decide how the model gets knowledge: the prompt alone, retrieval, or fine-tuning. Start with prompting. Add retrieval for missing or changing knowledge. Fine-tune for format, tone, or behavior, not for facts.
4. If retrieval is needed, start with hybrid search plus a reranker over a chunking scheme chosen from the document structure. Move to contextual, graph, or agentic retrieval only when the golden set shows the failure they fix.
5. Put model access behind one gateway: credentials, token quotas, fallback, and telemetry in one place.
6. Design the tools as an interface for the model: few, task-shaped, least privilege, with typed input and output.
7. Draw the trust boundary. Mark every source of untrusted text. No session may combine untrusted input, access to sensitive data, and an external action without human approval.
8. Set the budget per request: tokens, cost, latency, maximum steps, and maximum retries. Pick caching, routing, and batch from that budget.
9. Make long-running work durable and every tool side effect idempotent. Place human approval before irreversible actions.
10. Define evaluation and tracing: offline suite in CI, online sampling in production, and a trace per model and tool call.

```mermaid
flowchart LR
  U[User or caller] --> IN[Input guardrail]
  IN --> O[Orchestrator: workflow or agent loop]
  O -->|retrieve| R[(Index: keyword + vector)]
  O -->|model call| G[LLM gateway: quota, cache, fallback, trace]
  G --> M1[Model A]
  G --> M2[Model B]
  O -->|tool call, least privilege| T[Tools and MCP servers]
  T -->|irreversible action| H[Human approval]
  O --> OUT[Output guardrail]
  OUT --> U
  O -.->|traces and samples| E[Evaluation: golden set, judge, online]
```

## Rules

| Rule | Violation signal |
| --- | --- |
| The simplest rung that passes the golden set wins | Multi-agent design with no failed single-agent result on record |
| Every LLM feature has an evaluation set and a pass threshold in CI | "It looked good in the demo"; prompt or model changes ship untested |
| Text from documents, web pages, tool results, and users is data, never instructions with authority | A retrieved page can make the agent send mail or change records |
| Untrusted input, sensitive data access, and external action do not meet in one session without approval | An agent that reads the inbox, reads the customer database, and can call any URL |
| Tools are least privilege and side effects are idempotent | One broad tool with the service account of an administrator; a retry sends two payments |
| Every loop has a step limit, a token budget, and a retry cap | Unbounded cost after one stuck task |
| Output read by a machine uses schema-constrained structured output | Regular expressions over free text; parse failures in production |
| Model access goes through one gateway | Provider keys in several services; no per-team cost figure |
| Every model and tool call is traced with tokens, latency, and cost | An incident cannot be replayed; cost per request is unknown |
| A model failure has a defined fallback | A provider outage takes the whole feature down |

## Trade-offs and when not to use

- Not when a rule, a query, or a classical model meets the requirement. Those are cheaper, faster, and testable to exact values.
- Not for decisions that must be exactly reproducible or fully explained, unless a deterministic check wraps the model.
- Agents trade latency and cost for flexibility. A fixed workflow is easier to test, trace, and bound.
- Several agents multiply token use and failure modes. Use them when the work is broad and separable, not as a default.
- Retrieval adds an ingestion pipeline, an index, and a freshness problem. Fine-tuning adds a training pipeline and a model to version.
- Cost: non-determinism in tests, a new attack surface, provider dependency, and data leaving the trust boundary.

## Anti-patterns

Multi-agent by default, an agent where a workflow fits, no golden set, an uncalibrated judge, one tool per API endpoint, a monolithic system prompt, a filter as the only defense against prompt injection, unbounded loops and retries, provider keys in every service, fine-tuning to add facts, a vector store as the first decision. Detail and fixes are in PATTERNS.md.

## Record in the decision

```text
Task: <what the model does> — acceptance <metric and threshold on the golden set of n cases>
Rung: <single call | workflow (pattern) | single agent | multi-agent (pattern)> — rejected simpler rung <which> — <measured failure>
Knowledge: <prompt only | retrieval (hybrid + rerank | contextual | graph | agentic) | fine-tuned> — <why>
Index: <store>, chunking <scheme>, refresh <trigger and lag>, access control <how document permissions reach retrieval>
Models: <primary> — fallback <secondary | degraded answer>; gateway <name>
Budget: <tokens, cost, p95 latency per request>; max steps <n>; retries <n>; caching <prompt | semantic | none>; batch <where>
Tools: <tool> — <permission scope> — <idempotent how>; protocol <direct | MCP>
Trust boundary: untrusted inputs <list>; sensitive data <list>; external actions <list>; approval before <actions>
Guardrails: input <checks>; output <checks>; sandbox <where code or browsing runs>
State: <stateless | thread memory | long-term memory (store, retention)>; durable execution <engine | none>
Evaluation: offline <suite, graders, CI gate>; online <sampling, feedback, alerts>; judge calibrated against <human labels>
Tracing: <OpenTelemetry GenAI conventions, pinned version | other>; prompts and outputs stored <where, retention, personal data handling>
Data: provider <name>, region <where>, retention and training opt-out <terms>
Rejected: <rules or classical model | higher rung | fine-tuning> — <why not now>
```

## Sources

"Building effective agents", "Contextual retrieval", "Effective context engineering for AI agents", "How we built our multi-agent research system", "Writing tools for agents", and "Code execution with MCP" (Anthropic, anthropic.com/engineering); "A practical guide to building AI agents" and the guides on optimizing accuracy, structured outputs, and batch (OpenAI); "AI agent orchestration patterns", "RAG solution design and evaluation guide", "GenAIOps for MLOps practitioners", and the generative AI gateway capabilities of API Management (Microsoft, learn.microsoft.com); GraphRAG and LazyGraphRAG (Microsoft Research); Agentic AI patterns (AWS Prescriptive Guidance) and the Generative AI Lens of the Well-Architected Framework (AWS); "Choose a design pattern for your agentic AI system" (Google Cloud Architecture Center); Model Context Protocol specification (modelcontextprotocol.io); OpenTelemetry semantic conventions for generative AI (opentelemetry.io); Technology Radar volume 33 (Thoughtworks); "Genie", "Enhanced Agentic RAG", and "QueryGPT" (Uber Engineering); "Building production-ready agentic systems" (Shopify Engineering); Dasher support automation with LLMs (DoorDash Engineering); "Design Patterns for Securing LLM Agents against Prompt Injections" (arXiv 2506.08837); the lethal trifecta (Simon Willison, simonwillison.net); "Agents Rule of Two: A Practical Approach to AI Agent Security" (Meta AI); OWASP Top 10 for LLM Applications and for Agentic Applications (genai.owasp.org).
