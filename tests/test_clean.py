# SPDX-License-Identifier: GPL-3.0-only
"""Tests use synthetic wikitext rather than downloaded article text."""

import tempfile
import unittest
from pathlib import Path

from pipeline import clean, download


def article(content):
    return {
        "id": 1,
        "title": "Synthetic article",
        "url": "https://example.org/article",
        "revision": 42,
        "revision_url": "https://example.org/revision/42",
        "candidate_title": "Synthetic article",
        "selection_status": "provisional",
        "revision_timestamp": "2026-01-01T00:00:00Z",
        "content_model": "wikitext",
        "content": content,
    }


class CleanTests(unittest.TestCase):
    def setUp(self):
        self.settings = clean.load_settings()

    def test_prose_structure_links_and_source(self):
        source = article(
            "{{Infobox|name={{nested|example}}}}\n"
            "'''A person''' visited [[Kyoto|the city]].<ref>Source</ref>\n\n"
            "A second paragraph.\n"
            "== History ==\n"
            "The province was [[Province]].\n"
            "=== Early years ===\n"
            "The name was {{lang|ja|日本}}.\n"
            "== References ==\n"
            "A citation [[Excluded]].\n"
            "=== Notes ===\n"
            "An excluded subsection.\n"
            "== Legacy ==\n"
            "The legacy was documented."
        )
        result = clean.clean_article(source, self.settings)
        self.assertEqual(result["sections"][0]["paragraphs"], [
            "A person visited the city.", "A second paragraph."
        ])
        self.assertEqual(result["sections"][0]["heading"], None)
        self.assertEqual(result["sections"][2]["path"], ["History", "Early years"])
        self.assertEqual(result["sections"][2]["paragraphs"], ["The name was 日本."])
        self.assertEqual([s["heading"] for s in result["sections"]], [None, "History", "Early years", "Legacy"])
        self.assertEqual(result["links"], ["Kyoto", "Province"])
        self.assertEqual(result["revision"], source["revision"])
        self.assertEqual(result["url"], source["url"])
        self.assertEqual(result["revision_url"], source["revision_url"])
        self.assertNotIn("content", result)
        self.assertIn("{{Infobox", source["content"])

    def test_remove_tables_files_categories_and_comments(self):
        source = article(
            "First sentence.\n\n"
            "{| class=\"wikitable\"\n| cell contents\n|}\n"
            "[[File:Example.jpg|Caption text]]\n"
            "<!-- Hidden comment -->\n"
            "Second sentence. [[Category:Test]]"
        )
        result = clean.clean_article(source, self.settings)
        self.assertEqual(result["sections"][0]["paragraphs"], ["First sentence.", "Second sentence."])
        self.assertEqual(result["links"], [])

    def test_inline_unknown_template_omits_entire_paragraph(self):
        source = article(
            "A date was {{unknown|1600}} in [[Discarded]].\n\n"
            "A fact in [[Retained]] remains.<ref>source</ref>{{sfn|Author|2000}}"
        )
        result = clean.clean_article(source, self.settings)
        self.assertEqual(result["sections"][0]["paragraphs"], ["A fact in Retained remains."])
        self.assertEqual(result["links"], ["Retained"])
        self.assertEqual(result["cleaning"]["omitted_inline_template_paragraphs"], 1)

    def test_visible_link_labels_and_normalized_whitespace(self):
        result = clean.clean_article(article(
            "A&nbsp;test [[Example_page#Section|label]] and [https://example.org visible link].\n"
            "A line continues."
        ), self.settings)
        self.assertEqual(result["sections"][0]["paragraphs"], [
            "A test label and visible link. A line continues."
        ])
        self.assertEqual(result["links"], ["Example page"])

    def test_empty_prose_stays_a_traceable_record(self):
        result = clean.clean_article(article("{{Infobox|name=Example}}"), self.settings)
        self.assertEqual(result["sections"], [])
        self.assertEqual(result["cleaning"]["paragraph_count"], 0)
        self.assertEqual(result["revision"], 42)

    def test_collection_validates_input_and_preserves_raw(self):
        source = article("A retained paragraph.")
        link = {key: source[key] for key in (
            "id", "title", "url", "revision", "revision_url", "candidate_title", "selection_status"
        )}
        with tempfile.TemporaryDirectory() as directory:
            raw = Path(directory) / "raw"
            processed = Path(directory) / "processed"
            raw.mkdir()
            download.save_lines(raw / "links.jsonl", [link])
            download.save_lines(raw / "articles.jsonl", [source])
            before = (raw / "articles.jsonl").read_bytes()
            stats = clean.clean_collection(raw, processed, self.settings)
            self.assertEqual(stats["articles"], 1)
            self.assertEqual(stats["paragraphs"], 1)
            self.assertEqual((raw / "articles.jsonl").read_bytes(), before)
            output = list(download.read_lines(processed / "articles.jsonl"))
            self.assertEqual(output[0]["sections"][0]["paragraphs"], ["A retained paragraph."])
            download.save_lines(raw / "articles.jsonl", [])
            with self.assertRaisesRegex(SystemExit, "incomplete"):
                clean.clean_collection(raw, processed, self.settings)
            self.assertEqual(list(download.read_lines(processed / "articles.jsonl")), output)


if __name__ == "__main__":
    unittest.main()
