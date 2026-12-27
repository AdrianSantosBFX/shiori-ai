# SPDX-License-Identifier: GPL-3.0-only
"""Whole-word tokenizer shared by training and keyword search (ADR 0017)."""

import re
import unicodedata


def tokenize(text: str) -> list[str]:
    """Return ordered ASCII word tokens without modifying the source text."""
    text = unicodedata.normalize("NFKD", text)
    text = re.sub(r"[\u0300-\u036f]", "", text)
    text = text.lower()
    text = text.replace("\u2019", "'")
    # Explicit ASCII boundaries avoid different Unicode word-boundary rules.
    text = re.sub(r"(?<=[a-z0-9])'s(?![a-z0-9])", "", text)
    return re.findall(r"[a-z0-9]+", text)
