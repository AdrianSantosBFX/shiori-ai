# Overview

## Goal

Build a small, understandable and free AI that answers direct questions about Japanese history with real passages from the English Wikipedia.

The project is also a portfolio piece for AI internships, in Brazil and abroad. It therefore needs to show three things:

- a model trained from scratch, not just a call to an API;
- technical decisions with stated reasons;
- quality that is **measured**, with versions compared.

## What it does

1. Takes a question in English.
2. Shows the passage that best answers it, with the sentence highlighted inside its paragraph.
3. Links to the article and recommends related ones.
4. Says "not found" when no passage is good enough.

## What it does not do

- It does not write its own answers or hold a conversation.
- It does not answer in other languages or about other subjects.
- It does not combine several articles into a conclusion.
- It does not give opinions or historical judgments.
- It does not learn live: improvements arrive in a new version.

The project is built in [steps](steps/README.md). The first one covers only the unification of Japan (1467–1615). The full project goes from prehistory to 1989. The full scope, with reasons, is in [decision 0015](decisions/0015-scope.md).

## Questions that should work

| Type | Example | Expectation |
|---|---|---|
| Who | Who was Oda Nobunaga? | Good |
| When | When did the Edo period begin? | Good |
| What | What was the Meiji Restoration? | Good |
| Where | Where did the Battle of Sekigahara take place? | Good |
| Why | Why did the shogunate fall? | Fair: it needs a passage that explains it |
| Comparison | Which shogunate was the most important? | Out of scope |

These are expectations and have not been measured.

## Known limits

- **Coverage:** some topics may have little or no content. Coverage has not been measured yet.
- **Source errors:** if Wikipedia is wrong, Shiori repeats the error. The link and the date of the copy make this transparent.
- **Missing context:** a sentence such as "he died in 1616" does not say who "he" is. That is why the whole paragraph is shown.
- **False premises:** asked "When did Napoleon conquer Japan?", it may return a passage that does not answer.

## Glossary

| Term | Meaning |
|---|---|
| **Token** | A piece of text the model processes |
| **Embedding (vector)** | A list of numbers that represents a text |
| **Passage** | A piece of an article stored in the catalog |
| **Catalog** | The set of passages that can appear as answers |
| **Network 1** | The network that turns text into a vector |
| **Network 2 (ranker)** | The network that picks the best sentence |
| **Package** | A published version: models, vectors and catalog |
| **Baseline** | A system used only for comparison, outside the product |

### The same idea without technical terms

A **puppy** sniffs the whole library and learns that "war" and "battle" smell alike. When a question arrives, it brings the cards with a similar smell. A friend with a **magnifying glass** brings the cards that contain the same words. A little **owl** picks the best one. If none fits, the answer is "not found".

The puppy is Network 1, the magnifying glass is keyword search and the owl is Network 2.
