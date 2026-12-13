# OWASP Top 10:2025

The current web application list. Two categories are new for 2025 (A03 and A10); SSRF now sits under A01. For each category: what to check, and the control per stack.

## A01:2025 Broken Access Control

- Check: every endpoint and every object access is authorized on the server; IDOR (`/orders/{id}` returning another user's order); tenant isolation; privilege escalation through role or field changes; CORS; SSRF from user-supplied URLs.
- Spring: deny by default (`authorizeHttpRequests` ending in `anyRequest().authenticated()` or `denyAll()`), method security (`@PreAuthorize`) with ownership checks in the use case, tenant filter in one place; SSRF: allow-list hosts, block internal ranges and metadata endpoints, no redirects.
- React: hiding a button is not authorization; the server decides.

## A02:2025 Security Misconfiguration

- Check: defaults shipped in the diff (debug, stack traces, sample users, open admin), missing security headers, permissive CORS, verbose errors, exposed Actuator endpoints, cloud storage permissions, XML external entities.
- Spring: expose only `health` and `info` publicly; `server.error.include-stacktrace=never`; headers (HSTS, CSP, `X-Content-Type-Options`, frame options) through Spring Security; profiles that cannot enable dev settings in production.
- React: a Content Security Policy without `unsafe-inline` where possible; no source maps on public production unless intended.

## A03:2025 Software Supply Chain Failures

- Check: new or bumped dependencies (why, who maintains it, known CVEs), install or postinstall scripts, unpinned versions, typosquatting, CI actions not pinned to a commit, build provenance, compromised build tools.
- JVM: Gradle dependency verification or lockfiles, Maven enforcer, version catalog; scan with Dependency-Check or Trivy; SBOM in CycloneDX.
- React: lockfile committed, `npm ci`, review install scripts, pin GitHub Actions by SHA.

## A04:2025 Cryptographic Failures

- Check: sensitive data in transit without TLS or with verification disabled, at rest without encryption, weak algorithms (MD5, SHA-1, DES, ECB), static IVs, hard-coded keys, homemade crypto, password storage.
- JVM: passwords with Argon2id, bcrypt, or scrypt through Spring Security `PasswordEncoder`; AES-GCM for data; keys from a KMS or secret manager; `MessageDigest.isEqual` for constant-time compares.
- React: no secrets or keys in the bundle; HTTPS only.

## A05:2025 Injection

- Check: SQL, JPQL, NoSQL, LDAP, OS command, template, expression-language, log, and header injection; XSS in rendered output.
- JVM: parameterized queries and Spring Data methods; never concatenate into JPQL or native SQL; no `Runtime.exec` with user input; disable SpEL on user input; encode output.
- React: JSX escapes by default; `dangerouslySetInnerHTML` only with DOMPurify; validate URLs before using them in `href` (block `javascript:`).

## A06:2025 Insecure Design

- Check: missing threat model for new attack surface, business-logic abuse (skipping a step, replaying, negative quantities), missing rate limits on costly or sensitive flows, trust in client-calculated values.
- Controls: threat model in the architecture gate, invariants enforced server-side in the domain, rate limits and quotas, abuse-case tests.

## A07:2025 Authentication Failures

- Check: credential stuffing and brute force, weak password rules, missing MFA for sensitive accounts, session fixation, tokens without expiry, JWT `alg=none` or unverified signatures, password reset flaws, account enumeration.
- Spring: Spring Security with OAuth2 or OIDC resource server; validate issuer, audience, expiry, and signature; short-lived access tokens; rotate refresh tokens; lockout or throttling.
- React: tokens in secure, `HttpOnly`, `SameSite` cookies over `localStorage` when possible; PKCE for public clients.

## A08:2025 Software or Data Integrity Failures

- Check: unsigned updates or artifacts, insecure deserialization, CI/CD pipelines that run untrusted code, data accepted from untrusted sources without integrity checks.
- JVM: no Java native deserialization of untrusted input; Jackson without default typing; verify signatures of artifacts and webhooks (HMAC).
- React: Subresource Integrity for third-party scripts.

## A09:2025 Security Logging & Alerting Failures

- Check: authentication failures, access-control denials, and high-value actions are logged and alert someone; logs contain no secrets, tokens, or unnecessary personal data; log injection.
- JVM: structured security events with correlation ids; mask sensitive fields; alerts on spikes of 401/403.

## A10:2025 Mishandling of Exceptional Conditions

- Check: fail-open behavior on errors, timeouts, or partial failures; stack traces or internals in responses; resource exhaustion on error paths; unchecked return values; inconsistent state after a failure.
- JVM: fail closed in security decisions; `@ControllerAdvice` with RFC 9457 `ProblemDetail` and no internals; timeouts and bounded retries; transactions that roll back cleanly.
- React: error boundaries that show a safe message; never render raw error payloads.
