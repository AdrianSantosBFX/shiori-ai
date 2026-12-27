# 0013: English as the project language

**Status:** accepted on December 27, 2026. Supersedes [0012](0012-portuguese-wikipedia-as-only-source.md) and amends [0002](0002-japanese-history-niche.md). Amended by [0022](0022-collect-step-one-with-pinned-wikipedia-revisions.md), which permits the official API for the step 1 answer catalog.

## Context
The project was planned in Portuguese: questions, answers, source and repository. Record 0012 rejected the English Wikipedia because it would require translation or a bilingual model. That objection only held while the questions were in Portuguese.

Two facts weigh in favor of English:

- **Material.** The English Wikipedia had about 7.15 million articles in March 2026 ([size of Wikipedia](https://en.wikipedia.org/wiki/Wikipedia:Size_of_Wikipedia)). Its compressed article dump is roughly ten times the size of the Portuguese one: about 26 GB against 2.5 GB ([Wikimedia list](https://meta.wikimedia.org/wiki/Data_dump_torrents)).
- **Audience.** The project should also support applications for positions abroad and keep growing over time.

## Decision
- Questions, answers, interface, code, documentation and commits are in English.
- The English Wikipedia is the only source, obtained from the official dumps.
- The remaining rules of 0012 still apply: a link in every answer, the license and the date of the copy shown on the website.
- The niche from 0002 remains: the catalog contains only Japanese history.
- Network 1 trains on English Wikipedia text, in full or as a sample.

## Why
- More text for training and probably better coverage of minor topics.
- Question, passage and article are in the same language, so no translation is needed.
- Recruiters and contributors from any country can read and try it.
- The change costs little now, before any code exists. Later it would mean retraining, rating again and rewriting the test.

## Alternatives

| Alternative | Why not |
|---|---|
| Stay in Portuguese | Less material and a smaller audience |
| Questions in Portuguese, content in English | Needs a bilingual model, which is harder to train from scratch |
| Support both languages | Doubles the catalog, the ratings and the test |
| English repository, Portuguese AI | Reaches foreign readers, but they could not try the demo |
| Simple English Wikipedia as the source | Lighter and easier to read, but with much less content. It could still help in early experiments |

## Consequences
- **Heavier data.** The dump does not fit in the memory of a laptop. It must be processed as a stream, and training may use a sample.
- **A larger catalog is likely.** The estimate of 10,000 passages in 0007 may reach 30,000, or about 3.8 million multiplications per question. Comparing with every passage should remain viable, but it must be measured.
- **A larger package.** The working estimate is now 15 to 35 MB before compression.
- **Ratings must be made in English.** When a passage is not fully understood, it should be skipped rather than guessed, because a wrong rating teaches the wrong thing.
- **More competition.** English question-answering projects are common. The niche, the training from scratch and the published measurements are what set this one apart.

## When to revisit
If a second language becomes a goal. It would be a new catalog and a new package, not a change to this one.
