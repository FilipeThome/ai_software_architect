---
name: secure-coding
description: Developer-facing secure coding for the architect who writes guidelines.md - OWASP Top 10 Proactive Controls 2024 (C1..C10), OWASP ASVS 5.0.0 levels and chapters, the 2025 CWE Top 25 with prevention per weakness, and SCD- practices for input validation, output encoding, injection, authentication, sessions and JWT, authorization, cryptography, secrets, error handling, security logging, files, deserialization, SSRF, XXE, race conditions, memory safety, dependencies, framework defaults, LLM features, and security testing in the pipeline. Use when the architect picks the ASVS level per container and names the code-level controls developers must implement, or when a developer or reviewer needs the rule behind an SCD- ID.
disable-model-invocation: true
---

# Secure coding

This skill says what developers write so the code is secure. It does not model threats and does not list attacks.

- [PRACTICES.md](PRACTICES.md): the `SCD-` catalog. Proactive Controls, ASVS 5.0.0 map, CWE Top 25 (2025), practices by area, framework defaults, pipeline tools.
- Attacker view and severity: `.agents/skills/cybersecurity/SKILL.md`, [OWASP_TOP10_2025.md](../cybersecurity/OWASP_TOP10_2025.md), [API_AND_AI.md](../cybersecurity/API_AND_AI.md).
- Design-level controls (trust boundaries, identity, authorization model, keys, tenancy): `.agents/skills/security-architecture/SKILL.md` and [REFERENCE.md](../security-architecture/REFERENCE.md).
- Principles: `SEC-LP`, `SEC-DID`, `SEC-DEFAULT`, `SEC-TRUST`, `SEC-MIN`, `SEC-SECRET`, `SEC-PRIV`, `DES-PARSE`, `DES-FAIL` in [PRINCIPLES.md](../engineering-principles/PRINCIPLES.md).
- Language hazards that block review: [LANGUAGE_HAZARDS.md](../clean-code/LANGUAGE_HAZARDS.md).
- Supply chain in the pipeline: `DEL-LOCK`, `DEL-SBOM`, `DEL-SIGNART`, `DEL-SLSA` in [delivery-practices/PRACTICES.md](../delivery-practices/PRACTICES.md).

Do not copy those lists here. Cite their IDs.

## When to use

- The architect writes the Security section of `guidelines.md` (template: `architect-workflow/templates/guidelines.md`).
- A container handles input from outside its trust boundary, credentials, sessions, tokens, personal data, files, outbound URLs, XML, serialized objects, native code, or an LLM.
- `threat-model.md` has a threat whose control lives in code.
- A reviewer must cite the rule a change breaks.

## Procedure

1. **List the containers** from `decision.md`. Take the data class and exposure of each from `threat-model.md`.
2. **Pick the ASVS 5.0.0 level per container.** ASVS lets the organization pick the level by risk. Use this rule:

   | Level | Pick when | Example |
   | --- | --- | --- |
   | L1 | No personal or sensitive data; internal or low exposure; low impact. The floor for every container. | Internal read-only dashboard; public static content service |
   | L2 | Default. Authenticated users, personal data, internet exposure, or business transactions. | Customer portal; B2B API; back office with personal data |
   | L3 | High-value target: payments, health, identity provider, critical infrastructure, safety, or a regulator that asks for high assurance. | Online banking; IdP; clinical records |

   - A container that holds credentials, keys, or tokens for others takes the highest level among the containers it serves.
   - A shared library takes the highest level of its users.
   - Record the level and the reason (data class, exposure, impact). A level with no reason is a finding.
3. **Map features to ASVS chapters.** Each feature pulls in its chapter: uploads → V5, OAuth or OIDC → V10, JWT → V9, WebSocket or GraphQL → V4, WebRTC → V17. V1, V2, V8, V11, V13, V15, V16 apply to every container. Chapter map: PRACTICES.md section 2.
4. **Name the controls.** For each chapter, pick the `SCD-` practices from PRACTICES.md section 4. Cite the Proactive Control (`C1`..`C10`) it implements.
5. **Carry the threats.** For each threat in `threat-model.md` whose control lives in code, write one line: threat, `SCD-` ID, container, test that proves the forbidden action fails.
6. **Set the pipeline gate.** Name the SAST, SCA, secret-scanning, and DAST tools per stack (PRACTICES.md section 5). Name the condition that blocks a merge.
7. **Name the framework defaults to keep.** Use PRACTICES.md `SCD-FW-*`. A default that the team turns off needs an ADR.

## Rules

| Rule | Violation signal |
| --- | --- |
| Validate at the boundary with an allow-list; parse into a typed value once (`SCD-IN-1`, `DES-PARSE`) | A deny-list regex; the same check repeated deep in the domain |
| Encode output for its context (`SCD-ENC-1`) | String-built HTML; `innerHTML`, `\|safe`, `dangerouslySetInnerHTML` on unsanitized data |
| Keep data out of the code channel (`SCD-INJ-1`, `SCD-INJ-3`) | SQL, shell, or template text built with concatenation or interpolation |
| Authorize every object on the server, deny by default (`SCD-AUTHZ-1`, `SCD-AUTHZ-2`) | A repository `findById` with no owner or tenant predicate; a hidden button as the control |
| Store passwords with a password hashing function (`SCD-AUTHN-2`) | SHA-256, MD5, or unsalted hashes for passwords |
| Verify tokens fully (`SCD-SESS-4`) | JWT decoded without signature check; `alg` taken from the token; no `aud` check |
| Use vetted crypto and a CSPRNG (`SCD-CRYPTO-1`, `SCD-CRYPTO-4`) | A custom cipher; ECB; `Math.random()` or `java.util.Random` for a token |
| Keep TLS verification on (`SCD-CRYPTO-6`) | `verify=False`, `InsecureSkipVerify: true`, trust-all `TrustManager`, `rejectUnauthorized: false` |
| Keep secrets out of code, logs, and bundles (`SCD-SECRET-1`, `SCD-LOG-2`) | A key in the repo; a token in a log line; a secret in a `NEXT_PUBLIC_` or `VITE_` variable |
| Fail closed (`SCD-ERR-1`, `SEC-DEFAULT`) | A `catch` on an auth path that returns success or continues |
| Bound every resource (`SCD-RES-1`) | No body limit, page limit, timeout, or rate limit on a public endpoint |

## Anti-patterns

- **Blacklist validation.** Stripping `<script>` or `' OR` from input. Attackers find the next encoding. Use allow-lists and encode on output.
- **Homemade crypto.** Own cipher, own MAC, own token format, own password hash, XOR "encryption". Use the platform library at the highest level of abstraction.
- **Catching and logging secrets.** Logging the request body, headers, or the exception that carries a password, token, or connection string. Log an event with masked fields.
- **Trusting client-side checks.** Price, role, owner id, or "is admin" from the browser or mobile app. The server recomputes and re-checks.
- **String-built queries.** `"... WHERE id = " + id`, f-strings in `text()`, `format!` into SQL, interpolated JPQL. Use bind parameters.
- **Disabling TLS verification in code** "for the test environment". It ships. Trust the test CA instead.
- **Broad exception swallowing on auth paths.** `catch (Exception e) { return true; }`, `except: pass` around token checks. Catch the specific failure and deny.
- **Security by framework assumption.** "The framework handles it" without the setting that turns it on, for example FastAPI or Express with no auth dependency or middleware.

## Use in guidelines.md

Write one line per container in the Security section, then the controls table.

```text
Security: <container> — ASVS L2 (personal data, internet-facing) — Proactive Controls C1, C3, C7, C9
Controls: SCD-IN-1, SCD-ENC-1, SCD-INJ-1, SCD-AUTHZ-1, SCD-AUTHZ-2, SCD-SESS-1, SCD-SESS-4, SCD-LOG-1, SCD-LOG-2, SCD-ERR-1
Threat T3 (IDOR on /orders/{id}) — SCD-AUTHZ-2 — orders-api — test: other user's order returns 404
Framework: SCD-FW-1 (Spring Security defaults kept; CSRF on for browser sessions)
Pipeline: SCD-TEST-1 Semgrep + CodeQL; SCD-TEST-2 OSV-Scanner, block on fixable high; SCD-TEST-3 gitleaks pre-commit and CI
Review: reject string-built SQL (SCD-INJ-1); reject findById without owner predicate (SCD-AUTHZ-2)
```

Cite ASVS requirements as `v5.0.0-<chapter>.<section>.<requirement>` (the ASVS citation format), for example `v5.0.0-6.2.1`.

## Sources

- OWASP Top 10 Proactive Controls 2024 (top10proactive.owasp.org).
- OWASP Application Security Verification Standard 5.0.0, released May 2025 (github.com/OWASP/ASVS, tag `v5.0.0_release`).
- MITRE 2025 CWE Top 25 Most Dangerous Software Weaknesses (cwe.mitre.org/top25). The 2025 list is the current list on 2026-12-14.
- NIST SP 800-218 SSDF 1.1 (final, 2022); SP 800-218 Rev. 1, SSDF 1.2 (draft, December 2025).
- CISA and NSA, *Memory Safe Languages: Reducing Vulnerabilities in Modern Software Development* (June 2025).
- OWASP Cheat Sheet Series (cheatsheetseries.owasp.org); SEI CERT Coding Standards (Carnegie Mellon SEI).
