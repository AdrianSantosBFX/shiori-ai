# 0007: Compare with every passage, with no vector database

**Status:** accepted on December 27, 2026

## Context
Many projects that search by meaning use a vector database. It avoids comparing the question with every item, which matters when there are millions of them.

## Decision
Compare the question with every passage in the catalog, one by one, using the dot product.

## Why
- With about 10,000 passages (estimate) of 128 numbers, that is roughly 1.3 million multiplications. It is expected to take a few milliseconds on an ordinary computer.
- The result is exact. Approximate indexes can miss the best passage.
- It takes a few lines of code that are easy to explain and test.

## Alternatives

| Alternative | Why not |
|---|---|
| Vector database (Chroma, Qdrant, pgvector) | Usually needs a server and solves a scale problem we do not have |
| Approximate index in the browser (HNSW) | More code and an inexact result, with no noticeable gain |

## Consequences
- Search time grows with the catalog.

## When to revisit
If search becomes noticeably slow, to be measured on an ordinary phone.
