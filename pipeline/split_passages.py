# SPDX-License-Identifier: GPL-3.0-only
"""Build a passage catalog from the cleaned article paragraphs (ADR 0023)."""

import argparse
import tomllib
from pathlib import Path

from pipeline.download import PROJECT_ROOT, read_lines, save_lines


def load_settings():
    with (PROJECT_ROOT / "config.toml").open("rb") as file:
        return tomllib.load(file)["passages"]


def split_article(article):
    """Yield one unchanged paragraph with its source and catalog location."""
    article_id = article["id"]
    revision = article["revision"]
    for section_index, section in enumerate(article["sections"]):
        for paragraph_index, paragraph in enumerate(section["paragraphs"]):
            if not isinstance(paragraph, str) or not paragraph.strip():
                raise ValueError("Expected a non-empty cleaned paragraph")
            yield {
                "id": f"{article_id}:{revision}:{section_index}:{paragraph_index}",
                "article_id": article_id,
                "article_title": article["title"],
                "url": article["url"],
                "revision": revision,
                "revision_url": article["revision_url"],
                "revision_timestamp": article["revision_timestamp"],
                "selection_status": article["selection_status"],
                "section_heading": section["heading"],
                "section_level": section["level"],
                "section_path": section["path"],
                "section_index": section_index,
                "paragraph_index": paragraph_index,
                "text": paragraph,
            }


def build_catalog(input_folder, output_folder):
    source = input_folder / "articles.jsonl"
    if not source.is_file():
        raise SystemExit("Cleaned articles not found. Run pipeline.clean first.")
    stats = {"articles": 0, "passages": 0, "empty_articles": 0}
    seen = set()

    def records():
        for number, article in enumerate(read_lines(source), 1):
            try:
                article_id = article["id"]
                revision = article["revision"]
                if any(type(value) is not int or value <= 0 for value in (article_id, revision)):
                    raise ValueError("Expected positive integer article and revision IDs")
                if article_id in seen:
                    raise ValueError("Duplicate article ID")
                seen.add(article_id)
                stats["articles"] += 1
                count = 0
                for passage in split_article(article):
                    count += 1
                    yield passage
                if count != article["cleaning"]["paragraph_count"]:
                    raise ValueError("Paragraph count does not match cleaning metadata")
                stats["passages"] += count
                stats["empty_articles"] += count == 0
            except (KeyError, TypeError, ValueError) as error:
                raise SystemExit(f"Invalid cleaned article in {source}, line {number}: {error}") from error
        if not stats["passages"]:
            raise SystemExit("No passages found. Check the cleaned collection.")

    output_folder.mkdir(parents=True, exist_ok=True)
    output = output_folder / "passages.jsonl"
    # Do not replace a prior catalog until every source record has been read.
    save_lines(output, records())
    print(f"Articles read: {stats['articles']}")
    print(f"Passages: {stats['passages']}")
    print(f"Articles without passages: {stats['empty_articles']}")
    print(f"Output: {output}")
    return stats


def main():
    settings = load_settings()
    parser = argparse.ArgumentParser(description="Build the one-paragraph passage catalog.")
    parser.add_argument("--input-folder", type=Path, default=Path(settings["input_dir"]))
    parser.add_argument("--output-folder", type=Path, default=Path(settings["output_dir"]))
    options = parser.parse_args()
    processed_root = (PROJECT_ROOT / "data/processed").resolve()
    input_folder = (PROJECT_ROOT / options.input_folder).resolve()
    output_folder = (PROJECT_ROOT / options.output_folder).resolve()
    if not processed_root.is_relative_to(PROJECT_ROOT) or not input_folder.is_relative_to(processed_root):
        parser.error("--input-folder must be inside the project's data/processed directory")
    if not output_folder.is_relative_to(processed_root):
        parser.error("--output-folder must be inside the project's data/processed directory")
    build_catalog(input_folder, output_folder)


if __name__ == "__main__":
    main()
