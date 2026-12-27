# SPDX-License-Identifier: GPL-3.0-only
"""Passage catalog tests with synthetic cleaned articles."""

import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from pipeline import download, split_passages


def article(article_id=1):
    return {
        "id": article_id,
        "title": "Synthetic article",
        "url": "https://example.org/article",
        "revision": 42,
        "revision_url": "https://example.org/revision/42",
        "revision_timestamp": "2026-01-01T00:00:00Z",
        "selection_status": "provisional",
        "sections": [
            {"heading": None, "level": 0, "path": [], "paragraphs": ["Unchanged  text. 日本", "Same text."]},
            {"heading": "Early years", "level": 3, "path": ["History", "Early years"], "paragraphs": ["Same text."]},
        ],
        "cleaning": {"paragraph_count": 3},
    }


class PassageTests(unittest.TestCase):
    def test_one_passage_per_paragraph_and_source(self):
        source = article()
        passages = list(split_passages.split_article(source))
        self.assertEqual([p["text"] for p in passages], ["Unchanged  text. 日本", "Same text.", "Same text."])
        self.assertEqual([p["id"] for p in passages], ["1:42:0:0", "1:42:0:1", "1:42:1:0"])
        self.assertEqual(passages[0]["section_path"], [])
        self.assertIsNone(passages[0]["section_heading"])
        self.assertEqual(passages[2]["section_path"], ["History", "Early years"])
        self.assertEqual(passages[2]["section_level"], 3)
        self.assertEqual(passages[2]["section_index"], 1)
        self.assertEqual(passages[2]["paragraph_index"], 0)
        for passage in passages:
            self.assertEqual(passage["article_id"], source["id"])
            self.assertEqual(passage["article_title"], source["title"])
            for key in ("url", "revision", "revision_url", "revision_timestamp", "selection_status"):
                self.assertEqual(passage[key], source[key])

    def test_long_paragraph_is_not_truncated(self):
        source = article()
        paragraph = "A sentence. " * 500 + "End."
        source["sections"][0]["paragraphs"][0] = paragraph
        self.assertEqual(next(split_passages.split_article(source))["text"], paragraph)

    def test_catalog_is_deterministic_and_preserves_input(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            empty = article(2)
            empty["sections"] = []
            empty["cleaning"]["paragraph_count"] = 0
            source = folder / "articles.jsonl"
            download.save_lines(source, [article(), empty, article(3)])
            original = source.read_bytes()
            with redirect_stdout(StringIO()):
                stats = split_passages.build_catalog(folder, folder)
                output = folder / "passages.jsonl"
                first_run = output.read_bytes()
                split_passages.build_catalog(folder, folder)
            self.assertEqual(stats, {"articles": 3, "passages": 6, "empty_articles": 1})
            self.assertEqual(output.read_bytes(), first_run)
            self.assertEqual(source.read_bytes(), original)
            self.assertEqual(len({p["id"] for p in download.read_lines(output)}), 6)

    def test_invalid_input_does_not_replace_existing_catalog(self):
        blank = article(2)
        blank["sections"][0]["paragraphs"][0] = "  "
        wrong_count = article(2)
        wrong_count["cleaning"]["paragraph_count"] = 99
        cases = [[], [article(), article()], [article(), blank], [article(), wrong_count]]
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            output = folder / "passages.jsonl"
            for records in cases:
                with self.subTest(records=len(records)):
                    output.write_bytes(b"existing catalog\n")
                    download.save_lines(folder / "articles.jsonl", records)
                    with self.assertRaises(SystemExit):
                        split_passages.build_catalog(folder, folder)
                    self.assertEqual(output.read_bytes(), b"existing catalog\n")
                    self.assertFalse((folder / "passages.jsonl.tmp").exists())


if __name__ == "__main__":
    unittest.main()
