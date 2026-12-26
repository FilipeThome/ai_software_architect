# Security architecture reference

Read only the sections the decision needs. Vulnerability categories, ASVS levels, severity, and scanners are in `.agents/skills/cybersecurity/`; cite their IDs (`A01:2025`, `API1:2023`, `LLM01:2026`, `ASI01`) in the threat table.

## 1. Security-by-design principles

Saltzer and Schroeder (1975), extended by later practice. Each principle lists the design check.

| Principle | Design check |
| --- | --- |
| Least privilege | Each identity, service, token, and IAM role has only the permissions its use case needs, for the shortest time |
| Defense in depth | At least two independent controls stand between an attacker and each high-value asset |
| Fail secure (fail-safe defaults) | Default is deny; an error, timeout, or missing attribute denies |
| Complete mediation | Every access to every object is checked; caches of decisions have a short TTL and a revocation path |
| Economy of mechanism | Security-critical code is small and reviewed; one shared library per control |
| Open design | Security does not depend on secrecy of the design, only of keys |
| Separation of privilege | High-impact actions need two conditions (two people, two factors) |
| Least common mechanism | Tenants and roles share as few mechanisms as possible |
| Psychological acceptability | Secure path is the easy path for users and developers |
| Minimize attack surface | Unused ports, endpoints, features, and data are removed |
| Secure defaults | Shipped configuration is the hardened one |
| Assume breach | Design detection, containment, and recovery, not only prevention |

### Zero trust (NIST SP 800-207)

Tenets, condensed:

1. All data sources and computing services are resources.
2. All communication is secured regardless of network location.
3. Access is granted per session, per resource.
4. Access is decided by dynamic policy: identity, device state, behavior, environment.
5. The enterprise monitors the integrity and posture of all assets.
6. Authentication and authorization are dynamic and strictly enforced before access.
7. The enterprise collects telemetry to improve its posture.

Logical components: policy engine and policy administrator (together the policy decision point), and policy enforcement point in front of every resource.

```mermaid
flowchart LR
  S[Subject: user, service, agent] --> PEP[Policy enforcement point]
  PEP <--> PDP[Policy decision point]
  PDP --- IN[Signals: identity, device, threat intel, logs]
  PEP --> R[Resource]
```

## 2. Threat modeling

### Shostack's four questions

1. What are we working on? A DFD with trust boundaries.
2. What can go wrong? STRIDE, LINDDUN, attack trees.
3. What are we going to do about it? Mitigate, eliminate, transfer, accept.
4. Did we do a good job? Review coverage; validate with tests and the security engineer.

### Data flow diagram elements

| Element | Notation | Example |
| --- | --- | --- |
| External entity | Rectangle | User, partner system, identity provider |
| Process | Circle or rounded box | API service, worker, LLM agent |
| Data store | Parallel lines or cylinder | Database, bucket, queue |
| Data flow | Arrow | HTTPS request, event, file transfer |
| Trust boundary | Dashed line or subgraph | Internet to DMZ, service to database, tenant to tenant |

```mermaid
flowchart LR
  U[User browser] -->|HTTPS| GW
  subgraph Internal [Trust boundary: internal network]
    GW[API gateway] --> SVC[Order service]
    SVC --> DB[(Orders DB)]
  end
  SVC -->|HTTPS| PSP[Payment provider]
```

### STRIDE per element

| Threat | Property violated | Applies to | Typical controls |
| --- | --- | --- | --- |
| Spoofing | Authentication | External entity, process | MFA, OIDC, mTLS, signed tokens, workload identity |
| Tampering | Integrity | Process, data store, data flow | TLS, signatures, MACs, input validation, immutable logs |
| Repudiation | Non-repudiation | External entity, process | Audit logs with identity and time, signed records |
| Information disclosure | Confidentiality | Process, data store, data flow | Encryption, authorization, minimization, masking |
| Denial of service | Availability | Process, data store, data flow | Rate limits, quotas, timeouts, autoscaling, isolation |
| Elevation of privilege | Authorization | Process | Least privilege, authorization per request, sandboxing |

Data stores that hold logs are also subject to repudiation. Apply every applicable letter to every element that touches a boundary.

### LINDDUN (privacy)

| Threat | Meaning | Typical controls |
| --- | --- | --- |
| Linking | Associating data items or actions to the same person | Pseudonyms per context, aggregation |
| Identifying | Learning the identity of a person | Anonymization, minimization |
| Non-repudiation | Person cannot deny an action when they should be able to | Deniable designs where required |
| Detecting | Learning that a person's data exists | Uniform responses, access control on existence |
| Data disclosure | Excessive collection, storage, processing, or sharing | Minimization, retention, purpose limitation |
| Unawareness and unintervenability | Person does not know or cannot control processing | Notices, consent, access and erasure flows |
| Non-compliance | Processing breaks law or policy | DPIA, records of processing, audits |

### Attack trees

Root is the attacker goal (for example "transfer funds from another account"). Children are alternative (OR) or combined (AND) sub-goals. Annotate leaves with cost or likelihood; the cheapest path gets the first control.

```mermaid
flowchart TB
  G[Read another tenant's invoices] --> A[Forge tenant id in request]
  G --> B[Steal a session token]
  G --> C[Query shared DB directly]
  B --> B1[XSS in invoice view]
  B --> B2[Token in logs]
  C --> C1[Leaked DB credential AND network path]
```

### Risk rating

Use the project's matrix when one exists. Otherwise rate likelihood (1 to 3) × impact (1 to 3): 7 to 9 high, 4 to 6 medium, 1 to 3 low. Map to the severity scale in `cybersecurity` for the gate. Use CVSS v4 for found vulnerabilities, not for design threats.

### Threat table (attach to the decision)

```text
| ID | Element | Boundary | STRIDE/LINDDUN | Threat | Likelihood | Impact | Rating | Response | Control | Ref | Owner | Status |
| T1 | Order service | Gateway→service | S | Forged JWT accepted | 2 | 3 | high | mitigate | Verify signature, issuer, audience, expiry with JWKS | A07:2025, SEC-DID | orders team | planned |
```

`Ref` cites an OWASP ID from `cybersecurity` and a `SEC-*` principle. `Status`: planned, implemented, verified (test exists), accepted.

## 3. Identity architecture

### Human identity

| Protocol | Use for | Notes |
| --- | --- | --- |
| OpenID Connect | User login for web, mobile, SPA | ID token for authentication; built on OAuth 2.0 |
| OAuth 2.1 (consolidates 2.0 best practice) | Delegated API access | Authorization code with PKCE for every client; no implicit or password grant; exact redirect URI match; refresh token rotation or sender constraint |
| SAML 2.0 | Enterprise SSO with legacy IdPs | XML signatures; prefer OIDC for new work |
| WebAuthn / passkeys | Phishing-resistant MFA or passwordless | Preferred second factor |
| SCIM 2.0 | User provisioning from the enterprise directory | Deprovisioning is a security control |

Rules:

- One identity provider per population (workforce, customers); federate others to it.
- Short-lived access tokens (minutes); refresh tokens rotated or sender-constrained (DPoP, RFC 9449; mTLS, RFC 8705).
- For browser apps, prefer a backend-for-frontend holding tokens server-side with an HttpOnly, Secure, SameSite cookie.
- Validate every JWT: signature with a pinned algorithm, issuer, audience, expiry, not-before. Fetch keys from JWKS with caching.
- Step-up authentication for high-risk actions.

### Workload identity

| Mechanism | What it is | Fits |
| --- | --- | --- |
| Cloud workload identity (IAM roles for service accounts, Azure managed identity, GCP workload identity federation) | Platform issues short-lived credentials bound to the workload | Calls to cloud APIs |
| OIDC federation for CI | CI job exchanges its OIDC token for cloud credentials | Deploy pipelines without stored keys |
| mTLS | Both sides present certificates | Service-to-service authentication |
| SPIFFE / SPIRE | Standard workload identity (SPIFFE ID, SVID as X.509 or JWT) with attestation | Multi-platform, mesh, zero trust |
| Service mesh (Istio, Linkerd) | Automates mTLS and identity per pod | Kubernetes with a platform team |

Rules: no static long-lived service keys; identity bound to attested workload; authorization still checks the caller identity at the callee. Agents and LLM tools get their own identity with scoped, time-bound delegation from the user, never the user's full token.

## 4. Authorization models

| Model | Decision based on | Fits | Limits |
| --- | --- | --- | --- |
| ACL | Per-object list of subjects | Few objects, simple sharing | Hard to audit at scale |
| RBAC | Roles assigned to users; permissions to roles | Stable job functions | Role explosion with context rules |
| ABAC | Attributes of subject, resource, action, environment | Context rules (department, region, time, classification) | Harder to audit; attribute quality matters |
| ReBAC | Relationships between objects (Zanzibar tuples: object#relation@subject) | Sharing, hierarchies, documents, organizations | Needs a relationship store and consistency tokens |
| PBAC / policy as code | Policies evaluated by an engine | Central, testable, versioned rules across services | Engine on the request path |

Policy engines: Open Policy Agent (Rego), AWS Cedar (and Amazon Verified Permissions), OpenFGA and SpiceDB (Zanzibar-style ReBAC), Casbin. Use the OpenID AuthZEN interface when the team wants an engine-neutral API.

Rules:

- Enforce at the resource owner (the service), not only at the gateway.
- Check object-level access on every request that takes an id (`API1:2023`).
- Policies are code: versioned, reviewed, tested with allow and deny cases.
- Decide caching: decision TTL and consistency token for ReBAC to avoid the "new enemy" problem.
- Log every deny and every privileged allow.

## 5. Secrets management

- Store: HashiCorp Vault or OpenBao, AWS Secrets Manager, Azure Key Vault, Google Secret Manager; in Kubernetes, External Secrets Operator or the Secrets Store CSI driver.
- Prefer dynamic secrets (issued per lease) over static ones.
- Rotate on a schedule and on every suspected exposure; design consumers to reload without restart.
- Access by workload identity; no secret needed to fetch secrets ("secret zero") where the platform supports it.
- Scan repositories, images, and logs for secrets in CI (`cybersecurity` tooling).
- Separate secrets per environment and per tenant where tenancy requires.

## 6. Encryption

| Scope | Requirement |
| --- | --- |
| In transit, external | TLS 1.2 minimum, TLS 1.3 preferred; HSTS for web; modern cipher suites only |
| In transit, internal | TLS or mTLS on every hop that crosses a host or a trust boundary |
| At rest, platform | Storage and database encryption with managed keys enabled by default |
| At rest, application | Field-level or envelope encryption for highly sensitive fields (card data, health, secrets) |
| In use | Confidential computing only for a stated threat (untrusted operator) |

Rules: use vetted libraries and platform primitives; no custom algorithms; authenticated encryption (AES-GCM, ChaCha20-Poly1305); passwords hashed with Argon2id, scrypt, or bcrypt; plan crypto agility and track post-quantum migration guidance (NIST FIPS 203, 204, 205).

## 7. Key management

- Envelope encryption: a data key encrypts the data; a key encryption key in a KMS or HSM encrypts the data key.
- KMS: AWS KMS, Azure Key Vault (Managed HSM), Google Cloud KMS; HSM (FIPS 140-3 validated) where compliance requires.
- Customer-managed keys when contract or regulation requires control or revocation by the customer; bring-your-own-key or hold-your-own-key only for a stated force.
- Rotation period set per key type (NIST SP 800-57 cryptoperiods); rotation does not need data re-encryption with envelope encryption.
- Separation of duties: key administrators are not data users.
- Crypto-shredding: one key per tenant or subject lets deletion of the key erase data in backups and logs.

## 8. Tenant isolation

| Model | Isolation | Cost and operations | Fits |
| --- | --- | --- | --- |
| Silo | Dedicated stack or database per tenant | Highest per tenant; many deployments | Regulated or large tenants, residency, custom SLAs |
| Pool | Shared stack and storage; tenant id on every row and request | Lowest; one deployment | Many small tenants |
| Bridge (hybrid) | Shared compute, per-tenant storage, or a mix per layer | Middle | Most SaaS: isolate data, share compute |
| Tiered | Pool for the free and standard tiers, silo for enterprise | Mixed | Tier-based pricing |

Controls:

- Tenant context comes from the authenticated token, set once at the edge, propagated, never read from the request body.
- Enforce isolation below the application: row-level security, per-tenant schemas or databases, IAM policies scoped by tenant (for example session tags), per-tenant keys.
- Per-tenant quotas and rate limits against noisy neighbors.
- Tests that one tenant cannot read, write, or enumerate another tenant's data, on every new endpoint.
- Tenant-aware logs and metrics; never mix tenant data in one export.

## 9. Supply chain

| Control | What | Tools |
| --- | --- | --- |
| SBOM | Inventory of every component and version per artifact | CycloneDX, SPDX; Syft, cdxgen; Dependency-Track |
| SLSA | Build integrity levels for provenance (SLSA v1.0 build track L1 to L3) | Hosted builders with provenance generation |
| Signing and verification | Sign artifacts and provenance; verify at deploy | Sigstore cosign, Fulcio, Rekor; admission controllers (Kyverno, policy-controller) |
| Dependency hygiene | Pin, lock, review, update | Lock files, Renovate, Dependabot, OpenSSF Scorecard |
| Vulnerability exchange | State exploitability of found CVEs | VEX (CSAF, OpenVEX) |
| Build isolation | Ephemeral, hermetic builders; least-privilege CI tokens | OIDC federation for CI; no long-lived CI secrets |

Target at least SLSA build L2 for production artifacts; L3 for tier 0 or regulated workloads. Deploy only signed artifacts with verified provenance.

## 10. Compliance mapping

Compliance sets evidence requirements. Map each to an architectural control and the evidence it produces.

| Framework | Scope | Architectural controls it drives | Evidence |
| --- | --- | --- | --- |
| SOC 2 (AICPA Trust Services Criteria) | Service organizations; security plus optional availability, confidentiality, processing integrity, privacy | Access control, change management, logging and monitoring, vendor management, incident response | Audit logs, access reviews, CI/CD records, runbooks |
| ISO/IEC 27001:2022 | Information security management system; Annex A has 93 controls in four themes (organizational, people, physical, technological) | Risk assessment, asset inventory, access control, cryptography, secure development, supplier security | Statement of applicability, risk register, records |
| PCI DSS v4.0 | Systems that store, process, or transmit cardholder data | Scope reduction (tokenization, hosted payment pages), segmentation, encryption, key management, MFA, logging, quarterly scans | Network diagrams, data flow, scan reports, key procedures |
| HIPAA Security Rule | US protected health information | Access control, audit controls, integrity, transmission security, business associate agreements | Risk analysis, access logs, BAAs |
| GDPR / LGPD | Personal data of EU or Brazil subjects | Privacy by design, minimization, residency, erasure, breach notification readiness, DPIA | Records of processing, DPIA, data maps, erasure logs |

Rules:

- Reduce scope first: keep regulated data in the fewest components (tokenize card data, isolate health data).
- Record which components are in scope in the decision and the C4 diagram.
- Data residency and erasure detail: `.agents/skills/data-architecture/REFERENCE.md` section 17.
- Laws by jurisdiction, breach-notification deadlines, and the obligation-to-control matrix: `.agents/skills/regulatory-compliance/`.

## 11. Security architecture review checklist

Identity and access

- [ ] Every trust boundary on the DFD has an authentication mechanism and an authorization enforcement point.
- [ ] Users authenticate through the central IdP with MFA; privileged users with phishing-resistant MFA.
- [ ] Services use workload identity; no static shared keys.
- [ ] Authorization model chosen and enforced at the resource owner, with object-level checks.
- [ ] Admin and support access is just-in-time, audited, and separate from user paths.

Data

- [ ] Data classified on every flow and store; minimization applied.
- [ ] Encryption in transit and at rest per section 6; keys managed per section 7.
- [ ] Secrets in a manager with rotation.
- [ ] Tenant isolation model chosen and enforced below the application.

Resilience and detection

- [ ] Rate limits, quotas, and timeouts on every public entry.
- [ ] Security-relevant events logged centrally, tamper-evident, without secrets or unneeded personal data.
- [ ] Detection and alerting for authentication anomalies and privilege changes.
- [ ] Incident response path and breach notification owner named.

Supply chain and platform

- [ ] SBOM generated, artifacts signed, provenance verified at deploy.
- [ ] Network segmentation; no public data stores; egress restricted where possible.
- [ ] IaC and images scanned in CI.

AI and agents (when present)

- [ ] Agent identities, tool scopes, and human approval points defined; checked against the LLM and Agentic lists in `cybersecurity`.

Process

- [ ] Threat table attached, every high and critical threat mitigated or accepted by a named owner.
- [ ] Compliance scope and controls recorded.
- [ ] Security engineer validated the threat model.
