# 0022: Collect step one with pinned Wikipedia revisions

**Status:** accepted on December 27, 2026. Amends the dump-only acquisition method in [0013](0013-english-as-the-project-language.md) for the small step 1 answer catalog. The source remains English Wikipedia, and the source of Network 1 training text remains open.

## Context

Step 1 starts with a provisional target of 150 articles ([0021](0021-prototype-first-development-and-data-curation.md)). The original downloader searched a broad category tree and retrieved introductions, which neither limits the subjects sufficiently nor supplies full paragraphs for the answer catalog. Downloading the whole Wikipedia dump solely for this small collection is unnecessary.

## Decision

- Use the English Wikipedia [Action API](https://www.mediawiki.org/wiki/API:Main_page) to resolve the provisional candidate titles configured in `config.toml`. The list is a starting shortlist, not human-approved data or a claim of measured coverage.
- Restrict discovery to that list rather than following the general history category tree. Resolve redirects, skip missing pages, disambiguation pages, section redirects and non-article namespaces, and deduplicate by page ID.
- Record the resolved title, page ID, article URL, revision ID and permanent revision link in `data/raw/links.jsonl` before collecting text.
- Retrieve the complete main-slot wikitext of the pinned revisions through the [Revisions API](https://www.mediawiki.org/wiki/API:Revisions), including the revision timestamp. Store it in `data/raw/articles.jsonl`. Mark each record as provisional; cleaning and splitting are separate pipeline stages.
- Reuse the existing pinned list on reruns and fetch only missing revisions. Replace output files atomically so a failed batch does not destroy previously collected records. Use a separate output folder under `data/raw/` for a different collection or test run. Do not overwrite incompatible existing data.
- Send a descriptive user agent with contact information, use sequential batched requests, and back off on retryable failures, following [API etiquette](https://www.mediawiki.org/wiki/API:Etiquette).
- Keep downloaded files out of Git. Store adjustable values and the candidate list in `config.toml` using Python's standard library. No third-party collector dependency is needed.

## Why

- A small, explicit candidate list keeps scope selection explainable and easy to adjust after the first prototype.
- Pinned revisions make collection reproducible even if articles are edited between requests or between runs.
- Full wikitext retains paragraphs, section headings and links for subsequent processing without rewriting source text.
- The existing local environment can collect the small catalog without loading the full Wikipedia dump.

## Alternatives

| Alternative | Why not here |
|---|---|
| Download the complete dump for the initial answer catalog | Much more data than needed for the provisional prototype |
| Traverse the general history category tree | Difficult to constrain to the dates and subject of step 1 |
| Download introductions only | Omits information from the rest of each article |
| Retrieve the latest article on every rerun | Mixes revisions, makes experiments harder to reproduce and prevents reliable resumption |

## Consequences

- The collection stage needs network access to Wikipedia, but the published website remains static and local in the browser.
- The provisional titles are candidates; missing pages and redirects may reduce the number of usable articles. The collector reports failure if it cannot reach the requested target without expanding the configured list.
- A short candidate list can miss important subjects or contain unsuitable topics. The full human review required by [0021](0021-prototype-first-development-and-data-curation.md) still takes place before the stable version.
- This decision does not select the broader training dataset, perform cleaning, create an answer catalog of passages, train either network or approve a package.

## When to revisit

When expanding beyond the small step 1 answer catalog or when measured coverage shows that the configured candidates are insufficient.
