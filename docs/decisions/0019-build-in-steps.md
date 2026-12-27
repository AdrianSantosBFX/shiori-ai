# 0019: Build in steps, starting with the unification of Japan

**Status:** accepted on December 27, 2026. Amended by [0021](0021-prototype-first-development-and-data-curation.md), which defines experimental milestones before the stable version of step 1.

## Context
The full scope, Japanese history up to 1989, is large for a first version. Two smaller starts were considered: recommending only articles, and covering only one period.

## Decision
- The project is built in steps, documented in [docs/steps](../steps/README.md).
- **Step 1 covers only the unification of Japan,** from the Ōnin War (1467) to the Siege of Osaka (1615).
- Step 1 already shows **passages**, not only article links.
- The passages of step 1 are stored in the package.

## Why
- **A small subject allows the whole path to be tested:** collecting, training, searching, measuring and publishing.
- **The list of articles can be reviewed by hand,** which is impossible with thousands.
- **The period has a clear beginning and end,** well-known people and battles, and natural questions.
- **Passages make the AI more interesting and more useful** than a list of links, and the small catalog keeps the cost low.
- Ratings and tests concentrate on one period, so they say more.

## Alternatives

| Alternative | Why not |
|---|---|
| Start with the full scope | Slow to review, rate and test before knowing whether the idea works |
| Recommend only articles | Easier, but too close to an ordinary search |
| Read articles live from Wikipedia on each question | Avoids storing text, but depends on another service and its request limits, and tells it which articles are being read |
| Edo period | More than 250 years, with subjects spread out |
| Meiji Restoration | Well documented, but with more politics and law |
| Ancient Japan | Fewer certainties and approximate dates |

## Consequences
- Step 1 does not answer about other periods. The website must say so clearly.
- Good results in step 1 do not guarantee the same with a larger catalog, where there are more similar passages.
- The full text of the selected articles must be collected, not only the introductions.

## When to revisit
When step 1 is measured. Its results define step 2.
