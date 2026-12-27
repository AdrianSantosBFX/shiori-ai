# Steps

Shiori is built in steps. Each step ends with a small, complete and measured stable version: it works from the question to the answer, and only then does the next step begin. Within a step, experimental milestones allow the technical prototype to be built before systematic data curation and quality improvements (see [decision 0021](../decisions/0021-prototype-first-development-and-data-curation.md)).

| Step | Subject | What the AI does | Status |
|---|---|---|---|
| [1](step-1-unification-of-japan.md) | Unification of Japan (1467-1615) | Finds a passage and recommends its article | In progress (v0.1) |

Further steps are defined after step 1 is measured, because its results show what is worth doing next.

## Ideas for later

These are possibilities, not commitments:

- **More periods,** until the full scope of [decision 0015](../decisions/0015-scope.md) is covered.
- **Written answers based on the passages found.** This conflicts with [decision 0001](../decisions/0001-find-instead-of-generate.md) and with the rule of not using pretrained models in the product. It would need a new decision.

## What each step document contains

1. The goal, in one sentence
2. What is in and out
3. Examples of questions
4. How it works
5. How it is measured and when it is finished

## Rules

- A step does not change the full scope of the project. It says which part of it is being built now.
- Nothing from a later step is built early.
- The test questions of a finished step are kept, to check that later steps do not break it.
