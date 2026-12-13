---
name: twelve-factor
description: The Twelve-Factor App methodology, plus the widely used extensions (API first, telemetry, security), mapped to Spring Boot (Kotlin and Java) and React builds, with a checklist for design and review. Use in the architecture gate for any deployable service or frontend, and when an implementer touches configuration, dependencies, logging, startup, shutdown, background jobs, or deployment files.
disable-model-invocation: true
---

# Twelve-Factor App

The methodology Heroku published in 2011 for apps that deploy cleanly and scale out. It went open source in November 2024 and is being modernized by the community at github.com/twelve-factor/twelve-factor. The twelve factors below are still the canonical list.

## The factors

| # | Factor | Rule | Spring Boot (Kotlin, Java) | React |
| --- | --- | --- | --- | --- |
| I | Codebase | One codebase in version control, many deploys | One repo or one module per deployable; environments differ by config, not by branch | One build artifact promoted through environments |
| II | Dependencies | Declare and isolate every dependency | Gradle or Maven with lockfiles or the version catalog; no system-wide jars; a wrapper (`gradlew`, `mvnw`) pins the build tool | `package.json` plus the lockfile; `npm ci` in CI |
| III | Config | Config that varies by deploy lives in the environment | `application.yml` holds defaults only; overrides from environment variables or a config server; secrets from a secret manager | Build-time `VITE_`/`NEXT_PUBLIC_` variables are baked into the bundle; for build-once-deploy-many, load runtime config from an endpoint or an injected `config.js`. Never put secrets in the bundle |
| IV | Backing services | Databases, queues, caches, and APIs are attached resources addressed by URL or credentials in config | Swap Postgres, Kafka, or Redis by changing config only | API base URL from runtime config |
| V | Build, release, run | Separate build (artifact), release (artifact + config), and run | Build the jar or image once; tag it immutably; no code changes at runtime | Build once; release by pairing the static bundle with environment config |
| VI | Processes | Run as stateless, share-nothing processes | No in-memory sessions or local files as the source of truth; state in backing services | No server state in the SPA host; sessions in tokens or the backend |
| VII | Port binding | The app exports HTTP by binding a port itself | Embedded Tomcat, Jetty, or Netty on `server.port` from config | Static hosting or a Node server binding `PORT` |
| VIII | Concurrency | Scale out with more processes, by process type | Web and worker as separate process types or deployments; horizontal scaling over bigger machines | Scale the CDN or SSR replicas |
| IX | Disposability | Start fast, shut down gracefully, survive sudden death | `server.shutdown=graceful`, idempotent jobs, consumers that commit after work; consider CDS, AOT, or native images for startup | SSR servers drain on `SIGTERM` |
| X | Dev/prod parity | Keep environments as similar as possible | Same database engine locally (Testcontainers, Docker Compose), same image everywhere | Same build in every environment; mocks only in tests |
| XI | Logs | Logs are event streams on stdout | Structured JSON to stdout (Logback or Log4j2 encoder); no log files or rotation in the app; correlation ids | Client errors to a reporting service, never to the console in production |
| XII | Admin processes | One-off admin tasks run as separate processes with the same code and config | Flyway or Liquibase migrations as a release step or a one-off job; no admin endpoints doing schema changes | Build scripts and migrations live in the repo |

## Extensions

The original list predates containers and orchestrators. These additions, popularized by *Beyond the Twelve-Factor App* (Kevin Hoffman), are common practice and apply here:

- **API first**: publish the contract (OpenAPI, AsyncAPI, Protobuf) before the implementation; version additively.
- **Telemetry**: metrics, traces, and health endpoints, not only logs (Micrometer, OpenTelemetry, Actuator `liveness` and `readiness`).
- **Security**: authentication and authorization on every service, TLS everywhere, secrets never in config files or images. Hand the detail to the `cybersecurity` skill.

## Checklist

The architect lists the factors a change touches in the `Twelve-factor` line of the decision. The implementer and the reviewer reject:

- a hard-coded host, port, credential, or environment name;
- a secret in the repository, the image, the bundle, or a log line;
- a dependency that is not declared, or a build that needs a tool not pinned by the wrapper or lockfile;
- state that only lives in one process's memory or disk;
- a log file written by the app instead of stdout;
- a schema change run from application startup in a way that races between replicas, unless the migration tool locks;
- an environment-specific code path (`if (env == "prod")`) instead of configuration;
- a shutdown that drops in-flight work.

## Sources

12factor.net (Adam Wiggins, Heroku, 2011), the open-source Twelve-Factor project (github.com/twelve-factor/twelve-factor, since November 2024), *Beyond the Twelve-Factor App* (Kevin Hoffman, O'Reilly, 2016).
