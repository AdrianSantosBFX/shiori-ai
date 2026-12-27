# 0005: Combine embeddings and keywords

**Status:** accepted on December 27, 2026

## Context
Japanese history is full of rare names, such as "Sekigahara". A small network learns poorly from words it has seen only a few times. Keyword search, in turn, does not notice that "fall" and "end" are similar.

## Decision
Add the two signals together: vector similarity and keyword score.

## Why
- Each covers the other's weak spot.
- Keyword search is cheap and well understood (the BM25 algorithm is the natural candidate).
- It also serves as a baseline to check whether Network 1 really helps.

## Alternatives

| Alternative | Why not |
|---|---|
| Embeddings only | Fails on rare proper names |
| Keywords only | Fails when the question uses different words |

## Consequences
- The weight of each signal must be set with validation data.
- The package also includes a word index.
- Spelling variants (shogun, shōgun) must be normalized or listed as synonyms.

## When to revisit
If measurements show that one of the signals does not contribute.
