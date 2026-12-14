# Delivery practices catalog

Each entry: **ID — name**: the rule. *Apply:* what to do. *Violation:* the signal a reviewer cites. Cite the ID in `guidelines.md` and in review findings. Principles that already exist in `engineering-principles/PRINCIPLES.md` (COL-SMALL, COL-SEPARATE, COL-SCOUT, COL-CHESTERTON, COL-HEALTH, COL-LABEL, COL-BLAMELESS, ARC-OBS, SEC-SECRET) are linked, not redefined.

## 1. Version control

- **DEL-VCS — Everything in version control**: application code, tests, build scripts, pipeline definitions, infrastructure, database migrations, and documentation live in one versioned source. *Apply:* one repository or one module per deployable (`twelve-factor` factor I). *Violation:* a build step, a server setting, or a schema change that exists only on a machine or in a console.
- **DEL-TBD — Trunk-based development**: all developers integrate into one branch (trunk, `main`) and avoid long-lived development branches. *Apply:* integrate into trunk at least once every 24 hours. Small teams can commit to trunk directly. Larger teams use short-lived branches with pull requests. Hide unfinished work behind feature flags (DEL-FLAGS) or branch by abstraction (`evolution-migration`). *Violation:* a branch that lives for weeks; a "develop" branch that diverges from `main`; merge-day conflicts.
- **DEL-SHORTBRANCH — Short-lived branches**: a branch is the work of one workstation (one person, a pair, or a mob) and merges within a day or two. *Apply:* delete the branch after merge. Never build release artifacts from a feature branch. *Violation:* a branch shared by several developers; an artifact published from a branch that is not trunk or a release branch.
- **DEL-GHFLOW — GitHub flow**: branch from `main`, open a pull request, review, merge, deploy. *Apply:* use for web services and apps that deploy continuously and support one version in production. *Violation:* GitHub flow with no automated deploy, so `main` drifts from production for weeks.
- **DEL-GITFLOW — GitFlow only for versioned products**: GitFlow (`develop`, `release/*`, `hotfix/*`) fits explicitly versioned software or several versions supported in parallel. Its author recommends a simpler flow for teams that do continuous delivery. *Apply:* record the force (installed base on several versions, contractual maintenance) when you choose it. *Violation:* GitFlow on a single-version web service.
- **DEL-RELBRANCH — Release branches cut from trunk**: when a release needs hardening (mobile, on-premises, libraries), cut the branch from trunk just in time. Fix on trunk first, then cherry-pick to the release branch. Delete the branch when the version is out of support. *Violation:* a fix made only on the release branch and lost in the next release; development work on a release branch.
- **DEL-REPO — Monorepo or polyrepo by ownership and tooling**: a monorepo gives atomic cross-module changes and one dependency graph; it needs build tooling that builds and tests only what changed (Bazel, Gradle, Nx, Turborepo, Cargo or Go workspaces). Polyrepo gives independent access control and release cadence; it needs versioned contracts between repositories. *Apply:* choose per the team map (ARC-CONWAY). *Violation:* a monorepo whose CI builds everything on every change; polyrepos that must merge in lockstep (a distributed monolith).
- **DEL-OWNERS — Code owners**: every path has an owning team in a `CODEOWNERS` file (GitHub, GitLab) and the owner reviews changes to it. *Violation:* a shared path with no owner; an owner entry naming a person who left.

```text
# .github/CODEOWNERS — the last matching pattern wins
*                   @org/platform-team
/services/orders/   @org/orders-team
/infra/             @org/platform-team @org/security-team
/db/migrations/     @org/orders-team @org/dba
```

- **DEL-PROTECT — Protected trunk**: the trunk and release branches require a pull request, at least one approval from someone other than the author, green required checks, and an up-to-date branch. Force push and deletion are blocked. Administrators follow the same rules (GitHub rulesets or branch protection, GitLab protected branches). *Violation:* direct pushes to `main`; an admin bypass used for routine merges.
- **DEL-MQUEUE — Merge queue**: when many changes land per day, merge through a queue that tests each change on top of the changes ahead of it (GitHub merge queue, GitLab merge trains). *Violation:* trunk breaks after two green pull requests merge together; a person bypasses the queue to merge faster.
- **DEL-SIGN — Signed commits and tags**: commits and release tags carry a verifiable signature (GPG, SSH, S/MIME, or Sigstore `gitsign`). *Apply:* require signatures on protected branches where the regulator or the threat model asks for author proof. *Violation:* release tags without a signature in a regulated product.

## 2. Commits and changes

- **DEL-CC — Conventional Commits 1.0.0**: the commit header is `<type>[optional scope]: <description>`, followed by an optional body and optional footers. `feat` adds a feature (MINOR). `fix` repairs a bug (PATCH). `!` before the colon, or a `BREAKING CHANGE:` footer, marks a breaking change (MAJOR). Other types are allowed; `@commitlint/config-conventional` adds `build`, `chore`, `ci`, `docs`, `style`, `refactor`, `perf`, `test`. *Apply:* check the header in CI (commitlint) when tools generate versions or changelogs from commits. *Violation:* "fix stuff"; a breaking API change with no `!` or footer.
- **DEL-ATOMIC — One logical change per commit**: each commit builds, passes tests, and does one thing. Small batches (COL-SMALL); refactoring and behavior change in separate commits (COL-SEPARATE); clean-up in its own commit (COL-SCOUT). *Violation:* a commit that cannot be reverted alone without losing unrelated work.
- **DEL-PRSIZE — Small pull requests**: a reviewer can read the whole change in one sitting. *Apply:* split by layer or by step (expand, migrate, contract); stack dependent pull requests. *Violation:* a pull request of thousands of lines mixing features; "LGTM" on a change nobody read.
- **DEL-PRDESC — Pull request description**: the first line states what the change does, in the imperative. The body states why, how it was tested, the risk, the rollback, and the linked ticket or ADR. *Apply:* provide a template in the repository (`.github/pull_request_template.md`). Template: `What`, `Why`, `How tested`, `Risk and rollback`, `Links`. *Violation:* an empty description; "see ticket" with no context.

```text
feat(orders)!: reject orders without a delivery window

Orders without a window caused failed deliveries (INC-1234).
Clients must now send deliveryWindow; the API returns 422 otherwise.

BREAKING CHANGE: POST /orders requires deliveryWindow.
Refs: ADR-0012
```

```markdown
<!-- .github/pull_request_template.md -->
## What
<one sentence, imperative>
## Why
<problem, ticket, ADR>
## How tested
<tests added or run; manual steps if any>
## Risk and rollback
<blast radius; flag name; rollback action; migration step>
## Links
<ticket, ADR, dashboard>
```

## 3. Code review

- **DEL-REVIEW — Review for code health**: approve a change that improves overall code health, even if it is not perfect (COL-HEALTH). Look at design, functionality, complexity, tests, naming, comments, style, consistency, documentation, every line, and the context; also say what is good (Google engineering practices). *Violation:* blocking on personal preference; approving without reading the tests.
- **DEL-REVIEWFAST — Respond within one business day**: one business day is the maximum time to respond to a review request. When busy, reply with when you will review, or suggest another reviewer. Do not interrupt focused work for it. *Violation:* pull requests that wait days for a first response; authors batching work into large changes to avoid review latency.
- **DEL-REVIEWTONE — Courteous, explained, labeled comments**: comment on the code, not the person. Explain why. Label severity so the author knows what blocks: `Nit:`, `Optional:`, `FYI:` (Google), or the COL-LABEL set. *Violation:* "why did you do this?" with no reason; every nit treated as blocking.
- **DEL-REVIEWAUTO — Automate what a machine can check**: formatting, linting, static analysis, license checks, and secret scanning run in CI before a human reviews. *Violation:* review threads about formatting.

## 4. Versioning, changelog, release notes

- **DEL-SEMVER — Semantic Versioning 2.0.0**: `MAJOR.MINOR.PATCH`. Increment MAJOR for incompatible API changes, MINOR for backward-compatible features, PATCH for backward-compatible fixes. `0.y.z` is initial development: anything can change. `1.0.0` defines the public API. Pre-release: `-` plus dot-separated identifiers (`1.4.0-rc.1`); build metadata: `+` plus identifiers, ignored for precedence. *Apply:* libraries, SDKs, public APIs, CLIs, Helm charts. *Violation:* a breaking change in a MINOR or PATCH release; a library stuck at `0.x` while consumers depend on it in production.
- **DEL-CALVER — Calendar Versioning**: the version is built from the release date, for example `YYYY.0M.0D`, `YY.0M`, or `YY.MINOR.MICRO` (calver.org). *Apply:* products with a time-driven release cadence or support window (operating systems, mobile apps on a schedule, tools with large changing scope). CalVer does not signal breaking changes: pair it with a changelog and a time-based deprecation policy. *Violation:* CalVer on a library whose consumers need breaking-change signals.
- **DEL-BUILDID — Traceable build identity for services**: a deployed service is identified by an immutable artifact tag that maps to one commit (commit SHA, or SemVer or CalVer plus SHA in build metadata). The running process reports it (an `info` endpoint, a log field, an OpenTelemetry `service.version` resource attribute). *Violation:* the `latest` tag in production; nobody can say which commit is running.
- **DEL-APIVER — API versions are a contract decision**: version the public contract, not the deployable. Follow the policy in `.agents/skills/api-design/REFERENCE.md` (versioning and deprecation) and ARC-HYRUM. *Violation:* the service version leaking into the URL on every release.
- **DEL-CHANGELOG — Keep a Changelog 1.1.0**: a human-written `CHANGELOG.md`, latest version first, one dated section per version (ISO 8601), an `Unreleased` section on top, and changes grouped as `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`, `Security`. State whether the project follows SemVer. *Violation:* a raw commit log dump as the changelog; a removal or deprecation not listed.
- **DEL-NOTES — Release notes for the audience**: release notes tell users what changed for them, what they must do (migrations, configuration), and known issues. Generate a draft from Conventional Commits; edit it for humans. *Violation:* release notes that list internal ticket numbers only.

## 5. Continuous Integration

- **DEL-CI — Continuous Integration (Fowler)**: put everything in a version-controlled mainline; automate the build; make the build self-testing; everyone pushes commits to the mainline every day; every push to mainline triggers a build; fix broken builds immediately; keep the build fast; hide work in progress; test in a clone of the production environment; everyone can see what is happening; automate deployment. *Violation:* "CI" that runs only on feature branches; a red trunk left overnight.
- **DEL-FASTBUILD — Fast feedback**: the commit stage (compile, unit tests, static checks) gives a result in minutes. Run slower suites in later stages (TST-PYRAMID). *Apply:* cache dependencies, run tests in parallel, build only what changed. *Violation:* developers skip the local build because it takes too long; a commit stage of an hour.
- **DEL-REDSTOP — Red trunk stops the line**: when trunk is red, the next action is to fix or revert. Revert first if the fix is not obvious within minutes. *Violation:* new merges on top of a red trunk; flaky tests re-run until green (TST-DET).

## 6. Continuous Delivery and deployment

- **DEL-PIPELINE — Deployment pipeline (Humble and Farley)**: every change goes through one automated path: commit stage, automated acceptance tests, further test stages (performance, security), then deploy to production. Each stage gives more confidence; a failure stops the change. *Violation:* a second, manual path to production "for urgent fixes".

| Stage | Runs | Gate | Output |
| --- | --- | --- | --- |
| Pre-merge (pull request) | Compile, unit tests, lint, static analysis, secret scan, dependency scan, IaC plan | Required checks green; approvals; merge queue | Reviewed change on trunk |
| Commit (trunk) | Same checks on the merged result; build the artifact once; SBOM; sign; provenance | Green in minutes | Immutable artifact by digest |
| Acceptance | Contract tests, integration tests with real backing services, migrations against a copy of the schema | All green | Artifact marked as a release candidate |
| Further tests | Performance budget, security tests (DAST), accessibility for UI | Budgets met | Candidate ready to release |
| Deploy | Progressive rollout per environment; automated analysis against SLOs | No SLO regression | Running in production; DORA data recorded |
- **DEL-BUILDONCE — Build once, promote the same artifact**: build the binary or image one time, in the commit stage. Promote the same artifact, by digest, through every environment. Only configuration differs (`twelve-factor` factors III and V). *Violation:* a rebuild per environment; a production image different from the tested image.
- **DEL-CD — Continuous Delivery**: trunk is always in a releasable state, and a release is a push-button, low-risk business decision. *Violation:* a "stabilization phase" before each release; a release that needs a weekend.
- **DEL-CDEPLOY — Continuous Deployment**: every change that passes the pipeline goes to production without a manual step. *Apply:* when tests, monitoring, progressive delivery, and automatic rollback are trusted. *Violation:* continuous deployment with no automatic rollback trigger.
- **DEL-APPROVAL — Streamlined change approval**: replace external change boards with peer review on the pull request plus automated checks and an audit trail from the pipeline (DORA capability "Streamlining change approval"). In regulated work, the pipeline evidence (who reviewed, which checks passed, which artifact deployed) is the change record. *Violation:* a weekly change board that approves batches it cannot inspect.
- **DEL-DEPLOYAUTO — Automated, repeatable deploys**: a deploy is one command or one merge, the same in every environment, and safe to repeat. *Violation:* a deploy wiki page with manual steps; SSH into production to copy files.

## 7. DORA metrics and capabilities

- **DEL-DORA — Measure the five software delivery metrics** (dora.dev, guide updated 2026-01-05). Throughput: *change lead time* (commit to running in production), *deployment frequency*, *failed deployment recovery time* (time to recover from a deployment that needs immediate intervention). Instability: *change fail rate* (share of deployments that need immediate intervention, such as a rollback or hotfix), *deployment rework rate* (share of deployments that are unplanned and happen because of a production incident). *Apply:* measure per service from pipeline and incident data; use the trend to improve the team, never to compare or rank individuals. *Violation:* only deployment frequency tracked; metrics used as individual targets.

| Metric | Factor | Data source |
| --- | --- | --- |
| Change lead time | Throughput | Commit timestamp to production deploy timestamp (pipeline) |
| Deployment frequency | Throughput | Production deploy events (pipeline, GitOps agent) |
| Failed deployment recovery time | Throughput | Failed deploy to restored service (incident tool, rollback events) |
| Change fail rate | Instability | Deploys followed by rollback, hotfix, or incident / all deploys |
| Deployment rework rate | Instability | Unplanned deploys caused by a production incident / all deploys |

The 2025 report does not publish thresholds for deployment rework rate. Compare a team with its own trend, not with an external benchmark.
- **DEL-CAPS — Improve through capabilities, not metric targets**: the DORA capability catalog (dora.dev/capabilities) names what drives the metrics, among them version control, trunk-based development, continuous integration, test automation, deployment automation, database change management, loosely coupled teams, working in small batches, streamlining change approval, monitoring and observability, documentation quality, pervasive security, and generative culture. The DORA AI Capabilities Model (2025) adds the capabilities that amplify AI adoption: clear and communicated AI stance, healthy data ecosystems, AI-accessible internal data, version control, working in small batches, user-centric focus, and platform engineering. *Apply:* pick the weakest capability, change it, and watch the metrics. *Violation:* pressure to raise deployment frequency without investment in tests or automation.

## 8. Deployment strategies and progressive delivery

| Strategy | How | Fits | Cost and risk |
| --- | --- | --- | --- |
| Rolling | Replace instances in small batches (Kubernetes `maxSurge`, `maxUnavailable`) | Stateless services, compatible versions | Two versions serve at once; rollback is another roll |
| Blue/green | Run the new version beside the old one; switch the router | Fast rollback, release at a chosen time | Double capacity during the switch; shared database must fit both versions |
| Canary | Send a small share of traffic or users to the new version; widen in steps | High-traffic services with good metrics | Needs per-version metrics and an automatic analysis step |
| Shadow (dark launch) | Copy real traffic to the new version; discard its responses | Unknown load or latency | Side effects must be suppressed (`evolution-migration`) |
| Feature flag | Deploy dark; release by toggle per user, tenant, or percentage | Decoupling deploy from release | Toggle debt; combinations to test |

- **DEL-STRATEGY — Choose a strategy per service**: record the strategy and its rollback in `guidelines.md`. *Violation:* recreate (stop all, start all) on a service with an availability SLO.
- **DEL-FLAGS — Feature flags by Hodgson category**: release toggles (transitory, days to weeks), experiment toggles (as long as the experiment), ops toggles (mostly short-lived; kill switches may stay), permissioning toggles (long-lived). Give each flag an owner and an expiry date. Add the removal task when you add the flag. Fail a test when a flag passes its expiry. Cap the number of live flags. Prefer a vendor-neutral SDK (OpenFeature) when the flag service may change. *Violation:* toggle debt (`evolution-migration` anti-patterns); a flag nobody owns.
- **DEL-PROGRESSIVE — Progressive delivery**: release to growing audiences (internal users, a canary cohort, a region, everyone) with automated analysis against SLOs at each step and automatic rollback on regression (Argo Rollouts, Flagger, a flag platform, or store staged rollouts for mobile). *Violation:* a 100% rollout with nobody watching the metrics.
- **DEL-ROLLBACK — Rehearsed, fast rollback or roll forward**: every deploy has a rollback trigger as a metric and an action that is tested. Keep the previous artifact ready. Data changes stay backward compatible for one release (DEL-MIGRATE). *Violation:* a rollback that needs a database restore; "roll back if needed" with no metric.

## 9. Infrastructure as Code and GitOps

Tool choice, state, and drift rules are in `cloud-well-architected/PILLARS.md` section 13. Developer-facing rules:

- **DEL-IAC — Infrastructure as code, reviewed like code**: every environment is created from code in version control. Changes go through a pull request with a plan output in the review. Apply only from the pipeline. *Violation:* console changes; a plan nobody reads.
- **DEL-IMMUTABLE — Immutable infrastructure**: replace servers and containers; never patch them in place. A change is a new image and a new deploy. *Violation:* snowflake servers; configuration drift fixed by hand over SSH.
- **DEL-GITOPS — GitOps (OpenGitOps 1.0.0)**: the desired state is *declarative*, *versioned and immutable* (complete history), *pulled automatically* by software agents, and *continuously reconciled* against the actual state (Argo CD, Flux). *Apply:* for Kubernetes and declarative platforms; the pipeline writes a new image digest to the environment repository, and the agent applies it. *Violation:* `kubectl apply` from a laptop; CI holding cluster-admin credentials to push changes.

## 10. Environments and configuration promotion

- **DEL-ENV — Few, production-like environments**: keep dev/prod parity (`twelve-factor` factor X). Each environment differs only by configuration and scale. *Violation:* a staging environment with a different database engine; a long queue to use the one shared test environment.
- **DEL-PREVIEW — Ephemeral environments per pull request**: where cost allows, create a short-lived environment per pull request from the same IaC, and destroy it on merge. *Violation:* preview environments left running for months.
- **DEL-PROMOTE — Promote artifact and configuration together, by version**: an environment release is a pair: artifact digest plus versioned configuration (`twelve-factor` factor V). Configuration changes follow the same review and pipeline as code. *Violation:* a hand-edited configuration value in production that is not in version control.
- **DEL-CISECRET — Secrets never in CI logs or code**: inject secrets at run time from a secret manager (SEC-SECRET). Use workload identity federation (OIDC from the CI provider to the cloud) instead of long-lived keys. Do not echo secrets or values derived from them; CI masking covers only registered values. Scan commits and logs for secrets. *Violation:* a token in a build log; a cloud access key stored as a CI variable for years.

## 11. Database migrations in the pipeline

- **DEL-MIGRATE — Versioned, backward-compatible migrations**: schema changes are versioned scripts (Flyway, Liquibase, Alembic, Django migrations, golang-migrate, sqlx, EF Core) in the same repository as the code. The pipeline applies them as a release step or one-off job, with a lock, before the code that needs them (`twelve-factor` factor XII). Breaking changes use expand, migrate, contract over several releases (`evolution-migration`). *Violation:* a column rename in one migration; a migration edited after it ran; replicas racing to migrate at startup without a lock.

## 12. Software supply chain

- **DEL-SLSA — SLSA 1.2 levels as the supply chain target**: Build track: L0 no guarantees; L1 provenance exists; L2 hosted build platform that generates and signs provenance; L3 hardened builds (isolated runs, signing secrets out of reach of build steps). Source track: L1 version controlled; L2 history and provenance; L3 continuous technical controls on named branches; L4 two-party review. *Apply:* record the target level per artifact; most teams reach Build L2 with a hosted CI that emits signed provenance. *Violation:* release artifacts built on a developer laptop.
| Context | Build target | Source target |
| --- | --- | --- |
| Internal tool, low risk | L1 | L1 |
| Production service | L2 | L2, plus DEL-PROTECT |
| Published library, regulated system, or customer-installed software | L3 | L3 or L4 (two-party review) |

- **DEL-SBOM — Software bill of materials per release**: generate an SBOM for each released artifact in SPDX (3.0.1 current; ISO/IEC 5962:2021 covers 2.2.1) or CycloneDX (1.7; ECMA-424). Store it with the artifact. *Violation:* nobody can answer "do we ship the vulnerable version?" within an hour.

| Format | Steward | Strength | Choose when |
| --- | --- | --- | --- |
| SPDX | Linux Foundation | License compliance; ISO standard | Legal or procurement asks for SPDX; open-source distribution |
| CycloneDX | OWASP; Ecma (ECMA-424) | Security use cases (vulnerabilities, VEX, services) | Security tooling consumes the SBOM; the customer or regulator asks for CycloneDX |
- **DEL-SIGNART — Signed artifacts and provenance**: sign images and packages, and verify the signature before deploy. Sigstore: `cosign` signs; Fulcio issues short-lived certificates bound to an OIDC identity (keyless signing); Rekor records signatures in a public transparency log. *Violation:* the cluster runs any image from any registry.
- **DEL-LOCK — Lockfiles and pinned toolchains**: commit lockfiles (`package-lock.json`, `pnpm-lock.yaml`, `Cargo.lock` for binaries, `go.sum`, `uv.lock` or `poetry.lock`, Gradle lockfiles or a version catalog). Install from the lockfile in CI (`npm ci`). Pin the build tool through a wrapper. Pin third-party CI actions to a full commit SHA. *Violation:* floating `^` ranges resolved fresh in CI; an action referenced by a mutable tag.
- **DEL-DEPBOT — Automated dependency updates**: a bot (Dependabot, Renovate) opens small, grouped update pull requests on a schedule; the pipeline tests them; security updates merge first. *Violation:* dependencies untouched for years, then one big risky upgrade.
- **DEL-SSDF — Map to NIST SSDF**: in regulated or government work, map pipeline controls to NIST SP 800-218 (SSDF 1.1, final; version 1.2 is SP 800-218 Rev. 1, a draft since 2025-12). Detail in `cybersecurity` and `regulatory-compliance`. *Violation:* an attestation claim with no pipeline evidence behind it.

## 13. Observability for developers

Signal model, SLO dashboards, and sampling are in `cloud-well-architected/PILLARS.md` section 12. Developer-facing rules (ARC-OBS):

- **DEL-LOG — Structured logs**: one JSON event per line to stdout, with a stable message, typed fields, timestamp, severity, service, version, and trace and span ids. No secrets or personal data (SEC-PRIV). *Violation:* string-concatenated messages; a log line with a token or an email address.

```json
{"timestamp":"2026-12-14T10:15:02.120Z","severity":"WARN","service":"orders","service.version":"1.8.2+3f9c2ab","trace_id":"4bf92f3577b34da6a3ce929d0e0e4736","span_id":"00f067aa0ba902b7","event":"payment.retry","order_id":"o-7781","attempt":2,"message":"payment provider timeout, retrying"}
```
- **DEL-LEVELS — Log levels with meaning**: `ERROR` needs action; `WARN` is unexpected but handled; `INFO` is a business or lifecycle event; `DEBUG` and `TRACE` are off in production by default. *Violation:* `ERROR` for expected validation failures; `INFO` inside a hot loop.
- **DEL-OTEL — OpenTelemetry for traces, metrics, and logs**: instrument with OpenTelemetry SDKs and semantic conventions; export through the Collector. Traces and logs are stable in the specification; metrics have a stable API and protocol; profiles are in development. *Violation:* a vendor agent API called directly from domain code.
- **DEL-CORR — Correlation across boundaries**: propagate W3C Trace Context (`traceparent`) over HTTP and messaging; put the trace id in every log line and error response. *Violation:* a request that cannot be followed from the edge to the database.
- **DEL-SIGNALS — RED, USE, and golden signals**: per endpoint, emit rate, errors, and duration (RED, Wilkie). Per resource, utilization, saturation, and errors (USE, Gregg). Per service, the four golden signals: latency, traffic, errors, saturation (Google SRE). Keep metric labels low-cardinality. *Violation:* a user id as a metric label; no latency histogram.

## 14. SRE practices for teams

- **DEL-SLO — SLOs and error budgets drive release decisions**: definitions and burn-rate alerts are in `cloud-well-architected/PILLARS.md` section 8. *Apply:* when the budget is spent, the error budget policy slows feature releases. *Violation:* releases continue while the budget is spent.
- **DEL-ONCALL — Sustainable on-call**: the team that builds the service runs it. A named rotation, a secondary, handover notes, and pages only for user-facing symptoms. *Violation:* one person always on call; pages for CPU spikes that need no action.
- **DEL-RUNBOOK — A runbook per alert**: each paging alert links a runbook: what it means, how to check, how to mitigate, who to escalate to. *Violation:* an alert with no runbook link; a runbook not touched in a year.
- **DEL-POSTMORTEM — Blameless postmortems**: write one for every incident above an agreed severity: timeline, impact, contributing causes, and tracked actions with owners (COL-BLAMELESS). *Violation:* "human error" as the root cause; actions with no owner.

```markdown
# Runbook: <alert name>
Meaning: <what the user sees; which SLO burns>
Dashboards: <links>
Check: 1. <first diagnostic step> 2. <next>
Mitigate: <rollback command | flag to turn off | scale step>
Escalate: <team, rotation, when>
Last tested: <date>

# Postmortem: <incident id> — <title>
Summary | Impact (users, duration, error budget spent) | Timeline (UTC)
Detection (how, how fast) | Contributing causes (no names) | What went well
Actions: <action> — owner <team> — due <date> — ticket <id>
```
- **DEL-TOIL — Reduce toil**: toil is manual, repetitive, automatable, tactical work with no enduring value that grows with the service. Measure it; Google SRE aims to keep it below 50% of each engineer's time. Automate the biggest item each cycle. *Violation:* a weekly manual task that nobody plans to automate.

## 15. Documentation

- **DEL-DIATAXIS — Diátaxis**: separate four kinds of documentation: tutorials (learning), how-to guides (a task), reference (information), explanation (understanding). *Violation:* one long page that mixes a tutorial, an API reference, and design rationale.

| Kind | Reader need | Example in a service repository |
| --- | --- | --- |
| Tutorial | Learn by doing | "Run the service locally and place a first order" |
| How-to guide | Do a task | "Add a migration", "Rotate the database credential" |
| Reference | Look up a fact | OpenAPI contract, configuration keys, metrics list |
| Explanation | Understand why | Architecture overview, ADRs, delivery model |

- **DEL-README — README essentials**: purpose in one paragraph, how to build, test, and run locally in a few commands, configuration, how to deploy, owners and support channel, links to architecture and runbooks. *Violation:* a new developer needs a meeting to run the tests.

```markdown
# <service>
<one paragraph: what it does, for whom>
## Run locally    <prerequisites; 1-3 commands>
## Test           <command>
## Configure      <link to configuration reference>
## Deploy         <pipeline link; release model>
## Operate        <dashboards, runbooks, on-call rotation>
## Owners         <team, channel>
## Architecture   <link to architecture package and ADRs>
```
- **DEL-DOCSCODE — Docs as code**: documentation lives in the repository, changes in the same pull request as the behavior, and the pipeline checks links and builds it. *Violation:* a wiki page that describes last year's API.
- **DEL-ADR — Decisions as ADRs**: record significant decisions as ADRs per `.agents/skills/architecture-documentation/` (ARC-REV). *Violation:* the reason for a pipeline or branching choice lives only in chat.

## 16. Inner source and platform engineering

- **DEL-INNERSOURCE — Inner source**: other teams can propose changes to a repository through pull requests, with a `CONTRIBUTING.md`, code owners, and trusted committers who review. *Violation:* teams fork internal libraries because upstream accepts no contributions.
- **DEL-PLATFORM — Platform and golden paths**: a platform team offers an internal developer platform as a product: self-service templates for a new service, pipeline, observability, and deployment (a golden path). Teams can leave the path with a reason. *Apply:* only when several teams repeat the same delivery work (`enterprise-sociotechnical`, Team Topologies). *Violation:* a mandatory platform with no users' input; every team builds its own pipeline from scratch.

## Tensions and resolutions

| Tension | Resolution |
| --- | --- |
| DEL-TBD vs unfinished features | Merge dark behind DEL-FLAGS or branch by abstraction; never keep the work on a long branch. |
| DEL-CDEPLOY vs regulation | Automate the control instead of adding a manual gate: two-party review (SLSA Source L4), pipeline evidence, signed artifacts (DEL-APPROVAL). |
| DEL-PRSIZE vs a large refactoring | Split into a sequence of green steps (COL-SEPARATE, expand and contract); stack the pull requests. |
| DEL-FLAGS vs code simplicity | Every flag has an expiry and a removal task; cap the live count. |
| DEL-REVIEWFAST vs focus time | Review at natural breaks; send a short reply with a time when busy. |
| DEL-RELBRANCH vs DEL-TBD | Cut release branches only where distribution forces them (stores, installed versions); fix on trunk first. |
| DEL-DEPBOT vs stability | Group minor and patch updates; let the pipeline decide; pin majors and upgrade them as planned work. |
