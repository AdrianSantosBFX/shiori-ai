# 0016: GPL 3.0 for the code

**Status:** accepted on December 27, 2026

## Context
The repository is public. Without a license, people can read the code but are generally not given permission to reuse it. The project aims to be truly open source.

## Decision
The code is licensed under the **GNU General Public License, version 3 only** (`GPL-3.0-only`). The full text is in [LICENSE](../../LICENSE).

## Why
- Anyone can use, study, change and share the code, including commercially.
- Whoever distributes a modified version must also share its source under the GPL. Improvements that are distributed stay open.
- It fits the project's purpose: showing openly how an AI is made.

## What it covers

| Part | License |
|---|---|
| Code and documentation | GPL 3.0 |
| Wikipedia passages in the catalog | CC BY-SA, as in the source |
| Libraries used by the project | Their own licenses |
| Trained model files | CC BY-SA 4.0 ([0018](0018-cc-by-sa-for-the-trained-model.md)) |

The catalog is distributed as separate data, with its own notice in the package manifest and on the website.

## Alternatives

| Alternative | Why not |
|---|---|
| MIT | Simpler and more widely accepted by companies, but allows closed versions |
| Apache 2.0 | Like MIT in this respect, with patent terms |
| AGPL 3.0 | Also covers modified versions used over a network without distribution. Shiori's code is delivered to the browser, so the GPL is enough for the current design |
| GPL 3.0 "or later" | Would automatically accept future versions of the license, whose terms are not known yet |

## Consequences
- Some companies avoid GPL code, so fewer of them may reuse it. Reading it and assessing the author's work is not affected.
- New dependencies must have a license compatible with GPL 3.0. The planned ones use permissive licenses, to be checked again when they are added.
- The website must offer its source code. A visible link to the repository does this.
- If other people contribute, changing the license later requires their agreement.

This record explains the choice and is not legal advice.

## When to revisit
If the project becomes a library meant for use inside other products.
