# 0020: Branching and release strategy

**Status:** accepted on December 27, 2026

## Context

The initial project documentation and downloader were committed to `main`. From now on, the project needs a repeatable way to isolate changes, review them and keep the main branch stable. Shiori is maintained by one developer, with automated tests and measured model releases planned as the project grows.

## Decision

Adopt [GitHub Flow](https://docs.github.com/en/get-started/using-github/github-flow).

- `main` is the only permanent branch. It holds integrated, reviewed work, not unfinished experiments.
- Create a short-lived branch from the latest `main` for each independent change. Use a descriptive name in English, such as `feature/FR-12-article-collection`, `fix/tokenizer-normalization` or `docs/github-flow`.
- Make small, focused commits. Use an English description and include the requirement ID when implementing a functional or non-functional requirement.
- Push the working branch and open a pull request into `main`. Describe the problem, changes and checks performed. Review the diff, run the relevant available tests and resolve outstanding issues before merging.
- Merge through pull requests rather than pushing new work directly to `main`. Delete the working branch after the merge.
- Keep Git branches separate from releases. An integrated change does not automatically publish a model. Use version tags and GitHub Releases for approved packages, following [0008](0008-offline-pipeline-and-package.md), [0010](0010-fixed-test-and-baselines.md) and the requirements in the current step.
- Before staging or publishing any change, verify that downloaded and reproducible data, local environments and secrets remain excluded from Git. Human ratings remain eligible for tracking.

## Why

- A separate branch allows experiments and unfinished work without disturbing `main`.
- Pull requests document what changed, why it changed and how it was verified, even when there is only one maintainer.
- Short-lived branches limit divergence and simplify integration.
- The workflow supports future continuous integration and contributions without requiring a permanent development branch.
- Published model packages can be evaluated and versioned independently of ordinary source code changes.

## Alternatives

| Alternative | Why not here |
|---|---|
| Git Flow with permanent `main` and `develop` branches | Adds an integration branch and release coordination that a single-maintainer project does not currently need |
| Commit and push directly to `main` | Simpler, but loses the separate review and validation step |
| Trunk-based development with very frequent integration | A valid approach, but Shiori is starting with reviewable pull requests and does not yet have automated tests to support frequent integration |

## Consequences

- Each change requires a branch, a pull request and review before integration.
- Working branches must be kept small and merged or abandoned when the work is complete.
- The first commit already on `main` remains the starting point; there is no need to rewrite Git history.
- Automated checks and branch protection can reinforce the workflow when appropriate. Until then, the maintainer must perform the available checks manually.

## When to revisit

If several contributors need concurrent releases, long-term support branches or a different integration strategy, revisit the workflow with a new decision record.
