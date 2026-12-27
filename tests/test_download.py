# SPDX-License-Identifier: GPL-3.0-only
"""Offline tests of the collector. All Wikipedia responses are synthetic."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from pipeline import download


CONTACT = "https://example.org/test"


def page(title, page_id, revision, **extra):
    return {
        "title": title,
        "pageid": page_id,
        "lastrevid": revision,
        "fullurl": f"https://en.wikipedia.org/wiki/{title}",
        "ns": 0,
        "contentmodel": "wikitext",
        **extra,
    }


def link(page_id, revision):
    return {
        "id": page_id,
        "title": f"Example_{page_id}",
        "url": f"https://en.wikipedia.org/wiki/Example_{page_id}",
        "revision": revision,
        "revision_url": f"https://en.wikipedia.org/w/index.php?oldid={revision}",
        "candidate_title": f"Example_{page_id}",
        "selection_status": "provisional",
    }


def revision_response(article, content="Introduction.\n== History ==\nFull article text."):
    return {
        "query": {
            "pages": [{
                "pageid": article["id"],
                "ns": 0,
                "revisions": [{
                    "revid": article["revision"],
                    "timestamp": "2026-01-01T00:00:00Z",
                    "slots": {"main": {"contentmodel": "wikitext", "content": content}},
                }],
            }],
        },
    }


class DownloadTests(unittest.TestCase):
    def setUp(self):
        self.settings = download.load_settings()

    def test_title_resolution_and_duplicate_ids(self):
        self.settings["candidate_titles"] = ["Alias", "First", "Missing", "Disambiguation", "Second"]
        response = {"query": {
            "redirects": [{"from": "Alias", "to": "First"}],
            "pages": [
                page("Second", 2, 22),
                page("Disambiguation", 3, 33, pageprops={"disambiguation": ""}),
                {"title": "Missing", "ns": 0, "missing": True},
                page("First", 1, 11),
            ],
        }}
        with patch.object(download, "call", return_value=response):
            result = download.list_articles(2, CONTACT, self.settings)
        self.assertEqual([item["id"] for item in result], [1, 2])
        self.assertEqual(result[0]["candidate_title"], "Alias")
        self.assertEqual(result[0]["selection_status"], "provisional")

    def test_section_redirect_is_rejected(self):
        response = {"query": {
            "redirects": [{"from": "Part", "to": "Whole", "tofragment": "Section"}],
            "pages": [page("Whole", 1, 11)],
        }}
        with patch.object(download, "call", return_value=response):
            self.assertEqual(list(download.resolve_titles(["Part"], CONTACT, self.settings)), [])

    def test_insufficient_candidates_fails_clearly(self):
        self.settings["candidate_titles"] = ["Missing"]
        response = {"query": {"pages": [{"title": "Missing", "ns": 0, "missing": True}]}}
        with patch.object(download, "call", return_value=response):
            with self.assertRaisesRegex(SystemExit, "Only 0 of 1"):
                download.list_articles(1, CONTACT, self.settings)

    def test_full_content_and_pinned_revision(self):
        article = link(1, 11)
        text = "Introduction.\n== History ==\nFull article text with café."
        with patch.object(download, "call", return_value=revision_response(article, text)) as api:
            result = download.fetch_articles([article], CONTACT, self.settings)
        params = api.call_args.args[0]
        self.assertEqual(params["revids"], "11")
        self.assertNotIn("exintro", params)
        self.assertNotIn("titles", params)
        self.assertEqual(result[0]["content"], text)
        self.assertEqual(result[0]["revision"], 11)
        self.assertEqual(result[0]["revision_timestamp"], "2026-01-01T00:00:00Z")

    def test_incomplete_revision_is_not_saved(self):
        article = link(1, 11)
        with patch.object(download, "call", return_value=revision_response(article, "")):
            with self.assertRaisesRegex(SystemExit, "Missing or invalid full revisions"):
                download.fetch_articles([article], CONTACT, self.settings)

    def test_resume_uses_manifest_and_skips_completed_articles(self):
        self.settings["batch_size"] = 1
        first, second = link(1, 11), link(2, 22)
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            with patch.object(download, "list_articles", return_value=[first, second]), patch.object(
                download, "call", side_effect=[revision_response(first), SystemExit("Interrupted")]
            ):
                with self.assertRaisesRegex(SystemExit, "Interrupted"):
                    download.collect(folder, 2, CONTACT, self.settings)
            self.assertEqual(len(list(download.read_lines(folder / "articles.jsonl"))), 1)
            with patch.object(download, "list_articles") as discover, patch.object(
                download, "call", return_value=revision_response(second)
            ) as api:
                download.collect(folder, 2, CONTACT, self.settings)
                discover.assert_not_called()
                api.assert_called_once()
                self.assertEqual(api.call_args.args[0]["revids"], "22")
            with patch.object(download, "call") as api:
                download.collect(folder, 2, CONTACT, self.settings)
                api.assert_not_called()
            records = list(download.read_lines(folder / "articles.jsonl"))
            self.assertEqual([record["id"] for record in records], [1, 2])

    def test_incompatible_legacy_data_is_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            path = folder / "articles.jsonl"
            download.save_lines(path, [{"id": 1, "introduction": "Old format"}])
            before = path.read_bytes()
            with self.assertRaisesRegex(SystemExit, "no pinned title list"):
                download.collect(folder, 1, CONTACT, self.settings)
            self.assertEqual(path.read_bytes(), before)

    def test_atomic_write_preserves_previous_batch_on_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "articles.jsonl"
            download.save_lines(path, [{"id": 1}])

            def broken_batch():
                yield {"id": 2}
                raise RuntimeError("Interrupted")

            with self.assertRaises(RuntimeError):
                download.save_lines(path, broken_batch(), append=True)
            self.assertEqual(list(download.read_lines(path)), [{"id": 1}])


if __name__ == "__main__":
    unittest.main()
