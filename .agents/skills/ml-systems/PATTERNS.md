# Machine-learning system patterns in depth

Read only the sections the decision needs. Each line: what it is — use when — avoid when. "Published by" names an organization that documents the pattern in its own engineering material.

## Lifecycle and maturity

- **ML pipeline** — ingest, validate, build features, train, evaluate, register, deploy, monitor, as orchestrated and versioned steps — use for any model that will be retrained — avoid for a one-off analysis. Published by Google (TFX), AWS, Meta (FBLearner Flow).
- **MLOps maturity levels** — level 0: manual, notebook-driven, rare releases; level 1: an automated training pipeline with continuous training; level 2: CI/CD for the pipeline itself — choose a target per model; level 2 is not mandatory. Published by Google. Microsoft publishes a comparable five-level model.
- **Continuous training** — retrain on a schedule, on new data, or on a degradation trigger, behind automated data and model validation — use when data moves faster than the release cadence — avoid with late or unreliable labels; the pipeline then retrains on wrong targets.
- **CI/CD for ML** — test and deploy the pipeline code, not only the model artifact; a fast inner loop for experiments and a gated outer loop for release. Published by Google, Microsoft.
- **Production readiness rubric** — a checklist of tests and monitors for data, model, infrastructure, and monitoring, scored before release. Published by Google (the ML Test Score).

## Data and features

- **Feature store** — one feature definition materialized twice: an offline store with history for training and an online store for low-latency serving — use when features are shared across models or served online — avoid for a single batch model. Published by Uber (Michelangelo), LinkedIn, DoorDash, Airbnb.
- **Point-in-time correct join** — each training row receives feature values as they were at the label's timestamp — use for every time-dependent feature — the fix for temporal leakage. Published by Airbnb (Chronon).
- **Log features at serving** — store the feature values the model actually saw and train on those — use for skew-prone features — avoid when a new feature must be backtested now; use a backfill. Published by Google (Rules of ML).
- **Shared transformation** — one piece of code transforms features in training and in serving — use always; two implementations are the main source of skew.
- **Lambda features** — a batch path for long history and a streaming path for fresh values, merged at serving — use when both are needed — avoid when the two paths cannot be generated from one definition.
- **Kappa features** — one streaming path; history is rebuilt by replaying the log — use when the log is retained and one codebase matters — avoid for very large historical backfills. The styles are in [STYLES.md](../architecture-patterns/STYLES.md).
- **Data validation** — schema and statistics checks with anomaly detection before training and at serving — use always; an upstream change is the most common silent failure. Published by Google.
- **Data, code, and model versioning** — every run snapshots its code, data reference, and parameters. Published by Netflix (Metaflow).
- **Embeddings as shared features** — learned vectors for users, items, or text, versioned and reused across models — a new embedding version invalidates every index and model built on the old one.

Analytical storage, lineage, and data contracts are in [REFERENCE.md](../data-architecture/REFERENCE.md).

## Training and registry

- **Experiment tracking** — parameters, metrics, and artifacts recorded per run — use from the first experiment.
- **Model registry** — versioned artifacts with lineage, stage, and aliases — use with more than one model or environment; serving loads by alias, so promotion and rollback are an alias change.
- **Reusable pipeline components** — containerized steps with typed inputs and outputs shared across teams. Published by Meta, Google.
- **Offline evaluation gate** — a candidate must beat the current model on a held-out set, overall and per segment, before registration.
- **Checkpointing** — long training jobs save state so preemption does not lose the run; this also allows cheaper preemptible capacity.

## Serving

| Mode | What it is | Use when | Avoid when |
| --- | --- | --- | --- |
| Batch prediction | Precompute and store predictions | Latency-insensitive use, bounded key space | The request carries context that changes the answer |
| Online, model as a service | A stateless prediction service behind an API | Many models, independent scaling, fresh context | The network hop breaks a tight latency budget |
| Online, embedded model | The model runs inside the calling service | Very tight latency, small model | Models change more often than the service releases |
| Streaming and nearline | Events trigger computation; results are cached for later requests | Features or predictions must be seconds fresh | The added pipeline is not worth the freshness |
| On-device | Inference on the phone, browser, or edge node | Privacy, offline use, or network latency | Large models or fast iteration |

- **Offline, nearline, online tiers** — three complementary computation tiers: heavy offline jobs, event-driven nearline updates, and cheap online requests. Published by Netflix.
- **Central prediction service** — one service hosts many models with shared feature lookup, logging, and shadowing. Published by DoorDash, Uber.
- **Fallback and defaults** — default feature values on a store miss, a cached or precomputed result on a timeout, and the heuristic when the model fails — always for user-facing paths.
- **Batching and caching at inference** — group requests for the accelerator; cache predictions for repeated inputs — measure tail latency, not only throughput.
- **Federated learning** — training on devices with only updates sent to the server — for data that must not leave the device. Published by Google.

## Rollout and experimentation

- **Shadow** — the candidate scores live traffic and only logs — use to check latency, errors, and prediction distribution — avoid as proof of benefit when the outcome depends on the action taken.
- **Canary and blue-green** — staged traffic shift with alarms and automatic rollback. Deployment mechanics are in `delivery-practices`.
- **A/B test** — a randomized split measured on the business metric — the only test of benefit; needs enough traffic and a fixed duration.
- **Interleaving** — two rankers contribute to one result list and user choices show the preference — use to prune ranking candidates quickly before an A/B test. Published by Netflix.
- **Multi-armed and contextual bandits** — traffic moves toward better variants while still exploring — use with many variants and fast feedback — avoid with delayed rewards. Published by Netflix.
- **Champion and challenger** — the registry alias names the current winner; challengers run in shadow or on a small split.
- **Holdout group** — a small share of users never receives the model, to measure long-term effect.

## Recommenders and search

- **Two-stage retrieval and ranking** — a cheap candidate generator selects hundreds from millions, then a feature-rich ranker orders them — use when the corpus is too large to score in full — avoid for a small catalog. Published by Google (YouTube).
- **Multi-stage funnel** — retrieval, filtering, ranking, then re-ranking for diversity and business rules.
- **Approximate nearest-neighbor index** — retrieval over embeddings with a recall and latency trade-off — the index is rebuilt when the embedding model changes. Published by Meta (Faiss), Spotify (Voyager).
- **Exploration** — a share of traffic shows items the model would not choose, so new items collect feedback.

## Monitoring and feedback

- **Drift monitoring** — compare the distribution of inputs and predictions with a reference: covariate shift, label shift, and concept drift — when labels are late, watch features and predictions.
- **Training-serving skew monitoring** — compare feature distributions and performance between training data and serving logs. Published by Google.
- **Continued evaluation** — score logged predictions against labels as they arrive; a drop triggers retraining or rollback.
- **Feedback loop control** — a model shapes the data it later learns from; log what was shown, keep exploration, and use holdouts.
- **Human in the loop** — low-confidence predictions and a random sample go to reviewers; their labels return to training.
- **Operational metrics** — latency, error rate, feature freshness, and fallback rate on the same dashboards as any service; see `cloud-well-architected`.

## Governance

- **Model card** — intended use, training data, evaluation overall and per segment, limits, and owner.
- **Datasheet for a dataset** — motivation, composition, collection, and permitted uses.
- **Approval gate** — a named role approves promotion for models with legal or safety impact.
- **Lineage** — from a prediction back to the model version, the training data, and the code.

Legal duties for automated decisions and high-risk AI are in `regulatory-compliance`.

## Capacity and organization

- **Pooled accelerators** — teams share one pool with quotas and borrow idle capacity; training elasticity follows availability. Published by Uber.
- **Separate training and serving capacity** — training is bursty and can be preempted; serving needs headroom and a latency target.
- **Cost per prediction** — the unit metric for serving; cost per training run for training.
- **Central ML platform, models owned by product teams** — the platform team provides pipelines, feature store, registry, and serving; each product team owns its models end to end — build the platform after the second or third model shows the shared need. Published by Uber, DoorDash, LinkedIn. Team shapes are in `enterprise-sociotechnical`.

## Anti-patterns

The first five rows and the last are from "Hidden Technical Debt in Machine Learning Systems". The others are recurring findings in the sources of this skill.

| Anti-pattern | Signal | Fix |
| --- | --- | --- |
| Glue code | Most of the system adapts data to and from a general-purpose package | Wrap the package behind an owned interface |
| Pipeline jungle | Data preparation grown by accretion of joins and scrapes | Design the feature pipeline as a whole; delete dead paths |
| Entanglement | Changing one feature changes every weight (changing anything changes everything) | Isolate models; monitor prediction changes per release |
| Undeclared consumers | Unknown systems read the score | Access control and a declared consumer list |
| Hidden feedback loop | The model's output changes its future training data | Log exposure, explore, keep a holdout |
| Label or temporal leakage | Offline metrics far above online results | Point-in-time joins; split by time |
| Training-serving skew | Two implementations of a feature | One definition, or log at serving |
| No baseline | Nobody knows whether the model helps | Ship the heuristic first; A/B test |
| Notebook as production | A scheduled notebook with no tests or versions | A pipeline with versioned steps |
| Research and engineering wall | Models are rewritten by another team before release | One team owns the model through production |
| Platform before the second model | A feature store and registry serving one model | Build shared parts when the second use appears |
| Dead experimental paths | Old flags and branches in serving code | Remove them on a schedule |
