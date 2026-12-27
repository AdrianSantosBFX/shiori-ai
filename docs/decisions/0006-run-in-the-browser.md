# 0006: Run in the browser, with no server

**Status:** accepted on December 27, 2026

## Context
The project cannot have any cost. At the same time, a recruiter must be able to try it with one click.

## Decision
The website is static. The browser downloads the package and does all the math in plain JavaScript, without an AI library.

## Why
- Zero cost and no server to maintain.
- Questions never leave the person's computer.
- The networks are small: additions and multiplications are enough.
- "An AI trained from scratch, running in your browser" makes a strong demo.

## Alternatives

| Alternative | Why not |
|---|---|
| Our own Python API | Needs a server and maintenance; free plans usually have limits |
| Hugging Face Spaces | Checked in December 2026: Spaces that run code (Gradio or Docker) require a paid plan; only static ones are free |
| Local only, with no demo | Almost nobody would install it to try it |
| Converting to ONNX | Useful for complex networks; here it would only add a dependency |

## Consequences
- The model and the catalog must be small.
- There is a download on the first visit.
- The tokenizer must exist in Python and in JavaScript with identical results. **This is the project's biggest technical risk.**
- The model files are public, which is fine for an open source project.

## When to revisit
If the package becomes too large or the model starts to need a GPU.
