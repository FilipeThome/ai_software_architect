---
name: api-design
description: Deep guidance for designing APIs as contracts - API-first, choosing REST, gRPC, GraphQL, webhooks, or AsyncAPI, resource modeling, HTTP semantics per RFC 9110, problem details per RFC 9457, pagination, filtering, idempotency keys, ETag concurrency, versioning and deprecation with the Sunset header, backward compatibility, OpenAPI 3.1, OAuth 2.1 and OIDC scopes, rate limits, gateway and BFF, public vs internal APIs, governance with Spectral, and a review checklist. Use when the requirements add or change an API, when the architect must choose an API style, or when a decision publishes a contract to another team, a partner, or the public.
disable-model-invocation: true
---

# API design

An API is a contract that outlives its implementation. Design it before the code, from the consumer's use cases, and change it only in compatible steps. The one-line integration patterns are in [CATALOG.md](../architecture-patterns/CATALOG.md#integration). This skill goes deeper.

- [REFERENCE.md](REFERENCE.md): style selection, resource modeling, HTTP semantics, errors, pagination, filtering, idempotency, concurrency, versioning, compatibility, OpenAPI, security, rate limits, gateway and BFF, governance, review checklist.

## When to use

- The change adds, changes, or removes an endpoint, operation, event channel, or webhook.
- A new consumer (team, partner, public, mobile client) needs access to a capability.
- The architect must choose between REST, gRPC, GraphQL, and asynchronous messaging.
- A breaking change or a deprecation is on the table.

## Decision procedure

1. List consumers and their use cases. Classify the API: public, partner, internal cross-team, or private to one team.
2. Choose the style with the selection table in REFERENCE.md. One style per boundary unless a consumer type demands another.
3. Model resources or operations from the domain language, not from tables.
4. Write the contract first: OpenAPI 3.1 for HTTP, Protobuf for gRPC, SDL for GraphQL, AsyncAPI for events and webhooks.
5. Decide cross-cutting rules once: error format, pagination, filtering, idempotency, concurrency, versioning, rate limits, authentication and scopes.
6. Lint the contract (Spectral) and review it with a consumer before implementation.
7. Name the compatibility policy and the deprecation process.

```mermaid
flowchart LR
  UC[Consumer use cases] --> CL[Classify: public, partner, internal]
  CL --> ST[Choose style]
  ST --> MD[Model resources and operations]
  MD --> CT[Write contract: OpenAPI, Protobuf, SDL, AsyncAPI]
  CT --> LT[Lint and consumer review]
  LT --> IM[Implement and verify against contract]
  IM --> EV[Evolve additively; deprecate with Sunset]
```

## Rules

| Rule | Violation signal |
| --- | --- |
| The contract exists before the implementation and is the source of truth | Docs generated after release disagree with behavior |
| Methods keep RFC 9110 semantics: GET is safe, PUT and DELETE are idempotent | A GET that changes state; a PUT that appends |
| Errors use one format: RFC 9457 problem details | Each endpoint returns a different error shape |
| Collections are paginated from the first release | An unbounded list endpoint times out in production |
| Unsafe operations that clients retry accept an idempotency key | Duplicate payments after a network retry |
| Concurrent updates use ETag and `If-Match` | Lost updates between two editors |
| Changes are additive; breaking changes get a new version and a sunset date | Consumers break after a deploy |
| Every operation states authentication and the required scope | An endpoint reachable without authorization checks |
| Object-level authorization is checked on every request with an id | Changing an id in the URL returns another user's data |

## Trade-offs and when not to use

- REST is the default for public and partner APIs. Do not force it for internal, high-throughput, typed calls; gRPC fits better.
- GraphQL helps many client shapes over one graph. It costs caching, authorization per field, and query cost control. Do not expose it publicly without depth and complexity limits.
- Async APIs and webhooks decouple in time. Do not use them when the caller needs the answer now.
- Hypermedia (Richardson level 3) helps generic clients. Most APIs stop at level 2; record the choice.
- A BFF per client simplifies clients and duplicates aggregation. Do not add one for a single client that already fits the API.

## Anti-patterns

RPC over GET, verbs in resource paths, one generic `POST /execute`, 200 OK with an error body, database tables exposed as resources, chatty APIs that need many calls per screen, breaking changes without a version, version per endpoint drift, leaking internal ids or stack traces, authorization only at the gateway. Detail and fixes are in REFERENCE.md.

## Record in the decision

```text
API: <name> — <public | partner | internal | private> — consumers <list>
Style: <REST level 2 | REST level 3 | gRPC | GraphQL | webhooks | AsyncAPI events> — <why>; rejected <others> — <why not>
Contract: <OpenAPI 3.1 | Protobuf | GraphQL SDL | AsyncAPI> at <path>; lint <Spectral ruleset | buf lint | none>
Resources: <resource> — <operations>; one line per resource
Errors: RFC 9457 problem details, type URIs under <base>
Pagination: <cursor | offset> — default <n>, max <n>
Idempotency: <operations> accept Idempotency-Key, retention <duration>
Concurrency: <ETag + If-Match | none — why>
Versioning: <URI major | media type | header | none for internal> — compatibility policy <additive only>
Deprecation: Deprecation and Sunset headers, notice period <duration>
Security: <OAuth 2.1 / OIDC flow>, scopes <list>, object-level authorization <where>; OWASP API Top 10 reviewed by security-architect
Rate limits: <limit per client or tenant>, 429 with Retry-After
Edge: <API gateway | BFF per client | none> — <responsibilities>
```

## Sources

RFC 9110 HTTP Semantics, RFC 9111 HTTP Caching, RFC 9457 Problem Details, RFC 8594 Sunset header, RFC 9745 Deprecation header, RFC 8288 Web Linking, RFC 6585 (429, 428), RFC 3339 timestamps, RFC 7396 JSON Merge Patch, RFC 6902 JSON Patch, RFC 9205 Building Protocols with HTTP, RFC 9700 OAuth 2.0 Security Best Current Practice, RFC 7636 PKCE (all at rfc-editor.org); IETF drafts for OAuth 2.1, the Idempotency-Key header, and RateLimit header fields (datatracker.ietf.org); OpenAPI Specification (spec.openapis.org); AsyncAPI (asyncapi.com); GraphQL specification (spec.graphql.org); gRPC documentation (grpc.io); OpenID Connect Core (openid.net); OWASP API Security Top 10 2023 (owasp.org); Spectral (Stoplight); Google API Improvement Proposals (aip.dev); Microsoft REST API Guidelines; Zalando RESTful API Guidelines; Leonard Richardson, Richardson Maturity Model as described by Martin Fowler (martinfowler.com); *REST in Practice* (Webber, Parastatidis, Robinson); *API Design Patterns* (JJ Geewax); *Principles of Web API Design* (James Higginbotham); Roy Fielding's dissertation, chapter 5 (REST).
