# 0015: What is in and out of scope

**Status:** accepted on December 27, 2026

## Context
Two boundaries were missing: which **subjects** enter the catalog and which **features** enter the product. Wikipedia categories overlap: starting from "History of Japan" it is possible to end up in samurai anime.

## Decision

**Rule for subjects:** an article enters if its main subject is an event, person, institution, period or process of Japan's past, up to 1989.

**Rule for features:** a feature enters if it helps someone find a passage, trust it, or helps the author measure it.

### Subjects

| Subject | In? | Why |
|---|---|---|
| Periods, from prehistory to the end of the Shōwa era (1989) | Yes | Core of the subject. 1989 is a clear mark: the change of emperor |
| Battles, wars, treaties and reforms | Yes | Questions with direct answers |
| Biographies of historical figures | Yes | "Who was...?" is one of the most natural questions |
| Clans, shogunates and institutions | Yes | They connect people and events |
| Social, economic and religious history | Yes | Part of understanding each period |
| Historical works, such as the *Kojiki* | Yes, as works | They are documents of their time |
| Mythology (gods and legends) | No | It could be shown as if it were fact |
| Events after 1989 | No | Still changing, and articles are edited more often |
| Living people | No | Their articles change, and errors can harm someone |
| Anime, games, films and novels set in the past | No | Fiction could be mistaken for history |
| Culture with no historical focus (recipes, tourism) | No | Another subject |

Articles about wars and occupation include sensitive and disputed subjects. They are in scope. Shiori shows the passage and its source, without rewriting or taking sides.

### Features

| Feature | In? | Why |
|---|---|---|
| Finding a passage and linking to its article | Yes | The purpose of the project |
| Saying "not found" | Yes | Without it, every question would get an answer, right or wrong |
| Recommending related articles | Yes | Helps people learn more, and the links already exist |
| Local rating tool | Yes | The way the system improves |
| Scoreboard with baselines | Yes | Proves the quality |
| Generating or summarizing text | No | Risk of made-up facts ([0001](0001-find-instead-of-generate.md)) |
| Conversation with memory | No | Requires understanding context between questions, which is another problem |
| Other languages | No | Would multiply catalog, ratings and tests ([0013](0013-english-as-the-project-language.md)) |
| Accounts, history and favorites | No | Need a server and personal data |
| Public ratings | No | Need a server and moderation ([0009](0009-local-human-ratings.md)) |
| Images, maps and audio | No | Each image has its own license, and the model only handles text |
| Mobile app | No | The website already works on phones |
| Automatic catalog updates | No | Each new version must be evaluated first |

## Why a narrow scope
- One person builds, rates and tests everything.
- A finished small project says more in a portfolio than an unfinished large one.
- Each item left out has a reason, so saying "not now" does not depend on mood.

## Alternatives

| Alternative | Why not |
|---|---|
| Include everything in the "History of Japan" category tree | Brings in fiction, tourism and current affairs |
| End in 1945 or 1868 | Leaves out the occupation and postwar recovery, which many people ask about |
| Go up to the present | Facts still changing, and living people |
| Choose articles by hand | Precise, but slow and hard to repeat |

## Consequences
- The filter needs rules and an exclusion list, and a manual check of a sample of articles.
- Some articles sit on the boundary. An article that crosses 1989 enters if most of it is about the period before.
- Questions about mythology or anime should get "not found". This belongs in the test.

## When to revisit
After version 1 is published and measured, or if the filter proves impossible to apply consistently.
