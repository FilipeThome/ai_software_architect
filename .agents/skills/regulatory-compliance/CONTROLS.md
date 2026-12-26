# Obligations to architecture controls

Each section maps an obligation to a pattern, the evidence it produces, and a fitness function. Deadlines and statuses come from [REGULATIONS.md](REGULATIONS.md) (checked 2026-12-13). Architecture guidance, not legal advice.

Base controls that this file does not repeat:

- Privacy-by-design table, retention, backups: `.agents/skills/data-architecture/REFERENCE.md` sections 16 to 18.
- LINDDUN, threat table, encryption, keys, tenancy, framework table: `.agents/skills/security-architecture/REFERENCE.md` sections 2, 6 to 8, 10.

## 1. Lawful basis and consent

| Obligation | Pattern | Evidence |
| --- | --- | --- |
| A legal basis per purpose (GDPR Art. 6, LGPD Art. 7, PIPL Art. 13, DPDP s. 4) | Purpose registry: each purpose has an ID, a legal basis, data categories, retention, and the regimes it serves. Each data flow cites a purpose ID | Registry export; flows without a purpose fail CI |
| Consent is specific, informed, provable, and withdrawable (GDPR Art. 7, CCPA, DPDP s. 6) | Versioned consent store (below) | Consent records with notice hash |
| Purpose limitation | Purpose binding: a policy decision point checks `(subject, purpose, data category)` at the time of use, not at collection | Decision logs |
| Separate consent (PIPL sensitive data and transfers; MHMDA collection versus sharing; COPPA third-party disclosure) | One consent record per purpose and per recipient class. Do not bundle | Records per purpose |
| Opt-out of sale, sharing, targeted ads (US states) | Opt-out is a suppression flag on the subject, propagated by event to ad tech, CDP, and partners | Propagation log with timestamps |
| Universal opt-out signals (GPC; required in California and several other states) | Edge reads `Sec-GPC: 1`, writes an opt-out for the browser and, when known, the account | Edge logs; test with the header set |
| Cookies and device access (ePrivacy Art. 5(3), PECR) | Consent management platform. Tags load only after consent. Server-side tagging enforces the same decision | Tag audit crawler result per release |

Versioned consent store:

- Append-only table: `subject_id, purpose_id, decision (grant | deny | withdraw), notice_version, notice_hash, locale, channel, jurisdiction, actor (subject | parent | agent), proof (UI version, IP or device ID per policy), recorded_at`.
- The current state is a projection. Never update in place.
- A notice change creates a new version. Purposes that need new consent show as "re-consent required".
- Publish `ConsentChanged` events through the outbox. Consumers stop processing within the scenario measure.
- Keep withdrawal as easy as grant: same channel, same number of steps.

## 2. Minimization and purpose limitation

- Classify every field at design time: `public | internal | personal | sensitive | special-category`, plus the purpose IDs. Store the tags in the schema (column comments, Avro or Protobuf options, data contract).
- Collect only the fields a use case needs. Maryland's law and GDPR Art. 5(1)(c) make this testable.
- Default for events, logs, traces, and analytics: no direct identifiers. Use a pseudonymous subject token. Keep the token map in a restricted store.
- Prefer aggregates, k-anonymity thresholds, or differential privacy for analytics and AI training sets.
- Fitness function: a CI check that fails when a new column, event field, or log field has no classification tag, or when a field tagged `sensitive` reaches a log sink.

## 3. Data inventory, records of processing, data map, lineage

| Obligation | Pattern | Evidence |
| --- | --- | --- |
| Records of processing (GDPR Art. 30), PIPL records, LGPD Art. 37, Quebec inventory | Generate the record from the catalog: dataset, owner, purpose, categories, recipients, transfers, retention, security measures | Generated record per release |
| Data map for DSRs, residency, breach scoping | Catalog (DataHub, OpenMetadata, cloud catalog) plus lineage (OpenLineage) across services, lake, SaaS, and processors | Lineage graph; orphan datasets report |
| DPIA, PIA, RIPD, risk assessments (CCPA regs from 2026-01-01; DPDP SDFs; Quebec transfers) | Template in the decision package; triggered by a design that adds a high-risk purpose, a new transfer, or AI on people | Signed assessment linked to the ADR |

## 4. Data-subject requests (DSR)

Design:

1. Intake: web form, email, authorized agent, GPC, regulator portal (for example California DROP for data brokers). Each request gets an ID, type, jurisdiction, and a due date computed from the table below.
2. Identity verification proportional to risk. Never ask for more data than you hold.
3. Fan-out: the orchestrator sends the request to every system that the data map lists for the subject: services, lake, search, caches, CRM, support tool, processors (by API or ticket).
4. Each system replies `done | not-found | exempt (reason) | failed`. The orchestrator retries with backoff and escalates before the due date.
5. Erasure: delete, or crypto-shred the per-subject key, or suppress where a legal hold or a legal duty to keep applies. Add the subject to the deletion ledger so restored backups re-apply it.
6. Access and portability: assemble a machine-readable export (JSON or CSV) from the owners. Deliver through a time-limited signed URL.
7. Close with a response to the subject and an audit record. Keep the DSR record for the period the regime requires (CCPA: 24 months).

```mermaid
flowchart LR
  I[Intake: form, email, agent, GPC, DROP] --> V[Verify identity]
  V --> O[DSR orchestrator<br/>due date per regime]
  O --> M[(Data map / lineage)]
  M --> O
  O -->|command| S1[Service A owner]
  O -->|command| S2[Lake and warehouse]
  O -->|command| S3[Search, caches]
  O -->|ticket or API| P[Processors and SaaS]
  S1 & S2 & S3 & P -->|done / exempt / failed| O
  O --> L[(Deletion ledger<br/>re-applied on restore)]
  O --> K[KMS: shred per-subject key]
  O --> R[Response to subject + audit record]
  O -.->|SLA breach risk| E[Escalation to privacy owner]
```

Deadlines (shortest in scope wins; legal extensions need notice to the subject):

| Regime | Respond within | Extension |
| --- | --- | --- |
| GDPR, UK GDPR | 1 month | +2 months for complex or many requests |
| California CCPA | 45 days; opt-out of sale or sharing within 15 business days | +45 days |
| Other US state laws | 45 days (typical) | +45 days |
| LGPD (access, full form) | 15 days | none |
| PIPEDA, Quebec Law 25 | 30 days | PIPEDA +30 |
| Swiss FADP (access) | 30 days | Possible with notice |
| South Korea PIPA (access) | 10 days | Notice of reasons |
| Colombia | Queries 10 business days; claims 15 business days | +5 or +8 business days |
| Japan APPI | Without delay | none |
| India DPDP | Rules set the grievance period; from 2027-05-13 | none |

## 5. Retention and deletion

- Set retention per data class from law, contract, and purpose. Use the shortest that meets them. Record it in the catalog.
- Implement TTL in the platform: time-partition drops, object lifecycle rules, index lifecycle, key TTL. Do not depend on application cron jobs only.
- Legal hold: a flag per subject or record, set by a named role, that blocks deletion and expires on review.
- Crypto-shredding: encrypt personal fields with a per-subject (or per-tenant) data key in KMS. Delete the key to erase copies in immutable logs, event stores, and backups. Keep keys outside the backup set of the data.
- Backups: keep a fixed window (for example 35 days) so erasure is complete when the window expires. Re-apply the deletion ledger after every restore.
- Children's data (COPPA amended rule): written retention policy; no indefinite retention.
- India DPDP: erase when the purpose ends; the Rules set inactivity periods for large e-commerce, gaming, and social platforms.
- Fitness function: a daily job reports datasets older than their retention, per class.

## 6. Residency and localization

Patterns:

| Pattern | When | Note |
| --- | --- | --- |
| Regional cell (stamp) | Data of a region must stay in the region | Full stack per region: data plane, storage, backups, logs, search. Route by tenant or user home region |
| Per-region keys (KMS or HSM in region, customer-managed keys optional) | Sovereignty, access by foreign government, crypto-shredding | Key never leaves the region; key policy denies cross-region use |
| Global control plane, regional data plane | Central operations with local data | Control plane holds only non-personal metadata (tenant ID, region, config) |
| Sovereign or partner-operated cloud; EU Data Boundary offers | Public sector, regulated customers | Check what the boundary excludes (support, telemetry, security analytics) |
| Pseudonymized global analytics | Global reporting is needed | Export aggregates or tokens; keep the token map in region |
| Local copy plus transfer (China, Vietnam, India sector rules, Saudi draft) | Localization requires a local copy, transfers allowed with a mechanism | Local primary; export by approved mechanism only |

Rules:

- Residency covers every copy: replicas, DR, backups, logs, traces, metrics labels, search indexes, caches, data lake, ML features, support tickets, crash dumps.
- Remote access is a transfer. Admin and support access from another country needs a mechanism, just-in-time approval, session recording, and least privilege. Use follow-the-sun only within allowed regions, or through a proxy that masks personal data.
- Telemetry: strip personal data at the collector in the region. Export only scrubbed telemetry.
- Third-party SDKs and SaaS: record the processing region per vendor and per data flow.
- Fitness function: policy as code denies a resource outside allowed regions (for example cloud organization policy or SCP on location); a weekly scan checks backups and log sinks.

```mermaid
flowchart TB
  U1[EU users] --> GR[Global edge / router<br/>home region lookup, no PII stored]
  U2[US users] --> GR
  U3[IN users] --> GR
  CP[Global control plane<br/>tenant to region map, config, deploys<br/>no personal data]
  subgraph EUC[EU cell]
    EA[App] --> ED[(DB)] --> EB[(Backups EU)]
    EA --> EL[(Logs and traces EU)]
    EK[KMS EU keys]
  end
  subgraph USC[US cell]
    UA[App] --> UD[(DB)] --> UB[(Backups US)]
    UA --> UL[(Logs and traces US)]
    UKM[KMS US keys]
  end
  subgraph INC[India cell]
    IA[App] --> ID[(DB)] --> IB[(Backups IN)]
    IA --> IL[(Logs and traces IN)]
    IK[KMS IN keys]
  end
  GR --> EA & UA & IA
  CP -.->|config only| EA & UA & IA
  EA & UA & IA -->|aggregates or tokens| AN[(Global analytics<br/>pseudonymized)]
  SUP[Support staff] -->|JIT access, recorded,<br/>transfer mechanism| EA & UA & IA
```

## 7. Cross-border transfer mechanisms

| Mechanism | Regimes | Architecture duty |
| --- | --- | --- |
| Adequacy | GDPR Art. 45 (UK, Brazil, Japan, Korea, Switzerland, US DPF participants, others); UK data bridges; Swiss list; LGPD (EU and EEA) | Record the decision relied on; monitor its status (DPF litigation) |
| EU-U.S. DPF; UK Extension; Swiss-U.S. DPF | EU, UK, Swiss transfers to certified US importers | Check certification per importer; keep SCCs ready as fallback |
| SCCs + transfer impact assessment | GDPR (2021/914), UK (IDTA or Addendum), Brazil (ANPD SCCs, mandatory), Switzerland | TIA names supplementary measures: encryption with keys held in the exporter's region, pseudonymization, access controls |
| BCRs | GDPR, LGPD, PIPL certification | Intra-group flows only |
| CAC security assessment, standard contract, certification | China PIPL thresholds | Volume counters per year, by category, to know which route applies |
| Transfer impact assessment filing | Vietnam (within 60 days of first transfer) | Inventory of transfers per data category |
| Negative list | India DPDP s. 16 | Block flows to restricted countries by policy |
| US restrictions on outbound data | DOJ DSP, PADFA | Screen vendors, employees, and investors for country-of-concern links; apply CISA security requirements to restricted transactions |

## 8. Security baselines by regime

| Control | GDPR Art. 32 / UK | NIS2 Art. 21 | DORA | HIPAA | GLBA Safeguards | PCI DSS 4.0.1 | DPDP Rules | CMMC L2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Encryption at rest and in transit | Named measure | Required (crypto policy) | Required | Addressable now; proposed required | Required | Required | Required (encryption, masking, or tokens) | Required (FIPS-validated for CUI) |
| Key custody and rotation | Risk-based | Crypto policy | ICT risk framework | Risk-based | Risk-based | Key management procedures | none | Required |
| MFA | Risk-based | Required where appropriate | Strong authentication | Proposed required | Required | All CDE access | Access control | Required |
| Security logging and review | Risk-based | Incident handling | Required | Audit controls | Required | Daily or automated review; 12 months kept | Logs kept 1 year | Required |
| Vulnerability management | Risk-based | Required | Required, plus TLPT for some | Risk analysis | Scans 6-monthly, pen test yearly | Quarterly ASV scans, yearly pen test | none | Required |
| Backups and restore tests | Resilience (Art. 32(1)(c)) | Business continuity | Required | Contingency plan | Required | none | Continuity | Required |

Map these rows to the security-architecture decision lines (`Encryption:`, `Identity:`, `Secrets:`). One implementation satisfies several regimes; record each regime it serves.

## 9. Breach detection and notification pipeline

Pipeline:

1. Detection: SIEM, EDR, DLP, cloud audit logs, processor notices, bug bounty. Each alert carries `detected_at`.
2. Triage within hours: is personal data, a regulated service, or a listed product affected? Open an incident record. Start every clock in scope.
3. Scoping from the data map: which subjects, categories, regions, and regimes. This step is why the data map exists.
4. Decision record: notifiable or not, per regime, with the reason. A "not notifiable" decision is evidence too.
5. Notify regulators, subjects, customers (as processor), and sector bodies from templates. Track each submission and its acknowledgment.
6. Follow-up reports (intermediate, final) on the schedule below.

Deadlines (from awareness unless stated):

| Regime | Regulator | Individuals or others |
| --- | --- | --- |
| GDPR Art. 33, UK GDPR | 72 h | Without undue delay if high risk |
| GDPR (Digital Omnibus proposal) | 96 h, high-risk threshold `[pending]` | none |
| NIS2 Art. 23 | Early warning 24 h; notification 72 h; final 1 month | Recipients of the service if affected |
| DORA (Reg. 2025/301) | Initial 4 h after classification and max 24 h after awareness; intermediate 72 h after initial; final 1 month after last intermediate | Clients without undue delay |
| CRA Art. 14 | Early warning 24 h; notification 72 h; final 14 days after a fix (vulnerability) or 1 month (incident) | Users informed of the incident and measures |
| SEC Form 8-K Item 1.05 | 4 business days after the materiality determination | Investors (public filing) |
| SEC Reg S-P | none | Individuals within 30 days |
| HIPAA | HHS within 60 days (500+); annual log otherwise | Individuals max 60 days; media if 500+ in a state |
| FTC Safeguards Rule | FTC within 30 days (500+ consumers) | none |
| US banking agencies | Primary regulator 36 h | Bank customers by service providers as soon as possible |
| NYDFS Part 500 | 72 h; ransom payment 24 h | none |
| CIRCIA | 72 h; ransom 24 h, after the final rule `[pending]` | none |
| US states | 30 to 60 days or "most expedient time" | Residents; Attorney General above thresholds |
| LGPD (Res. 15/2024) | 3 business days | 3 business days |
| PIPEDA | As soon as feasible | As soon as feasible |
| Quebec Law 25 | Promptly | Promptly |
| China incident measures | CIIO 1 h; central and state bodies 2 h; others 4 h; 72 h supplement; 30-day final | PIPL: notify individuals of the incident and measures |
| India | CERT-In 6 h; DPDP Board without delay plus 72 h report (from 2027-05-13) | Each affected person without delay |
| Japan APPI | Prompt (3 to 5 days in guidance); final 30 days (60 if wrongful purpose) | Individuals |
| South Korea PIPA | 72 h | 72 h |
| Singapore PDPA | 3 calendar days after the assessment | As soon as practicable |
| Australia NDB | Assess within 30 days; then as soon as practicable | As soon as practicable |
| Australia SOCI | Critical incident 12 h; other 72 h | none |
| Vietnam PDPL | 72 h | none |
| Indonesia PDP | 3 x 24 h | 3 x 24 h |
| Saudi PDPL | 72 h | Without delay if harm |
| Nigeria NDPA | 72 h | Immediately if high risk |
| Kenya DPA | 72 h | Within a reasonable time |
| South Africa POPIA | As soon as reasonably possible, via eServices portal | As soon as reasonably possible |
| Switzerland FADP | As soon as possible (high risk) | When needed for protection |

Quality-attribute scenario: "A confirmed exfiltration of EU and US customer records is detected at 02:00. The incident record lists affected regimes, subjects, and regions within 24 h; every regulator notice is sent before its deadline; each submission is logged."

## 10. Children's data and age assurance

- Find the age bands in scope: COPPA under 13; GDPR Art. 8 consent age 13 to 16 per member state; DPDP under 18 (verifiable parental consent); DSA no profiling-based ads to minors; Australia Children's Online Privacy Code (registration due 2026-12-10, status `[verify]`); US state children's and app-store laws `[verify]`.
- Age assurance proportional to risk: self-declaration, then estimation, then verification. Keep the age signal, not the evidence document. Delete verification artifacts after the check.
- Child profile by default: high privacy settings, no profiling ads, no precise geolocation, no public visibility.
- Verifiable parental consent flow with its own consent records (section 1) and actor `parent`.
- Separate consent for disclosure to third parties (COPPA amended rule).
- Written security program and retention policy for children's data (COPPA amended rule).

## 11. Automated decision-making and AI governance

| Obligation | Pattern | Evidence |
| --- | --- | --- |
| AI system inventory (AI Act, ISO/IEC 42001, Colorado, CCPA ADMT) | Model registry: purpose, owner, risk tier per regime, training data sources, version, evaluation results, deployer instructions | Registry export |
| Logging (AI Act Art. 12; deployer log retention) | Decision log: input reference, features used, model version, output, confidence, reviewer, final decision, timestamps; retention per regime | Immutable decision log |
| Human oversight and review (AI Act Art. 14; GDPR Art. 22; Colorado SB26-189; CCPA ADMT; Korea) | Review queue with override; the reviewer sees the inputs and the explanation; no rubber-stamp metrics (time per review tracked) | Override rate; review records |
| Explanation and adverse-decision notice (Colorado 30 days; CCPA ADMT access; PIPL Art. 24; Korea PIPA) | Explanation service builds plain-language reasons from features and policy rules | Notices sent with timestamps |
| Opt-out of ADMT (CCPA from 2027-01-01) | Route opted-out subjects to a human or non-ADMT path | Routing logs |
| Bias and accuracy testing (NYC LL 144, AI Act, Illinois HB 3773) | Evaluation pipeline per release with protected-attribute slices where lawful | Audit reports |
| Transparency for chatbots and generated content (AI Act Art. 50 from 2026-08-02; Korea) | Disclosure in the UI; machine-readable marking (C2PA or watermark) | UI tests; marking checks |
| Data for training | Purpose registry entry for training; opt-out honored; no special-category data without a basis | Dataset lineage |
| Incident reporting (AI Act Art. 73; California SB 53 for frontier developers) | Route AI incidents into the breach pipeline with their own clock | Incident records |

## 12. Third parties and processors

- Contract per processor: GDPR Art. 28 terms, BAA (HIPAA), service-provider terms (CCPA), Safeguards Rule oversight, DORA contract clauses and register of information.
- Subprocessor list with region, purpose, and data categories. Notify customers before changes, as the DPA requires.
- Vendor risk tier decides the review: questionnaire, SOC 2 or ISO 27001 report, pen test summary, on-site audit.
- Technical controls: scoped API tokens per vendor, egress allow-list, field-level minimization before export, data-loss checks on egress.
- Exit plan: export format and deletion certificate (DORA exit strategy; Data Act switching).
- Fitness function: a CI check fails when a new outbound domain or SDK has no vendor record.

## 13. Audit evidence as code

- Policy as code: OPA/Rego, Cedar, cloud organization policies, Kyverno or Gatekeeper. Examples: allowed regions, encryption on, public buckets denied, MFA on admin roles, log retention set.
- Compliance fitness functions in CI: classification tags present, no personal data in logs, dependency and SBOM checks (CRA), infrastructure scanned before apply.
- Continuous control monitoring: scheduled checks write pass or fail with the control ID (for example ISO 27001 A.8.24, PCI DSS 3.5.1, NIST CSF PR.DS) to an evidence store.
- Evidence store: append-only, time-stamped, access-controlled, retention set to the longest audit period in scope (SOC 2 Type II period; CCPA risk assessment 5 years).
- Map each control once to several frameworks with a common control set (for example CSA CCM, NIST SP 800-53, or the auditor's mapping).

## 14. Accessibility

- Target WCAG 2.2 AA. It meets EN 301 549 V3.2.1 (WCAG 2.1 AA, the cited EAA reference) and prepares for V4.1.1 once cited.
- Put accessibility in the design system: semantic components, focus management, color contrast tokens, motion preferences, accessible names, error messaging.
- Server-rendered or progressively enhanced pages for critical flows (checkout, login, account).
- Accessibility statement and feedback channel (EAA, Web Accessibility Directive).
- Fitness function: automated checks (axe-core, Pa11y) in CI on each component and on key journeys; manual screen-reader tests each release for critical flows. Automated checks find only part of the issues; record the manual result.
- Third-party widgets (chat, payment, consent banners) are in scope. Require a conformance report (VPAT or EN 301 549 statement) from the vendor.
