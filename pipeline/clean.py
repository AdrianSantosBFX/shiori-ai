# SPDX-License-Identifier: GPL-3.0-only
"""Transform pinned Wikipedia wikitext into structured prose (FR-12)."""

import argparse
import re
import tomllib
from pathlib import Path

import mwparserfromhell
from mwparserfromhell.nodes import (
    Argument, Comment, ExternalLink, Heading, HTMLEntity, Tag, Template, Text, Wikilink,
)

from pipeline.download import PROJECT_ROOT, completed_ids, read_lines, save_lines


# Mark unsupported inline markup so a paragraph with missing prose is not
# silently presented as a faithful answer. Link markers retain only links in
# paragraphs that survive cleaning. Neither marker is written to the output.
UNEXPANDED = "\x00"
LINK_MARKER = re.compile(r"\x01(\d+)\x02")
STANDALONE_TEMPLATE = re.compile(r"(?m)^[ \t]*(?:\x00[ \t]*)+(?:\n|$)")
PARAGRAPH_BREAK = re.compile(r"\n[ \t]*\n+")
NON_PROSE_NAMESPACES = {
    "file", "image", "media", "category", "template", "portal", "wikipedia",
    "help", "special", "user", "talk", "draft", "module", "book",
}


def load_settings():
    with (PROJECT_ROOT / "config.toml").open("rb") as file:
        return tomllib.load(file)["cleaning"]


def unique(items):
    return list(dict.fromkeys(items))


def render_nodes(nodes, settings, link_targets):
    """Keep literal visible text; never expand arbitrary templates or generate prose."""
    parts = []
    for node in nodes:
        if isinstance(node, Text):
            parts.append(str(node))
        elif isinstance(node, HTMLEntity):
            parts.append(node.normalize())
        elif isinstance(node, Comment):
            continue
        elif isinstance(node, Wikilink):
            target = str(node.title).strip().lstrip(":")
            namespace = target.partition(":")[0].casefold()
            has_namespace = ":" in target
            if has_namespace and namespace in NON_PROSE_NAMESPACES:
                continue
            visible = (
                render_nodes(node.text.nodes, settings, link_targets)
                if node.text is not None else str(node.title).replace("_", " ")
            )
            parts.append(visible)
            article = target.split("#", 1)[0].replace("_", " ").strip()
            if article and not (has_namespace and re.fullmatch(r"[a-z-]{2,12}", namespace)):
                index = len(link_targets)
                link_targets.append(article)
                parts.append(f"\x01{index}\x02")
        elif isinstance(node, ExternalLink):
            if node.title is not None:
                parts.append(render_nodes(node.title.nodes, settings, link_targets))
        elif isinstance(node, Template):
            name = " ".join(str(node.name).replace("_", " ").split()).casefold()
            if name.startswith("cite ") or name in settings["citation_templates"]:
                continue
            # These common inline templates expose a literal text parameter.
            parameter = None
            if name in {"nihongo", "nowrap", "nobreak", "small", "abbr"}:
                parameter = "1"
            elif name == "lang":
                parameter = "2"
            if parameter and node.has(parameter):
                parts.append(render_nodes(node.get(parameter).value.nodes, settings, link_targets))
            else:
                parts.append(UNEXPANDED)
        elif isinstance(node, Tag):
            tag = str(node.tag).strip().casefold()
            if tag in settings["excluded_tags"]:
                if tag not in {"ref", "references"}:
                    parts.append("\n\n")
                continue
            if tag == "br":
                parts.append("\n")
            elif node.contents is not None:
                content = render_nodes(node.contents.nodes, settings, link_targets)
                if tag in {"p", "div", "blockquote", "poem", "li", "ul", "ol", "dl", "dt", "dd"}:
                    parts.append(f"\n\n{content}\n\n")
                else:
                    parts.append(content)
        elif isinstance(node, Argument):
            parts.append(UNEXPANDED)
        else:
            parts.append(UNEXPANDED)
    return "".join(parts)


def source_sections(wikitext):
    """Keep the lead and each heading exactly once, including its parent path."""
    path, nodes = [], []
    for node in mwparserfromhell.parse(wikitext).nodes:
        if isinstance(node, Heading):
            yield path.copy(), nodes
            nodes = []
            while path and path[-1][0] >= node.level:
                path.pop()
            heading = " ".join(node.title.strip_code().split())
            path.append((node.level, heading))
        else:
            nodes.append(node)
    yield path.copy(), nodes


def clean_section(nodes, settings):
    targets = []
    rendered = render_nodes(nodes, settings, targets)
    # Top-level standalone templates may be infoboxes, navigation or notices.
    # Remove them without treating the prose that follows as missing inline text.
    rendered = STANDALONE_TEMPLATE.sub("\n\n", rendered)
    paragraphs, links, omitted = [], [], 0
    for part in PARAGRAPH_BREAK.split(rendered):
        if UNEXPANDED in part:
            omitted += 1
            continue
        indexes = [int(match) for match in LINK_MARKER.findall(part)]
        text = " ".join(LINK_MARKER.sub("", part).split())
        if text:
            paragraphs.append(text)
            links.extend(targets[index] for index in indexes)
    return paragraphs, unique(links), omitted


def clean_article(article, settings):
    excluded_sections = {heading.casefold() for heading in settings["excluded_sections"]}
    sections, links, omitted = [], [], 0
    for path, nodes in source_sections(article["content"]):
        if any(heading.casefold() in excluded_sections for _, heading in path):
            continue
        paragraphs, section_links, skipped = clean_section(nodes, settings)
        omitted += skipped
        if paragraphs:
            sections.append({
                "heading": path[-1][1] if path else None,
                "level": path[-1][0] if path else 0,
                "path": [heading for _, heading in path],
                "paragraphs": paragraphs,
                "links": section_links,
            })
            links.extend(section_links)
    return {
        **{key: value for key, value in article.items() if key != "content"},
        "sections": sections,
        "links": unique(links),
        "cleaning": {
            "paragraph_count": sum(len(section["paragraphs"]) for section in sections),
            "omitted_inline_template_paragraphs": omitted,
        },
    }


def clean_collection(input_folder, output_folder, settings):
    links = list(read_lines(input_folder / "links.jsonl"))
    raw = input_folder / "articles.jsonl"
    if not links or not raw.is_file() or len(completed_ids(raw, links)) != len(links):
        raise SystemExit("The pinned article collection is incomplete. Finish the download first.")
    stats = {"articles": 0, "paragraphs": 0, "empty_articles": 0, "omitted": 0}

    def records():
        for article in read_lines(raw):
            cleaned = clean_article(article, settings)
            stats["articles"] += 1
            stats["paragraphs"] += cleaned["cleaning"]["paragraph_count"]
            stats["empty_articles"] += not cleaned["sections"]
            stats["omitted"] += cleaned["cleaning"]["omitted_inline_template_paragraphs"]
            yield cleaned

    output_folder.mkdir(parents=True, exist_ok=True)
    output = output_folder / "articles.jsonl"
    save_lines(output, records())
    print(f"Cleaned articles: {stats['articles']}")
    print(f"Retained paragraphs: {stats['paragraphs']}")
    print(f"Articles without retained prose: {stats['empty_articles']}")
    print(f"Paragraphs omitted for unsupported inline markup: {stats['omitted']}")
    print(f"Output: {output}")
    return stats


def main():
    settings = load_settings()
    parser = argparse.ArgumentParser(description="Clean complete pinned Wikipedia revisions.")
    parser.add_argument("--input-folder", type=Path, default=Path(settings["input_dir"]))
    parser.add_argument("--output-folder", type=Path, default=Path(settings["output_dir"]))
    options = parser.parse_args()
    raw_root = (PROJECT_ROOT / "data/raw").resolve()
    processed_root = (PROJECT_ROOT / "data/processed").resolve()
    input_folder = (PROJECT_ROOT / options.input_folder).resolve()
    output_folder = (PROJECT_ROOT / options.output_folder).resolve()
    if not raw_root.is_relative_to(PROJECT_ROOT) or not input_folder.is_relative_to(raw_root):
        parser.error("--input-folder must be inside the project's data/raw directory")
    if not processed_root.is_relative_to(PROJECT_ROOT) or not output_folder.is_relative_to(processed_root):
        parser.error("--output-folder must be inside the project's data/processed directory")
    clean_collection(input_folder, output_folder, settings)


if __name__ == "__main__":
    main()
