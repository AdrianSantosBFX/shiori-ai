# 0014: Languages and tools

**Status:** accepted on December 27, 2026

## Context
The project has two sides with different needs: building the AI (data and training) and using it (a web page). It must be free, run on a laptop with 8 GB of RAM and be explainable by one person.

**Rule for choosing:** use the standard library until it is not enough. Each dependency must save much more work than it creates.

## Decision

### Languages

| Where | Language |
|---|---|
| Pipeline | Python |
| Website | JavaScript, HTML and CSS, with no framework and no build step |

### Tools

| Need | Choice | Used in |
|---|---|---|
| Reading the dump | Python standard library (`bz2`, `xml.etree`) | Pipeline |
| Cleaning wiki markup | mwparserfromhell | Pipeline |
| Training the networks | PyTorch | Pipeline |
| Vector math outside training | NumPy | Pipeline |
| Keyword search (BM25) | Our own code | Pipeline and website |
| Pretrained baseline | sentence-transformers | Evaluation only |
| Python tests | pytest | Tests |
| JavaScript tests | Node.js built-in test runner | Tests |
| Python formatting and linting | Ruff | Development |
| Python environment | `venv` and `pip` | Development |
| Free GPU | Kaggle Notebooks | Training Network 1 |
| Code and packages | GitHub and GitHub Releases | Publishing |
| Automated tests | GitHub Actions | Publishing |
| Website hosting | Cloudflare Pages | Publishing |
| Coding assistant | Codex | Development |

Exact versions are pinned when the first code is written, starting from the Python version available on Kaggle, so that the laptop and Kaggle match.

## Why these and not others

### Languages

| Alternative | Why not |
|---|---|
| Java for the pipeline | Good language, but most machine learning tools, examples and internships use Python |
| C++ or Rust for the pipeline | Faster, but the slow part already runs in optimized code inside PyTorch |
| TypeScript for the website | Catches type errors, but needs a build step. The website is small; JSDoc comments cover the main cases |
| Python in the browser (Pyodide) | Would avoid writing the tokenizer twice, but adds a download of several megabytes before the first question |
| WebAssembly | Faster, but plain JavaScript should be enough for a few million multiplications |

### Tools

| Choice | Alternative | Why not |
|---|---|---|
| PyTorch | TensorFlow / Keras | Also capable. PyTorch reads like ordinary Python and is common in research and teaching |
| PyTorch | Only NumPy | Very instructive, but gradients would be written by hand and there would be no GPU |
| mwparserfromhell | Regular expressions | Wiki markup is nested; regular expressions break on it |
| Our own reading and cleaning | Ready-made cleaned dataset (Hugging Face) | Much quicker, but it does not keep the links and section structure that Network 1 learns from |
| Our own BM25 | Library or Elasticsearch | It takes a few dozen lines and must exist in JavaScript anyway |
| No website framework | React, Vue or Svelte | The website has one screen with one form |
| Our own ranking code | LangChain or LlamaIndex | Made to connect ready-made pieces; here the pieces are the project |
| `venv` and `pip` | Poetry, uv or Docker | `venv` and `pip` come with Python, and one environment is enough |
| Kaggle | Google Colab | Works as a backup, but does not publish its usage limits |
| Cloudflare Pages | GitHub Pages | Also free and suitable. The author already uses Cloudflare |

## Consequences
- The tokenizer and BM25 exist in two languages and need shared tests.
- Cleaning in pure Python is slow over a large dump. It runs once per copy, and a sample can be used while developing.
- Cloudflare Pages accepts files of up to 25 MiB ([limits](https://developers.cloudflare.com/pages/platform/limits/)). Larger package files must be split.
- Without TypeScript, some errors only show up in tests.

## When to revisit
- If the website grows beyond a few screens: TypeScript and a framework.
- If cleaning takes too long even with a sample: parallel processing first, another language later.
