# Step 1: the unification of Japan (1467–1615)

**Status:** planned

## Goal

Answer questions about the unification of Japan, from the Ōnin War (1467) to the Siege of Osaka (1615), by showing a real passage and recommending the article it came from.

## What is in and out

| In | Out |
|---|---|
| Battles, sieges and campaigns of the period | Events before 1467 or after 1615 |
| People whose main role was in the period, such as Oda Nobunaga, Toyotomi Hideyoshi and Tokugawa Ieyasu | People only loosely linked to it |
| Clans, castles, alliances and policies of the period | The later history of the same clans and castles, when it has its own article |
| Contact with Europeans, firearms and Christianity in Japan at the time | Games, series, films and novels set in the period |
| The Japanese invasions of Korea (1592–1598) | Legends told as fact |

An article that crosses the dates enters if most of it is about the period.

**Starting size:** 150 to 300 articles, with the list reviewed by hand. This is a planning number; how many suitable articles exist has not been measured.

## Questions

| Type | Example | Expected article |
|---|---|---|
| Who | Who was Oda Nobunaga? | Oda Nobunaga |
| What | What was the Siege of Osaka? | Siege of Osaka |
| When or where | When was the Battle of Sekigahara? | Battle of Sekigahara |
| Indirect | Who betrayed Nobunaga? | Akechi Mitsuhide or Honnō-ji Incident |
| No answer | Who was Napoleon? | "Not found" |

**Indirect questions matter most.** In the others, the name of the article is in the question, so keyword search already finds it. Indirect questions show whether Network 1 understands meaning. A question may have more than one accepted article.

## How it works

1. The articles are collected with their full text and links.
2. Each article is split into passages, which form the catalog.
3. Hybrid search finds the passages closest to the question.
4. The best sentence is highlighted inside its paragraph.
5. The answer shows the passage, the article and its link, or "not found".

The passages are stored in the package. With a few hundred articles the text is small, so the website does not need to read Wikipedia while answering.

**Network 2 comes in last.** At first, the order comes from hybrid search. Network 2 is trained once there are enough ratings, and it stays only if it improves the results.

Network 1 is still trained on general English Wikipedia text. A few hundred articles are not enough to learn the language.

## How it is measured

About 60 test questions, written before the results are seen:

| Kind | Number |
|---|---|
| Direct (who, what, when, where) | 30 |
| Indirect | 20 |
| No answer in the catalog | 10 |

Another set of about 30 questions is used for validation, to set weights and the "not found" threshold. The two sets never mix.

Three systems answer the same questions: keyword search alone, a pretrained embedding model and Shiori. Results are shown by kind of question, because an overall average would hide the indirect ones.

With 20 indirect questions, each one is worth 5 percentage points. Small differences may be chance and must not be presented as an improvement.

## Finished when

- [ ] The list of articles has been reviewed by hand.
- [ ] Every displayed passage is identical to the catalog and links to its article.
- [ ] The website answers in the browser, with no server.
- [ ] The three systems have been measured with the same test.
- [ ] The scoreboard is published, including where Shiori loses.

Beating keyword search on indirect questions is the **goal**. Measuring and explaining the result, whatever it is, is what **finishes** the step.
