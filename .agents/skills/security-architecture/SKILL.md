---
name: security-architecture
description: Security architecture for the architect - security-by-design principles (least privilege, defense in depth, fail secure, complete mediation, zero trust per NIST SP 800-207), a threat modeling procedure (Shostack's four questions, STRIDE per element on a data flow diagram, LINDDUN for privacy, attack trees, risk rating) that produces a threat table for the decision, identity architecture (OAuth 2.1, OIDC, SAML, workload identity, mTLS, SPIFFE), authorization models (RBAC, ABAC, ReBAC, policy as code), secrets and key management, encryption, tenant isolation (silo, pool, bridge), supply chain (SBOM, SLSA, Sigstore), compliance mapping (SOC 2, ISO 27001, PCI DSS, HIPAA, GDPR, LGPD), and a review checklist. Use when a design adds or changes a trust boundary, identity, permission model, tenant model, sensitive data, a third-party integration, or a compliance scope.
disable-model-invocation: true
---

# Security architecture

Security is a design property, not a gate at the end. The architect decides where trust boundaries sit, who may cross them, and how a crossing is proven. Code-level checks belong to the security engineer.

- [REFERENCE.md](REFERENCE.md): principles, threat modeling method and threat table, identity, authorization, secrets, encryption, keys, tenancy, supply chain, compliance mapping, review checklist.
- Vulnerability lists (OWASP Top 10:2025, API Security Top 10 2023, LLM and Agentic Top 10 2026), ASVS levels, severity, and tooling: `.agents/skills/cybersecurity/`. Do not repeat them here; cite their IDs in the threat table.
- `SEC-*` principle IDs: `.agents/skills/engineering-principles/PRINCIPLES.md`. Pattern one-liners (federated identity, gatekeeper, valet key): `.agents/skills/architecture-patterns/CATALOG.md`.

## When to use

- A new or changed trust boundary: public endpoint, partner API, admin surface, internal service mesh, agent or LLM tool access.
- A new identity type (users, services, devices, agents) or a new identity provider.
- A new permission model, role, tenant model, or data-sharing rule.
- Sensitive data: credentials, payment, health, personal data, secrets, keys.
- A compliance scope enters the requirements (SOC 2, ISO 27001, PCI DSS, HIPAA, GDPR, LGPD).

## Decision procedure

1. Ask Shostack's four questions: what are we working on, what can go wrong, what are we going to do about it, did we do a good job.
2. Draw a data flow diagram: external entities, processes, data stores, data flows, trust boundaries. Classify the data on each flow.
3. Apply STRIDE per element (REFERENCE.md section 2). Apply LINDDUN where personal data flows.
4. For high-value assets, draw an attack tree to find the cheapest path.
5. Rate each threat (likelihood × impact, or the project's matrix). Pick a response: mitigate, eliminate, transfer, accept (with an owner).
6. Choose the identity and authorization model per boundary (REFERENCE.md sections 3–4).
7. Decide secrets, encryption, and key management (sections 5–7) and the tenant isolation model (section 8).
8. Map controls to the compliance scope (section 10).
9. Ask the security engineer to validate the threat table before approval. Attach the table to the decision.

## Rules

| Rule | Violation signal |
| --- | --- |
| Every trust boundary authenticates and authorizes every request (`SEC-DID`) | Internal services trust the network; authorization only at the gateway |
| Least privilege per identity, scope, and token (`SEC-LP`) | Shared admin role; wildcard IAM; long-lived broad tokens |
| Fail closed (`SEC-DEFAULT`) | Policy engine timeout grants access; missing claim treated as allowed |
| Complete mediation: check on every access, not once per session | Permission cached for the session lifetime with no revocation path |
| Identity is federated and centralized | Each service stores passwords |
| Machine identity is short-lived and attested | Static API keys shared between services |
| Secrets come from a manager, never code or images (`SEC-SECRET`) | Credentials in env files committed, images, or CI logs |
| Keys are managed, rotated, and separated from data | Encryption key stored next to the ciphertext |
| Tenant context is enforced in one place below the application | Tenant filter added by hand in each query |
| Build provenance is verifiable | Unsigned artifacts; dependencies unpinned |
| Every threat has a response and an owner | Threat list with no mitigations; "accepted" with no name |

## Trade-offs and when not to use

- Zero trust and mTLS everywhere need certificate automation (service mesh or SPIFFE). Without it, start with authenticated tokens per call and network segmentation.
- ReBAC and policy engines add a dependency on the authorization path; use RBAC until relationships or attributes drive real rules.
- Silo tenancy is strongest and costliest; pool is cheapest and needs the strictest code discipline.
- A full STRIDE pass on a change inside one boundary with no new input, data, or permission is waste; record "no boundary change".
- Compliance frameworks set a floor, not a design. Do not let a checklist replace the threat model.

## Anti-patterns

- Security by obscurity: hidden endpoints as the only control.
- Perimeter-only trust: a flat internal network.
- Roles explosion: one role per user or per screen.
- JWT as a session with no expiry or revocation; `alg: none` or symmetric keys shared across services.
- Rolling your own crypto, auth protocol, or password storage.
- Tenant id taken from the request body instead of the authenticated token.
- Secrets passed through tickets, chat, or wiki pages.
- Threat model done once and never updated.

## Record in the decision

```text
Trust boundaries: <boundary> — <who crosses> — <how authenticated> — <how authorized>
Data classes: <flow or store> — <class> — <law or contract>
Threat table: attached (REFERENCE.md section 2 format); open high or critical: <count>
Identity: users <IdP, protocol, MFA>; services <workload identity, mTLS, SPIFFE>
Authorization: <RBAC | ABAC | ReBAC> — <policy engine or in-code> — <enforcement point>
Secrets: <manager> — <rotation period>
Encryption: in transit <TLS version, mTLS scope>; at rest <method> — keys <KMS, HSM, CMK> — rotation <period>
Tenancy: <silo | pool | bridge> — <isolation mechanism>
Supply chain: SBOM <format> — SLSA level <target> — signing <tool>
Compliance: <framework> — <controls this design satisfies> — <gaps>
Accepted risks: <threat> — <owner> — <review date>
```

## Sources

Saltzer and Schroeder "The Protection of Information in Computer Systems" (1975), NIST SP 800-207 *Zero Trust Architecture*, NIST SP 800-53, NIST SP 800-57 key management, NIST Cybersecurity Framework 2.0, Shostack's *Threat Modeling: Designing for Security* and the Threat Modeling Manifesto, Microsoft STRIDE and SDL, LINDDUN (KU Leuven), Schneier on attack trees, OWASP Threat Modeling Cheat Sheet, IETF OAuth 2.1 draft, RFC 6749, RFC 7636 (PKCE), RFC 9700 (OAuth 2.0 Security Best Current Practice), RFC 8705 (mTLS-bound tokens), RFC 9449 (DPoP), OpenID Connect Core 1.0, OASIS SAML 2.0, SPIFFE and SPIRE (CNCF), Google Zanzibar paper (USENIX ATC 2019), Open Policy Agent, AWS Cedar, AWS SaaS Lens tenant isolation, SLSA (slsa.dev), Sigstore, CycloneDX and SPDX, AICPA SOC 2 Trust Services Criteria, ISO/IEC 27001:2022, PCI DSS v4.0, HIPAA Security Rule, GDPR, LGPD.
