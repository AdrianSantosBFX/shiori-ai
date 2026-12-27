# 0001: Find passages instead of generating answers

**Status:** accepted on December 27, 2026

## Context
The first idea was a "mini ChatGPT" that predicts the next word until it forms an answer. A model of that kind, small enough for this project, would write plausible sentences with wrong dates and names. In history, that ruins the whole answer.

## Decision
Shiori selects a real passage from an article and shows it unchanged, with a link to the source.

## Why
- It does not make up facts: all displayed text exists in the source.
- Errors are visible: a passage unrelated to the question is easy to notice.
- If the sentence is wrong but the article is right, the person still reaches the answer.
- It needs a much smaller model.

## Alternatives

| Alternative | Why not |
|---|---|
| Mini GPT trained from scratch | Makes things up with confidence; needs more data and computing power |
| Existing LLM through an API | Has a cost or a quota, and the main part would not be ours |
| Full RAG (search plus an LLM that writes) | More fluent answers, but it brings back the risk of invention and the dependence on a large model |

## Consequences
- Answers are less fluent and do not combine several articles.
- A passage may lack context, so the whole paragraph is shown.
- The system must know how to say "not found".

## When to revisit
If the goal becomes explaining or summarizing. The current search would be the base of a RAG system.
