# Decisions

Each file is an Architecture Decision Record (ADR): the context, the choice, the alternatives and what is lost by choosing it.

| No. | Decision | Status |
|---|---|---|
| [0001](0001-find-instead-of-generate.md) | Find passages instead of generating answers | Accepted |
| [0002](0002-japanese-history-niche.md) | Answer only about Japanese history | Accepted, amended by 0013 |
| [0003](0003-own-embeddings.md) | Train our own embeddings | Accepted |
| [0004](0004-two-networks.md) | Use two small networks | Accepted |
| [0005](0005-hybrid-search.md) | Combine embeddings and keywords | Accepted |
| [0006](0006-run-in-the-browser.md) | Run in the browser, with no server | Accepted |
| [0007](0007-compare-with-every-passage.md) | Compare with every passage, with no vector database | Accepted |
| [0008](0008-offline-pipeline-and-package.md) | Offline pipeline with a versioned package | Accepted |
| [0009](0009-local-human-ratings.md) | Binary, double and local human ratings | Accepted |
| [0010](0010-fixed-test-and-baselines.md) | Measure with a fixed test and baselines | Accepted |
| [0011](0011-one-repository-organized-by-step.md) | One repository, organized by step | Accepted |
| [0012](0012-portuguese-wikipedia-as-only-source.md) | Portuguese Wikipedia as the only source | Superseded by 0013 |
| [0013](0013-english-as-the-project-language.md) | English as the project language | Accepted, amended by 0022 |
| [0014](0014-languages-and-tools.md) | Languages and tools | Accepted |
| [0015](0015-scope.md) | What is in and out of scope | Accepted |
| [0016](0016-gpl-3-license.md) | GPL 3.0 for the code | Accepted |
| [0017](0017-whole-word-tokenizer.md) | Whole-word tokenizer | Accepted |
| [0018](0018-cc-by-sa-for-the-trained-model.md) | CC BY-SA 4.0 for the trained model | Accepted |
| [0019](0019-build-in-steps.md) | Build in steps, starting with the unification of Japan | Accepted, amended by 0021 |
| [0020](0020-branching-and-release-strategy.md) | Adopt GitHub Flow and separate integration from releases | Accepted |
| [0021](0021-prototype-first-development-and-data-curation.md) | Build a working prototype, then improve it through data curation | Accepted |
| [0022](0022-collect-step-one-with-pinned-wikipedia-revisions.md) | Collect the step 1 catalog through the official API with pinned revisions | Accepted |
| [0023](0023-paragraph-as-passage.md) | Use one complete paragraph per passage | Accepted |

All were recorded on December 27, 2026. Records 0001 to 0012 were first written in Portuguese and translated when 0013 was accepted.

## Open questions

Not decided yet. Codex must not settle them on its own.

| Question | What is at stake |
|---|---|
| Actual coverage | How many articles and passages exist? Only measuring will tell |
| Source of the training text | Process the official dump ourselves, or use Wikimedia's structured dataset already hosted on Kaggle, which keeps sections and links? |
| Training sample size | How much of the English Wikipedia does Network 1 need? |
| Use of the article rating | Only for measuring quality, or also for training the order of results? |
| "Not found" threshold | Must be tuned on validation data |
| Unicode normalization version | The current tokenizers pass the shared contract and catalog checks, but different runtime Unicode databases can disagree on newly assigned characters. Decide whether to pin normalization to one version or explicitly define supported input limits before claiming universal equivalence. |

## How to record a new decision

1. Create a file with the next number.
2. Use the same sections as the existing ones.
3. If it replaces another, mark the old one as "Superseded by NNNN" without deleting its text. The history shows how the project evolved.
