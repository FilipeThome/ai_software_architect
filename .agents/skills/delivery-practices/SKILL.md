---
name: delivery-practices
description: How code goes from a developer's machine to production and how the team runs it - trunk-based development, GitHub flow and GitFlow, monorepo or polyrepo, code owners, branch protection, merge queues, signed commits, Conventional Commits, pull request and code review practice (Google engineering practices), SemVer 2.0.0 and CalVer, Keep a Changelog, Continuous Integration, Continuous Delivery and the deployment pipeline, Continuous Deployment, the five DORA metrics and capabilities, rolling, blue/green, canary, shadow, feature flags and progressive delivery, infrastructure as code, immutable infrastructure, GitOps, environment promotion, database migrations, supply chain (SLSA 1.2, SBOM, Sigstore, lockfiles, update bots, NIST SSDF), observability for developers, on-call, runbooks, postmortems, toil, Diátaxis documentation, inner source, and platform engineering. Use when the architect writes the delivery part of `guidelines.md`, chooses a branching, versioning, pipeline, or release model for a system, or a review cites a `DEL-` ID.
disable-model-invocation: true
---

# Delivery practices

A design that cannot ship safely and often is not done. The architect picks one delivery model per system and writes it in `guidelines.md` with `DEL-` IDs. Developers apply the IDs; reviewers cite them.

- [PRACTICES.md](PRACTICES.md): the `DEL-` catalog, one entry per practice, with *Apply* and *Violation*.
- Collaboration principles (COL-SMALL, COL-SEPARATE, COL-SCOUT, COL-CHESTERTON, COL-HEALTH, COL-LABEL, COL-BLAMELESS): `.agents/skills/engineering-principles/PRINCIPLES.md`. Link them; do not restate them.
- Config, build-release-run, logs, admin processes: `.agents/skills/twelve-factor/`.
- SLOs, error budgets, signal model, IaC tools, GitOps summary: `.agents/skills/cloud-well-architected/PILLARS.md` sections 8, 12, 13.
- Feature toggles, expand and contract, dark launch, rollback safety: `.agents/skills/evolution-migration/`.
- API versioning: `.agents/skills/api-design/`. ADRs and docs-as-code: `.agents/skills/architecture-documentation/`.

## When to use

- The architecture package needs `guidelines.md`.
- A new system, service, library, or mobile app needs a branching, versioning, pipeline, or release model.
- Requirements state a release cadence, an audit or regulatory control, or a supply chain obligation (SBOM, signed artifacts, SSDF attestation).
- DORA metrics, incident reviews, or review latency show that delivery is slow or unstable.

## Procedure: choose a delivery model per system

1. List the deliverables: service, web frontend, mobile app, library or SDK, CLI, infrastructure. Each one gets its own line in `guidelines.md`.
2. Record the forces: team count and size, target release cadence, number of versions supported at once, distribution channel (server you run, app store, package registry, customer premises), regulation and audit needs, availability SLO.
3. Pick the branching model from the table. Default to trunk-based development (DEL-TBD). Move away from it only for a named force.
4. Pick versioning: SemVer for anything others depend on, CalVer for time-driven releases, an immutable build id for services (DEL-SEMVER, DEL-CALVER, DEL-BUILDID).
5. Define the pipeline stages and the gates per stage: commit stage under the agreed time, acceptance, security, deploy (DEL-PIPELINE, DEL-BUILDONCE). State Continuous Delivery or Continuous Deployment.
6. Pick the deployment strategy and the rollback trigger per deliverable (DEL-STRATEGY, DEL-ROLLBACK). Link the SLO that the trigger watches.
7. Set the supply chain target: SLSA Build and Source levels, SBOM format, signing, update bot (DEL-SLSA, DEL-SBOM, DEL-SIGNART, DEL-DEPBOT).
8. Set the run model: observability baseline, on-call owner, runbooks, postmortem threshold (DEL-OTEL, DEL-ONCALL, DEL-POSTMORTEM).
9. Name the DORA metrics the team tracks and where they come from (DEL-DORA).
10. Record any choice that is hard to reverse (repository layout, GitFlow, regulated approval flow) as an ADR (DEL-ADR).

| Context | Branching | Release | Versioning | Typical strategy |
| --- | --- | --- | --- | --- |
| Web service or SaaS, one version live | Trunk-based, short-lived branches, merge queue at high volume | Continuous Deployment, or Continuous Delivery with a release button | Build id (SHA); SemVer for its public API contract | Canary or rolling; feature flags |
| Web frontend | Trunk-based | Continuous Deployment | Build id | Blue/green at the CDN or flags; preview environment per pull request |
| Regulated system (finance, health, public sector) | Trunk-based, signed commits, two-party review | Continuous Delivery; pipeline evidence is the change record (DEL-APPROVAL) | Build id plus release tag | Blue/green or canary with recorded approval |
| Mobile app | Trunk-based plus a release branch cut per store release (DEL-RELBRANCH) | Scheduled store release with staged rollout | SemVer or CalVer marketing version plus build number | Store staged rollout; remote flags and kill switches |
| Library, SDK, CLI | Trunk-based; maintenance branches only for supported majors | Release on demand from tags | SemVer 2.0.0; Conventional Commits drive the bump | Pre-releases (`-rc.N`) before a major |
| Product with several versions in the field (on-premises, embedded) | GitFlow or release branches (DEL-GITFLOW) | Versioned releases with a support policy | SemVer or CalVer | Customer-controlled upgrade; migration notes |

Team size changes the mechanics, not the model: one or two developers can commit to trunk directly; more teams add pull requests, code owners, and a merge queue.

## Rules

| Rule | Violation signal |
| --- | --- |
| Trunk is the integration point and stays releasable | A branch older than a few days; a red trunk overnight |
| One automated path to production | A manual hotfix path; deploy steps in a wiki |
| Build once, promote the same artifact | A rebuild per environment; `latest` in production |
| Every deploy has a metric-based rollback trigger | "Roll back if needed"; a rollback that needs a restore |
| Deploy is separate from release | Unfinished features visible to users because the code merged |
| Schema changes are backward compatible for one release | A breaking migration in the same release as the code change |
| Every artifact is traceable to a commit, an SBOM, and a signature | Nobody can tell which commit runs or what it contains |
| Review responds within one business day | Pull requests idle for days; giant batches to avoid review |
| Every paging alert has a runbook and an owner | Pages nobody can act on |
| Delivery is measured with the DORA metrics, by team, over time | Metrics used to rank individuals |

## Anti-patterns

- **Long-lived feature branches**: weeks of divergence, merge hell, late integration. Use DEL-TBD with DEL-FLAGS or branch by abstraction.
- **Manual deploys**: SSH, copied files, console clicks. Unrepeatable and unaudited. Use DEL-DEPLOYAUTO.
- **Snowflake servers**: hand-patched hosts nobody can rebuild. Use DEL-IAC and DEL-IMMUTABLE.
- **Release trains that hide risk**: many unrelated changes ship together on a date; one failure blocks or rolls back all of them, and nobody knows which change broke production. Ship small batches (COL-SMALL); keep a schedule only for distribution reasons (app store, customer windows), and keep trunk releasable between trains.
- **Merge-queue or protection bypass**: an admin merges around required checks "just this once". Trunk breaks and the audit trail has a gap. Treat a bypass as an incident (DEL-PROTECT, DEL-MQUEUE).
- **Secrets in CI logs**: a token echoed by a debug step or a derived value that masking misses. Rotate it, then fix the pipeline (DEL-CISECRET).
- **GitFlow by default**: `develop` and release branches on a service that has one version in production (DEL-GITFLOW).
- **Toggle debt**: flags with no owner or expiry (DEL-FLAGS).
- **Change board theater**: external approvals of batches nobody can inspect, instead of peer review and pipeline evidence (DEL-APPROVAL).

## Use in guidelines.md

Write one line per topic. Cite IDs; do not copy the catalog text. Omit a line that does not apply and say why in one phrase.

```text
Branching: <trunk-based | GitHub flow | release branches | GitFlow> — <branch lifetime> — DEL-TBD, DEL-SHORTBRANCH, DEL-PROTECT[, DEL-MQUEUE][, DEL-SIGN]
Repository: <monorepo | polyrepo> — <build tool for affected-only builds> — DEL-REPO, DEL-OWNERS
Commits: Conventional Commits 1.0.0 — <commitlint in CI yes/no> — DEL-CC, DEL-ATOMIC, COL-SMALL, COL-SEPARATE
Pull requests: <size limit> — template <path> — DEL-PRSIZE, DEL-PRDESC
Review: <approvals required> — response within one business day — DEL-REVIEW, DEL-REVIEWFAST, DEL-REVIEWTONE, COL-HEALTH, COL-LABEL
Versioning: <SemVer 2.0.0 | CalVer <scheme> | build id> — <what is versioned> — DEL-SEMVER | DEL-CALVER, DEL-BUILDID[, DEL-APIVER]
Changelog: Keep a Changelog 1.1.0 — release notes <audience> — DEL-CHANGELOG, DEL-NOTES
Pipeline: <stages> — commit stage under <minutes> — build once, promote by digest — DEL-CI, DEL-PIPELINE, DEL-BUILDONCE, DEL-REDSTOP
Release: <Continuous Deployment | Continuous Delivery> — approval <peer review + pipeline evidence> — DEL-CD | DEL-CDEPLOY, DEL-APPROVAL
Deploy: <rolling | blue/green | canary | store staged rollout> — rollback trigger <metric and threshold> — DEL-STRATEGY, DEL-PROGRESSIVE, DEL-ROLLBACK
Flags: <tool or OpenFeature provider> — owner and expiry required — DEL-FLAGS
Environments: <list> — preview per pull request <yes/no> — DEL-ENV, DEL-PROMOTE[, DEL-PREVIEW]
Infrastructure: <IaC tool> — GitOps <Argo CD | Flux | none> — DEL-IAC, DEL-IMMUTABLE[, DEL-GITOPS]
Migrations: <tool> — expand/migrate/contract — DEL-MIGRATE
Secrets: <secret manager> — CI identity <OIDC federation> — DEL-CISECRET, SEC-SECRET
Supply chain: SLSA Build L<n>, Source L<n> — SBOM <SPDX | CycloneDX> — signing <cosign keyless | other> — updates <Dependabot | Renovate> — DEL-SLSA, DEL-SBOM, DEL-SIGNART, DEL-LOCK, DEL-DEPBOT[, DEL-SSDF]
Observability: OpenTelemetry — JSON logs to stdout — W3C Trace Context — RED per endpoint — DEL-LOG, DEL-LEVELS, DEL-OTEL, DEL-CORR, DEL-SIGNALS, ARC-OBS
Operations: SLO <link> — on-call <team> — runbook per alert — postmortem above <severity> — DEL-SLO, DEL-ONCALL, DEL-RUNBOOK, DEL-POSTMORTEM, DEL-TOIL, COL-BLAMELESS
Docs: Diátaxis — README essentials — docs in the same pull request — DEL-DIATAXIS, DEL-README, DEL-DOCSCODE, DEL-ADR
Metrics: DORA five (change lead time, deployment frequency, failed deployment recovery time, change fail rate, deployment rework rate) — source <pipeline, incident tool> — DEL-DORA, DEL-CAPS
Platform: <golden path or none> — DEL-PLATFORM[, DEL-INNERSOURCE]
```

## Sources

trunkbaseddevelopment.com (Paul Hammant); "A successful Git branching model" and its 2020 note of reflection (Vincent Driessen, nvie.com); GitHub Docs (GitHub flow, rulesets and branch protection, CODEOWNERS, merge queue, commit signature verification, security hardening for GitHub Actions); Conventional Commits 1.0.0 (conventionalcommits.org); Semantic Versioning 2.0.0 (semver.org); calver.org; Keep a Changelog 1.1.0 (keepachangelog.com); Google Engineering Practices, code review guides (google.github.io/eng-practices); "Continuous Integration" (Martin Fowler, revised 2024-01-18); *Continuous Delivery* (Jez Humble, David Farley); *Accelerate* (Forsgren, Humble, Kim); DORA metrics guide, capabilities catalog, and *State of AI-assisted Software Development 2025* with the DORA AI Capabilities Model (dora.dev); "Feature Toggles (aka Feature Flags)" (Pete Hodgson), "BlueGreenDeployment" and "CanaryRelease" (martinfowler.com); OpenFeature (openfeature.dev); OpenGitOps principles 1.0.0 (opengitops.dev); SLSA specification 1.2 (slsa.dev); SPDX 3.0.1 (spdx.dev) and ISO/IEC 5962:2021; CycloneDX 1.7 (cyclonedx.org) and ECMA-424; Sigstore documentation (docs.sigstore.dev); NIST SP 800-218 SSDF 1.1 and draft SP 800-218 Rev. 1 (csrc.nist.gov); OpenTelemetry specification status and W3C Trace Context; *Site Reliability Engineering* and *The Site Reliability Workbook* (Google); RED method (Tom Wilkie), USE method (Brendan Gregg); Diátaxis (diataxis.fr, Daniele Procida); *Team Topologies* (Skelton, Pais); InnerSource Commons (innersourcecommons.org); CNCF Platforms White Paper.
