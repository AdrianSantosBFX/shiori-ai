# Architecture

## Summary

Shiori uses an **offline pipeline with a static application**. The heavy work happens beforehand, in Python, and produces a package of files. The website reads that package and does everything in the browser.

```mermaid
flowchart TD
    subgraph offline["OFFLINE (Python)"]
        A[English Wikipedia] --> B[Clean]
        B --> C[Training text]
        B --> D[Filter: Japanese history]
        D --> E[Passage catalog]
        C --> F[Train Network 1]
        F --> G[Catalog vectors]
        E --> G
        H[Human ratings] --> I[Train Network 2]
        G --> I
        G --> J{Evaluation: better?}
        I --> J
    end
    J -->|yes| K[Versioned package]
    subgraph online["ONLINE (browser)"]
        L[Question] --> M[Hybrid search]
        M --> N[Network 2 picks the sentence]
        N --> O{Confident enough?}
        O -->|yes| P[Passage, article and related reading]
        O -->|no| Q[Not found]
    end
    K --> M
    K --> N
```

## Offline side

| Step | Input | Output |
|---|---|---|
| Download | Official Wikipedia data (pinned API revisions for the step 1 answer catalog; dump is an option for broader training) | Raw file |
| Clean | Raw file | Ordered sections and paragraphs, internal links and pinned source metadata, without markup, tables or references |
| Filter | Clean text | Articles on Japanese history |
| Split | Cleaned in-scope articles | One complete paragraph per passage, with deterministic ID, source revision, title, section and link ([0023](decisions/0023-paragraph-as-passage.md)) |
| Train Network 1 | English Wikipedia text | Embedding table |
| Train Network 2 | Human ratings | Ranker weights |
| Evaluate | Test questions | Scoreboard for the version |
| Package | Approved models and catalog | Versioned package |

Network 1 can be trained on Kaggle's free GPU. The other steps run on a laptop.

For the step 1 provisional catalog, [decision 0022](decisions/0022-collect-step-one-with-pinned-wikipedia-revisions.md) defines a small API-based collection of full, pinned article revisions. This collection is separate from the broader training text, whose source and sample size are still open questions.

### The size of the source

The compressed dump of the English Wikipedia's current articles was about 26 GB in June 2026 ([Wikimedia list](https://meta.wikimedia.org/wiki/Data_dump_torrents)). Two rules follow:

- **Every step reads the dump as a stream**, one article at a time. It never fits in memory.
- **Training can use a sample.** Network 1 is small and may not benefit from every article. The sample must include all of the Japanese history articles. Its size is an open question.

### Network 1: embeddings

Turns a text into a vector.

```
text → tokens → row of each token in the table → average → vector
```

Tokens are whole words, in lowercase and without accents ([decision 0017](decisions/0017-whole-word-tokenizer.md)).

The Python and JavaScript tokenizers both expose `tokenize(text)` and are verified using the same expected outputs in `contract/tokenizer_cases.json` (NFR-03). Tokens are an intermediate search and training representation; the original catalog text is kept unchanged.

It learns from pairs Wikipedia already provides:

- title ↔ first paragraph;
- section title ↔ section text;
- article ↔ linked article.

Training pulls true pairs together and pushes random pairs apart (contrastive learning).

Proposed starting size: 50,000 words × 128 numbers = **6.4 million parameters**, about 6 MB at 8 bits per number.

**Limitation:** the average ignores word order. "A attacked B" and "B attacked A" produce the same vector.

### Network 2: ranker

Gives each candidate sentence a chance of answering the question. It receives four clues:

1. similarity between the question and sentence vectors;
2. keyword search score;
3. presence of the kind of information asked for (for example, a date when the question is "when");
4. position of the sentence in the article.

```
4 clues → 16 neurons (ReLU) → 1 output (sigmoid): 0 to 100%
```

That is **97 parameters**: (4 × 16 + 16) + (16 + 1). Being this small, it can learn from hundreds of ratings.

Until there are enough ratings, the order comes from hybrid search alone.

## The package

It is the only link between the two sides. Planned contents:

| Item | Contents |
|---|---|
| Manifest | Version, date of the Wikipedia copy, sizes, scoreboard, credits and the license of each part |
| Vocabulary | List of tokens |
| Embeddings | Network 1 table compressed to 8 bits |
| Ranker | Network 2 weights |
| Catalog | Passages, titles, sections, links and related articles |
| Vectors | Precomputed vector of each passage |
| Word index | Data for keyword search |

Working estimate: 10,000 to 30,000 passages and 15 to 35 MB before compression, to be confirmed once the catalog exists. This is for the full project; [step 1](steps/step-1-unification-of-japan.md) should be much smaller.

## Online side

1. On the first visit, the browser downloads the package.
2. The question is split into tokens and becomes a vector.
3. Hybrid search compares the question with every passage and keeps the best.
4. Network 2 scores each sentence of the selected passages.
5. If the best score is above the threshold, the answer is shown. If not, "not found" is shown.

The networks are simple enough to run in plain JavaScript, without an AI library.

## Improvement cycle

```
ask → rate (👍/👎) → retrain → measure → publish only if better
```

Each answer gets two ratings: **did the passage answer?** and **is the article useful?** Rating happens in a local tool, not on the public website.

## How quality is measured

| Measure | Question it answers |
|---|---|
| Article accuracy | Was the right article among the top 3? |
| Passage accuracy | Does the chosen sentence answer the question? |
| Correct refusal | Did it say "not found" when there was no answer? |
| Wrong refusal | Did it say "not found" when there was one? |

The scoreboard compares Shiori with two baselines: keyword search alone and a pretrained embedding model.

## Risks

| Risk | How it is handled |
|---|---|
| A tokenizer that differs between Python and JavaScript worsens results without raising an error | Shared cases in `contract/`, tested on both sides |
| Spelling variants (shogun, shōgun; Tōkyō, Tokyo) | Accents removed by the tokenizer; synonyms from Wikipedia redirects |
| Name order (Oda Nobunaga, Nobunaga Oda) | Averaging and keyword search both ignore order |
| Wikipedia categories lead to unrelated subjects, such as anime | Depth limit and exclusion list in the filter |
| The dump is too large for the laptop | Streaming and sampled training |
| Memorizing the ratings (overfitting) | Separate training, validation and test data |
| A package file above the hosting limit of 25 MiB | Split large files when building the package |
| Losing the human ratings | Keeping them in Git |

## When this architecture would stop fitting

- Millions of passages: a vector database and a server.
- Public ratings: a backend and spam protection.
- Answers that combine several articles: a generative model.

None of these is in the current scope.
