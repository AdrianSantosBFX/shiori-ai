# 0004: Use two small networks

**Status:** accepted on December 27, 2026

## Context
There are two different problems: finding out **what** the question is about and deciding **which sentence** answers it. For the first, Wikipedia offers millions of examples. For the second, there are only human ratings.

## Decision
- **Network 1:** turns text into a vector. Millions of parameters, trained on Wikipedia.
- **Network 2:** picks the sentence from four clues. 97 parameters, trained on 👍/👎.

## Why
- Each network has the size its data can support.
- Ratings affect the result without disturbing Network 1.
- Each part can be tested and replaced on its own.
- With four clues, it is possible to explain why a sentence won.

## Alternatives

| Alternative | Why not |
|---|---|
| A single end-to-end network | Millions of parameters and few ratings: it would memorize the examples |
| Network 1 alone | Finds the subject but does not separate a sentence that answers from one that merely mentions it |
| Handwritten rules instead of Network 2 | Simple, but they do not learn from ratings. They serve as a starting point |
| Reinforcement learning (RLHF) | Made for models that generate text; unnecessary for choosing among options |

## Consequences
- If Network 1 does not bring the right passage, Network 2 cannot fix it.
- There are two training runs and two measurements.

## When to revisit
If there are thousands of ratings, or if the four clues prove insufficient.
