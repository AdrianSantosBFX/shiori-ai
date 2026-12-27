# Step 1: the unification of Japan (1467–1615)

**Status:** in progress (v0.1)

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

**Starting size:** a provisional catalog targeting 150 full articles. This is a planning number; how many suitable articles exist has not been measured. The initial catalog must follow the subject boundaries and retain source information, but exhaustive human review is deferred until the technical prototype works. The entire final article list must be reviewed by hand before step 1 is complete.

## Development milestones

Following [decision 0021](../decisions/0021-prototype-first-development-and-data-curation.md), step 1 starts with technical implementation, then shifts toward evidence-driven data curation and answer quality.

| Milestone | Goal |
|---|---|
| v0.1 | Collect and process the provisional catalog, train Network 1, implement hybrid search and display real passages in the browser |
| v0.2 | Use development and validation results to review the catalog and correct observed retrieval errors |
| v0.3 | Gather human ratings and improve ranking, keeping Network 2 only if it improves validation results |
| v1.0 | Complete manual article review, meet all Must requirements and perform the formal evaluation |

These are planned experimental milestones within step 1, not approved releases. Changes after the first prototype are driven by observed errors rather than an obligation to add new features. The catalog may grow if the evidence supports it.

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
2. Each retained paragraph becomes one unchanged passage, and the passages form the catalog.
3. Hybrid search finds the passages closest to the question.
4. The best sentence is highlighted inside its paragraph.
5. The answer shows the passage, the article and its link, or "not found".

The passages are stored in the package. With a few hundred articles the text is small, so the website does not need to read Wikipedia while answering.

### Initial collection

The provisional candidates and collection settings live in `config.toml`. The collector resolves the titles through the official Wikipedia API, pins the article revisions in `data/raw/links.jsonl`, and saves full wikitext in `data/raw/articles.jsonl`. Repeating the same command resumes the pinned collection instead of downloading already saved articles. This is the collection component of FR-12, not the finished passage catalog. See [decision 0022](../decisions/0022-collect-step-one-with-pinned-wikipedia-revisions.md) and the commands in [AGENTS.md](../../AGENTS.md).

### Text cleaning

`pipeline/clean.py` uses the pinned `mwparserfromhell` dependency in [requirements.txt](../../requirements.txt) (MIT license; see [decision 0014](../decisions/0014-languages-and-tools.md)). It reads the complete raw collection one article at a time. The output `data/processed/articles.jsonl` preserves the source article ID, title, URL, revision, timestamp, and provisional selection status. Each article contains ordered sections with heading paths, paragraphs and internal links. The lead section has level zero and no heading. References, non-prose sections, tables, navigation and other structural markup are excluded.

The cleaner does not expand arbitrary Wikipedia templates. It preserves visible literal parameters of a small set of inline templates and excludes paragraphs containing unresolved inline markup instead of presenting incomplete statements. Omitted paragraphs and articles without retained prose are counted. This conservative policy can reduce coverage and does not replace human review; it can be refined during curation. The raw data is not changed. See [AGENTS.md](../../AGENTS.md) for the commands and tests.

### Passage catalog

`pipeline/split_passages.py` streams `data/processed/articles.jsonl` and writes `data/processed/passages.jsonl`. Following [decision 0023](../decisions/0023-paragraph-as-passage.md), each cleaned paragraph is stored unchanged, with a deterministic ID derived from its article ID, pinned revision and zero-based section and paragraph indexes. It retains the source URLs, title, section path, revision timestamp and provisional selection status. No tokenization, sentence splitting, ranking or model training happens here. Article-level and section-level links remain available in the cleaned source. The catalog is provisional and must still undergo manual review. See [AGENTS.md](../../AGENTS.md) for commands.

**Local prototype measurement (December 27, 2026):** 150 collected articles yielded 4,987 passages (3,934,573 bytes of JSONL), with no articles lacking retained prose. All passage IDs were unique, each passage matched its corresponding cleaned paragraph and source metadata exactly, and rerunning the splitter produced identical output bytes without changing the cleaned input. The separate three-article smoke collection yielded 137 passages. These are engineering checks on the local snapshot, not retrieval quality or human review results.

### Tokenization (NFR-03)

`pipeline/tokenizer.py` and `site/src/tokenizer.js` expose the same `tokenize(text)` operation following [decision 0017](../decisions/0017-whole-word-tokenizer.md): NFKD normalization, removal of marks U+0300 through U+036F, lowercase, conversion of U+2019 to a straight apostrophe, removal of terminal `'s` preceded by an ASCII letter or digit, and extraction of ASCII letter/digit runs. The token list preserves order and repetitions; empty or entirely unsupported text returns an empty list. Only the search and training representation is normalized, never the displayed catalog text. Vocabulary selection and token IDs belong to later training and packaging work.

Both implementations are tested against the same manually specified expected outputs in `contract/tokenizer_cases.json`. The cases are synthetic tokenizer examples, not evaluation questions. See [AGENTS.md](../../AGENTS.md) for the commands.

**Local prototype measurement:** all 35 contract cases passed on Python 3.12.10 and Node.js 24.14.0. An independent streaming comparison matched the token arrays for all 4,987 catalog passages, producing 247,756 token occurrences. Three retained passages produced empty token lists; these are not removed by the tokenizer. The catalog hash remained unchanged. This measures tokenization consistency on the current snapshot, not model quality.

**Known compatibility limitation:** the tested Python uses Unicode 15.0 and Node.js uses Unicode 17.0. For example, U+1CCD6 produced no tokens in Python but `a` in Node.js because the newer Unicode database defines its compatibility decomposition. The approved normalization algorithm is unchanged. Before claiming equivalence for arbitrary Unicode input, decide how to align normalization versions and extend the contract. Browser compatibility has not yet been measured.

**Network 2 comes in last.** At first, the order comes from hybrid search. Network 2 is trained once there are enough ratings, and it stays only if it improves the results.

Network 1 is still trained on general English Wikipedia text. A few hundred articles are not enough to learn the language.

## How it is measured

About 60 final test questions, written and fixed before model results are seen. They must not be used during the experimental milestones, including to select or curate articles:

| Kind | Number |
|---|---|
| Direct (who, what, when, where) | 30 |
| Indirect | 20 |
| No answer in the catalog | 10 |

Another set of about 30 questions is used for validation, to set weights and the "not found" threshold and investigate failures during the experimental milestones. Development questions may also be used for debugging. Neither source may include questions from the final test set. Keep the final test untouched until the stable candidate is ready for formal evaluation.

Three systems answer the same questions: keyword search alone, a pretrained embedding model and Shiori. Results are shown by kind of question, because an overall average would hide the indirect ones.

With 20 indirect questions, each one is worth 5 percentage points. Small differences may be chance and must not be presented as an improvement.

## Finished when

- [ ] The list of articles has been reviewed by hand.
- [ ] Every displayed passage is identical to the catalog and links to its article.
- [ ] The website answers in the browser, with no server.
- [ ] The three systems have been measured with the same test.
- [ ] The scoreboard is published, including where Shiori loses.

Beating keyword search on indirect questions is the **goal**. Measuring and explaining the result, whatever it is, is what **finishes** the step.
