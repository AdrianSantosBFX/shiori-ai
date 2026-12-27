# AGENTS.md: instructions for Codex

## The project in one paragraph

Shiori AI answers questions about **Japanese history**, in English. It **finds** a real passage from Wikipedia, links to the article and recommends related reading. It **does not generate text**. Training is offline, in Python. Usage is in the browser, in JavaScript, with no server. It is an open source portfolio project for AI internships: clarity and explainable decisions matter more than sophistication.

**Current status:** the step 1 collector (`pipeline/download.py`), text cleaner (`pipeline/clean.py`), passage catalog (`pipeline/split_passages.py`) and whole-word tokenizers (`pipeline/tokenizer.py` and `site/src/tokenizer.js`) are implemented. They collect complete pinned Wikipedia revisions and produce structured, cleaned article paragraphs with section paths, links and source metadata. Each retained paragraph becomes one unchanged passage. Model training is still pending. The prototype targets 150 full articles; exhaustive human review follows the working prototype and remains required for the stable version.

```
.\.venv\Scripts\python.exe -B pipeline/download.py --contact https://github.com/AdrianSantosBFX/shiori-ai
```

Record new commands in this file as they appear.

## Local environment setup (Windows PowerShell)

Run from the project root. Initialize Git only once and create the isolated Python environment before running the pipeline.

```powershell
git init -b main
python -m venv .venv
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pip --version
.\.venv\Scripts\python.exe -B pipeline/download.py --help
```

The downloader uses only the standard library. The cleaner requires the MIT-licensed `mwparserfromhell`, approved in [decision 0014](docs/decisions/0014-languages-and-tools.md). It parses nested MediaWiki markup more reliably than regular expressions. Use the pinned version in `requirements.txt`:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The environment is local and must not be committed.

Run the offline pipeline tests (compatible with pytest and runnable with the standard library test runner after installing the required parser):

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

Before collecting data, verify Git's ignore rules:

```powershell
git check-ignore -v -- data/raw/links.jsonl data/raw/articles.jsonl
git ls-files -- data/raw/
git status --short --untracked-files=all
git ls-files --others --exclude-standard
```

The first command must identify the `/data/raw/` ignore rule. The second must print nothing, and the last two must not list files under `data/raw/`. The last command lists untracked files eligible for ordinary addition without modifying the Git index. Do not proceed to data collection until these checks pass in the actual project repository. Files under `data/human/` must remain eligible for tracking.

## Collecting step 1 articles (FR-12)

Follow [decision 0022](docs/decisions/0022-collect-step-one-with-pinned-wikipedia-revisions.md). Use a real contact website or e-mail in the user agent, as in the following project URL examples. First try a small collection in a separate ignored folder:

```powershell
.\.venv\Scripts\python.exe -B pipeline/download.py --contact https://github.com/AdrianSantosBFX/shiori-ai --max-articles 3 --folder data/raw/smoke
```

After the smoke collection succeeds, collect the default target of 150 articles:

```powershell
.\.venv\Scripts\python.exe -B pipeline/download.py --contact https://github.com/AdrianSantosBFX/shiori-ai
```

The default output directory is `data/raw/`. A successful run saves `links.jsonl` (pinned revision list) and `articles.jsonl` (full wikitext and revision metadata). Repeat the identical command to resume without downloading completed revisions. To change the article limit or start another snapshot, use a new folder inside `data/raw/`; do not overwrite incompatible records. Do not run concurrent collections in the same folder. The target and candidate titles are in `config.toml`. A target is not an observed collection count, and every article is still provisional until manual review.

## Cleaning step 1 articles (FR-12)

After the pinned collection is complete and the parser is installed, run the cleaner from the project root. Use the separate smoke collection first:

```powershell
.\.venv\Scripts\python.exe -B -m pipeline.clean --input-folder data/raw/smoke --output-folder data/processed/smoke
```

Then process the complete collection:

```powershell
.\.venv\Scripts\python.exe -B -m pipeline.clean
```

The cleaner streams the input one article at a time and atomically writes `data/processed/articles.jsonl` (or the selected processed folder). Each record has source metadata, ordered sections with heading paths, cleaned paragraphs, internal article links and cleaning counts. It removes references, tables, non-prose sections, file/category links and formatting. Common literal inline templates retain their source text; unsupported inline templates cause the affected paragraph to be omitted rather than inventing missing text. This conservative choice can reduce coverage and must be considered during curation. The cleaner reports omitted paragraphs and articles without retained prose. It does not modify `data/raw/`, split passages, train models or approve articles. Its settings live in `config.toml`.

Verify that the generated data stays outside Git:

```powershell
git ls-files -- data/raw/ data/processed/
git check-ignore -v -- data/processed/articles.jsonl
```

## Building the passage catalog (FR-12)

Follow [decision 0023](docs/decisions/0023-paragraph-as-passage.md). After cleaning, run the smoke catalog first, then the complete catalog:

```powershell
.\.venv\Scripts\python.exe -B -m pipeline.split_passages --input-folder data/processed/smoke --output-folder data/processed/smoke
.\.venv\Scripts\python.exe -B -m pipeline.split_passages
```

The splitter reads `articles.jsonl` and writes `passages.jsonl` in the selected processed folder. One retained paragraph becomes one passage, unchanged. The passage ID uses the article ID, revision ID, zero-based section index and zero-based paragraph index. Each record retains the article and revision URLs and metadata, section path, and selection status. The output is replaced atomically and the cleaned input is never modified. This stage does not tokenize, train models, evaluate answers or approve articles. It uses only the Python standard library.

```powershell
git ls-files -- data/raw/ data/processed/
git check-ignore -v -- data/processed/passages.jsonl
```

## Tokenization (NFR-03)

Follow [decision 0017](docs/decisions/0017-whole-word-tokenizer.md). Call `tokenize(text)` in `pipeline/tokenizer.py` during offline processing and import `tokenize` from `site/src/tokenizer.js` in the browser. Both apply the six normalization rules in the same order and return a list of ASCII word tokens, preserving order and repetitions. They do not change the catalog, build a vocabulary, assign token IDs or train a model. No third-party dependency is needed.

Both implementations must pass the same synthetic cases in `contract/tokenizer_cases.json`. Run these checks whenever either tokenizer or the contract changes:

```powershell
node --version
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
node --test tests/test_tokenizer.mjs
```

Different Unicode database versions in Python and JavaScript runtimes can disagree on new characters. The contract and the current catalog have been checked on the local runtime versions; they do not establish universal equivalence. See the tokenizer measurement in [step 1](docs/steps/step-1-unification-of-japan.md). Do not change the normalization rules or silently introduce a Unicode version policy without a recorded decision.

## GitHub Flow

Follow [decision 0020](docs/decisions/0020-branching-and-release-strategy.md). Do not commit or push new work directly to `main`. Start each independent change from an up-to-date `main`, with a clean working tree:

```powershell
git switch main
git pull --ff-only origin main
git switch -c docs/example-change
```

Use descriptive short-lived branches (`feature/FR-12-article-collection`, `fix/tokenizer-normalization`, `docs/github-flow`). If branch creation is blocked, ask the author to create it; do not bypass repository permissions.

Review the changes, run the available relevant checks and stage only the files belonging to the change. For example:

```powershell
git status --short
git diff
git add -- AGENTS.md
git diff --cached
git ls-files -- data/raw/
git commit -m "docs: clarify development instructions"
git push -u origin docs/example-change
```

Write commit messages in English. Include the requirement ID when applicable, for example `feat(FR-12): collect full text from reviewed articles`. Never stage secrets, downloaded data, generated data or the virtual environment.

Open a pull request with `main` as the base branch. Explain what changed, why, and which checks passed. Do not claim that tests passed if they were not run. Merge only after reviewing the changes and completing the available checks. After the pull request is merged:

```powershell
git switch main
git pull --ff-only origin main
git branch -d docs/example-change
```

If Git refuses to delete a branch, verify that the work was merged before taking further action. Publishing a package remains a separate, evaluated release process; do not publish a model just because its code was merged.

## Read before working

1. `docs/overview.md`: scope and limits
2. `docs/steps/README.md`: the current step. **Build only what it asks for**
3. `docs/requirements.md`: what must be delivered, with IDs and priorities
4. `docs/architecture.md`: components and data flow
5. `docs/project-structure.md`: where each file goes
6. `docs/decisions/README.md`: decisions made and open questions

## Language

- **Everything in the repository is in English:** code, comments, file names, documentation, commit messages, interface text, questions and answers.
- **Talk to the author in Brazilian Portuguese.** Explanations and questions in the chat are in Portuguese; what gets written to files is in English.

## Rules that must not be broken

1. **Never generate the answer.** Displayed text is copied from the catalog without rewriting. Do not call LLMs to answer.
2. **No paid services and no server.** The website is static.
3. **No pretrained model in the product.** Pretrained models may only appear in evaluation, as a baseline.
4. **Never train or tune anything with `data/human/test_questions.jsonl`.** It is only read in the final evaluation.
5. **Never invent, change or delete human ratings** in `data/human/`. They are the only data that cannot be regenerated.
6. **`pipeline/` and `site/` do not depend on each other.** They communicate only through the versioned package.
7. **The tokenizer must give the same result in Python and JavaScript.** If one changes, change the other and run the cases in `contract/`.
8. **Every answer shows a link to its source article.**
9. **Every package states the license of each part:** CC BY-SA 4.0 for the model, CC BY-SA for the passages, with credit to Wikipedia. The code is GPL 3.0.
10. **Do not publish numbers that were not measured.** Estimates must be labeled as estimates.

## Languages and tools

- **Pipeline:** Python, PyTorch, NumPy, mwparserfromhell, pytest, Ruff, `venv` and `pip`.
- **Website:** plain JavaScript (ES modules), HTML and CSS. No framework, no bundler, no TypeScript. Tests with the Node.js built-in runner.
- **Evaluation only:** sentence-transformers.
- **Do not use:** LangChain, LlamaIndex, vector databases or web frameworks.
- The author develops on Windows: commands must work there.

Reasons and alternatives are in `docs/decisions/0014-languages-and-tools.md`.

The tokenizer uses whole words. Follow the exact rules, in order, from `docs/decisions/0017-whole-word-tokenizer.md`.

## Scope

- **Current step:** only the unification of Japan, from 1467 to 1615 (`docs/steps/step-1-unification-of-japan.md`).
- **Current milestone:** v0.1, a working prototype with a provisional catalog targeting 150 full articles. Follow [decision 0021](docs/decisions/0021-prototype-first-development-and-data-curation.md). Keep the final test set isolated during development and curation; do not mark step 1 finished until manual review and formal evaluation are complete.
- **Full project:** articles about Japan's past, up to 1989. No mythology, fiction or living people.
- Build **Must** requirements first. Do not add features that are not in `docs/requirements.md`.
- Mention the requirement ID (for example, FR-04) in commits that implement it.

The full list is in `docs/decisions/0015-scope.md`.

## How to work

- Do only what was asked. Do not jump ahead or create empty folders.
- Prefer the simplest solution that works. Avoid layers, classes and abstractions with no immediate use.
- The author's computer has 8 GB of RAM and no dedicated GPU. Process large files as a stream; never load a full dump into memory.
- Before adding a dependency, explain why the standard library is not enough and check that its license is compatible with GPL 3.0.
- If a request conflicts with a recorded decision, say so before implementing it.
- An architecture change needs a new record in `docs/decisions/`. Do not rewrite the old decision: mark it as superseded.
- Do not settle an open question on your own. Present the options.
- When finished, explain in simple terms what was done and why. The author must be able to explain every part in an interview.

## Conventions

- Python file names in `snake_case`.
- Comments explain **why**; the code shows **what**.
- Adjustable values live in `config.toml`, not scattered through the code.
- Training uses a fixed random seed so results can be reproduced.
- Text files are UTF-8.
- Source files start with `SPDX-License-Identifier: GPL-3.0-only` in a comment.

## What stays out of Git

- `data/raw/` and `data/processed/`: large and reproducible
- `packages/`: distributed through GitHub Releases
- `.venv/` and Python caches: local and reproducible
- Keys, passwords and `.env` files

`data/human/` **does** go into Git.
