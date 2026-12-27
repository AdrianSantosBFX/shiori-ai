# 0012: Portuguese Wikipedia as the only source

**Status:** superseded by [0013](0013-english-as-the-project-language.md) on December 27, 2026, before any code was written. The text below is kept as history.

## Context
The model needs text for training and content to display. The project is public, so its use of the material must be permitted.

## Decision
Use only the Portuguese Wikipedia, obtained from the official copies (dumps). Every answer links to the article, and the website states the license and the date of the copy.

## Why
- The CC BY-SA license allows the text to be reused, with credit and the same license for adaptations.
- The official copies make scraping the website unnecessary.
- Titles, sections, links and redirects provide ready-made training examples.
- A single source simplifies cleaning and citation.

## Alternatives

| Alternative | Why not |
|---|---|
| Other history websites | Free to read does not mean free to copy |
| English Wikipedia | More content, but it would require translation or a bilingual model |
| Books and academic papers | More reliable, but usually protected |

## Consequences
- Quality and coverage depend on the Portuguese Wikipedia.
- Catalog texts remain under CC BY-SA, separate from the code license.
- The content ages until a new copy is processed.

This record describes the care taken and is not legal advice.

## When to revisit
If the measured coverage is insufficient.
