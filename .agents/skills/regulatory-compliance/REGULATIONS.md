# Regulations by jurisdiction

Status checked 2026-12-13. Architecture guidance, not legal advice. The control behind each obligation is in [CONTROLS.md](CONTROLS.md).

Markers:

- `[pending]`: a proposal or draft. It is not law. Do not design to it; design so that it can be adopted.
- `[verify]`: not confirmed from an authoritative source in this check. Confirm before you rely on it.
- `[secondary]`: confirmed from law-firm or tracker sources only, not from the regulator.
- Penalties are listed only where the statutory maximum was confirmed. "MS" means member states set the penalties.

Read only the jurisdictions in scope.

## 0. Triggers to regimes

| Trigger | Regimes to check |
| --- | --- |
| Establishment in the EU, or offering goods or services to people in the EU, or monitoring their behavior | GDPR, ePrivacy, DSA, AI Act (output used in the EU), Data Act |
| Sector in NIS2 Annex I or II, medium size or larger (50+ staff or more than EUR 10M turnover and balance sheet); some entities regardless of size | NIS2 national law |
| EU financial entity or its ICT third-party provider | DORA |
| Hardware or software product with digital elements sold in the EU | CRA, Data Act (connected products), EAA (listed products) |
| UK establishment or UK data subjects | UK GDPR, DPA 2018, DUAA 2025, PECR |
| US health plans, providers, clearinghouses, or their vendors | HIPAA (+ BAA); state health-data laws (WA MHMDA) |
| US financial institution | GLBA, FTC Safeguards Rule or banking agency rules, SEC Reg S-P (broker-dealers, advisers) |
| US public company | SOX (financial reporting systems), SEC cyber disclosure |
| US children under 13 | COPPA; state children's codes |
| US federal agency system or cloud service to agencies | FISMA, FedRAMP, NIST SP 800-53 |
| US defense contractor with FCI or CUI | CMMC, DFARS 252.204-7012, NIST SP 800-171 |
| Bulk US sensitive data accessible to a country of concern | DOJ Data Security Program (28 CFR Part 202), PADFA |
| Residents of US states above volume thresholds | State comprehensive privacy laws (section 4.3) |
| Biometric data | BIPA (IL), CUBI (TX), WA RCW 19.375, GDPR Art. 9, PIPL sensitive PI |
| AI makes or supports consequential decisions | AI Act high-risk, CCPA ADMT rules, Colorado SB26-189, NYC LL 144, Illinois HB 3773, Korea AI Basic Act |
| Card data | PCI DSS (contract) |
| Consumer digital services or products in the EU | European Accessibility Act |

## 1. European Union

### 1.1 GDPR (Regulation (EU) 2016/679)

- Trigger: EU establishment (Art. 3(1)); or offering goods or services to, or monitoring, people in the EU (Art. 3(2)). Non-EU controllers under Art. 3(2) appoint an EU representative (Art. 27).
- Architecture obligations: lawful basis per purpose (Art. 6), special categories (Art. 9), data protection by design and by default (Art. 25), records of processing (Art. 30), security of processing (Art. 32), DPIA for high-risk processing (Art. 35), processor contracts (Art. 28), automated decisions with legal or similar effect (Art. 22).
- Breach: supervisory authority within 72 hours of awareness unless unlikely to result in risk (Art. 33). Data subjects without undue delay if high risk (Art. 34).
- Transfers (Ch. V): adequacy (Art. 45); SCCs (Implementing Decision (EU) 2021/914) or BCRs with a transfer impact assessment after Schrems II (C-311/18) and EDPB Recommendations 01/2020; derogations (Art. 49) for occasional transfers only.
- Rights: access, rectification, erasure, restriction, portability, objection, Art. 22. Respond in 1 month, extendable by 2 months (Art. 12(3)).
- Regulator: national supervisory authorities, one-stop shop via the lead authority; EDPB. Penalty: up to EUR 20M or 4% of worldwide annual turnover, whichever is higher (Art. 83(5)).
- Procedure: Regulation (EU) 2025/2518 on cross-border enforcement. In force 2026-01-01, applies from 2027-04-02 [eur-lex.europa.eu].

### 1.2 EU-U.S. Data Privacy Framework and adequacy list

- DPF adequacy: Implementing Decision (EU) 2023/1795. Transfers to self-certified US organizations need no SCCs. Check the importer on dataprivacyframework.gov.
- Litigation: the General Court dismissed Latombe v Commission (T-553/23) on 2025-09-03. Appeal C-703/25 P is pending at the Court of Justice; no hearing or AG opinion announced at the check date [secondary]. After Trump v. Slaughter (US Supreme Court, 2026-06-29) noyb asked the Commission to repeal the decision and threatened an annulment action; no filing confirmed [secondary]. The PCLOB has no quorum [secondary].
- Design consequence: keep SCCs and a TIA ready as a fallback for every US flow that relies on DPF. Keep a region-local option for data that must not leave the EU if DPF falls.
- Other adequacy decisions of note: UK (renewed 2025-12-19, runs to 2031-12-27) [ec.europa.eu, secondary detail]; Brazil (C(2026) 373, adopted 2026-01-26, mutual with ANPD Resolution 32/2026) [ec.europa.eu presscorner IP/26/229]; Japan, Korea, Switzerland, Canada (commercial), Argentina, Israel, New Zealand, Uruguay, and others on the Commission adequacy page.

### 1.3 Other EU acts

| Act | Trigger | Obligations that change architecture | Incident deadline | Penalty | Status (2026-12-13) |
| --- | --- | --- | --- | --- | --- |
| ePrivacy Directive 2002/58/EC, Art. 5(3) | Storing or reading information on a user's device (cookies, SDKs, pixels, fingerprinting) | Prior consent except strictly necessary; consent before any non-essential tag fires | Telecom providers: Reg. 611/2013 | MS | In force. ePrivacy Regulation proposal withdrawn by the Commission in 2025 [verify]. Cookie changes in the Digital Omnibus are `[pending]` |
| NIS2 Directive (EU) 2022/2555 | Essential and important entities in Annex I and II sectors, by size | Art. 21 risk measures: risk analysis, incident handling, business continuity and backups, supply chain, secure development and vulnerability handling, crypto, access control, MFA; management liability (Art. 20) | Early warning 24 h, notification 72 h, final report 1 month (Art. 23) | Essential: at least EUR 10M or 2%; important: at least EUR 7M or 1.4% | Transposition deadline 2024-10-17. On 2026-07-08 the Commission referred IE, ES, FR, NL to the CJEU for non-transposition [ec.europa.eu IP/26/1499]. Check the national law of each member state |
| DORA (EU) 2022/2554 | Financial entities and ICT third-party providers | ICT risk framework, incident classification, resilience testing incl. TLPT, register of information on ICT providers, exit plans, oversight of critical ICT providers | Major ICT incident: initial within 4 h of classification and 24 h of awareness; intermediate 72 h after initial; final 1 month after last intermediate (Delegated Reg. (EU) 2025/301 Art. 5) | MS; CTPP periodic penalty up to 1% average daily worldwide turnover | Applies since 2025-01-17 |
| AI Act (EU) 2024/1689 | Providers and deployers of AI systems placed on or used in the EU | See 1.4 | Serious incidents by providers of high-risk AI (Art. 73) | EUR 35M or 7% (prohibited practices); EUR 15M or 3% (other duties, GPAI); EUR 7.5M or 1% (incorrect information) | Amended by Regulation (EU) 2026/1744 (Digital Omnibus on AI), in force 2026-07-27 [eur-lex.europa.eu/eli/reg/2026/1744/oj] |
| Data Act (EU) 2023/2854 | Makers of connected products and related services; data holders; cloud and edge providers | User access to product and service data; design for access by default; B2B sharing on FRAND terms; cloud switching, export, functional equivalence; safeguards against unlawful non-EU government access | None | MS | Applies since 2025-09-12. Art. 3(1) design duty for products placed on the market after 2026-09-12. Switching charges prohibited from 2027-01-12 (Art. 29). Omnibus changes `[pending]` [secondary] |
| Cyber Resilience Act (EU) 2024/2847 | Products with digital elements on the EU market | Secure by default, no known exploitable vulnerabilities, security updates for the support period, SBOM, vulnerability handling, CE marking | Actively exploited vulnerability or severe incident: early warning 24 h, notification 72 h, final report (14 days after a fix for vulnerabilities; 1 month for incidents) via ENISA Single Reporting Platform | EUR 15M or 2.5% (essential requirements) | Reporting applies since 2026-09-11; full application 2027-12-11 [digital-strategy.ec.europa.eu/en/policies/cra-reporting] |
| Data Governance Act (EU) 2022/868 | Data intermediation services, data altruism organizations, re-use of protected public-sector data | Structural separation of intermediation services; secure processing environments for re-use | None | MS | Applies since 2023-09-24 |
| DSA (EU) 2022/2065 | Intermediary services, hosting, online platforms; VLOPs and VLOSEs | Notice and action, statements of reasons, no dark patterns, ad transparency, no profiling-based ads to minors or on special-category data, recommender transparency (VLOPs: a non-profiling option), researcher data access | None | Up to 6% worldwide turnover | Applies since 2024-02-17 |
| DMA (EU) 2022/1925 | Designated gatekeepers only | Data portability, interoperability, consent to combine data across services | None | Up to 10% (20% repeat) | Applies since 2023-05-02 |
| EHDS (EU) 2025/327 | EHR system makers, health data holders, users of health data | EHR interoperability and logging components; secondary use only in secure processing environments under a permit | None | MS | Applies from 2027-03-26; primary use and EHR duties phased 2029-03-26 and 2031-03-26; secondary use from 2029-03-26 [secondary; verify Art. 105] |
| European Accessibility Act, Directive (EU) 2019/882 | Listed products and services: e-commerce, banking, e-books, transport, telecom, and more; micro-enterprise services exempt | Accessible web and app front ends; see section 10 | None | MS | Applies since 2025-06-28 |

### 1.4 AI Act dates and tiers

| Tier | Examples | Duty | Applies from |
| --- | --- | --- | --- |
| Prohibited (Art. 5) | Social scoring, manipulative techniques, untargeted facial scraping, emotion recognition at work or school | Do not build | 2025-02-02 |
| New prohibitions added by 2026/1744 | AI that generates non-consensual intimate imagery or child sexual abuse material | Do not build | 2026-12-02 [secondary] |
| General-purpose AI models | Foundation models | Technical documentation, copyright policy, training-data summary; systemic-risk models: evaluation, incident reporting, cybersecurity | 2025-08-02 (models placed earlier: 2027-08-02) |
| Transparency (Art. 50) | Chatbots, deepfakes, synthetic content | Tell users they interact with AI; mark generated content in machine-readable form | 2026-08-02; marking for systems placed before that date: 2026-12-02 [secondary] |
| High-risk, Annex III | Employment, credit scoring, education, essential services, biometrics, law enforcement, migration | Risk management, data governance, logging (Art. 12), technical documentation, human oversight (Art. 14), accuracy and robustness, conformity assessment, registration; deployers: FRIA for some, monitoring, log retention | 2027-12-02 (was 2026-08-02) |
| High-risk, Annex I | Safety components of regulated products (machinery, medical devices, toys) | As above, via product conformity | 2028-08-02 (was 2027-08-02) |
| Minimal | Spam filters, recommendations | Voluntary codes | none |

### 1.5 Digital Omnibus (data part) `[pending]`

- Proposal COM(2025) 837, 2025-11-19, procedure 2025/0360(COD). It amends GDPR, ePrivacy, Data Act, and incident reporting.
- Proposed: GDPR breach deadline 96 h with a "high risk" threshold; one EU single entry point for NIS2, GDPR, DORA, eIDAS, and CER incident reports; new cookie consent exemptions; changes on AI training and sensitive data.
- Council mandate agreed 2026-10-21 [consilium.europa.eu]. The Council keeps the current definition of personal data, keeps cookies in ePrivacy, deleted the duty to respect browser signals, and prefers national entry points [consilium.europa.eu; secondary detail].
- Parliament has no position. A vote is expected spring 2027 at the earliest [secondary, Council progress report]. No trilogue has started.
- Until publication in the Official Journal, GDPR Art. 33 (72 h) and ePrivacy Art. 5(3) apply unchanged. A targeted NIS2 amendment proposal (January 2026) is also `[pending]` [verify].

## 2. United Kingdom

| Regime | Trigger | Obligations and changes | Breach | Transfers | Rights | Regulator; penalty | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| UK GDPR + DPA 2018 | UK establishment or targeting UK residents | GDPR-equivalent; UK representative for non-UK controllers | ICO within 72 h | UK adequacy regulations ("data bridges"); IDTA or UK Addendum to EU SCCs; transfer risk assessment | 1 month + 2 | ICO; GBP 17.5M or 4% | In force |
| Data (Use and Access) Act 2025 | Amends UK GDPR, DPA 2018, PECR | Recognized legitimate interests; wider automated decision-making with safeguards (stricter for special-category data); new cookie exemptions (analytics, functionality); SAR "reasonable and proportionate" search and stop-the-clock; mandatory internal complaints procedure; "data protection test" for transfers; smart data schemes | No change | New transfer test | Complaints first to the controller | ICO, to become the Information Commission | Royal Assent 2025-06-19. Main data protection changes from 2026-02-05 (SI 2026/82); complaints duty from 2026-06-19 [secondary]. ICO states the data protection and PECR provisions are in force [verify on ico.org.uk] |
| PECR 2003 | Electronic marketing, cookies, telecom | Consent for non-exempt cookies and for electronic marketing to individuals | Telecom providers: ICO within 24 h | none | none | ICO; DUAA raised PECR fines to UK GDPR levels [secondary] | In force |
| UK-U.S. data bridge | Transfers to US organizations certified to the UK Extension of the DPF | No IDTA needed for certified importers | none | none | none | none | Since 2023-10-12 |

## 3. Switzerland

| Regime | Trigger | Obligations | Breach | Transfers | Rights | Regulator; penalty | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Revised FADP (SR 235.1) | Processing with effects in Switzerland | Privacy by design and default, DPIA, records of processing (exemption for small low-risk firms), Swiss representative for some foreign controllers | FDPIC "as soon as possible" if high risk (Art. 24); no fixed hours | Federal Council adequacy list (Annex 1 DPO); Swiss-U.S. DPF since 2024-09-15 [secondary]; SCCs with Swiss amendments | Access in 30 days | FDPIC (no fining power); criminal fines on individuals up to CHF 250,000 | In force since 2023-09-01 |

## 4. United States

No federal omnibus privacy law. The House SECURE Data Act (H.R. 8413, draft 2026-04-22) would preempt state laws; referred to committee, no markup at 2026-11-14 `[pending]` [secondary].

### 4.1 Federal sector laws

| Law | Trigger | Obligations that change architecture | Incident deadline | Status (2026-12-13) |
| --- | --- | --- | --- | --- |
| HIPAA Privacy, Security, Breach Notification Rules (45 CFR 160, 164) | Covered entities and business associates handling PHI | Risk analysis; access control, audit controls, integrity, transmission security; minimum necessary; BAAs down the chain | Individuals without unreasonable delay, max 60 days; HHS within 60 days if 500+ (else annual log); media if 500+ in a state | Security Rule NPRM (90 FR 898, 2025-01-06) not final; Unified Agenda moved final action to long-term, July 2027 [secondary]. Design to the current rule; MFA, encryption, asset inventory, and 72-h restore are proposed, not required |
| GLBA + FTC Safeguards Rule (16 CFR 314) | Non-bank financial institutions | Qualified individual, risk assessment, encryption in transit and at rest, MFA, logging, annual pen test, vulnerability scans every 6 months, change management, vendor oversight | FTC within 30 days for unencrypted data of 500+ consumers | Notification duty in force since 2024-05-13 |
| Banking agencies computer-security incident rule | Banks and their service providers | Incident detection and escalation | Primary regulator within 36 h; providers notify bank customers "as soon as possible" | In force since 2022 |
| SEC Reg S-P (17 CFR 248) | Broker-dealers, investment companies, registered advisers, transfer agents | Written incident response program, service-provider oversight, record keeping | Affected individuals within 30 days | Compliance 2025-12-03 (larger), 2026-06-03 (smaller) [sec.gov] |
| SEC cybersecurity disclosure | SEC registrants | Materiality assessment process; board oversight disclosure (Reg S-K Item 106) | Form 8-K Item 1.05 within 4 business days of the materiality determination | In force. Rescission petitions pending; no proposal at the check date [secondary] |
| SOX §404 | Public companies | IT general controls on financial-reporting systems: access, change management, segregation of duties, audit trails | none | In force |
| COPPA Rule (16 CFR 312) | Online services directed to children under 13, or with actual knowledge | Verifiable parental consent; separate consent to disclose to third parties (for example for targeted ads); written security program; written retention policy, no indefinite retention; biometrics are personal information | none | Amendments effective 2025-06-23; compliance 2026-04-22 [federalregister.gov 2025-05904] |
| FERPA (34 CFR 99) | Schools receiving federal funds and their vendors (school-official exception) | Access control to education records; disclosure logging; vendor use limited to the school purpose | None federal | In force |
| FCRA | Consumer reporting agencies, users and furnishers of consumer reports | Permissible-purpose checks, accuracy, dispute handling, adverse-action notices | none | In force |
| DOJ Data Security Program (28 CFR Part 202, EO 14117) | US persons in transactions giving countries of concern (China incl. Hong Kong and Macau, Cuba, Iran, North Korea, Russia, Venezuela) or covered persons access to bulk US sensitive data or government-related data | Prohibited transactions (data brokerage; bulk human 'omic data); restricted transactions (vendor, employment, investment) only with CISA security requirements; data compliance program, annual audit, reports | Rejected prohibited transaction: report within 14 days | Effective 2025-04-08; program, audit, and reporting duties since 2025-10-06 [secondary]. Bulk thresholds per data type in §202.205 [verify] |
| PADFA (2024) | Data brokers | No sale of US persons' sensitive data to foreign-adversary-controlled entities | none | In force; FTC enforces |
| FISMA, FedRAMP, NIST SP 800-53 Rev. 5 | Federal agency systems; cloud services sold to agencies | Control baselines (Low, Moderate, High), continuous monitoring, authorization boundary, US-person and US-location requirements at some levels | US-CERT/CISA reporting per agency policy | FedRAMP 20x modernization in progress [verify on fedramp.gov] |
| CMMC (32 CFR 170; DFARS 252.204-7021) | Defense contractors handling FCI or CUI | Level 1 (FAR 52.204-21), Level 2 (NIST SP 800-171), Level 3 (selected SP 800-172); CUI enclave scoping | DFARS 7012: DoD within 72 h | Program rule since 2024-12-16; DFARS rule since 2025-11-10; Phase 1 (self-assessments) in effect. Phase 2 (C3PAO by default from 2026-11-10) suspended by a DoD CIO memo of 2026-07-10 [secondary; verify] |
| CJIS Security Policy | Access to FBI criminal justice information | Advanced authentication, encryption, personnel screening, audit, US-only access controls | Per agency | Version 6.0 issued December 2024 [verify current version on fbi.gov] |
| CIRCIA | Covered critical-infrastructure entities | Incident reporting to CISA | 72 h incident; 24 h ransom payment | Final rule not published; reporting not required until it takes effect [secondary] |

### 4.2 California (CCPA as amended by CPRA)

- Trigger: for-profit doing business in California and (annual gross revenue above USD 25M, CPI-adjusted [verify current figure]; or buys, sells, or shares personal information of 100,000+ consumers or households; or 50%+ revenue from selling or sharing).
- Rights: know and access, delete, correct, portability, opt out of sale and sharing (cross-context behavioral advertising), limit use of sensitive personal information. Respond in 45 days, extendable by 45. Opt-out requests within 15 business days. Honor opt-out preference signals (Global Privacy Control).
- CPPA regulations on ADMT, risk assessments, and cybersecurity audits: effective 2026-01-01 [cppa.ca.gov/announcements/2025/20250923.html].
  - ADMT for significant decisions (employment, housing, education, health care, financial services): pre-use notice, opt-out, access. Comply from 2027-01-01.
  - Risk assessments: from 2026-01-01; processing that started earlier assessed by 2027-12-31; first submission to the CPPA by 2028-04-01.
  - Cybersecurity audit certifications: 2028-04-01 (revenue above USD 100M), 2029-04-01 (USD 50 to 100M), 2030-04-01 (below USD 50M).
- Delete Act: data brokers must process deletion requests from the CPPA DROP platform from 2026-08-01 [verify]. Opt Me Out Act: browsers must offer an opt-out preference signal from 2027-01-01 [cppa.ca.gov].
- Breach: Civ. Code §1798.82, "most expedient time possible"; Attorney General copy if 500+ residents. Private right of action for breaches of unencrypted data due to unreasonable security (§1798.150).
- Regulator: CPPA ("CalPrivacy") and the Attorney General. Penalty: USD 2,500 per violation, USD 7,500 intentional or minors, CPI-adjusted [verify current figures].

### 4.3 Other state comprehensive privacy laws `[secondary]`

Rights pattern: access, correction, deletion, portability, opt out of targeted advertising, sale, and profiling with legal or similar effects; opt-in consent for sensitive data (most states); data protection assessments for high-risk processing. Typical response: 45 days, extendable by 45. Many states require honoring a universal opt-out signal (GPC). Thresholds differ; several states (for example Texas, Nebraska) have no revenue or volume threshold for most duties.

| State | Effective | State | Effective |
| --- | --- | --- | --- |
| Virginia | 2023-01-01 | Iowa | 2025-01-01 |
| Colorado | 2023-07-01 | Delaware | 2025-01-01 |
| Connecticut | 2023-07-01 (amended 2026) | Nebraska | 2025-01-01 |
| Utah | 2023-12-31 | New Hampshire | 2025-01-01 |
| Texas | 2024-07-01 | New Jersey | 2025-01-15 |
| Oregon | 2024-07-01 | Tennessee | 2025-07-01 |
| Montana | 2024-10-01 | Minnesota | 2025-07-31 |
| Indiana | 2026-01-01 | Maryland (strict data minimization) | 2025-10-01 |
| Kentucky | 2026-01-01 | Rhode Island | 2026-01-01 |
| Oklahoma (signed 2026-03-20) | 2027-01-01 | Louisiana (signed 2026-05-29) | 2027-01-01 |
| Alabama (signed 2026-04-17) | 2027-05-01 | Vermont (signed 2026-06-16) | 2028-01-01 |

Trackers count 23 or 24 laws depending on whether narrow laws (for example Florida) are counted. Confirm on the IAPP state tracker before you scope.

### 4.4 State biometric, health, and AI laws

| Law | Duty that changes architecture | Status |
| --- | --- | --- |
| Illinois BIPA (740 ILCS 14) | Written notice and release before collection; public retention schedule; destroy at purpose end or 3 years after last interaction; no sale; private right of action | 2024 amendment (P.A. 103-0769, 2024-08-02): one recovery per person; electronic signature valid. Seventh Circuit (Clay v. Union Pacific, 2026-04-01) applied it to pending cases [secondary] |
| Texas CUBI | Consent before capture; destroy within a reasonable time, max 1 year after purpose ends; AG enforcement | In force |
| Washington RCW 19.375 and My Health My Data Act (RCW 19.373) | Consumer health data (broad, includes inferred and location data): separate consent to collect and to share; signed authorization to sell; no geofence around health facilities; private right of action | MHMDA in force since 2024-03-31; class actions filed against tracking SDKs and pixels [secondary] |
| Colorado SB26-189 (ADMT) | Developers give deployers documentation; deployers explain adverse consequential decisions in 30 days; consumer right to human review, correction; 3-year records | Repealed and replaced SB24-205. Signed 2026-05-14; applies to decisions from 2027-01-01; AG rules in progress [leg.colorado.gov/bills/sb26-189]. Enforcement on hold: a federal court stayed enforcement on 2026-04-27, and the AG will not enforce before rulemaking ends; design for it, but expect enforcement no earlier than late 2027 [secondary, checked 2026-12-13] |
| Texas TRAIGA (HB 149) | Prohibited intents (manipulation, unlawful discrimination); disclosures by state agencies; NIST AI RMF safe harbor | In force since 2026-01-01 [secondary] |
| California SB 53 | Frontier developers: published safety framework, transparency reports, critical safety incident reporting | In force since 2026-01-01 [secondary] |
| Illinois HB 3773 | No discriminatory effect from AI in employment decisions; notice to employees | In force since 2026-01-01 [secondary] |
| NYC Local Law 144 | Bias audit and notice for automated employment decision tools | In force since 2023-07-05 |
| Federal EO 14365 (2025-12-11) | DOJ AI Litigation Task Force challenges state AI laws; an EO does not preempt state law by itself | Task Force joined a suit against Colorado SB24-205 in 2026 [secondary] |

### 4.5 State breach-notification laws

All 50 states, DC, Puerto Rico, Guam, and the US Virgin Islands have laws. Common pattern:

- Trigger: unauthorized acquisition of unencrypted personal information (name plus SSN, driver's license, account or card number with code, and in many states biometric, health, or login credentials).
- Encryption safe harbor, unless the key was also compromised. Design consequence: encrypt at rest and keep keys separate.
- Deadline: "most expedient time" or a fixed limit, usually 30 to 60 days (for example Colorado, Florida, and Washington 30 days; Texas 60 days and Attorney General within 30 days for 250+ residents) [verify per state].
- Regulator copy above a resident threshold (often 500 or 1,000); consumer reporting agencies above a larger threshold.
- Sector rules add to this: NYDFS 23 NYCRR 500 (72 h; ransom payment 24 h) for New York financial services.

## 5. Canada

| Regime | Trigger | Obligations | Breach | Transfers | Rights | Regulator; penalty | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PIPEDA | Private-sector commercial activity (except where a provincial law is substantially similar) | Consent, purpose limitation, safeguards, accountability for processors | OPC and individuals "as soon as feasible" when real risk of significant harm; keep a record of every breach for 24 months | Accountability: contracts give comparable protection; no adequacy regime | Access in 30 days (+30) | OPC; fines up to CAD 100,000 per offense | In force. Bill C-27 died on prorogation (January 2025) |
| Bill C-36, Protecting Privacy and Consumer Data Act | Would replace PIPEDA Part 1 | New commission with penalty powers; privacy impact assessment before transfers outside Canada | none | PIA for transfers | none | none | `[pending]` Introduced 2026-06-15; at second reading in October 2026 [secondary] |
| Quebec Law 25 | Enterprises processing personal information in Quebec | Privacy officer; PIA for projects and before transfers outside Quebec; privacy by default; notice of automated decisions; incident register; portability | CAI and individuals promptly if risk of serious injury | PIA and written agreement | 30 days | CAI; penal fines up to CAD 25M or 4% of worldwide turnover | In force; final phase (portability) 2024-09-22 |

Also check Alberta and British Columbia PIPA, and provincial health laws (for example Ontario PHIPA) for health data.

## 6. Latin America

| Regime | Trigger | Obligations | Breach | Transfers | Rights | Regulator; penalty | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Brazil LGPD (Law 13.709/2018) | Processing in Brazil, offering to people in Brazil, or data collected in Brazil | 10 legal bases; DPO (Res. CD/ANPD 18/2024); RIPD (impact report); security | ANPD and data subjects within 3 business days (Res. CD/ANPD 15/2024); keep incident records 5 years | Res. CD/ANPD 19/2024: adequacy, Brazilian SCCs (mandatory since 2025-08-23), BCRs; EU and EEA recognized adequate (Res. 32/2026) | Access in 15 days (full form) | ANPD; 2% of Brazilian revenue, max BRL 50M per infraction | In force [gov.br/anpd; ec.europa.eu] |
| Mexico LFPDPPP (2025) | Private parties processing personal data | Privacy notice, consent, ARCO rights, security measures | Notify data subjects of breaches that significantly affect them [verify] | Consent or listed exceptions | ARCO; deadlines in the law and its Reglamento [verify] | Secretaría Anticorrupción y Buen Gobierno (INAI dissolved); up to 320,000 UMA [secondary] | New law published 2025-03-20; new Reglamento not confirmed [verify] |
| Argentina Law 25.326 | Processing in Argentina | Database registration, security, consent | AAIP resolution guidance [verify] | Adequate countries or contract | Access in 10 days [verify] | AAIP | In force; reform bill pending `[pending]`; EU adequacy |
| Chile Ley 21.719 | Replaces Ley 19.628 regime | GDPR-like duties, DPIA, DPO option, new Agencia de Protección de Datos Personales | Agency and data subjects [verify] | Adequacy, contract clauses, BCRs | none | Agencia; up to 20,000 UTM [secondary] | Postponed by Ley 21.855 (Diario Oficial 2026-11-23) to 2027-10-15 [secondary]. Ley 19.628 applies until then |
| Colombia Law 1581/2012, Decree 1377/2013 | Processing in Colombia | Authorization, privacy policy, database registration (RNBD) above an asset threshold | SIC within 15 business days of detection [verify] | Adequate countries per SIC, or contract | Queries 10 business days, claims 15 business days | SIC | In force |

## 7. Asia-Pacific

### 7.1 China

- PIPL (2021-11-01): applies to processing in China and to processing abroad of people in China for offering products or services or analyzing behavior; foreign processors appoint a representative. Separate consent for sensitive personal information, transfers abroad, and public disclosure. PI protection impact assessment before sensitive processing, automated decisions, and transfers. Rights: access, copy, correction, deletion, portability, explanation of automated decisions. Penalty: up to RMB 50M or 5% of prior-year turnover.
- Transfer routes: CAC security assessment; CAC standard contract (filed); certification (measures effective 2026-01-01) [loc.gov, secondary].
- Thresholds (Provisions on Promoting and Regulating Cross-Border Data Flows, 2024-03-22): security assessment for CIIOs, important data, or more than 1M individuals' personal information (or more than 10,000 sensitive) since 1 January of the year; standard contract or certification for 100,000 to 1M (or fewer than 10,000 sensitive); exemptions include fewer than 100,000, contract performance, cross-border HR, emergencies; free-trade-zone negative lists.
- Data Security Law (2021-09-01): data classification; important data and core data; risk assessments. Network Data Security Management Regulations in force 2025-01-01.
- Cybersecurity Law: amendments in force 2026-01-01 add AI provisions and raise fines (up to RMB 10M for operators) [secondary]. CIIO localization. Incident reporting measures in force 2025-11-01: CIIOs 1 h, central and state bodies 2 h, other operators 4 h; supplementary 72 h; final 30 days [secondary].
- Regulator: CAC, with MIIT, MPS, SAMR, and sector regulators.

### 7.2 India

- DPDP Act 2023 + DPDP Rules 2025 (G.S.R. 846(E), notified 2025-11-13). Applies to digital personal data processed in India, and abroad when offering goods or services to people in India.
- Phases: Board provisions immediately; consent-manager registration from 2026-11-13; all other duties (notice, consent, security, breach, children, Significant Data Fiduciary duties, rights, penalties) from 2027-05-13 [secondary]. A proposal to compress the timeline was discussed in 2025 to 2026 and not notified at the last check `[pending]` [verify].
- Obligations: itemized notice; consent (consent managers); verifiable parental consent under 18; reasonable security safeguards (encryption or masking, access control, logs); erasure when the purpose ends; Significant Data Fiduciaries: annual DPIA and audit, algorithmic due diligence, possible localization of specified data.
- Breach: Board and each affected person without delay; detailed report to the Board within 72 h.
- Transfers: allowed except to countries the government restricts (negative list); sector rules can be stricter.
- Penalty: up to INR 250 crore per breach type. Regulator: Data Protection Board of India.
- Sector: CERT-In directions (2022): report listed incidents within 6 h; keep ICT logs 180 days in India. RBI: payment system data stored only in India.

### 7.3 Other Asia-Pacific

| Regime | Obligations that change architecture | Breach | Transfers | Regulator; penalty | Status |
| --- | --- | --- | --- | --- | --- |
| Japan APPI | Purpose specification; security control measures; records of third-party provision; pseudonymously processed information | PPC and individuals for listed breaches (sensitive data, financial harm, wrongful purpose, 1,000+): preliminary promptly (3 to 5 days in PPC guidance), final 30 days (60 for wrongful purpose) | Consent with information on the foreign regime, or equivalent measures, or adequate country (EU, UK) | PPC | In force. 2026 amendment act promulgated 2026-07-17: administrative surcharges, children's data, facial data, AI-training consent exceptions; in force within 2 years [secondary; verify] |
| South Korea PIPA | Consent granularity; pseudonymization; right to refuse and explanation of automated decisions (since 2024-03-15) | PIPC and data subjects within 72 h | Consent, certification, adequacy, or contract necessity | PIPC; up to 3% of total revenue (excluding unrelated revenue) | In force |
| South Korea AI Basic Act | High-impact AI: risk management, explanation, human oversight, documentation; generative AI labeling; domestic representative for large foreign operators | none | none | MSIT; fines up to KRW 30M; at least 1-year grace on fines | In force since 2026-01-22 [secondary] |
| Singapore PDPA | Consent, purpose, protection, retention limitation; DNC registry | PDPC within 3 calendar days after assessing a breach notifiable (significant harm or 500+); assess within 30 days | Comparable protection (contract, BCRs, certifications) | PDPC; up to 10% of Singapore turnover (above SGD 10M) or SGD 1M | In force |
| Australia Privacy Act 1988 + POLA Act 2024 | APPs; ADM transparency in privacy policies (APP 1.7 to 1.9) from 2026-12-10; statutory privacy tort (2025-06-10); Children's Online Privacy Code | NDB scheme: assess within 30 days; notify OAIC and individuals as soon as practicable | APP 8 accountability for overseas recipients | OAIC; serious interference: greater of AUD 50M, 3x benefit, or 30% adjusted turnover | Children's Code must be registered by 2026-12-10; not registered at 2026-11-21 [secondary; verify]. Tranche 2 reform exposure draft `[pending]`. SOCI Act: critical incidents 12 h, others 72 h |
| Vietnam PDPL (Law 91/2025/QH15) + Decree 356/2025 | Consent; processing impact assessment; DPO; sensitive data rules; Data Law and Cybersecurity Law localization (Decree 53/2022) | 72 h to the authority (A05) | Transfer impact assessment filed within 60 days of the first transfer | Ministry of Public Security; cross-border violations up to 5% of prior-year revenue [secondary] | In force since 2026-01-01 [secondary] |
| Indonesia PDP Law (27/2022) + GR 33/2026 | Legal bases; DPIA; DPO; controller and processor duties | Data subjects and agency within 3 x 24 h | Adequacy, safeguards, or consent; tools depend on the agency | Agency not established at last check; Komdigi oversees; administrative fines up to 2% of annual revenue | Law fully effective since 2024-10-17; GR 33/2026 effective 2027-01-16 [secondary] |

Others to check when in scope `[verify]`: Malaysia PDPA amendments (breach notification, DPO, portability), Thailand PDPA (72 h), Philippines DPA (72 h), New Zealand Privacy Act 2020 (new IPP 3A), Hong Kong PDPO, Taiwan PDPA amendments.

## 8. Middle East and Africa

| Regime | Obligations that change architecture | Breach | Transfers | Regulator; penalty | Status |
| --- | --- | --- | --- | --- | --- |
| Saudi Arabia PDPL | Registration on the national portal for some controllers; DPO in listed cases; records of processing; impact assessments | SDAIA within 72 h where harm is likely | Transfer Regulation (amended 2024-09-01): adequacy, safeguards, or exceptions with risk assessment; sector localization (NCA cloud controls) | SDAIA; up to SAR 5M | In force; enforcement since 2024-09-14. Draft amendments to the Implementing Regulation (local storage by default, registration of exporters, 72 h without harm test) consulted 2026-10-06 to 2026-11-05 `[pending]` [secondary] |
| UAE PDPL (Federal Decree-Law 45/2021) | Consent, DPO in listed cases, DPIA, records | Details deferred to Executive Regulations | Adequacy or listed mechanisms, details deferred | Federal Authority for AI and Data (created 2026-06-14, absorbing the UAE Data Office) [secondary] | Law in force since 2022-01-02. Executive Regulations not issued at 2026-11-19 [secondary]. Excludes free-zone regimes and sector laws (health data law) |
| DIFC Data Protection Law (No. 5 of 2020); ADGM Data Protection Regulations 2021 | GDPR-like; DIFC Regulation 10 on autonomous and semi-autonomous systems | Commissioner as soon as practicable (DIFC); 72 h (ADGM) [verify] | Adequacy lists and safeguards | DIFC Commissioner; ADGM Office of Data Protection | In force |
| South Africa POPIA | 8 conditions; prior authorization for some processing; Information Officer registration | Regulator and data subjects as soon as reasonably possible; report through the eServices portal (mandatory since 2025-04-01) | Adequate law, binding rules, consent, or contract (s72) | Information Regulator; up to ZAR 10M | In force [inforegulator.org.za, secondary] |
| Nigeria NDPA 2023 + GAID 2025 | Data controllers of major importance register; annual compliance audit returns; DPO; DPIA | NDPC within 72 h; data subjects immediately if high risk | Adequacy or listed bases | NDPC; higher of NGN 10M or 2% of annual gross revenue (major importance) | GAID in force since 2025-09-19 [secondary] |
| Kenya Data Protection Act 2019 | Registration of controllers and processors above thresholds; DPIA; localization of processing for listed strategic purposes (2021 Regulations) | ODPC within 72 h | Appropriate safeguards, adequacy, or consent for sensitive data | ODPC; up to KES 5M or 1% of annual turnover | In force |

## 9. Standards and frameworks (contractual, not law)

| Standard | Scope | Architecture effect | Status (2026-12-13) |
| --- | --- | --- | --- |
| PCI DSS v4.0.1 | Systems that store, process, transmit, or can affect cardholder data | Scope reduction (hosted fields, tokenization), segmentation, MFA for all CDE access (8.4.2), payment-page script inventory and tamper detection (6.4.3, 11.6.1), keyed hashes for PAN (3.5.1.1), automated log review (10.4.1.1), annual scope confirmation (12.5.2) | v4.0.1 is the only active version; future-dated requirements mandatory since 2025-03-31; RFC for the next version ran 2026-06/07, no release date [secondary] |
| SOC 2 (AICPA TSC 2017, points of focus revised 2022) | Service organizations | Access reviews, change management, monitoring, vendor management, incident response, evidence over a Type II period | Current |
| ISO/IEC 27001:2022 | ISMS | Annex A 93 controls; statement of applicability | Transition from the 2013 edition ended 2025-10-31 |
| ISO/IEC 27701:2025 | Privacy information management | Standalone PIMS; controller and processor controls | Published 2025-10-14; 2019 certificates end with the transition (2028-10-31) [secondary] |
| ISO/IEC 42001:2023 | AI management system | AI policy, impact assessment, AI system inventory, lifecycle controls | Current |
| HITRUST CSF | US health and others | Harmonized control set; e1, i1, r2 assessments | v11.x [verify current release] |
| NIST CSF 2.0 | Any | Govern, Identify, Protect, Detect, Respond, Recover; profiles | Published 2024-02-26 |
| NIST Privacy Framework 1.1 | Any | Privacy outcomes aligned with CSF 2.0; ML and ADM privacy risk | Final as CSWP 40 on 2026-12-08 [csrc.nist.gov] |
| NIST AI RMF 1.0 + Generative AI Profile (NIST AI 600-1) | AI systems | Govern, Map, Measure, Manage; safe harbor reference in Texas TRAIGA | Current |
| CSA Cloud Controls Matrix v4 | Cloud services | Cloud control mapping, STAR registry | v4.x [verify current minor version] |

## 10. Accessibility (front-end architecture)

| Regime | Standard | Status (2026-12-13) |
| --- | --- | --- |
| European Accessibility Act | EN 301 549. V3.2.1 (WCAG 2.1 AA) is the cited reference; V4.1.1 (WCAG 2.2) published 2026-09-02, Official Journal citation pending at the last check [accessible-eu-centre.ec.europa.eu, secondary] | Applies since 2025-06-28; service contracts before that date until 2030-06-28 |
| EU Web Accessibility Directive (EU) 2016/2102 | EN 301 549 | Public-sector sites and apps |
| ADA Title II rule (28 CFR 35, 2024) | WCAG 2.1 AA for state and local governments | Interim final rule 2026-04-20 moved compliance to 2027-04-26 (population 50,000+) and 2028-04-26 (smaller entities) [federalregister.gov 2026-07663] |
| ADA Title III | No technical rule; courts and DOJ guidance point to WCAG | Litigation risk for public accommodations |
| Section 508 | Revised 508 Standards (WCAG 2.0 AA by reference) | Federal agencies and their ICT vendors |
| WCAG 2.2 | W3C Recommendation | Current W3C version; target 2.2 AA so that the newer EN and future US rules are met |

## Sources checked on 2026-12-13

Official: eur-lex.europa.eu (2016/679, 2023/1795, 2024/1689, 2026/1744, 2025/2518, 2025/301, 2025/327), consilium.europa.eu (press release 2026-10-21; 2026-06-29), ec.europa.eu (IP/26/1499 NIS2 referrals; IP/26/229 Brazil adequacy), digital-strategy.ec.europa.eu (NIS2 transposition; CRA reporting), cppa.ca.gov (2025-09-23 announcement; August 2026 audits update), leg.colorado.gov (SB26-189), federalregister.gov (COPPA 2025-05904; ADA Title II 2026-07663), sec.gov (Reg S-P), csrc.nist.gov (CSWP 40), gov.br/anpd (Resolution 19/2024 annex). Secondary (law firms and trackers, named in the search results): IAPP-derived state trackers, HIPAA status trackers, CMMC, DOJ DSP, China CSL and incident measures, India DPDP phases, Japan APPI amendment, Korea AI Basic Act, Vietnam, Indonesia, Chile Ley 21.855, Saudi draft, UAE, Nigeria GAID, POPIA portal, PCI SSC RFC, ISO/IEC 27701:2025, EN 301 549 V4.1.1.
