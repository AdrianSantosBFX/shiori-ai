# 0002: Answer only about Japanese history

**Status:** accepted on December 27, 2026. Amended by [0013](0013-english-as-the-project-language.md), which changed the language and the source; the niche remains.

## Context
The subject went through three versions: anything, general history and, finally, Japanese history. Human ratings are few and made by one person.

## Decision
The answer **catalog** contains only Japanese history. The **training** of Network 1 uses the whole Portuguese Wikipedia.

## Why
- Hundreds of ratings cover much of a small subject and nearly vanish in a huge one.
- A set of about 200 test questions is already representative.
- The author studies the subject and can judge the answers.
- A smaller catalog fits in the browser.
- The project gains an identity of its own.

Training stays broad because the articles on Japan alone would have too little text to teach what words mean.

## Alternatives

| Alternative | Why not |
|---|---|
| General history | Ratings spread too thin |
| Game development | The author knows it, but Wikipedia alone would not be the best source |
| Computing | Uneven coverage in Portuguese |
| Training only on articles about Japan | Too little text to learn the language |

## Consequences
- Questions outside the subject must get "not found".
- The boundary of the subject must be defined, because Wikipedia categories overlap.
- Minor topics may have little content in Portuguese.

## When to revisit
If the measured coverage is too small. The structure allows a new subject by changing the filter, the catalog and the ratings.
