// SPDX-License-Identifier: GPL-3.0-only
// Keep these rules in the same order as pipeline/tokenizer.py (ADR 0017).

export function tokenize(text) {
    text = text.normalize("NFKD");
    text = text.replace(/[\u0300-\u036f]/g, "");
    text = text.toLowerCase();
    text = text.replace(/\u2019/g, "'");
    // Explicit ASCII boundaries avoid different Unicode word-boundary rules.
    text = text.replace(/(?<=[a-z0-9])'s(?![a-z0-9])/g, "");
    return text.match(/[a-z0-9]+/g) ?? [];
}
