---
name: twelve-factor
description: The Twelve-Factor App (Wiggins, Heroku, 12factor.net) with stable IDs TF-01 to TF-12, plus the three additions of Kevin Hoffman's Beyond the Twelve-Factor App (TF-API, TF-TELEMETRY, TF-AUTH) that make the 15-factor view, mapped to JVM (Spring Boot, Kotlin, Java), Node and React, Python, Go, and Rust, with a review checklist and a guidelines.md format. Use when designing, reviewing, or writing guidelines for any deployable service or frontend, or when code touches configuration, dependencies, logging, startup, shutdown, background jobs, or deployment files.
disable-model-invocation: true
---

# Twelve-Factor App

## Sources and status

- **Original**: Adam Wiggins and Heroku, 12factor.net, 2011. Twelve factors for apps that deploy cleanly and scale out. The site still serves the original text. Cite TF-01 to TF-12 from it.
- **Open source**: Heroku opened the manifesto under CC-BY-4.0 in November 2024 (github.com/twelve-factor/twelve-factor). The community rewrites it in the `next` branch. The maintainers say the count stays at twelve and the scope stays the same. Open proposals include workload identity, config from mounted volumes (TF-03), and logs widened to telemetry (TF-11). On 2026-12-14 the rewrite is not published on 12factor.net. Treat the proposals as direction, not as canon.
- **15-factor view**: Kevin Hoffman, *Beyond the Twelve-Factor App*, O'Reilly, 2016. It reorders and renames the twelve factors and adds API first, telemetry, and authentication and authorization.

## The twelve factors

Each entry: **ID — name** (original summary). *Rule:* what the developer does. *Violation:* the signal a reviewer cites. Roman numerals match 12factor.net.

- **TF-01 — I. Codebase** (one codebase tracked in revision control, many deploys). *Rule:* one repository or one module per deployable; every environment runs a build of that codebase; shared code becomes a versioned dependency. *Violation:* a branch per environment; two deployables built from copied code.
- **TF-02 — II. Dependencies** (explicitly declare and isolate dependencies). *Rule:* declare every dependency in the manifest, commit the lockfile, pin the build tool, and install in isolation. *Violation:* a build that needs a globally installed tool or library; an unpinned version range with no lockfile.
- **TF-03 — III. Config** (store config in the environment). *Rule:* everything that varies between deploys (hosts, credentials, feature switches per environment) comes from the environment or a secret manager; code holds defaults only. *Violation:* a hard-coded host, port, or credential; `if (env == "prod")`; a config file per environment baked into the artifact.
- **TF-04 — IV. Backing services** (treat backing services as attached resources). *Rule:* reach databases, queues, caches, mail, and third-party APIs by a URL and credentials in config; local and third-party services are equal. *Violation:* a code change to swap a database host or a provider.
- **TF-05 — V. Build, release, run** (strictly separate build and run stages). *Rule:* build one immutable artifact; a release is that artifact plus config, with a unique id; run never changes code. *Violation:* a rebuild per environment; a patch applied on a running server; a release you cannot roll back by id.
- **TF-06 — VI. Processes** (execute the app as one or more stateless processes). *Rule:* processes share nothing; state lives in backing services. *Violation:* in-memory sessions, sticky sessions, or local files used as the source of truth.
- **TF-07 — VII. Port binding** (export services via port binding). *Rule:* the app is self-contained and binds the port it gets from config. *Violation:* an app that needs an external servlet container or web server injected at runtime; a hard-coded port.
- **TF-08 — VIII. Concurrency** (scale out via the process model). *Rule:* scale by adding processes per process type (web, worker, scheduler); let the platform manage them. *Violation:* one process doing web and background work that cannot scale apart; a self-daemonizing process.
- **TF-09 — IX. Disposability** (maximize robustness with fast startup and graceful shutdown). *Rule:* start in seconds; on `SIGTERM` stop taking work, finish or return in-flight work, and exit; make jobs idempotent so a sudden death is safe. *Violation:* a shutdown that drops in-flight requests or messages; a consumer that acknowledges before it works.
- **TF-10 — X. Dev/prod parity** (keep development, staging, and production as similar as possible). *Rule:* same backing service types and versions, same artifact, short time from commit to production. *Violation:* SQLite or an in-memory database locally and PostgreSQL in production; a staging stack that differs in engine or version.
- **TF-11 — XI. Logs** (treat logs as event streams). *Rule:* write one structured event per line to stdout; the platform routes and stores it. *Violation:* the app writes, rotates, or ships its own log files; secrets or personal data in a log line.
- **TF-12 — XII. Admin processes** (run admin and management tasks as one-off processes). *Rule:* run migrations and one-off tasks from the same release, code, and config, as separate processes or release steps. *Violation:* a manual SQL change in production; an HTTP endpoint that changes the schema; a migration that races between replicas without a lock.

## Beyond the Twelve-Factor App (15 factors)

Hoffman's order and names, mapped to the IDs above:

| # | Hoffman factor | ID |
| --- | --- | --- |
| 1 | One codebase, one application | TF-01 |
| 2 | API first | TF-API |
| 3 | Dependency management | TF-02 |
| 4 | Design, build, release, and run | TF-05 |
| 5 | Configuration, credentials, and code | TF-03 |
| 6 | Logs | TF-11 |
| 7 | Disposability | TF-09 |
| 8 | Backing services | TF-04 |
| 9 | Environment parity | TF-10 |
| 10 | Administrative processes | TF-12 |
| 11 | Port binding | TF-07 |
| 12 | Stateless processes | TF-06 |
| 13 | Concurrency | TF-08 |
| 14 | Telemetry | TF-TELEMETRY |
| 15 | Authentication and authorization | TF-AUTH |

The renames sharpen the rule: one codebase holds one application (TF-01), design comes before build (TF-05), and credentials are config, never code (TF-03).

- **TF-API — API first**. *Rule:* design and publish the contract (OpenAPI, AsyncAPI, Protobuf, GraphQL schema) before the implementation, so other teams build against it in parallel; change it additively and version it (`api-design`, ARC-HYRUM). *Violation:* a contract generated after the fact from the implementation; a consumer blocked until the provider ships.
- **TF-TELEMETRY — Telemetry**. *Rule:* emit application metrics (throughput, latency, errors), health (liveness, readiness), and domain events, not only logs; propagate trace context across calls (OpenTelemetry). *Violation:* a service you can watch only by reading logs; no readiness signal, so traffic reaches a process that is not ready.
- **TF-AUTH — Authentication and authorization**. *Rule:* every endpoint authenticates the caller and authorizes the action, service to service included; TLS on every hop; credentials from a secret manager and rotated (`cybersecurity`, `security-architecture`, SEC-LP). *Violation:* an internal endpoint with no authentication because "it is behind the gateway"; a shared static API key.

## Stack mapping

TF-01, TF-04, TF-06, and TF-08 do not change by stack. The others:

| ID | JVM (Spring Boot, Kotlin, Java) | Node and React | Python | Go | Rust |
| --- | --- | --- | --- | --- | --- |
| TF-02 | Gradle version catalog and lockfiles, or Maven; `gradlew`/`mvnw` pin the tool | Lockfile committed; `npm ci` or `pnpm install --frozen-lockfile` | `pyproject.toml` plus a lockfile (`uv.lock`, `poetry.lock`); virtual environment; `uv sync --locked` | `go.mod` and `go.sum`; `go mod verify` | `Cargo.lock` committed for binaries; `cargo build --locked` |
| TF-03 | `application.yml` defaults; environment overrides bound to `@ConfigurationProperties` | `process.env` validated once at startup. React: `VITE_`/`NEXT_PUBLIC_` values are baked into the bundle and are public; for build once, deploy many, load runtime config from an endpoint or an injected `config.js` | `pydantic-settings` or one settings module reading `os.environ` | Typed config struct filled from `os.LookupEnv` at startup | Typed config struct from `std::env` or `envy`/`config` crates |
| TF-05 | One jar or OCI image, tagged by digest | One image or one static bundle per commit | One wheel or image | One static binary or image | One release binary or image |
| TF-07 | Embedded Tomcat, Jetty, or Netty on `server.port` | `server.listen(process.env.PORT)`; static SPA served by a CDN (record TF-07 as not applicable) | Uvicorn, Gunicorn, or Hypercorn binds the port | `net/http` `Server.ListenAndServe` | axum or actix-web on a `TcpListener` |
| TF-09 | `server.shutdown=graceful`; CDS, AOT, or native image for startup | `SIGTERM` handler calls `server.close()`; SSR replicas drain | Server graceful timeout; workers finish the current task | `signal.NotifyContext` plus `Server.Shutdown(ctx)` | `tokio::signal` plus `with_graceful_shutdown` |
| TF-10 | Testcontainers or Docker Compose, same engine and version | Same; same build in every environment, mocks only in tests | Same; no SQLite stand-in for PostgreSQL | Same | Same |
| TF-11 | JSON to stdout (Spring Boot structured logging, Logback or Log4j2 encoder) | `pino` to stdout; browser errors to a reporting service | `logging` with a JSON formatter, or `structlog` | `log/slog` with `JSONHandler` | `tracing` with a JSON `tracing-subscriber` |
| TF-12 | Flyway or Liquibase as a release step or job | Prisma Migrate, Knex, or the ORM's migrator as a job | Alembic or `manage.py migrate` as a job | `golang-migrate` or `goose` as a job | `sqlx migrate` or `refinery` as a job |

## Checklist

The architect lists the factors a change touches in the `Twelve-factor` line of the decision. The implementer and the reviewer reject:

- a hard-coded host, port, credential, or environment name (TF-03, TF-07);
- a secret in the repository, the image, the bundle, or a log line (TF-03, TF-11, TF-AUTH);
- a dependency that is not declared, or a build that needs a tool not pinned by the wrapper or lockfile (TF-02);
- state that only lives in one process's memory or disk (TF-06);
- a log file written by the app instead of stdout (TF-11);
- a schema change run from application startup in a way that races between replicas, unless the migration tool locks (TF-12);
- an environment-specific code path (`if (env == "prod")`) instead of configuration (TF-03);
- a shutdown that drops in-flight work (TF-09);
- a rebuild per environment (TF-05);
- a published contract changed without a version (TF-API);
- a service without metrics, health, and trace context (TF-TELEMETRY);
- an endpoint without authentication and authorization (TF-AUTH).

## Use in guidelines.md

In the `Twelve-factor` section of `guidelines.md`, the architect:

1. Lists every deployable (service, worker, frontend, job) from the container view.
2. Per deployable, names each factor that applies and writes the concrete rule for this project: the tool, the file, the variable, or the command. Not a restatement of the factor.
3. Marks a factor `n/a` only with the reason (for example TF-07 for a static SPA on a CDN).
4. Uses a `Deployable` column, or one table per deployable, inside the template's `Factor | Rule for this project` table.

Example:

| Deployable | Factor | Rule for this project |
| --- | --- | --- |
| `orders-api` (Spring Boot, Kotlin) | TF-03 | Config only from environment variables, bound in one `@ConfigurationProperties` class; secrets from the vault. |
| `orders-api` | TF-12 | Flyway runs as a Kubernetes Job before rollout; the app never migrates on startup. |
| `billing-worker` (Go) | TF-09 | On `SIGTERM`, stop polling, finish the current message, commit, exit within 30 s. |
| `web` (React) | TF-03 | Runtime config from `/config.json`; no `VITE_` variable holds an environment value. |
| `web` | TF-07 | n/a: static bundle served by the CDN. |

## Sources

- 12factor.net, Adam Wiggins, Heroku, 2011.
- github.com/twelve-factor/twelve-factor, open source under CC-BY-4.0 since November 2024; `next` branch and `UPDATE_FAQ.md`.
- Kevin Hoffman, *Beyond the Twelve-Factor App: Exploring the DNA of Highly Scalable, Resilient Cloud Applications*, O'Reilly, 2016.
