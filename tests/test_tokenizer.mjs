// SPDX-License-Identifier: GPL-3.0-only
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

import { tokenize } from "../site/src/tokenizer.js";

const cases = JSON.parse(readFileSync(
    new URL("../contract/tokenizer_cases.json", import.meta.url), "utf8",
));

assert.ok(cases.length > 0);

for (const { name, text, tokens } of cases) {
    test(name, () => assert.deepEqual(tokenize(text), tokens));
}
