# Requirements

**Functional requirements** say what Shiori does. **Non-functional requirements** say how well it must do it.

Priorities:

- **Must:** version 1 is not published without it.
- **Should:** important, but version 1 can ship without it.
- **Could:** a nice addition if everything else is done.

Numbers marked *target* are goals. None has been measured yet.

## Functional requirements

### For the person asking (website)

| ID | Requirement | Priority | Done when |
|---|---|---|---|
| FR-01 | Accept a question typed in English | Must | Enter and the button both send it; an empty question does nothing |
| FR-02 | Show the best passage, unchanged, with the chosen sentence highlighted | Must | The text is identical to the catalog entry |
| FR-03 | Show the title of the source article and a link to it | Must | No answer appears without a link |
| FR-04 | Say "not found" when no passage is good enough | Must | Unrelated questions can produce this result |
| FR-05 | Show loading progress and a clear message if loading fails | Must | The person never faces a blank page |
| FR-06 | Show the package version, the date of the Wikipedia copy, the content license and a link to the source code | Must | All four are visible on the website |
| FR-07 | Recommend up to 3 related articles | Should | Each has a title and a link |
| FR-08 | Show the other passages among the top 3 results | Should | The person can open them when the first is wrong |
| FR-09 | Offer example questions | Should | One click fills in and sends the question |
| FR-10 | Show the evaluation scoreboard | Should | It matches the published package |
| FR-11 | Explain why a passage was chosen, using the four clues | Could | The four values are shown in plain language |

### For the author (pipeline and local tools)

| ID | Requirement | Priority | Done when |
|---|---|---|---|
| FR-12 | Turn official English Wikipedia content into a catalog of Japanese history passages (dump or, for step 1, official API per [0022](decisions/0022-collect-step-one-with-pinned-wikipedia-revisions.md)) | Must | Each passage keeps its article, section and link |
| FR-13 | Train Network 1 | Must | Produces the embedding table and records the settings used |
| FR-14 | Rate answers locally with 👍, 👎 or "skip", for the passage and for the article | Must | Each rating is saved as one line, with question, passage, date and version |
| FR-15 | Train Network 2 with the ratings | Must | Works without ratings by falling back to hybrid search |
| FR-16 | Evaluate a version against the baselines and the previous version | Must | Produces a scoreboard with the four measures |
| FR-17 | Build a numbered package | Must | Refuses to mark a version as publishable if it did worse than the previous one |

## Non-functional requirements

| ID | Category | Requirement | How it is checked |
|---|---|---|---|
| NFR-01 | Cost | Running and publishing the project costs nothing | No paid service in use |
| NFR-02 | Fidelity | 100% of displayed passages exist word for word in the catalog | Automated test |
| NFR-03 | Consistency | The tokenizer gives identical results in Python and JavaScript | 100% of the cases in `contract/` pass on both sides |
| NFR-04 | Quality | Shiori beats keyword search alone in article accuracy | Scoreboard. If it does not, the result is published and explained |
| NFR-05 | Speed | *Target:* answer in up to 200 ms on a laptop and 500 ms on an ordinary phone, once loaded | Measured in the browser |
| NFR-06 | Size | *Target:* first visit downloads up to 25 MB, compressed. No single file above 25 MiB | Checked when the package is built |
| NFR-07 | Memory | The pipeline runs on a computer with 8 GB of RAM. *Target:* peak of 4 GB | Measured at each step |
| NFR-08 | Reproducibility | Same data, settings and seed give the same catalog and an equivalent scoreboard | Repeated runs. Exact equality is not required for GPU training |
| NFR-09 | Privacy | Questions never leave the browser; no tracking and no cookies | Network panel shows no request after loading |
| NFR-10 | Security | Catalog text and questions are inserted as text, never as HTML | Automated test with a passage containing HTML tags |
| NFR-11 | Accessibility | Works with keyboard only, on small screens and with readable contrast (WCAG 2.2 AA as the reference) | Manual check and an automated audit |
| NFR-12 | Compatibility | Works in the current versions of Chrome, Edge, Firefox and Safari | Manual check |
| NFR-13 | Explainability | Every step has a short document or comment explaining why it exists | Review before each version |

### Why there is no accuracy target yet

Any number chosen now would be a guess. The two baselines are measured first, and the target comes from them. Until then, the requirement is relative: beat keyword search (NFR-04).

## Version 1

Version 1 is every **Must** requirement, applied to the subject of [step 1](steps/step-1-unification-of-japan.md): the unification of Japan. In one sentence: a person asks a question in the browser and gets a real passage with its source, or "not found", and the author can prove how often that works.

Experimental milestones before version 1 can use a provisional catalog and may not yet satisfy every Must requirement. This does not waive any requirement for the stable release or the final evaluation. The development and curation strategy is recorded in [decision 0021](decisions/0021-prototype-first-development-and-data-curation.md).

What is inside and outside the scope, and why, is in [decision 0015](decisions/0015-scope.md). The languages and tools are in [decision 0014](decisions/0014-languages-and-tools.md).
