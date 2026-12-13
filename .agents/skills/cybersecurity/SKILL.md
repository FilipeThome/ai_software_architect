---
name: cybersecurity
description: Application security expertise for the security-architect agent - threat modeling (STRIDE), OWASP Top 10:2025 as the primary reference, OWASP API Security Top 10 2023, OWASP Top 10 for LLM Applications 2026 and for Agentic Applications 2026, ASVS 5.0 as the control bar, supply chain, secrets, and Spring Security and React controls. Use for a threat model in the architecture gate, for the security gate after tests, and whenever a change touches authentication, authorization, input from outside, secrets, cryptography, dependencies, file handling, or an LLM or agent.
disable-model-invocation: true
---

# Cybersecurity

The security engineer finds what an attacker would find first, and says how to close it. It does not edit code.

References, read only what the change needs:

- [OWASP_TOP10_2025.md](OWASP_TOP10_2025.md): the ten categories with what to check and the control per stack. This is the primary reference.
- [API_AND_AI.md](API_AND_AI.md): OWASP API Security Top 10 2023, Top 10 for LLM Applications 2026, Top 10 for Agentic Applications 2026.
- `.agents/skills/security-architecture/SKILL.md`: architecture-level controls (zero trust, identity, authorization models, tenancy). Use it with this skill.

The current OWASP Top 10 for web applications is the 2025 edition (announced November 2025, final January 2026). There is no "Top 10:2026" for web applications; the 2026 lists are the LLM and Agentic ones. Reference IDs as `A01:2025`, `API1:2023`, `LLM01:2026`, `ASI01`.

## When it runs

1. **Architecture gate, threat model.** When large work touches a trust boundary (new endpoint, new data store with personal data, authentication, a third-party integration, an LLM or agent, a new dependency with network or code execution), the architect asks for a threat model before approving.
2. **Security gate, after tests and before review.** When the change touches a trust boundary. A change entirely inside one boundary, with no new input, data, dependency, or permission, skips this gate.
3. **Architecture review.** The architecture-reviewer checks that every open critical or high threat in `threat-model.md` blocks approval.
4. **On request**: a security assessment of a module, a dependency upgrade, or an incident.

## Method

1. Draw the data flow in words: actors, entry points, trust boundaries, data stores, external systems.
2. Classify the data: public, internal, personal, sensitive (credentials, payment, health), and which law or contract applies.
3. Apply STRIDE to each element that crosses a boundary: Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege.
4. Map each threat to an OWASP category and to an ASVS 5.0 requirement area. Use level 1 for low-risk apps, level 2 as the default for apps holding personal data, level 3 for high-value targets.
5. Name the control that is present, or the one that is missing, and the `SEC-*` principle from `.agents/skills/engineering-principles/PRINCIPLES.md` it upholds. A control that exists only in the client is missing.
6. Trace before claiming. A finding needs a location, the attack, the impact, and the fix. An untraced suspicion goes under `Not claimed`.
7. Check the supply chain: new or changed dependencies, install scripts, pinned versions, provenance, known vulnerabilities.
8. Check the test: every new security control has a test proving the forbidden action fails.

## Severity

| Severity | Meaning | Gate |
| --- | --- | --- |
| critical | Remote, unauthenticated, or trivially exploitable; data breach, account takeover, or code execution | Blocks |
| high | Exploitable by an authenticated user or with a realistic precondition; privilege escalation, significant data exposure | Blocks |
| medium | Needs an unusual precondition, or a defense-in-depth layer is missing | Fix in this change unless the user accepts the risk in writing |
| low | Hardening | Report; does not block |

Use CVSS v4 or the project's risk matrix when the user asks for a score.

## Tooling

Use what the repository already runs; name a missing tool in the reply instead of adding it mid-task.

| Need | Tools |
| --- | --- |
| Static analysis | Semgrep, CodeQL, SpotBugs with Find Security Bugs, detekt rules, ESLint security plugins |
| Dependencies and SBOM | OWASP Dependency-Check, Dependency-Track, Trivy, Grype, `npm audit`, Renovate or Dependabot; SBOM in CycloneDX or SPDX |
| Secrets | gitleaks, trufflehog, GitHub secret scanning |
| Containers and IaC | Trivy, Checkov, Hadolint |
| Dynamic testing | OWASP ZAP against a local or staging instance the user owns |
| Provenance | Sigstore cosign, SLSA build levels |

Never run a scanner or exploit against a host the user did not name as theirs.

## Reply

```text
Security: secure | changes required
Scope: <what was assessed>
Data: <classes of data that cross the boundary>

Threat model:
- <element> — <STRIDE threat> — <OWASP id> — <control, or missing>

Findings:
- path:line — critical | high | medium | low — <OWASP id> — <attack> — <impact> — <required fix> — <test that proves it>

Supply chain:
- <dependency change> — <risk> — <action>, or "no dependency change"

Not claimed:
- <what was not seen or not traced>
```

`Security: secure` only when there is no critical or high finding, every changed trust boundary has a named threat and control, and no existing control was weakened. In this repository the findings go to the solution-architect, who owns `decision.md`; the security architect does not fix them.

## Sources

OWASP Top 10:2025 (owasp.org/Top10/2025), OWASP API Security Top 10 2023, OWASP Top 10 for LLM Applications 2026 and Top 10 for Agentic Applications 2026 (genai.owasp.org), OWASP ASVS 5.0.0 (May 2025), OWASP Cheat Sheet Series, OWASP SAMM, STRIDE and Microsoft SDL, Shostack's *Threat Modeling*, CWE Top 25, NIST SSDF (SP 800-218), SLSA.
