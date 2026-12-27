# 0008: Offline pipeline with a versioned package

**Status:** accepted on December 27, 2026

## Context
Training needs Python, a lot of data and sometimes a GPU. Using the AI needs only a few megabytes and a browser. These are very different needs.

## Decision
Separate the two sides. The pipeline produces a numbered package (v1, v2...) and the website only reads it. A package is published only if it beats the previous one in evaluation.

## Why
- The website and the AI evolve independently.
- Versions can be compared and rolled back.
- Every result can be tied to an exact version.
- Slow steps do not have to be repeated when only the last ones change.

## Alternatives

| Alternative | Why not |
|---|---|
| Learning live from each rating | A batch of bad ratings would worsen the model without anyone noticing |
| Microservices | One person and one flow: complexity with no gain |
| Orchestration tool (Airflow and similar) | Made for many scheduled flows; scripts run in sequence are enough here |

## Consequences
- Improvements are not immediate: they need new training, measurement and publishing.
- The package format is a contract. Changing it affects both sides.

## When to revisit
If the content needs frequent updates.
