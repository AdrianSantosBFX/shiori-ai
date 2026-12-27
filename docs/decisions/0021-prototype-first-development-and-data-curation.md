# 0021: Prototype-first development and data curation

**Status:** accepted on December 27, 2026. Amends [0019](0019-build-in-steps.md) by defining experimental milestones within step 1, without changing its subject or completion criteria.

## Context

The first step covers the unification of Japan (1467-1615). It originally called for a manually reviewed starting catalog of 150 to 300 articles. Reviewing the entire catalog before the pipeline and search work would delay learning which kinds of data problems actually affect answers.

The first technical goal is to make the system work end to end. After that, observed failures can guide article selection, catalog improvements and model experiments.

## Decision

- Start with a provisional catalog targeting **150 full English Wikipedia articles** relevant to step 1. This is a planning target, not measured coverage or a guarantee of quality. The catalog may grow as evidence supports it.
- Apply the existing subject boundaries, remove duplicates and preserve article identity, links and source revision information during collection. Provisional selection is not the same as completed human review.
- Build and validate the technical path from collection to a real passage displayed in the browser before undertaking exhaustive curation. This still uses the approved architecture, including hybrid search and a ranker that is introduced when sufficient ratings are available.
- The provisional catalog is the answer collection, not the training corpus of Network 1. Its broader training text source and sample size remain open questions.
- After the prototype works, use development and validation questions to identify errors. Improve the catalog, human ratings, search and ranking in response to those errors. Record the changes, measured results and limitations of each experiment.
- Keep the final test questions fixed and isolated from all training, tuning, article selection and prototype experiments. Use them only for the final evaluation as defined in [0010](0010-fixed-test-and-baselines.md).
- Complete human review of the article list before finishing step 1. The stable version must meet all Must requirements, retain the source and fidelity guarantees, and be evaluated against both baselines. Publish the measured scoreboard even if Shiori loses to a baseline.

The planned milestones, not claims of completed work or commitments to publish unapproved packages, are:

| Milestone | Focus |
|---|---|
| v0.1 | Working experimental prototype with a provisional catalog of around 150 articles |
| v0.2 | First systematic catalog curation and correction of observed retrieval errors |
| v0.3 | Human ratings and ranking improvements, retaining Network 2 only if it improves the measured validation results |
| v1.0 | Reviewed catalog, all Must requirements, final evaluation and first stable version |

The order of improvements after the first prototype is guided by measured errors, not by a fixed list of additional features. These milestones are parts of step 1, not new historical subjects. Experimental milestones do not bypass the existing package approval and release rules in [0008](0008-offline-pipeline-and-package.md) and [0020](0020-branching-and-release-strategy.md).

## Why

- A smaller provisional catalog lets the author build and debug the entire system before spending time on exhaustive review.
- Observing real retrieval failures makes it possible to distinguish missing content, preprocessing errors, weak retrieval and ranking errors.
- Curation becomes an evidence-driven improvement process rather than an arbitrary attempt to increase the number of articles.
- Keeping the final test separate preserves a meaningful evaluation of the stable system.

## Alternatives

| Alternative | Why not here |
|---|---|
| Review every article before the first technical prototype | More initial work before the system can reveal which data problems matter |
| Start with 300 articles immediately | A valid option, but a larger initial collection is less convenient for inspecting and debugging the first pipeline |
| Treat the provisional catalog as the stable release | It does not satisfy the manual review and formal evaluation requirements of step 1 |
| Improve only the neural networks | Cannot fix missing or unsuitable source articles and may hide the cause of retrieval failures |

## Consequences

- Early prototypes may have incomplete coverage or unsuitable articles; their results are experimental and must be described as such.
- The article list and catalog may change during development, but provenance and human review records must be preserved.
- Development must not tune the system using the final evaluation questions or report unmeasured improvements.
- The first stable release still requires human review, all Must requirements and a measured evaluation. The project's scope and architecture remain unchanged.

## When to revisit

After the first end-to-end prototype is measured on development and validation questions. Use observed errors to decide the next curation and improvement tasks.
