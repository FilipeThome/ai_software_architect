---
name: ml-systems
description: Deep guidance for systems that train and serve machine-learning models - the lifecycle as a pipeline, MLOps maturity levels, continuous training, feature stores with point-in-time correct joins, training-serving skew, experiment tracking and the model registry, serving modes (batch, online, streaming and nearline, on-device), rollout patterns (shadow, canary, A/B test, interleaving, bandits, champion and challenger), two-stage retrieval and ranking, embeddings with approximate nearest-neighbor indexes, drift and skew monitoring, feedback loops, human review, heuristic fallbacks, model cards, accelerator capacity, platform team shape, and the technical-debt anti-patterns of ML systems. Use when requirements contain a prediction, score, ranking, recommendation, forecast, fraud or anomaly detection, or personalization, or when the architect must choose how a model is trained, served, released, and monitored.
disable-model-invocation: true
---

# Machine-learning systems

A model is code plus data plus parameters. It can fail with no code change, because the world it learned from moved. Most of an ML system is not the model: it is data collection, features, validation, serving, and monitoring. The architecture makes training repeatable, keeps training and serving consistent, and detects when the model stops being right. The one-line patterns are in [CATALOG.md](../architecture-patterns/CATALOG.md). This skill goes deeper.

- [PATTERNS.md](PATTERNS.md): lifecycle and maturity, data and features, training and registry, serving, rollout and experimentation, recommenders and search, monitoring and feedback, governance, capacity and organization, anti-patterns.

Systems built on hosted language models (prompts, retrieval, agents) are in `ai-llm-systems`. Analytical storage, lineage, and data contracts are in `data-architecture`. AI regulation is in `regulatory-compliance`.

## When to use

- A requirement is a prediction, score, ranking, recommendation, forecast, or detection learned from data.
- The rules are too many, too subtle, or change too fast to write by hand, and labeled outcomes exist or can be collected.
- A model already exists as a notebook and must become a product.

## Decision procedure

1. State the decision the prediction drives, the business metric it should move, and the cost of each kind of error. A model with no decision attached is rejected.
2. Set the baseline: a heuristic or the current rule. The first release may ship the heuristic with full logging. The model must beat it in an online experiment.
3. Define the label: where it comes from, how late it arrives, and how it can be wrong. Label delay sets the retraining cadence and the monitoring method.
4. Choose the serving mode from the freshness and latency requirement: batch if predictions can be precomputed, online if the request carries new context, streaming if features must be seconds fresh, on-device for privacy or offline use.
5. Design features for consistency: one definition used for training and serving, point-in-time correct training data, and a store only when features are shared or served online.
6. Choose the maturity target per model: manual, automated training pipeline, or automated pipeline with its own CI/CD. Do not build level 2 for one model that retrains twice a year.
7. Define release: offline validation gates, then shadow, then canary or A/B test on the business metric, with rollback to the previous registered version.
8. Define monitoring: input validation, drift on features and predictions, performance when labels arrive, and the retraining trigger.
9. Define the fallback for a missing feature, a slow model, or a failed model: default values, a cached prediction, or the heuristic.
10. Record governance: data provenance, intended use, evaluation by segment, and who approves a release.

```mermaid
flowchart LR
  S[(Sources and event log)] --> V[Data validation]
  V --> F[Feature pipelines, one definition]
  F --> OFF[(Offline store, point-in-time history)]
  F --> ON[(Online store, low latency)]
  OFF --> T[Training pipeline]
  T --> EV[Evaluation gates]
  EV --> REG[(Model registry)]
  REG -->|shadow, canary, A/B| SRV[Prediction service]
  ON --> SRV
  SRV --> APP[Application decision]
  SRV -.->|logged features and predictions| MON[Monitoring: drift, skew, performance]
  APP -.->|outcomes become labels| S
  MON -.->|trigger| T
```

## Rules

| Rule | Violation signal |
| --- | --- |
| Every model has a heuristic baseline and beats it online | A model shipped on offline accuracy alone |
| Training and serving use the same feature definition | Two implementations of one feature; good offline, poor online |
| Training data is point-in-time correct | Features computed with data from after the label time; leakage |
| Every trained model is reproducible from versioned code, data, and parameters | Nobody can rebuild the model in production |
| Models reach production only through the registry | Files copied to a server by hand |
| A new model runs in shadow or canary before full traffic | A release that changed every prediction at once |
| Inputs are validated and drift is monitored | Silent quality loss after an upstream schema change |
| Serving has a fallback and a latency budget | A slow feature lookup fails the user request |
| Consumers of predictions are declared | An unknown system breaks when the score distribution changes |
| Each model has an owner, an intended use, and evaluation by segment | Unfair or unsafe behavior found by users |

## Trade-offs and when not to use

- Not when a rule or a query meets the requirement. A heuristic is explainable, testable, and has no training pipeline.
- Not without outcome data. No labels and no way to collect them means no supervised model.
- Online serving buys freshness and pays with a latency budget, an online store, and on-call. Batch prediction is simpler when the key space is bounded.
- A feature store pays off with shared features or online serving. For one batch model it is overhead.
- Continuous training fits fast-moving data and prompt labels. With late or noisy labels it automates mistakes.
- Cost: data dependencies that cost more than code dependencies, non-deterministic tests, accelerators, and a second release train for models.

## Anti-patterns

Glue code, pipeline jungles, entanglement, undeclared consumers, hidden feedback loops, label and temporal leakage, training-serving skew, a model with no baseline, notebooks as production, a hand-off wall between research and engineering, an ML platform before the second model. Detail and fixes are in PATTERNS.md.

## Record in the decision

```text
Decision served: <what the prediction changes> — business metric <name, target>; error costs <false positive, false negative>
Baseline: <heuristic or current rule> — result <metric>
Label: <source> — delay <time> — noise <known issues>
Serving: <batch | online | streaming | on-device> — latency budget <p99>, freshness <max age>
Features: <definition location>; training data <point-in-time join | logged at serving>; store <offline, online | none> — <why>
Maturity: <manual | automated training pipeline | pipeline with CI/CD>; retraining <schedule | trigger>
Reproducibility: code <ref>, data <snapshot or version>, parameters and metrics <tracker>, registry <name>
Release: gates <offline metrics, data validation>; rollout <shadow | canary | A/B | interleaving | bandit>; rollback <previous version>
Monitoring: input validation <tool>; drift <features, predictions>; performance <when labels arrive>; alert and trigger <thresholds>
Fallback: <default features | cached prediction | heuristic> on <timeout, missing feature, model failure>
Consumers: <systems that read predictions>
Governance: owner <team>; model card <path>; segments evaluated <list>; regime <see regulatory-compliance | none>
Capacity: training <accelerators, schedule>; serving <instances, autoscaling signal>; cost per 1000 predictions <value>
Rejected: <heuristic only | other serving mode | feature store | continuous training> — <why not now>
```

## Sources

"Rules of Machine Learning" (Martin Zinkevich, developers.google.com); "Hidden Technical Debt in Machine Learning Systems" (Sculley et al., NeurIPS 2015); "MLOps: Continuous delivery and automation pipelines in machine learning" (Google Cloud Architecture Center); "The ML Test Score" (Breck et al., Google); "TFX: A TensorFlow-Based Production-Scale Machine Learning Platform" (KDD 2017); "Data Validation for Machine Learning" (MLSys 2019); "Deep Neural Networks for YouTube Recommendations" (Covington et al.); *Machine Learning Design Patterns* (Lakshmanan, Robinson, Munn); *Designing Machine Learning Systems* (Chip Huyen) and huyenchip.com; "Meet Michelangelo" and "Scaling Michelangelo" (Uber Engineering); "System Architectures for Personalization and Recommendation", "Interleaving in Online Experiments", "Artwork Personalization", and "Open-Sourcing Metaflow" (Netflix Technology Blog); "Introducing FBLearner Flow" and "Faiss" (Meta Engineering); "Introducing Voyager" (Spotify Engineering); "Federated Learning: Collaborative Machine Learning without Centralized Training Data" (Google Research); "From Predictive to Generative: How Michelangelo Accelerates Uber's AI Journey" (Uber Engineering); Chronon (Airbnb, chronon.ai); "Scaling Machine Learning Productivity at LinkedIn"; DoorDash Engineering on its prediction service, feature store, and drift monitoring; "How we built it: Stripe Radar" (stripe.dev); "Machine learning operations v2" (Microsoft, learn.microsoft.com); Machine Learning Lens of the Well-Architected Framework and SageMaker deployment guardrails (AWS); MLflow Model Registry documentation (mlflow.org); "Questioning the Lambda Architecture" (Jay Kreps); "Model Cards for Model Reporting" (Mitchell et al.); "Datasheets for Datasets" (Gebru et al.).
