# 0010: Measure with a fixed test and baselines

**Status:** accepted on December 27, 2026

## Context
Without measurement, "the AI got better" is only an impression. In a portfolio, measurement is what separates a serious experiment from a demo.

## Decision
- Keep a fixed set of test questions, with a target of about 200, that **never** enters training or tuning.
- Include questions with no answer in the catalog, to test "not found".
- Compare Shiori with two baselines: keyword search and a pretrained embedding model.
- Publish the scoreboard even when it is unfavorable.

## Why
- Someone who studies the answer key does well on the exam without having learned. The same goes for models.
- A number alone says nothing; the comparison shows whether Network 1 is worth the effort.
- Explaining a bad result also shows competence.

## Alternatives

| Alternative | Why not |
|---|---|
| Trying a few questions by hand | Tends to favor the ones that work |
| Using an LLM as the judge | Fast, but the judge also makes mistakes. It can help, not replace |
| Same questions for training and testing | The result would be artificially high |

## Consequences
- Writing the questions and expected answers takes manual work.
- Separate validation data is needed to tune weights and thresholds.

## When to revisit
If the test becomes too easy. In that case, create a new set and keep the old one for comparison.
