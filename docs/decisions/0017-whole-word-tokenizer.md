# 0017: Whole-word tokenizer

**Status:** accepted on December 27, 2026

## Context
The tokenizer cuts text into the units the system reads. It must exist in Python (training) and in JavaScript (website) with identical results. A difference between them worsens the answers without raising any error, which makes this the project's biggest technical risk.

## Decision
Each token is a whole word. Both languages apply the same rules, in this order:

1. Normalize the text with Unicode NFKD, which separates letters from their accents.
2. Remove the accents (characters U+0300 to U+036F).
3. Convert to lowercase.
4. Turn the curly apostrophe (’) into a straight one (').
5. Remove the possessive `'s` at the end of words.
6. Keep each sequence of `a-z` and `0-9` as a token. Everything else separates words.

| Text | Tokens |
|---|---|
| Who was Oda Nobunaga? | `who` `was` `oda` `nobunaga` |
| Tokugawa shōgun | `tokugawa` `shogun` |
| Nobunaga's castle | `nobunaga` `castle` |
| Jun'ichirō | `jun` `ichiro` |
| Satsuma-Chōshū | `satsuma` `choshu` |

**Vocabulary:** 50,000 words. Part of it is reserved for words from the Japanese history catalog, so that names like "Sekigahara" get in even though they are rare in the rest of Wikipedia. Proposed split: 40,000 frequent words in general and up to 10,000 from the catalog.

**Words outside the vocabulary** are ignored by Network 1. Keyword search still finds them if they appear in the catalog.

## Why
- The rules fit in a few lines and are easy to compare between languages.
- Keyword search needs whole words anyway: one tokenizer serves both searches.
- Shiori only has to find text. Models that write need word pieces so they can form any word.
- Limiting tokens to `a-z` and `0-9` avoids differences in how each language classifies letters.

A first check ran these rules on 16 difficult cases (accents, Japanese characters, apostrophes, full-width letters) with Python 3.13 and Node.js 22. The results were identical. This does not replace the tests in `contract/`.

## Alternatives

| Alternative | Why not |
|---|---|
| Word pieces (BPE, WordPiece) | Handle rare words and some typos better, but are harder to keep identical in two languages |
| Single characters | No unknown words, but averaging letters says almost nothing about meaning |
| Reducing words to their root (stemming) | Would join "shogun" and "shoguns", but adds rules that make mistakes with Japanese names |

## Consequences
- "shogun" and "shoguns" are different tokens. Network 1 may learn that they are close; keyword search will not.
- Typos usually produce unknown words.
- Questions written in Japanese characters produce no tokens and get "not found".
- Letters that do not separate from their marks, such as "ß" and "æ", are lost. They are rare in this subject.
- Numbers with a comma are split: "1,603" becomes `1` and `603`.

## When to revisit
If evaluation shows that plurals or typos cause many errors. Changing the tokenizer requires retraining Network 1 and rebuilding the package.
