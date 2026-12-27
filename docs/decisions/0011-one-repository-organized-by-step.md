# 0011: One repository, organized by step

**Status:** accepted on December 27, 2026

## Context
The project mixes Python, JavaScript, data and documentation. It will be read by recruiters, by Codex and by anyone who wants to study it.

## Decision
A single public GitHub repository, with folders separated by the question they answer: `pipeline/` (how it is made), `site/` (how it is used), `data/` (what it learns from), `contract/` (what both sides share) and `docs/` (why).

Details are in [Project structure](../project-structure.md).

## Why
- The structure shows the architecture before any file is opened.
- A change to the contract updates both sides in the same commit.
- Codex finds code and documentation in the same place.

## Alternatives

| Alternative | Why not |
|---|---|
| Everything in a notebook | Hard to test and reuse |
| Folders by type (`models/`, `utils/`) | They do not tell what the project does |
| Two repositories | They would split the contract |
| Clean Architecture | Too many layers for little code |

## Consequences
- Two programming languages live in the same repository.
- Data and packages stay out of Git and must be generated or downloaded.

## When to revisit
If the website or the pipeline gets its own team or release cycle.
