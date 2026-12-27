# 0018: CC BY-SA 4.0 for the trained model

**Status:** accepted on December 27, 2026. Settles the question left open in [0016](0016-gpl-3-license.md).

## Context
A published version has three parts: the code, the catalog of Wikipedia passages and the trained model files. The first two already had a license. The model files are tables of numbers produced by training on CC BY-SA text, and it is legally unsettled whether such files inherit the license of the training text.

## Decision
The trained model files are licensed under **Creative Commons Attribution-ShareAlike 4.0 International** ([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)).

| Part of the package | License |
|---|---|
| Embedding table and vocabulary (Network 1) | CC BY-SA 4.0 |
| Ranker weights (Network 2) | CC BY-SA 4.0 |
| Passage vectors and word index | CC BY-SA 4.0 |
| Catalog passages | CC BY-SA, as in the source |

The code that creates and reads these files remains under GPL 3.0.

## Why
- It is the cautious choice: it works whether or not the model counts as an adaptation of the text.
- Creative Commons suggests that public models based on ShareAlike content use the same license, while noting that this may go beyond what the law requires ([guidance](https://creativecommons.org/using-cc-licensed-works-for-ai-training-2/)).
- There is a close precedent: fastText's Wikipedia word vectors were published under a Creative Commons Attribution-ShareAlike license ([source](https://fasttext.cc/docs/en/pretrained-vectors)).
- It matches the spirit of the GPL: whoever shares a modified version keeps the same freedom for others.

## Alternatives

| Alternative | Why not |
|---|---|
| GPL 3.0 | One license for everything, but it was written for programs, not for tables of numbers |
| MIT or CC0 | Almost total freedom, but if the model inherits Wikipedia's terms, we would be promising more than we can give |
| No license | Nobody would clearly be allowed to reuse the model |

## Consequences
- Whoever shares an adapted version of the model must give credit and keep the license.
- The package manifest states the license of each part, credits Wikipedia, links to the source and gives the date of the copy.
- The website shows the same information.
- The model may be used commercially, under the same conditions.

This record explains the choice and is not legal advice.

## When to revisit
If the law or the Creative Commons guidance becomes clearer, or if the training data changes.
