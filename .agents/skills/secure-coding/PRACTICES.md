# Secure coding practices catalog

Each entry: **ID — name**: the rule. *Apply:* what to write. *Violation:* the signal a reviewer cites. Same format as `engineering-principles/PRINCIPLES.md`.

Read only the sections the container needs. Attack categories are in `cybersecurity/OWASP_TOP10_2025.md` and `cybersecurity/API_AND_AI.md`. Design-level controls are in `security-architecture/REFERENCE.md`. Language hazards are in `clean-code/LANGUAGE_HAZARDS.md`. Do not repeat them; cite them.

## 1. OWASP Top 10 Proactive Controls 2024

The 2024 edition is the current release (top10proactive.owasp.org). Each control maps to the practices developers write.

- **SCD-PC1 — C1: Implement Access Control**: decide on the server, for every request and every object. *Apply:* `SCD-AUTHZ-*`. *Violation:* access decided by what the UI shows.
- **SCD-PC2 — C2: Use Cryptography to Protect Data**: protect data in transit and at rest with vetted libraries and managed keys. *Apply:* `SCD-CRYPTO-*`, `SCD-SECRET-*`. *Violation:* plaintext personal data in a column; a key in the repo.
- **SCD-PC3 — C3: Validate all Input & Handle Exceptions**: allow-list input at the boundary; keep data out of interpreters; fail closed on errors. *Apply:* `SCD-IN-*`, `SCD-INJ-*`, `SCD-ERR-*`. *Violation:* unchecked input reaches SQL, a shell, or a template; an exception path continues the transaction.
- **SCD-PC4 — C4: Address Security from the Start**: security requirements and the ASVS level exist before code. *Apply:* threat model (`security-architecture`), ASVS level per container (SKILL.md procedure). *Violation:* a security control added after a penetration test finding.
- **SCD-PC5 — C5: Secure By Default Configurations**: the shipped configuration is the safe one. *Apply:* `SCD-FW-*`; debug off; no sample users; minimal exposed endpoints. *Violation:* a production profile that inherits developer settings.
- **SCD-PC6 — C6: Keep your Components Secure**: know, pin, scan, and update every dependency. *Apply:* `SCD-DEP-*`. *Violation:* a dependency with a known exploited CVE past the remediation window.
- **SCD-PC7 — C7: Secure Digital Identities**: strong authentication, safe password storage, session and token handling. *Apply:* `SCD-AUTHN-*`, `SCD-SESS-*`. *Violation:* own password hashing; sessions that never expire.
- **SCD-PC8 — C8: Leverage Browser Security Features**: let the browser enforce isolation. *Apply:* `SCD-WEB-*`. *Violation:* no CSP; session cookie without `HttpOnly` or `SameSite`.
- **SCD-PC9 — C9: Implement Security Logging and Monitoring**: log security events, protect logs, alert. *Apply:* `SCD-LOG-*`. *Violation:* failed logins nobody can see.
- **SCD-PC10 — C10: Stop Server Side Request Forgery**: the server fetches only destinations it allows. *Apply:* `SCD-SSRF-*`. *Violation:* a webhook or image URL fetched as given.

## 2. OWASP ASVS 5.0.0

Stable release: 5.0.0 (May 2025). Cite a requirement as `v5.0.0-<chapter>.<section>.<requirement>`.

### Levels

| Level | Share of requirements | Character |
| --- | --- | --- |
| L1 | About 20% | Minimum; first layer of defense against common attacks that need no precondition |
| L2 | About 50% more (L1 + L2 is about 70%) | Most applications should reach it; less common attacks or more complex protections |
| L3 | The last about 30% | Highest assurance; defense in depth and hard-to-implement controls |

ASVS does not prescribe a level. The organization picks it by risk and the sensitivity of the application. The pick rule for this repository is in SKILL.md.

### Chapter map (what developers implement)

- **V1 Encoding and Sanitization**: contextual output encoding, injection prevention, sanitization, memory and unmanaged code, safe deserialization. → `SCD-ENC`, `SCD-INJ`, `SCD-DESER`, `SCD-MEM`.
- **V2 Validation and Business Logic**: documented input rules, input validation, business-logic sequence and limits, anti-automation. → `SCD-IN`, `SCD-RACE`, `SCD-RES`.
- **V3 Web Frontend Security**: content interpretation, cookie setup, security headers, origin separation (CSRF, CORS), external resource integrity. → `SCD-WEB`.
- **V4 API and Web Service**: generic web service rules, HTTP message validation, GraphQL, WebSocket. → `SCD-IN`, `SCD-RES`; `API1:2023`..`API10:2023`.
- **V5 File Handling**: upload size and type, storage, download. → `SCD-FILE`.
- **V6 Authentication**: password security, brute-force controls, factor lifecycle and recovery, MFA, out-of-band, cryptographic authenticators, identity provider. → `SCD-AUTHN`.
- **V7 Session Management**: token generation, timeout, termination, session abuse, federated re-authentication. → `SCD-SESS`.
- **V8 Authorization**: documented rules, function, data, and field level, operation-level checks. → `SCD-AUTHZ`.
- **V9 Self-contained Tokens**: token source and integrity, token content (time span, audience). → `SCD-SESS-4`.
- **V10 OAuth and OIDC**: client, resource server, authorization server, OIDC client, provider, consent. → `SCD-AUTHN-6`, `SCD-SESS-4`; protocol choice in `security-architecture`.
- **V11 Cryptography**: crypto inventory, implementation, algorithms, hashing, random values, public key, in-use data. → `SCD-CRYPTO`.
- **V12 Secure Communication**: TLS, HTTPS to external services, service-to-service. → `SCD-CRYPTO-6`.
- **V13 Configuration**: configuration documentation, backend communication, secret management, information leakage. → `SCD-SECRET`, `SCD-FW`, `SCD-ERR-2`.
- **V14 Data Protection**: data classification, general protection, client-side data. → `SCD-LOG-2`, `SEC-PRIV`, `SEC-MIN`.
- **V15 Secure Coding and Architecture**: dependency rules, dangerous functionality, defensive coding, safe concurrency. → `SCD-DEP`, `SCD-RACE`, `SCD-DESER`.
- **V16 Security Logging and Error Handling**: security events, log protection, error handling, fail securely. → `SCD-LOG`, `SCD-ERR`.
- **V17 WebRTC**: TURN server, media, signaling. Apply only when the container uses WebRTC.

## 3. CWE Top 25 (2025) → prevention

The 2025 list (MITRE, December 2025) is the latest list on 2026-12-14. Rank in brackets.

| Group | Weaknesses | Prevention | Practices |
| --- | --- | --- | --- |
| Injection and code | CWE-79 XSS [1], CWE-89 SQL injection [2], CWE-78 OS command injection [9], CWE-94 code injection [10], CWE-77 command injection [23] | Encode output by context; bind parameters; no shell; no `eval` of data | `SCD-ENC-*`, `SCD-INJ-*` |
| Browser origin | CWE-352 CSRF [3] | `SameSite` cookies, framework CSRF tokens or Fetch Metadata checks | `SCD-WEB-1`, `SCD-WEB-2` |
| Access control | CWE-862 missing authorization [4], CWE-863 incorrect authorization [17], CWE-284 improper access control [19], CWE-639 user-controlled key [24] | Deny by default; object-level check with owner or tenant from the token; central policy | `SCD-AUTHZ-*` |
| Authentication | CWE-306 missing authentication for critical function [21] | Authenticate every non-public route by default; test the unauthenticated path | `SCD-AUTHN-1`, `SCD-FW-*` |
| Memory | CWE-787 out-of-bounds write [5], CWE-416 use after free [7], CWE-125 out-of-bounds read [8], CWE-120 classic buffer overflow [11], CWE-476 NULL dereference [13], CWE-121 stack overflow [14], CWE-122 heap overflow [16] | Memory-safe language for new code; sanitizers and fuzzing for C and C++; small audited `unsafe` | `SCD-MEM-*` |
| Files and paths | CWE-22 path traversal [6], CWE-434 dangerous file upload [12] | Server-generated names; canonicalize and jail; allow-list types; store outside web root | `SCD-FILE-*` |
| Data handling | CWE-502 untrusted deserialization [15], CWE-20 improper input validation [18], CWE-200 sensitive information exposure [20] | Data-only formats; allow-list validation; response DTOs; no internals in errors | `SCD-DESER-*`, `SCD-IN-*`, `SCD-ERR-2` |
| Outbound and resources | CWE-918 SSRF [22], CWE-770 allocation without limits [25] | Destination allow-list; limits on size, count, time, and rate | `SCD-SSRF-*`, `SCD-RES-*` |

## 4. Practices by area

### 4.1 Input validation (C3, V2)

- **SCD-IN-1 — Allow-list at the boundary**: accept only known-good type, length, range, format, and set. *Apply:* schema validation (Bean Validation, Pydantic, zod, serde with typed structs) at the adapter; reject, do not repair. *Violation:* a deny-list regex; validation only in the frontend.
- **SCD-IN-2 — Parse, don't validate**: turn input into a typed value once and pass the type inward (`DES-PARSE`). *Apply:* value objects such as `Email`, `OrderId`, `Money`. *Violation:* raw `String` ids and amounts in the domain.
- **SCD-IN-3 — Canonicalize before you check**: decode and normalize (URL decoding, Unicode normalization, path resolution) once, then validate the result. *Violation:* a check on the raw value and use of the decoded value.
- **SCD-IN-4 — Reject unknown fields on sensitive input**: bind to a request DTO with explicit fields; no binding into entities. *Violation:* mass assignment sets `role` or `ownerId` (`API3:2023`).
- **SCD-IN-5 — Validation is not the injection defense**: validate and also bind parameters and encode output. *Violation:* "the input is validated, so concatenation is safe".

### 4.2 Output encoding (V1, V3)

- **SCD-ENC-1 — Encode for the output context**: HTML body, HTML attribute, JavaScript, CSS, and URL each need their own encoder. *Apply:* auto-escaping templates (JSX, Thymeleaf, Django, Go `html/template`); OWASP Java Encoder where code writes HTML. *Violation:* HTML built with string concatenation.
- **SCD-ENC-2 — Raw HTML only after sanitization**: sanitize user HTML with a maintained allow-list sanitizer (DOMPurify, OWASP Java HTML Sanitizer, nh3 in Python, ammonia in Rust). *Violation:* `dangerouslySetInnerHTML`, `v-html`, `|safe`, `mark_safe`, `th:utext` on stored user data.
- **SCD-ENC-3 — Safe URLs in links**: allow `https:` and `mailto:` schemes only for user URLs in `href` and `src`. *Violation:* a `javascript:` URL renders.
- **SCD-ENC-4 — Encode logs and headers**: strip or encode CR and LF in values written to logs and HTTP headers. *Apply:* structured (JSON) logs. *Violation:* forged log lines; header splitting.

### 4.3 Injection prevention (V1.2)

- **SCD-INJ-1 — Bind parameters**: SQL, JPQL, HQL, and NoSQL use placeholders. *Apply:* `PreparedStatement`, Spring Data `:param`, SQLAlchemy `text()` with `bindparams`, Django ORM, `database/sql` `?`/`$1`, sqlx `query!`/`.bind()`. *Violation:* concatenation, f-strings, template literals, or `format!` in query text.
- **SCD-INJ-2 — Allow-list identifiers**: column names, sort fields, and table names cannot be bound; map input to a fixed set. *Violation:* `ORDER BY ${sort}`.
- **SCD-INJ-3 — No shell for OS commands**: call the program with an argument array; put `--` before user arguments. *Apply:* `ProcessBuilder(list)`, `subprocess.run([...])` without `shell=True`, `exec.Command(name, args...)`, Node `execFile`/`spawn` without `shell`. *Violation:* `Runtime.exec(String)`, `os.system`, Node `exec` with input.
- **SCD-INJ-4 — Know the ORM escape hatches**: raw APIs do not parameterize for you. *Apply:* review every `nativeQuery`, `.raw()`, `.extra()`, `RawSQL`, `literal()`, `$queryRawUnsafe`. *Violation:* user text inside any of them.
- **SCD-INJ-5 — No template or expression injection**: never build template source or an expression from input; pass input as data. *Violation:* user text compiled by Jinja2, FreeMarker, Velocity, SpEL, OGNL, or JavaScript `eval`/`new Function`.
- **SCD-INJ-6 — LDAP, XPath, and header values**: use the library encoder for each interpreter. *Violation:* a filter string built from input.

### 4.4 Authentication (C7, V6)

- **SCD-AUTHN-1 — Authenticated by default**: every route needs authentication unless it is on an explicit public list. *Violation:* a new admin or internal endpoint reachable without login (CWE-306).
- **SCD-AUTHN-2 — Store passwords with a password hashing function**: per OWASP Password Storage Cheat Sheet: Argon2id, minimum m=19 MiB, t=2, p=1; else scrypt N=2^17, r=8, p=1; bcrypt only for legacy, cost 10 or more, input limit 72 bytes; PBKDF2-HMAC-SHA256 with 600,000 iterations or more when FIPS-140 is required. *Apply:* the framework encoder (Spring `DelegatingPasswordEncoder`, Django hashers, `argon2-cffi`, `argon2` crate); rehash on login when parameters rise. *Violation:* SHA-256 or MD5 of a password; a shared salt.
- **SCD-AUTHN-3 — Password rules from ASVS**: minimum 8 characters, 15 strongly recommended (`v5.0.0-6.2.1`); allow at least 64 characters (`v5.0.0-6.2.9`); check new passwords against breached-password lists. *Violation:* a 16-character maximum; mandatory composition rules.
- **SCD-AUTHN-4 — Throttle guessing**: rate-limit and slow down failed logins per account and per source (`v5.0.0-6.3.1`). *Violation:* unlimited login attempts.
- **SCD-AUTHN-5 — MFA at L2 and above**: L2 requires MFA or a combination of factors; L3 requires a hardware-based, phishing-resistant factor (`v5.0.0-6.3.3`). *Apply:* WebAuthn or passkeys first; TOTP next; SMS only as a fallback the risk allows. *Violation:* single factor on an L2 container.
- **SCD-AUTHN-6 — Prefer the identity provider**: use OIDC with a maintained library; do not write login, reset, or MFA flows by hand when an IdP exists. *Violation:* each service stores passwords (`security-architecture`).
- **SCD-AUTHN-7 — Safe recovery and no enumeration**: reset tokens from a CSPRNG, single use, short expiry, stored hashed; same response and timing for known and unknown accounts; end other sessions after a reset. *Violation:* "user not found" on the reset form.

### 4.5 Sessions and tokens (C7, V7, V9)

- **SCD-SESS-1 — Session ids from a CSPRNG**: at least 128 bits of entropy (`v5.0.0-7.2.3`); verified by a trusted backend (`v5.0.0-7.2.1`). *Violation:* a sequential or time-based session id.
- **SCD-SESS-2 — Rotate on login**: issue a new session token on authentication and re-authentication; end the old one (`v5.0.0-7.2.4`). *Violation:* session fixation.
- **SCD-SESS-3 — Expire and revoke**: idle and absolute timeouts per the documented policy; logout and password change invalidate on the server. *Violation:* logout only deletes the cookie.
- **SCD-SESS-4 — Verify self-contained tokens fully**: check the signature or MAC before reading claims (`v5.0.0-9.1.1`); allow-list algorithms and never accept `none` (`v5.0.0-9.1.2`); check `exp` and `nbf` (`v5.0.0-9.2.1`) and `aud` against the service (`v5.0.0-9.2.3`) and `iss`. *Apply:* the framework resource server (Spring Security OAuth2 resource server, a maintained JOSE library); RFC 8725. *Violation:* `jwt.decode` without verification; `alg` read from the token header.
- **SCD-SESS-5 — Tokens hold no secrets**: a signed JWT is readable by anyone. *Violation:* personal data or internal flags in a JWT payload.
- **SCD-SESS-6 — Short-lived access, rotated refresh**: short access-token lifetime; refresh tokens rotate and are bound to the client. *Violation:* a 30-day bearer token with no revocation.

### 4.6 Browser features (C8, V3)

- **SCD-WEB-1 — Cookie attributes**: session cookies `Secure`, `HttpOnly`, `SameSite=Lax` or `Strict`; prefer the `__Host-` prefix. *Violation:* a session cookie readable by JavaScript.
- **SCD-WEB-2 — CSRF defense for cookie sessions**: keep the framework CSRF protection on, or check Fetch Metadata and `Origin` on unsafe methods. *Violation:* CSRF disabled on a cookie-session application "because it is an API".
- **SCD-WEB-3 — Security headers**: CSP without `unsafe-inline` where possible, HSTS, `X-Content-Type-Options: nosniff`, `frame-ancestors` or `X-Frame-Options`, Referrer-Policy. *Violation:* no CSP on a page that renders user content.
- **SCD-WEB-4 — Explicit CORS**: allow-list origins; never reflect `Origin` with credentials; never `*` with credentials. *Violation:* `Access-Control-Allow-Origin` echoes the request.
- **SCD-WEB-5 — Third-party scripts**: Subresource Integrity on CDN scripts; no secrets in the bundle. *Violation:* a script tag to a CDN with no `integrity`.

### 4.7 Authorization in code (C1, V8)

- **SCD-AUTHZ-1 — Deny by default**: the policy ends in deny; a missing rule denies. *Apply:* Spring `anyRequest().authenticated()` or `denyAll()`; a router-level dependency in FastAPI; middleware on every Express or axum router. *Violation:* new routes are public until someone adds a rule.
- **SCD-AUTHZ-2 — Object-level check in the use case**: load by id and owner or tenant together; take owner and tenant from the authenticated principal, never from the body or path. *Apply:* `findByIdAndOwnerId`; tenant filter in one place. *Violation:* `findById(id)` then return (CWE-639, `API1:2023`).
- **SCD-AUTHZ-3 — One policy point**: express rules in one module (policy service, `@PreAuthorize` with a policy bean, OPA or Cedar per `security-architecture`); controllers call it. *Violation:* role checks copied into many handlers.
- **SCD-AUTHZ-4 — Field-level control**: response DTOs expose only allowed fields; write DTOs accept only editable fields. *Violation:* the entity serialized straight to JSON (`API3:2023`).
- **SCD-AUTHZ-5 — Test the forbidden path**: each rule has a test where another user, another tenant, or a lower role fails. *Violation:* only happy-path tests for a protected endpoint.

### 4.8 Cryptography (C2, V11, V12)

- **SCD-CRYPTO-1 — No custom crypto**: use the platform library at the highest level (JCA with AES-GCM, Python `cryptography`, Go `crypto/*`, Tink, libsodium, RustCrypto or `ring`). *Violation:* an own cipher, MAC, or key-derivation scheme.
- **SCD-CRYPTO-2 — Approved algorithms**: AES with at least 128-bit keys, ideally 256, in an authenticated mode, GCM or CCM first (`v5.0.0-11.3.2`); unique nonce per key; RSA only for interoperability, at least 2048 bits with OAEP. *Violation:* ECB; a static IV; MD5 or SHA-1 for integrity or signatures.
- **SCD-CRYPTO-3 — Plan the post-quantum move**: keep a crypto inventory (ASVS V11.1); NIST IR 8547 deprecates RSA key establishment after 2030 and disallows it after 2035, per the OWASP Cryptographic Storage Cheat Sheet. *Violation:* algorithms hard-coded in many places with no inventory.
- **SCD-CRYPTO-4 — CSPRNG for anything unguessable**: at least 128 bits (`v5.0.0-11.5.1`). Use `SecureRandom`, Python `secrets`, Go `crypto/rand`, Node `crypto.randomBytes`, Rust `OsRng`. UUIDs do not meet the rule. *Violation:* `Math.random()`, `java.util.Random`, `math/rand`, `random` for tokens.
- **SCD-CRYPTO-5 — Keys outside the data**: keys from a KMS or HSM; envelope encryption; rotation (`security-architecture` sections 6–7). Compare MACs in constant time (`MessageDigest.isEqual`, `hmac.compare_digest`, `subtle.ConstantTimeCompare`, `crypto.timingSafeEqual`). *Violation:* the key in the same table as the ciphertext; `==` on a MAC.
- **SCD-CRYPTO-6 — TLS on, verification on**: TLS for every external and service-to-service call; keep certificate and hostname checks on; trust a private CA explicitly when needed. *Violation:* `verify=False`, `InsecureSkipVerify: true`, `rejectUnauthorized: false`, `NODE_TLS_REJECT_UNAUTHORIZED=0`, `danger_accept_invalid_certs(true)`, a trust-all `TrustManager`.

### 4.9 Secrets in code and CI (V13.3, SEC-SECRET)

- **SCD-SECRET-1 — Inject at runtime**: secrets come from a secret manager or the runtime environment; never from source, images, or client bundles. *Violation:* a secret in a `NEXT_PUBLIC_` or `VITE_` variable, a Dockerfile `ENV`, or `application.yml`.
- **SCD-SECRET-2 — Scan before and after commit**: pre-commit hook and CI secret scanning; push protection where the host offers it. *Violation:* a key found in history after release.
- **SCD-SECRET-3 — Revoke first**: on a leak, revoke and rotate, then clean history. Rewriting history alone is not remediation. *Violation:* a leaked key still valid.
- **SCD-SECRET-4 — Short-lived CI credentials**: CI gets cloud access through OIDC federation, not long-lived keys; untrusted pull requests get no secrets. *Violation:* a static cloud admin key in CI variables.

### 4.10 Error handling (C3, V16.5)

- **SCD-ERR-1 — Fail closed**: an exception in validation, authentication, or authorization stops the operation (`v5.0.0-16.5.3`, `SEC-DEFAULT`). *Violation:* `catch (Exception e) { return true; }`; `except: pass` around a token check.
- **SCD-ERR-2 — Generic errors outside, detail inside**: clients get a safe message and a correlation id (RFC 9457 problem details); logs get the detail. *Violation:* stack traces, SQL, or library versions in a response (CWE-200).
- **SCD-ERR-3 — Catch narrowly**: catch the specific exception you can handle; let the rest reach one boundary handler. *Violation:* a broad `catch` that turns failure into success (`clean-code/LANGUAGE_HAZARDS.md`).

### 4.11 Security logging (C9, V16, OWASP Logging Cheat Sheet)

- **SCD-LOG-1 — Log security events**: authentication successes and failures, authorization failures, input validation failures, session management failures, use of high-risk functions (admin actions, permission changes, data export), and security-relevant errors. Record when, where, who, what, and the outcome. *Violation:* no log line for a denied access.
- **SCD-LOG-2 — Never log secrets or sensitive data**: no passwords, access tokens, session ids (hash them if you must correlate), connection strings, encryption keys, payment data, sensitive personal data, or source code. Mask or drop them (`v5.0.0-16.2.5`). *Violation:* the full request or exception object logged on an auth path.
- **SCD-LOG-3 — Structured and encoded**: JSON logs with fixed fields and a correlation id; encode CR and LF (`SCD-ENC-4`). *Violation:* free text that a user can inject lines into.
- **SCD-LOG-4 — Protect and alert**: logs go to an append-only store with restricted access; alerts on spikes of 401, 403, and lockouts. *Violation:* application users can read or delete security logs.

### 4.12 Files and paths (V5)

- **SCD-FILE-1 — Server-generated names and a jail**: store files under generated names; resolve the path, then check it is inside the base directory. *Apply:* Java `toRealPath()` plus `startsWith(base)`; Python `Path.resolve()` plus `is_relative_to`; Go `os.Root` (Go 1.24+). *Violation:* user file names joined into a path (CWE-22).
- **SCD-FILE-2 — Allow-list upload types**: check extension and content signature; limit size and count; re-encode images when you can. *Violation:* upload accepted by `Content-Type` alone (CWE-434).
- **SCD-FILE-3 — Store outside the web root**: object storage or a non-executable directory; serve with `Content-Disposition: attachment` and `nosniff`. *Violation:* uploads served from the application origin as HTML.
- **SCD-FILE-4 — Bound archives**: limit entries, total size, and compression ratio; reject entries with `..` or absolute paths. *Violation:* zip slip; a decompression bomb.

### 4.13 Deserialization (V1.5)

- **SCD-DESER-1 — Data-only formats**: JSON, Protocol Buffers, or CBOR into explicit types. *Violation:* Java `ObjectInputStream`, Python `pickle`, `yaml.load`, .NET `BinaryFormatter`, PHP `unserialize` on untrusted bytes.
- **SCD-DESER-2 — No polymorphic type from input**: no Jackson default typing or class-name type ids; allow-list subtypes; use `ObjectInputFilter` when Java serialization cannot be removed. *Violation:* `@JsonTypeInfo(use = Id.CLASS)` on external input.
- **SCD-DESER-3 — Sign what round-trips**: data that leaves and returns (state, cookies, cache keys) carries an HMAC that is verified first. *Violation:* server state trusted from a client cookie.

### 4.14 SSRF (C10)

- **SCD-SSRF-1 — Allow-list destinations**: scheme, host, and port from a fixed list or a per-tenant registered list. *Violation:* any user URL fetched.
- **SCD-SSRF-2 — Check the resolved address**: resolve once; block loopback, private, link-local (including `169.254.169.254`), and their IPv6 forms; connect to the checked address. *Violation:* host-name check only; DNS rebinding.
- **SCD-SSRF-3 — No blind redirects**: turn off redirects or re-check each hop. *Violation:* an allowed host that redirects to the metadata endpoint.
- **SCD-SSRF-4 — Isolate egress**: route user-driven fetches through an egress proxy with its own allow-list; do not return raw responses. *Violation:* the fetcher runs with the service's network and cloud role.

### 4.15 XML and XXE (V1)

- **SCD-XML-1 — Turn off DTDs and external entities**: Java `disallow-doctype-decl` on `DocumentBuilderFactory` and `SAXParserFactory`; Python `defusedxml`; .NET `DtdProcessing.Prohibit`. *Violation:* a default parser on uploaded XML, SVG, or Office files (OWASP XXE Prevention Cheat Sheet).
- **SCD-XML-2 — Prefer JSON for new interfaces**: when XML is required, validate against a schema after safe parsing. *Violation:* entity expansion bombs accepted.

### 4.16 Concurrency and race conditions (V15.4)

- **SCD-RACE-1 — Atomic check-and-act**: put the check and the change in one statement or transaction: conditional `UPDATE ... WHERE balance >= :amount`, unique constraints, `SELECT ... FOR UPDATE`, optimistic version columns. *Violation:* read balance, then write balance (TOCTOU); a coupon redeemed twice in parallel.
- **SCD-RACE-2 — Idempotency keys**: retried or parallel requests apply once (`DES-IDEM`). *Violation:* a double charge on retry.
- **SCD-RACE-3 — Files without check-then-use**: open with exclusive create flags; operate on the handle, not the path. *Violation:* `exists()` then `open()` on a shared directory.

### 4.17 Resource limits (CWE-770, V2.4, V15.2)

- **SCD-RES-1 — Bound every input**: body size, page size, array length, upload size, GraphQL depth and cost, request rate per client. *Violation:* `?limit=1000000` accepted (`API4:2023`).
- **SCD-RES-2 — Timeouts everywhere**: inbound server timeouts and outbound client timeouts (`ARC-NET`). *Violation:* an HTTP client with no timeout.
- **SCD-RES-3 — Safe regular expressions**: no user-built patterns; use linear-time engines (Go `regexp`, Rust `regex`, RE2) for untrusted text. *Violation:* catastrophic backtracking on user input (ReDoS).

### 4.18 Memory safety (V1.4)

- **SCD-MEM-1 — Memory-safe language for new code**: CISA and NSA (June 2025) recommend memory-safe languages and a roadmap for existing C and C++. *Violation:* a new parser or network service in C or C++ without a recorded reason.
- **SCD-MEM-2 — Small, documented `unsafe`**: each Rust `unsafe` block states its invariant in a `// SAFETY:` comment, is wrapped in a safe API, and has tests under Miri. *Violation:* `unsafe` spread through business code (`LANGUAGE_HAZARDS.md`, Rust).
- **SCD-MEM-3 — Guard the FFI boundary**: check lengths, nulls, ownership, and lifetimes where Rust, Go (cgo), Java (JNI), or Python (C extensions, `ctypes`) meet native code. *Violation:* a pointer and length from the caller used unchecked.
- **SCD-MEM-4 — Harden what stays native**: compiler hardening flags, AddressSanitizer and UBSan in CI, continuous fuzzing of parsers. *Violation:* C or C++ that is never fuzzed.

### 4.19 Dependency hygiene (C6, V15.2)

- **SCD-DEP-1 — Lock and pin**: commit lockfiles; pin CI actions by SHA (`DEL-LOCK`). *Violation:* floating ranges resolved in CI.
- **SCD-DEP-2 — Scan and act in a window**: SCA in every pipeline; fix within the documented remediation window (`v5.0.0-15.2.1`); an automated update bot (`DEL-DEPBOT`). *Violation:* a known exploited CVE past its window.
- **SCD-DEP-3 — Know the source**: SBOM per release (`DEL-SBOM`); dependencies only from the expected registry; defend against dependency confusion (`v5.0.0-15.2.4`); verify signatures and provenance (`DEL-SIGNART`, `DEL-SLSA`). *Violation:* an internal package name also resolvable on the public registry.
- **SCD-DEP-4 — Justify each new dependency**: maintainer health, license, install scripts, transitive count. Mark risky components (`v5.0.0-15.1.4`). *Violation:* a library added for one helper function.

### 4.20 Secure defaults per framework (C5)

Keep these defaults on. Turning one off needs an ADR.

- **SCD-FW-1 — Spring Security (Kotlin, Java)**: with Spring Boot, secures all endpoints when on the classpath; CSRF protection on; default headers (cache control, `nosniff`, HSTS on HTTPS, frame options). *Apply:* end `authorizeHttpRequests` with deny or authenticated; method security with ownership checks; `DelegatingPasswordEncoder`; expose only `health` and `info` from Actuator. *Violation:* `csrf { disable() }` on a cookie-session app; `permitAll()` as the last rule.
- **SCD-FW-2 — Django**: auto-escaping templates, `CsrfViewMiddleware`, ORM parameterization, `SecurityMiddleware`. *Apply:* run `manage.py check --deploy`; `DEBUG = False` in production. *Violation:* `|safe` on user data; `.raw()` or `.extra()` with string formatting.
- **SCD-FW-3 — FastAPI**: Pydantic validates declared types; authentication is not on by default. *Apply:* a security dependency on each router; explicit `CORSMiddleware` origins; disable `docs_url` and `openapi_url` where the API is not public; add CSRF defense if cookies carry auth. *Violation:* a router with no auth dependency.
- **SCD-FW-4 — Express and Next.js**: Express ships few defaults: add `helmet`, body size limits, auth middleware, and `app.disable("x-powered-by")`. Next.js Server Actions accept only POST and compare `Origin` with the host; Route Handlers get no CSRF check. *Apply:* check authentication and authorization inside every Server Action and Route Handler; middleware is not the only check. *Violation:* auth only in `middleware.ts`; a state-changing Route Handler with cookie auth and no `Origin` check.
- **SCD-FW-5 — Go `net/http`**: `html/template` escapes by context; `http.Server` has no timeouts by default. *Apply:* set `ReadHeaderTimeout`, `ReadTimeout`, `WriteTimeout`, `IdleTimeout`; `http.MaxBytesReader`; `http.CrossOriginProtection` (Go 1.25+, use 1.25.1 or later for CVE-2025-47910). *Violation:* `text/template` for HTML; a zero-value `http.Server` on a public port.
- **SCD-FW-6 — Rust axum**: `DefaultBodyLimit` caps `Bytes`, `String`, `Json`, and `Form` at 2 MB; no authentication by default. *Apply:* auth as an extractor or `tower` middleware on every router; `tower-http` timeout and body-limit layers; keep `DefaultBodyLimit` unless you replace it. *Violation:* `DefaultBodyLimit::disable()` with no other limit.

### 4.21 LLM and AI features (`cybersecurity/API_AND_AI.md`)

- **SCD-AI-1 — Model input is untrusted**: user text, retrieved documents, tool results, and images can carry instructions (prompt injection). Separate instructions from data; never let content change the tool set or goal. *Violation:* retrieved text concatenated into the system prompt.
- **SCD-AI-2 — Model output is untrusted input**: encode, validate against a schema, and bind parameters before use. *Violation:* model output into SQL, a shell, `eval`, HTML, or a URL fetch.
- **SCD-AI-3 — The model never authorizes**: authorization runs in code with the user's identity; tools get least privilege; irreversible actions need human approval. *Violation:* a tool call that uses a service admin token.
- **SCD-AI-4 — Nothing secret in prompts**: assume system prompts and context leak; filter personal data out; respect tenant boundaries in retrieval. *Violation:* an API key or authorization rule in the system prompt.
- **SCD-AI-5 — Bound consumption**: token, rate, cost, and time limits per user. *Violation:* one user can run an unbounded agent loop.

## 5. Security testing in the pipeline

- **SCD-TEST-1 — SAST on every change**: block on new high findings. *Violation:* SAST runs nightly and nobody reads it.
- **SCD-TEST-2 — SCA on every change and on a schedule**: new CVEs appear in unchanged code. *Violation:* scanning only at release.
- **SCD-TEST-3 — Secret scanning before push and in CI**. *Violation:* scanning only the default branch.
- **SCD-TEST-4 — DAST against a deployed test instance the team owns**: baseline scan per deploy; full scan on a schedule. *Violation:* no dynamic test before production.
- **SCD-TEST-5 — Security unit tests and fuzzing**: tests prove forbidden actions fail (`SCD-AUTHZ-5`); fuzz parsers and decoders. *Violation:* a security control with no test.

| Stack | SAST | SCA | Fuzzing and extras |
| --- | --- | --- | --- |
| Kotlin, Java | Semgrep, CodeQL, SpotBugs with Find Security Bugs, detekt | OWASP Dependency-Check, Trivy, Grype, OSV-Scanner | Jazzer; Gradle dependency verification |
| Python | Bandit, Semgrep, CodeQL | pip-audit, OSV-Scanner | Atheris |
| Go | gosec, CodeQL, Semgrep | govulncheck, OSV-Scanner | `go test -fuzz` |
| Rust | Clippy, Semgrep | cargo-audit, cargo-deny, OSV-Scanner | cargo-fuzz, Miri for `unsafe` |
| TypeScript, React, Node | ESLint with `eslint-plugin-security`, Semgrep, CodeQL | `npm audit`, OSV-Scanner, Trivy | — |
| All | — | Syft or the build plugin for the SBOM | Secrets: gitleaks, trufflehog, GitHub secret scanning; DAST: ZAP; containers and IaC: Trivy, Checkov |

Use what the repository already runs. Never scan a host the user did not name as theirs (`cybersecurity`).

## 6. Reference standards

- **SEI CERT Coding Standards** (Carnegie Mellon SEI): rules for C, C++, Java, and Android. Cite them for native and JVM code reviews.
- **OWASP Cheat Sheet Series**: Password Storage, Cryptographic Storage, Logging, Session Management, Authentication, Authorization, Input Validation, Cross Site Scripting Prevention, SQL Injection Prevention, Query Parameterization, OS Command Injection Defense, Cross-Site Request Forgery Prevention, Server Side Request Forgery Prevention, XML External Entity Prevention, Deserialization, File Upload, JSON Web Token for Java, Secrets Management.
- **NIST SP 800-218 SSDF**: version 1.1 is final; version 1.2 (Rev. 1) is a draft from December 2025. Map pipeline evidence with `DEL-SSDF`.

## Sources

OWASP Top 10 Proactive Controls 2024; OWASP ASVS 5.0.0 (tag `v5.0.0_release`, May 2025); MITRE 2025 CWE Top 25; OWASP Password Storage, Cryptographic Storage, and Logging Cheat Sheets (read 2026-12-14); NIST SP 800-218 and SP 800-218 Rev. 1 (draft); NIST IR 8547 as cited by OWASP; CISA and NSA *Memory Safe Languages: Reducing Vulnerabilities in Modern Software Development* (June 2025); RFC 8725 JWT Best Current Practices; RFC 9457 Problem Details; Go 1.25 `net/http` `CrossOriginProtection` documentation; axum `DefaultBodyLimit` documentation; Next.js `serverActions` documentation.
