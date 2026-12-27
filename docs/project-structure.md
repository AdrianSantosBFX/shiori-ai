# Project structure

**Principle:** each folder answers one question. If it is not clear where a file goes, its question is not clear yet.

This is the **planned** structure. Folders are created together with their first file; empty folders are not created.

```
shiori-ai/
├── README.md                   what is the project?
├── AGENTS.md                   instructions for Codex
├── LICENSE                     GPL 3.0
├── config.toml                 adjustable values
├── requirements.txt            Python dependencies
├── .github/workflows/          automated tests
│
├── docs/                       why is it like this?
│   ├── overview.md
│   ├── requirements.md
│   ├── architecture.md
│   ├── project-structure.md
│   ├── steps/                  what is being built now
│   └── decisions/              one file per decision
│
├── pipeline/                   how is the AI made? (Python)
│   ├── download.py
│   ├── clean.py
│   ├── filter_japan.py
│   ├── split_passages.py
│   ├── tokenizer.py
│   ├── network1_embeddings.py
│   ├── network2_ranker.py
│   ├── annotate.py             local 👍/👎 tool
│   ├── evaluate.py
│   └── build_package.py
│
├── notebooks/                  how is it trained on Kaggle?
│
├── data/                       what does it learn from?
│   ├── raw/                    not in Git
│   ├── processed/              not in Git
│   └── human/                  in Git
│       ├── ratings.jsonl
│       └── test_questions.jsonl
│
├── contract/                   what must Python and JavaScript do alike?
│   └── tokenizer_cases.json
│
├── packages/                   what gets published? (not in Git)
│
├── site/                       how do people use it? (JavaScript)
│   ├── index.html
│   ├── style.css
│   └── src/
│       ├── tokenizer.js
│       ├── search.js
│       ├── ranker.js
│       └── ui.js
│
└── tests/                      how do we know it works?
```

## Why each part exists

### `pipeline/` and `site/` kept apart
One builds the AI, the other uses it. They do not import each other's code and communicate only through the package. The interface can be rebuilt without retraining, and the model can be retrained without touching the interface.

### `pipeline/` with one file per step
The list of files tells how the AI is made. When something fails, the name of the step shows where to look. Each step reads files and writes files, so it can be repeated without redoing the previous ones.

### `data/` split by origin

| Folder | Origin | If deleted | Git |
|---|---|---|---|
| `raw/` | Downloaded from Wikipedia | Download again | No |
| `processed/` | Produced by the pipeline | Produce again | No |
| `human/` | Made by hand | **Lost forever** | **Yes** |

### `data/human/` in JSONL
JSONL is a text file with one record per line. Git shows exactly which ratings changed. It cannot do that with an SQLite database, which is a binary file.

### `contract/` outside `pipeline/` and `site/`
The tokenizer test cases belong to both sides. If they lived inside one, the other would depend on it.

### `notebooks/` with no logic of its own
The notebook only prepares Kaggle and calls the code in `pipeline/`. If it had its own logic, there would be two versions of the training.

### `packages/` outside Git
Each version may take tens of megabytes, and Git would keep all of them forever. GitHub Releases exists for this.

### `config.toml` at the root
Vector size, the "not found" threshold and other values live in one place. Changing an experiment does not mean hunting for numbers in the code.

## Other ways to organize it

| Alternative | Advantage | Why not here | When it would make sense |
|---|---|---|---|
| Everything in a notebook | Quick to start | Hard to test, review and reuse | Throwaway exploration |
| By type (`models/`, `utils/`, `helpers/`) | Common and familiar | Says nothing about what the project does; `utils` becomes a dumping ground | Frameworks that require it |
| Two repositories (AI and website) | Independent histories | The contract would be split and one change would need two commits | Separate teams |
| Clean Architecture | Isolates complex business rules | Many layers for little code | Systems with many rules and integrations |
| Installable Python package (`src/shiori/`) | Good for publishing a library | The pipeline is run here, not installed by others | If it becomes a library |

## The cost of this choice

- The tokenizer exists in two languages. `contract/` lowers the risk but does not remove the duplicated work.
- Cloning the repository does not bring the data or the packages. They must be generated or downloaded.
