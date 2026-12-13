# API design reference

Read only the sections the decision needs. Security detail lives in `cybersecurity`; event contracts live in `event-driven`.

## API-first

1. Write the contract from consumer use cases.
2. Review it with at least one consumer.
3. Lint it in CI. Generate mocks, docs, and client or server stubs from it.
4. Implement. Verify the implementation against the contract in tests (schema validation, contract tests).
5. Treat a contract change as a change request with a compatibility check.

The contract lives in the repository of the owning service, versioned with the code.

## Style selection

| Style | Fits | Strengths | Costs | Contract |
| --- | --- | --- | --- | --- |
| REST over HTTP | Public, partner, CRUD-like resources, cacheable reads | Universal tooling, HTTP caching, simple clients | Over- and under-fetching; many round trips for rich screens | OpenAPI 3.1 |
| gRPC | Internal service-to-service, low latency, streaming, polyglot | Binary, typed, codegen, deadlines, bidirectional streaming | Browser needs gRPC-Web or transcoding; harder to debug by hand; HTTP/2 needed end to end | Protobuf |
| GraphQL | Many client shapes over one graph; aggregating several sources for UIs | Client selects fields; one round trip; strong typing; introspection | HTTP caching harder; N+1 resolvers; per-field authorization; query cost control | GraphQL SDL |
| Webhooks | Notify external consumers of events | Simple for consumers; push, no polling | Delivery retries, signatures, consumer downtime, ordering | AsyncAPI or OpenAPI `webhooks` |
| Async messaging | Internal events and commands across services | Temporal decoupling, load leveling, fan-out | Eventual consistency, duplicates, broker operations | AsyncAPI |
| Server-sent events, WebSockets | Live updates to browsers | Push to clients over HTTP | Connection management, scaling, auth on long-lived connections | AsyncAPI |

Selection rules:

- Public or partner: REST. Add webhooks for events.
- Internal, typed, high throughput or streaming: gRPC.
- A frontend team needs flexible reads over several services: GraphQL in a BFF or a federated graph.
- Facts that many services react to: events, see `event-driven`.
- Long-running work behind HTTP: 202 Accepted with a status resource (asynchronous request-reply).

## Richardson maturity model

| Level | Meaning | Note |
| --- | --- | --- |
| 0 | One endpoint, one method, RPC payloads | Avoid for new APIs |
| 1 | Resources with their own URIs | |
| 2 | HTTP methods and status codes with their semantics | Default target |
| 3 | Hypermedia controls (links drive state transitions) | Use when clients must discover transitions, or with a hypermedia format (HAL, JSON:API, Siren) |

## Resource modeling

- Resources are nouns from the ubiquitous language: `/orders`, `/orders/{orderId}/items`.
- Collections are plural. Identifiers are opaque strings; do not expose database sequences in public APIs.
- Nest at most one level for ownership. Use top-level resources with filters for other relations.
- Model state transitions as sub-resources or fields, not verbs in paths: `POST /orders/{id}/cancellation` or `PATCH` status with rules, not `POST /cancelOrder`.
- When an operation is not CRUD, use a custom method on a resource (`POST /orders/{id}:cancel`, Google AIP-136 style) and record the convention once.
- Fields: `camelCase` or `snake_case`, one choice per organization. Timestamps in RFC 3339 UTC. Money as amount plus ISO 4217 currency; amount as a decimal string or integer minor units.
- Enumerations are extensible: clients must handle unknown values.
- Do not expose tables. A resource is a consumer view of the domain.

## HTTP semantics (RFC 9110)

| Method | Safe | Idempotent | Typical use | Success codes |
| --- | --- | --- | --- | --- |
| GET | Yes | Yes | Read a resource or collection | 200, 304 |
| HEAD | Yes | Yes | Metadata only | 200, 304 |
| POST | No | No | Create in a collection, or run a process | 201 with `Location`, 202, 200 |
| PUT | No | Yes | Replace a resource at a known URI | 200, 204, 201 |
| PATCH | No | No, unless designed | Partial update (JSON Merge Patch RFC 7396, JSON Patch RFC 6902) | 200, 204 |
| DELETE | No | Yes | Remove | 204, 202, 200 |
| OPTIONS | Yes | Yes | Capabilities, CORS preflight | 204, 200 |

Status codes to use consistently:

| Code | Meaning |
| --- | --- |
| 400 | Malformed request or validation failure |
| 401 | Missing or invalid authentication; send `WWW-Authenticate` |
| 403 | Authenticated but not allowed |
| 404 | Not found, or hidden for authorization reasons |
| 409 | Conflict with current state |
| 412 | Precondition failed (`If-Match` mismatch) |
| 415 | Unsupported media type |
| 422 | Semantically invalid content |
| 428 | Precondition required (RFC 6585) |
| 429 | Too many requests; send `Retry-After` |
| 500 | Unexpected server error; no internals in the body |
| 503 | Temporarily unavailable; send `Retry-After` when known |

- Caching (RFC 9111): set `Cache-Control` on GET responses explicitly; use `ETag` for validation.
- Content negotiation with `Accept` and `Content-Type`. Reject unsupported types with 406 or 415.

## Errors (RFC 9457 problem details)

- Media type `application/problem+json`.
- Members: `type` (URI identifying the problem type), `title`, `status`, `detail`, `instance`. Add extension members for machine-readable data, for example `errors` with field pointers.
- One `type` URI per problem kind, documented. Clients branch on `type`, not on `detail` text.
- Never return stack traces, SQL, internal hostnames, or secrets.

```json
{
  "type": "https://api.example.com/problems/insufficient-funds",
  "title": "Insufficient funds",
  "status": 422,
  "detail": "Balance is lower than the transfer amount.",
  "instance": "/transfers/7f3c",
  "errors": [{ "pointer": "/amount", "detail": "exceeds available balance" }]
}
```

## Pagination

| Method | How | Strengths | Weaknesses | Use when |
| --- | --- | --- | --- | --- |
| Cursor (keyset) | Opaque cursor encodes the last sort key; `?after=<cursor>&limit=50` | Stable under inserts, fast on large sets | No jump to page N; total count expensive | Default for large or changing collections, feeds |
| Offset | `?offset=100&limit=50` | Simple, random access | Slow at depth; duplicates or gaps under writes | Small, stable collections, admin UIs |
| Page token (AIP-158) | `page_token` and `next_page_token` | Same as cursor; server controls format | Same as cursor | gRPC and Google-style APIs |

- Set a default and a maximum page size. Reject or clamp larger requests; document which.
- Return the next link in the body or in a `Link` header (RFC 8288, `rel="next"`).
- Cursors are opaque and may be signed. Clients do not parse them.

## Filtering, sorting, field selection

- Filters as query parameters with documented operators: `?status=open&createdAfter=2026-01-01T00:00:00Z`.
- For complex filters, use a small documented grammar (AIP-160 filtering) instead of exposing a query language.
- Sorting: `?sort=-createdAt,name`. Only allow indexed fields.
- Field selection (`?fields=id,status`) only when payloads are large and clients differ.
- Validate every parameter against an allow-list. Unknown parameters return 400 or are ignored; document which.

## Idempotency keys

- Clients send `Idempotency-Key: <unique value>` on unsafe operations they may retry (POST payments, orders). The header is an IETF draft; the pattern is standard practice.
- The server stores key, request fingerprint, and response for a retention window (for example 24 hours).
- Same key and same request: return the stored response. Same key and different request: 422 or 409.
- A request still in progress with the same key: 409.
- Scope keys per client or tenant. The key does not replace business uniqueness constraints.

```mermaid
sequenceDiagram
  participant C as Client
  participant A as API
  participant S as Key store
  C->>A: POST /payments, Idempotency-Key K
  A->>S: Lookup K
  S-->>A: Not found
  A->>A: Process, store K with response
  A-->>C: 201 Created
  C->>A: Retry POST /payments, Idempotency-Key K
  A->>S: Lookup K
  S-->>A: Stored response
  A-->>C: 201 Created (same body)
```

## Concurrency (ETag and If-Match)

- Return a strong `ETag` (version or hash) on GET.
- Clients send `If-Match: <etag>` on PUT, PATCH, DELETE. Mismatch returns 412.
- Require it on contended resources; return 428 when it is missing.
- `If-None-Match: *` on PUT creates only if absent. `If-None-Match: <etag>` on GET enables 304.
- Map the ETag to the aggregate version used for optimistic locking.

## Versioning and deprecation

| Strategy | Example | Strengths | Weaknesses |
| --- | --- | --- | --- |
| URI major version | `/v1/orders` | Visible, easy routing and caching | Version per whole API; URIs change |
| Media type | `Accept: application/vnd.example.v2+json` | Resource URIs stay stable | Harder to test and cache; less visible |
| Header | `Api-Version: 2026-06-01` | Date-based releases, fine-grained | Custom; needs gateway support |
| No version (internal) | Additive evolution only | Simplest | Needs strict compatibility discipline |

- Version only on breaking changes. Run old and new versions in parallel.
- Deprecation: announce in docs and changelog; send `Deprecation` (RFC 9745) and `Sunset` (RFC 8594) headers with a `Link` to the migration guide.
- Measure usage per version and per client. Remove only when traffic is zero or the sunset date has passed with notice.
- Public APIs: state the minimum notice period in the decision (for example 6 or 12 months).
- gRPC: new major version is a new package (`example.orders.v2`). GraphQL: evolve the schema; mark fields `@deprecated(reason: ...)`.

## Backward compatibility rules

Compatible:

- Add an optional request field or parameter.
- Add a response field.
- Add an endpoint, operation, or resource.
- Add an enum value, when clients were told to handle unknown values.
- Relax a validation rule.

Breaking:

- Remove or rename a field, parameter, endpoint, or enum value.
- Change a type, format, unit, or meaning.
- Make an optional field required, or tighten validation.
- Change status codes, error `type` values, or default behavior.
- Change authentication or required scopes for existing operations.
- Change pagination defaults or sort order clients rely on.

Detect breaking changes in CI with a diff tool (oasdiff or openapi-diff for OpenAPI, `buf breaking` for Protobuf, GraphQL Inspector for SDL).

## OpenAPI 3.1 contracts

- OpenAPI 3.1 aligns its Schema Object with JSON Schema 2020-12. Use `type: [string, "null"]` instead of `nullable`.
- Define reusable `components`: schemas, parameters, responses (problem details), security schemes.
- Declare `securitySchemes` (OAuth 2 flows, OpenID Connect) and per-operation `security` with scopes.
- Use the top-level `webhooks` object for outgoing webhooks.
- Give every operation an `operationId`, a summary, examples, and every error response.
- Later minor versions of OpenAPI exist; pick one per organization and enforce it with the linter.

## Security

- **OAuth 2.1** (IETF draft consolidating OAuth 2.0 and RFC 9700 best practice): authorization code with PKCE for user-facing clients; client credentials for service-to-service; no implicit grant; no resource owner password grant; exact redirect URI matching.
- **OpenID Connect** for user authentication on top of OAuth. ID tokens are for the client, access tokens for the API.
- **Scopes** are coarse permissions per API capability (`orders:read`, `orders:write`). Fine-grained checks (this user, this order) happen in the service.
- Validate access tokens on every request: signature, issuer, audience, expiry. Prefer sender-constrained tokens (DPoP RFC 9449, mTLS RFC 8705) for high-value APIs.
- Check object-level and function-level authorization in the service, not only at the gateway.
- Do not put secrets, tokens, or personal data in URLs.
- Webhooks: sign payloads (HMAC with a shared secret or asymmetric signatures, for example the Standard Webhooks scheme), include a timestamp, reject replays, and let consumers rotate secrets.
- Threats: review against the OWASP API Security Top 10 2023 in [API_AND_AI.md](../cybersecurity/API_AND_AI.md). The security engineer owns the threat model.

## Rate limits

- Limit per client, per tenant, and per expensive operation. Protect authentication endpoints harder.
- Return 429 with `Retry-After`. Expose remaining quota with the IETF RateLimit header fields draft (`RateLimit`, `RateLimit-Policy`) or a documented equivalent.
- Algorithms: token bucket for bursts, sliding window for fairness. Enforce at the gateway; keep a service-side guard for expensive work.
- Bound request size, page size, query complexity (GraphQL depth and cost), and upload size. This is OWASP API4.

## API gateway and BFF

| Concern | Gateway | BFF | Service |
| --- | --- | --- | --- |
| TLS, routing, request limits | Yes | | |
| Token validation | Yes | Yes | Yes |
| Coarse rate limits | Yes | | |
| Aggregation for one client | | Yes | |
| Response shaping per client | | Yes | |
| Business rules and authorization decisions | | | Yes |

- A gateway with business logic becomes a bottleneck and a hidden monolith.
- A BFF belongs to the client team. It does not call other BFFs.
- See `microservices` PATTERNS.md for gateway, mesh, and discovery.

## Public vs internal APIs

| Aspect | Public or partner | Internal |
| --- | --- | --- |
| Style | REST, webhooks | REST, gRPC, events |
| Versioning | Explicit, long notice periods | Additive, coordinated with consumer tests |
| Compatibility | Strict; consumers unknown | Verified with consumer-driven contracts |
| Docs | Portal, guides, SDKs, changelog | Contract and examples in the catalog |
| Security | OAuth 2.1, quotas, abuse monitoring | Workload identity, mTLS or signed tokens, still authorize |
| Inventory | Every version and host registered (OWASP API9) | Registered in the service catalog |

## Documentation and governance

- One style guide per organization. Base it on an existing guide (Zalando, Microsoft, Google AIP) and record the deviations.
- Lint OpenAPI and AsyncAPI with Spectral using a shared ruleset in CI. Lint Protobuf with `buf lint`.
- Run a breaking-change check on every pull request that touches a contract.
- Publish contracts and docs to a catalog or portal. Every API has an owner, a lifecycle state, and a changelog.
- Review new public APIs and breaking changes in an API review with a consumer present.

## Anti-patterns

| Anti-pattern | Signal | Fix |
| --- | --- | --- |
| RPC over GET | `GET /deleteUser?id=1` | Correct method on a resource |
| Verbs in paths | `/createOrder`, `/getOrders` | Nouns plus methods; custom method convention for non-CRUD |
| Tunneling | One `POST /api` with an action field | Resources or gRPC operations |
| 200 with error body | `{"success": false}` on 200 | Status codes plus problem details |
| Table-shaped API | Resources mirror tables and join keys | Model consumer views of the domain |
| Chatty API | A screen needs ten calls | Composite resource, BFF, or GraphQL |
| Unbounded collections | No limit on list endpoints | Pagination with max page size |
| Silent breaking change | Field renamed in place | Additive change, new version, sunset |
| Leaky errors | Stack traces or SQL in responses | Problem details with safe `detail` |
| Gateway-only authorization | Services trust any caller behind the gateway | Authorize in every service |
| Shadow APIs | Undocumented hosts or old versions still live | Inventory, retire, monitor |

## API review checklist

- [ ] Consumers and use cases are named; the API class (public, partner, internal) is set.
- [ ] The style choice is recorded with rejected alternatives.
- [ ] The contract exists, lints clean, and has examples for every operation.
- [ ] Resource names use the domain language; no verbs in paths; no table shapes.
- [ ] Methods and status codes follow RFC 9110; safe and idempotent methods behave as such.
- [ ] Every error response uses RFC 9457 problem details with documented `type` URIs.
- [ ] Every collection is paginated with a default and maximum size.
- [ ] Filters and sorts are allow-listed and indexed.
- [ ] Retried unsafe operations accept an idempotency key.
- [ ] Contended updates require `If-Match`.
- [ ] The compatibility policy is stated; the breaking-change check runs in CI.
- [ ] Deprecation uses `Deprecation` and `Sunset` headers and a migration guide.
- [ ] Every operation declares authentication and scopes; object-level authorization is in the service.
- [ ] Rate limits, request size, and query cost limits are set; 429 carries `Retry-After`.
- [ ] No secrets or personal data in URLs, logs, or error bodies.
- [ ] The OWASP API Security Top 10 2023 review is done by the security engineer.
- [ ] The API is registered in the catalog with an owner and lifecycle state.
