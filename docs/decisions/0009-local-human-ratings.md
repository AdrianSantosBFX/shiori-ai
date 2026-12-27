# 0009: Binary, double and local human ratings

**Status:** accepted on December 27, 2026

## Context
One of the project's central ideas is that the rating given to an answer improves the next ones.

## Decision
- Each answer gets two 👍/👎 ratings: **did the passage answer?** and **is the article useful?**
- Ratings are made by the author, in a local tool.
- They are stored in `data/human/ratings.jsonl` and used in the next training run.

## Why
- **Binary:** today's 7 may be tomorrow's 5; "it answered or it did not" is more consistent.
- **Double:** the article may be right and the passage wrong. A single rating would not show where the error is.
- **Local:** no spam, no server and controlled quality.
- **JSONL in Git:** the history shows what changed, and the data is not lost.

## Alternatives

| Alternative | Why not |
|---|---|
| A score from 0 to 10 | Varies with the day and the criteria |
| Choosing between two answers | Very consistent, but mostly useful for models that generate text |
| Public ratings on the website | Needs a backend and moderation |
| SQLite | Good for queries, but Git cannot show changes in a binary file |

## Consequences
- The model reflects one person's judgment.
- Hundreds of ratings are needed for an effect.
- It is still open whether the article rating will be used in training or only for measurement.

## When to revisit
If other people are willing to rate.
