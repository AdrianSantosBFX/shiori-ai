# Shiori AI

**A small AI for Japanese history that finds the passage answering your question and recommends what to read next.**

*Shiori* (栞) means "bookmark" in Japanese. That is what it does: it marks the right page.

> **Current status:** early implementation. The provisional article collector, text cleaner, paragraph passage catalog and Python/JavaScript whole-word tokenizers are implemented; models and the website interface are still planned. There is no trained model yet. The first step covers only the unification of Japan (1467-1615).

## What it does

Illustrative example of an answer:

> **When did the Tokugawa shogunate begin?**
>
> "...Tokugawa Ieyasu received the title of shogun in **1603**, beginning the shogunate..."
>
> **Read the article:** Tokugawa shogunate
> **Related:** Battle of Sekigahara, Edo period

If no passage is good enough, it answers **"not found"**.

Shiori does not write answers. It selects real passages from the English Wikipedia and links to the source, so it does not make up dates or names. It can still select the wrong passage.

## How it works

1. **Network 1 (embeddings):** turns text into lists of numbers, so that texts about the same subject end up close together. Trained from scratch on English Wikipedia text.
2. **Hybrid search:** combines the similarity computed by Network 1 with keyword search.
3. **Network 2 (ranker):** picks the best sentence among the candidates. It learns from human ratings.

Training happens beforehand, in Python. The website only reads the finished files and runs entirely in the browser, with no server.

## Documentation

| Document | Answers |
|---|---|
| [Overview](docs/overview.md) | What it is, what is in scope and what is not |
| [Steps](docs/steps/README.md) | What is being built now |
| [Requirements](docs/requirements.md) | What it must do, and how well |
| [Architecture](docs/architecture.md) | How the parts work together |
| [Project structure](docs/project-structure.md) | Where everything goes, and why |
| [Decisions](docs/decisions/README.md) | Why it is built this way and not another |
| [AGENTS.md](AGENTS.md) | Instructions for Codex |

## About the project

A portfolio project by Adrian Santos, a Software Engineering and Business Administration student in Brazil, aimed at AI internships. The code is written with the help of Codex, and the decisions are recorded in this repository.

Blog: [adriansantos.blog](https://adriansantos.blog)

## License and content source

Code and documentation: Copyright (C) 2026 Adrian Santos, licensed under the [GNU GPL, version 3](LICENSE).

Trained model files, once published: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

Historical text comes from the [English Wikipedia](https://en.wikipedia.org), under the CC BY-SA license. Every answer links to its source article. These texts keep their own license and are not covered by the GPL.
