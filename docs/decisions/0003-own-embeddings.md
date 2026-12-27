# 0003: Train our own embeddings

**Status:** accepted on December 27, 2026

## Context
Search by meaning needs a model that turns text into vectors. Free pretrained models exist and are probably better than one trained here.

## Decision
Train a simple network from scratch: an embedding table followed by an average. The examples come from Wikipedia's own structure (titles, sections and links).

## Why
- The goal is to learn and to show how a model is made.
- The network is simple enough for the author to explain every part.
- It stays light: about 6 MB at 8 bits per number.
- The training examples already exist, with no manual labeling.

## Alternatives

| Alternative | Why not |
|---|---|
| Pretrained model | Probably better results, but the central part would not be ours. Used only as a baseline |
| Fine-tuning a pretrained model | A valid middle ground, but heavier in the browser and less instructive |
| Transformer from scratch | Takes word order into account, but is more complex and slower to train |

## Consequences
- Quality will probably fall below a pretrained model. The gap will be measured and published.
- The average ignores word order.
- Quality depends heavily on text cleaning.

## When to revisit
If Network 1 does not beat keyword search. A small attention layer would be the first improvement to consider.
