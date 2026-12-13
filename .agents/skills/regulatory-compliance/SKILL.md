---
name: regulatory-compliance
description: Privacy, security, sector, and AI regulation for the architect - how to find the regimes in scope (EU GDPR, ePrivacy, NIS2, DORA, AI Act, Data Act, CRA, DSA; UK GDPR and the Data (Use and Access) Act; Swiss FADP; US federal sector laws such as HIPAA, GLBA, COPPA, SEC rules, the DOJ bulk data rule, FedRAMP, CMMC, and the state privacy, biometric, and AI laws; Canada; LGPD and Latin America; China, India, Japan, Korea, Singapore, Australia, Vietnam, Indonesia; Gulf and African laws) and the standards that contracts require (PCI DSS, SOC 2, ISO 27001, 27701, 42001, NIST, WCAG). It turns each regime into architecture constraints, quality-attribute scenarios, controls, and evidence with owners, with breach and data-subject-request deadlines and residency patterns. Use when the requirements name users, data subjects, data stores, or operations in more than one country; personal, health, financial, children's, biometric, or location data; a regulated sector; an AI feature that makes or supports decisions about people; or a customer contract that names a framework.
disable-model-invocation: true
---

# Regulatory compliance

A regulation is a force. It sets constraints the design cannot trade. This skill finds the regimes in scope and turns each one into constraints, scenarios, controls, and evidence.

This is architecture guidance, not legal advice. Counsel confirms the applicability and the interpretation. The architect records the assumptions that counsel must confirm.

- [REGULATIONS.md](REGULATIONS.md): regimes by jurisdiction. For each: trigger, obligations that change architecture, breach deadline, transfer rules, rights, regulator, penalty, and status as of 2026-12-13.
- [CONTROLS.md](CONTROLS.md): obligation-to-pattern matrix. Consent store, data-subject requests, retention and deletion, residency, transfers, breach pipeline, children, AI governance, security baselines, processors, evidence as code, accessibility.
- Do not repeat these. Link to them:
  - Privacy-by-design controls, retention, and backups: `.agents/skills/data-architecture/REFERENCE.md` sections 16 to 18.
  - LINDDUN, threat table, encryption, keys, tenancy, and the framework-to-control table: `.agents/skills/security-architecture/REFERENCE.md` sections 2, 6 to 8, and 10.
  - Scope questions that change the style: `.agents/skills/requirements-analysis/QUALITY_ATTRIBUTES.md`, "Security and compliance".
  - Cell-based and multi-region patterns: `.agents/skills/architecture-patterns/CATALOG.md`.

Statuses change. Each entry in REGULATIONS.md shows its check date. Before you rely on a `[pending]` or `[verify]` entry, check the official source again.

## When to use

- Users, customers, employees, or data subjects are in more than one country, or in a country other than the hosting region.
- The system stores health, financial, children's, biometric, genetic, precise-location, or government-ID data.
- The organization is in a regulated sector: finance, health, telecom, energy, transport, public sector, defense, education, critical infrastructure.
- An AI feature makes or supports a decision about a person (credit, hiring, housing, insurance, health, education, benefits), or generates content.
- A contract, an RFP, or a customer names a framework: SOC 2, ISO 27001, PCI DSS, HIPAA BAA, FedRAMP, CMMC.
- A design adds a new data store, region, processor, analytics flow, or cross-border flow.

## Procedure

1. **Find the regimes in scope.** Answer the questions at the end of this file. Read the trigger column in REGULATIONS.md section 0 for each answer.
   - Location of data subjects. Most privacy laws apply by where the person is, not where the company is (GDPR Art. 3(2), PIPL, DPDP, LGPD, US state laws).
   - Location of storage, processing, and remote access. Support access from another country is a transfer.
   - Sector and role: controller or processor, covered entity or business associate, financial entity, essential or important entity, gatekeeper, frontier developer.
   - Size and volume thresholds: revenue, employee count, number of residents processed, sensitive-data counts.
   - Data categories: health, financial, children, biometric, genetic, precise geolocation, government ID, criminal records.
   - AI use: AI Act risk tier, consequential or significant decisions, profiling, generated content.
   - Record each regime as in scope or excluded, with the trigger or the reason.
2. **Derive the architecture requirements.**
   - Write each fixed rule as a constraint `C-n` of type `regulatory`, with its source. Example: `C-4 regulatory — personal data of EU subjects is stored and processed in the EU, including backups, logs, and support tooling — GDPR Ch. V and customer DPA`.
   - Write each deadline or capability as a quality-attribute scenario. Example: source data subject; stimulus erasure request; artifact all stores and processors; response deleted or suppressed everywhere, backups expire; measure complete in 30 days, backups expire in 35 days, evidence kept.
   - Add breach-notification scenarios with the shortest deadline in scope (CONTROLS.md section 9).
3. **Map to controls.** For each constraint, pick the pattern in CONTROLS.md. Add privacy threats with LINDDUN to the threat table. Mark the components in scope on the C4 container diagram. Reduce scope first: tokenize, isolate, minimize.
4. **Record evidence and owners.** For each control, name the evidence (log, report, test, policy-as-code result), where it is stored, how long it is kept, and the owner role. Add a fitness function where a check can run in CI or in production.

## Rules

| Rule | Violation signal |
| --- | --- |
| Every regime is in scope or excluded, with the reason | `Compliance:` line lists only the obvious regime; no exclusions |
| Residency covers every copy | Primary database in region, but backups, logs, traces, search, or support access cross the border |
| Every personal-data store has an owner, a purpose, a legal basis, and a retention period | Table with personal fields and no classification tag or TTL |
| Erasure reaches every copy that lineage finds | Deletion only in the primary store; events, lake, caches, and processors keep the data |
| Consent is versioned and checked at the time of use | Boolean `marketing_opt_in` column; no notice version; no withdrawal history |
| The breach clock starts at detection, and the pipeline meets the shortest deadline in scope | Incident runbook says "notify legal"; no timestamps; no regulator matrix |
| Each processor and cross-border flow has a transfer mechanism and a record | Third-party SDK sends data to another country with no DPA or TIA |
| AI decisions about people are logged, explainable, and open to human review where law requires | Model output applied with no record of inputs, model version, or reviewer |
| Evidence is produced by the system, not written after the audit request | Screenshots collected by hand before the audit |
| A `[pending]` or `[verify]` status is not a design input until confirmed | Design built for a proposed deadline that is not law |

## Anti-patterns

- Compliance by policy document only: the policy says "we delete after 2 years"; no job deletes anything.
- Residency claimed, but backups, DR replicas, logs, telemetry, the support ticket tool, or follow-the-sun admin access cross the border.
- Personal data in event payloads, logs, analytics, or ML features with no erasure path and no retention.
- Consent stored with no versioning, no purpose, no proof, and no withdrawal history.
- One global "most strict" setting for all users with no data map. It fails when two regimes conflict (localization versus global search).
- A cookie banner that sets trackers before consent, or ignores the Global Privacy Control signal where the law requires it.
- Crypto-shredding with keys in the same backup set as the data.
- A DSR handled by hand in each service, with no deadline tracking.
- AI vendor receives personal data for "service improvement" with no contract term or opt-out.
- Accessibility left to the end. Retrofitting a component library costs more than building it accessible.

## Record in the decision

Add these lines to `decision.md` (the `Compliance:` line in the template) and to the threat model.

```text
Compliance: <regimes in scope, with trigger>; excluded: <regime> — <reason>; counsel to confirm: <assumptions>
Residency: <data class> — <region or country> — <stores, backups, logs, support access> — <exceptions with mechanism>
Transfers: <from> -> <to> — <mechanism: adequacy | DPF | SCCs + TIA | BCRs | consent | CAC contract> — <processor>
Data classes: <class> — <regime> — <retention> — <deletion method: delete | TTL | crypto-shred>
Rights: <request types> — <shortest deadline in scope> — <orchestrator> — <evidence>
Breach: <shortest regulator deadline in scope> — <detection source> — <owner role>
AI: <system> — <AI Act tier or "none"> — <human review> — <logs and model inventory>
Standards: <PCI DSS | SOC 2 | ISO 27001 | ...> — <scope components> — <gaps>
Evidence: <control> — <artifact> — <store and retention> — <owner role>
Status checked: <date> — <[pending] or [verify] items the design depends on>
```

A decision with personal data and no `Compliance:` and `Residency:` lines is `changes required`.

## Questions for the requirements analyst

Ask these. The answers decide the regimes.

| Area | Question |
| --- | --- |
| Who | Who are the data subjects: consumers, employees, patients, students, children (age bands), business contacts? |
| Where (people) | In which countries and US states do users and data subjects live? How many residents per state or country per year? |
| Where (data) | Where is data stored, processed, backed up, and logged? From which countries do staff, support, and vendors access it? |
| What data | Do we process health, financial, biometric, genetic, precise-location, government-ID, children's, or criminal data? Do we sell or share data for advertising? |
| Sector | Is the organization a bank, insurer, payment provider, health provider or insurer (or a vendor to one), school, public body, defense contractor, telecom, or critical-infrastructure operator? |
| Role | Are we controller, processor, or both? Are we a vendor to regulated customers who will flow obligations down by contract? |
| Size | What are the annual revenue, headcount, and listing status (public company, SEC registrant)? |
| AI | Does an AI system make or support decisions about people, profile them, or generate content shown to them? Who built the model? |
| Cards | Do we store, process, or transmit card data, or can a hosted payment page or tokenizer take it? |
| Contracts | Which frameworks do customers or the board require (SOC 2, ISO 27001, PCI DSS, HITRUST, FedRAMP, CMMC)? |
| Accessibility | Do we sell consumer digital services in the EU, or serve US public entities or federal agencies? |
| Retention | Which records must be kept by law (tax, health, finance) and for how long? Which must be deleted on request? |

## Sources

Official texts and regulator pages: eur-lex.europa.eu, ec.europa.eu, digital-strategy.ec.europa.eu, consilium.europa.eu, edpb.europa.eu, enisa.europa.eu, legislation.gov.uk, ico.org.uk, fedlex.admin.ch, edoeb.admin.ch, federalregister.gov, ecfr.gov, hhs.gov, ftc.gov, sec.gov, justice.gov, cisa.gov, nist.gov, fedramp.gov, dodcio.defense.gov, cppa.ca.gov, oag.ca.gov, leg.colorado.gov, priv.gc.ca, cai.gouv.qc.ca, gov.br/anpd, cac.gov.cn, meity.gov.in, ppc.go.jp, pipc.go.kr, pdpc.gov.sg, oaic.gov.au, sdaia.gov.sa, inforegulator.org.za, ndpc.gov.ng, odpc.go.ke, pcisecuritystandards.org, iso.org, aicpa-cima.com, w3.org/WAI. Trackers: IAPP (iapp.org) US state and global trackers. Statuses marked secondary were confirmed only from law-firm or tracker sources; REGULATIONS.md names them.
