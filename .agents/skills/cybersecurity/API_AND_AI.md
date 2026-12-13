# API, LLM, and agentic security

## OWASP API Security Top 10 2023

The current API list. Apply it to every REST, GraphQL, or gRPC surface.

| ID | Risk | Check |
| --- | --- | --- |
| API1:2023 | Broken Object Level Authorization | Ownership check on every object id the client sends |
| API2:2023 | Broken Authentication | Token validation, brute-force protection, no credentials in URLs |
| API3:2023 | Broken Object Property Level Authorization | No mass assignment; response DTOs expose only allowed fields |
| API4:2023 | Unrestricted Resource Consumption | Pagination limits, payload size limits, rate limits, timeouts, GraphQL depth and cost limits |
| API5:2023 | Broken Function Level Authorization | Admin and internal operations are authorized by role on the server |
| API6:2023 | Unrestricted Access to Sensitive Business Flows | Anti-automation on purchase, signup, and voucher flows |
| API7:2023 | Server Side Request Forgery | Allow-list for outbound URLs supplied by clients |
| API8:2023 | Security Misconfiguration | CORS, headers, verbose errors, unused HTTP methods |
| API9:2023 | Improper Inventory Management | Every exposed version and environment is known; old versions retired |
| API10:2023 | Unsafe Consumption of APIs | Validate and bound data from third-party APIs as untrusted input |

## OWASP Top 10 for LLM Applications 2026

Apply when the change calls a language model, builds prompts, or uses retrieval.

| ID | Risk | Control |
| --- | --- | --- |
| LLM01:2026 | Prompt Injection | Treat all model input from users, documents, tools, images, or audio as untrusted; separate instructions from data; never let model output authorize an action by itself |
| LLM02:2026 | Sensitive Information Disclosure | Do not send secrets or unneeded personal data to the model; filter outputs; respect tenant boundaries in retrieval |
| LLM03:2026 | Excessive Agency | Least privilege for tools; human approval for irreversible actions; narrow tool scopes |
| LLM04:2026 | Supply Chain | Pin and verify models, datasets, and plugins; know their provenance |
| LLM05:2026 | Data and Model Poisoning | Control training and fine-tuning data; validate retrieval sources |
| LLM06:2026 | Unbounded Consumption | Token, rate, and cost limits per user; timeouts |
| LLM07:2026 | Misinformation | Ground answers in sources; show uncertainty; human review for high-stakes output |
| LLM08:2026 | Hidden Context Exposure | Assume system prompts and hidden context can leak; keep secrets and authorization logic out of them |
| LLM09:2026 | Vector and Embedding Weaknesses | Access control on vector stores, per-tenant partitioning, validation of embedded content |
| LLM10:2026 | Improper Output Handling | Treat model output as untrusted input: encode, validate, and never execute or query with it directly |

## OWASP Top 10 for Agentic Applications 2026

Apply when the change builds an agent that plans, keeps memory, calls tools, or talks to other agents. This repository's own agents fall under it.

| ID | Risk | Control |
| --- | --- | --- |
| ASI01 | Agent Goal Hijack | Untrusted content cannot change the goal; instructions only from the principal |
| ASI02 | Tool Misuse and Exploitation | Allow-listed tools with validated arguments; dry-run or approval for destructive calls |
| ASI03 | Identity and Privilege Abuse | Each agent has its own identity and least-privilege credentials; no shared admin tokens |
| ASI04 | Agentic Supply Chain Vulnerabilities | Pin and review tools, MCP servers, plugins, and prompts the agent loads |
| ASI05 | Unexpected Code Execution (RCE) | Sandbox generated code; no `eval` of model output |
| ASI06 | Memory & Context Poisoning | Validate what enters long-term memory; provenance on stored facts |
| ASI07 | Insecure Inter-Agent Communication | Authenticate and authorize agent-to-agent messages; integrity checks |
| ASI08 | Cascading Failures | Limits, timeouts, and circuit breakers between agents; stop on repeated failure |
| ASI09 | Human-Agent Trust Exploitation | Show what the agent will do before it acts; never present guesses as facts |
| ASI10 | Rogue Agents | Monitoring, audit trails, and a kill switch; scope that cannot grow at runtime |
