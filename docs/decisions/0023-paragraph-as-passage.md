# 0023: Use one complete paragraph per passage

**Status:** accepted on December 27, 2026.

## Context

The cleaned step 1 articles contain ordered sections and prose paragraphs, but search needs independently addressable passages. FR-12 requires each passage to retain its article, section and source link. Shiori must return catalog text without generating or rewriting it.

## Decision

- Each retained cleaned paragraph becomes exactly one passage. Do not split, join, truncate, rewrite or deduplicate paragraphs by text, even when they are long or identical.
- Preserve the original cleaned article and paragraph order. Each passage includes its source article ID, title, URL, revision ID, permanent revision URL, revision timestamp, selection status, section heading, level, path and original cleaned text.
- Use `article_id:revision:section_index:paragraph_index` as the passage ID. Both indexes start at zero and refer to the cleaned article structure, not raw wikitext offsets. IDs are reproducible for the same cleaned input; changes to cleaning or revision may change them, so ratings must remain associated with their catalog version.
- Stream cleaned articles into `data/processed/passages.jsonl`, replacing the result atomically only after the complete input has been read. Count articles, passages and articles without prose, and keep the generated file out of Git.
- Keep section-level related article links in the cleaned article data, rather than attributing them to individual paragraphs without evidence. Related reading, sentence highlighting and model training remain separate stages.

## Why

- Paragraph boundaries retain natural context and make retrieved answers understandable.
- Every passage is traceable to an exact cleaned source paragraph and pinned Wikipedia revision.
- No tokenizer, embedding model or additional dependency is needed for this stage.

## Alternatives

| Alternative | Why not here |
|---|---|
| Fixed token windows | Can cut context mid-sentence, requires a tokenizer and introduces overlap decisions |
| One sentence per passage | May lose context such as names and references from surrounding sentences |
| One article per passage | Makes retrieval less precise and shows more text than necessary |

## Consequences

Passage lengths vary. Long paragraphs may dilute retrieval signals; short paragraphs may lack context. Measure these effects on development and validation data and revisit this decision if evidence warrants it. Sentence highlighting is still required for the product, but it does not change the passage boundary. This decision neither approves the provisional articles nor completes the stable step.
