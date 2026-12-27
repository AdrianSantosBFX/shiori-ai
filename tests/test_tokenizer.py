# SPDX-License-Identifier: GPL-3.0-only
"""Verify Python against the same tokenizer contract as the website."""

import json
import unittest
from pathlib import Path

from pipeline.tokenizer import tokenize


class TokenizerTests(unittest.TestCase):
    def test_shared_contract(self):
        path = Path(__file__).resolve().parents[1] / "contract" / "tokenizer_cases.json"
        with path.open(encoding="utf-8") as file:
            cases = json.load(file)
        self.assertTrue(cases)
        for case in cases:
            with self.subTest(case=case["name"]):
                self.assertEqual(tokenize(case["text"]), case["tokens"])


if __name__ == "__main__":
    unittest.main()
