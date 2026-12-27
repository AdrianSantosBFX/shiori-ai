# SPDX-License-Identifier: GPL-3.0-only
"""Collect a provisional step 1 catalog from English Wikipedia (FR-12).

Resolve the configured titles and freeze their revision IDs in links.jsonl.
Collect their complete wikitext in articles.jsonl. Both files stay in data/raw/.
"""

import argparse
import json
import shutil
import time
import tomllib
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def load_settings():
    with (PROJECT_ROOT / "config.toml").open("rb") as file:
        return tomllib.load(file)["collection"]


def call(params, contact, settings):
    """Request data serially and respect temporary API failures."""
    query = urllib.parse.urlencode(
        {
            "action": "query",
            "format": "json",
            "formatversion": 2,
            "maxlag": settings["maxlag"],
            **params,
        }
    )
    request = urllib.request.Request(
        f"{settings['api_url']}?{query}",
        headers={"User-Agent": f"ShioriAI/0.1 ({contact})"},
    )
    attempts = settings["max_attempts"]
    for attempt in range(attempts):
        wait = settings["retry_base_seconds"] * (attempt + 1)
        try:
            with urllib.request.urlopen(
                request, timeout=settings["timeout_seconds"]
            ) as response:
                data = json.load(response)
            if "error" not in data:
                time.sleep(settings["pause_seconds"])
                return data
            if data["error"].get("code") not in ("maxlag", "ratelimited"):
                raise SystemExit(f"Wikipedia refused the request: {data['error']}")
        except urllib.error.HTTPError as error:
            if error.code != 429 and error.code < 500:
                raise SystemExit(f"Wikipedia refused the request: {error}") from error
            retry_after = error.headers.get("Retry-After", "")
            if retry_after.isdigit():
                wait = max(wait, int(retry_after))
        except (urllib.error.URLError, TimeoutError) as error:
            print(f"  connection problem: {error}")
        if attempt + 1 < attempts:
            print(f"  waiting {wait}s before trying again")
            time.sleep(wait)
    raise SystemExit("Wikipedia did not answer. Try again later.")


def batches(items, size):
    for start in range(0, len(items), size):
        yield items[start:start + size]


def resolve_titles(titles, contact, settings):
    """Resolve titles, including redirects, without trusting API order."""
    query = call(
        {
            "titles": "|".join(titles),
            "redirects": 1,
            "prop": "info|pageprops",
            "inprop": "url",
            "ppprop": "disambiguation",
        },
        contact,
        settings,
    )["query"]
    changes = {
        item["from"]: item["to"]
        for item in query.get("normalized", []) + query.get("redirects", [])
    }
    section_redirects = {
        item["from"] for item in query.get("redirects", []) if item.get("tofragment")
    }
    pages = {page["title"]: page for page in query["pages"]}
    for title in titles:
        resolved, seen = title, set()
        while resolved in changes and resolved not in seen:
            seen.add(resolved)
            resolved = changes[resolved]
        page = pages.get(resolved, {})
        if (
            resolved in seen
            or seen & section_redirects
            or "missing" in page
            or "invalid" in page
            or page.get("ns") != 0
            or "disambiguation" in page.get("pageprops", {})
            or page.get("contentmodel") != "wikitext"
            or not page.get("pageid")
            or not page.get("lastrevid")
            or not page.get("fullurl")
        ):
            print(f"  skipped: {title}")
            continue
        yield {
            "id": page["pageid"],
            "title": page["title"],
            "url": page["fullurl"],
            "revision": page["lastrevid"],
            "revision_url": f"https://en.wikipedia.org/w/index.php?oldid={page['lastrevid']}",
            "candidate_title": title,
            "selection_status": "provisional",
        }


def list_articles(limit, contact, settings):
    """Select the requested target from the narrow provisional title list."""
    articles = {}
    titles = list(dict.fromkeys(settings["candidate_titles"]))
    for group in batches(titles, settings["batch_size"]):
        for article in resolve_titles(group, contact, settings):
            articles.setdefault(article["id"], article)
            if len(articles) == limit:
                return list(articles.values())
        print(f"  {len(articles)} of {limit} distinct articles selected")
    raise SystemExit(
        f"Only {len(articles)} of {limit} articles resolved. "
        "Review the provisional candidates or request a smaller collection."
    )


def fetch_articles(links, contact, settings):
    """Fetch the frozen revisions, not whichever version is current today."""
    expected = {link["revision"]: link for link in links}
    response = call(
        {
            "revids": "|".join(map(str, expected)),
            "prop": "revisions",
            "rvprop": "ids|timestamp|content",
            "rvslots": "main",
        },
        contact,
        settings,
    )
    collected = {}
    for page in response.get("query", {}).get("pages", []):
        for revision in page.get("revisions", []):
            revision_id = revision.get("revid")
            link = expected.get(revision_id)
            slot = revision.get("slots", {}).get("main", {})
            content = slot.get("content", "")
            if (
                link is None
                or page.get("pageid") != link["id"]
                or page.get("ns") != 0
                or slot.get("contentmodel") != "wikitext"
                or not isinstance(content, str)
                or not content.strip()
                or not revision.get("timestamp")
            ):
                continue
            collected[revision_id] = {
                **link,
                "revision_timestamp": revision["timestamp"],
                "collected_at": datetime.now(timezone.utc).isoformat(),
                "content_model": "wikitext",
                "content": content,
            }
    missing = expected.keys() - collected.keys()
    if missing:
        raise SystemExit(f"Missing or invalid full revisions: {sorted(missing)}. Try again later.")
    return [collected[link["revision"]] for link in links]


def read_lines(path):
    """Read one record at a time rather than loading all article text."""
    with path.open(encoding="utf-8") as file:
        for number, line in enumerate(file, 1):
            try:
                if not line.endswith("\n"):
                    raise ValueError("incomplete line")
                yield json.loads(line)
            except ValueError as error:
                raise SystemExit(
                    f"Invalid JSONL in {path}, line {number}. Use a clean output folder."
                ) from error


def save_lines(path, records, append=False):
    """Replace a file only after writing a complete batch."""
    temporary = path.with_suffix(path.suffix + ".tmp")
    try:
        with temporary.open("wb") as file:
            if append and path.exists():
                with path.open("rb") as existing:
                    shutil.copyfileobj(existing, file)
            for record in records:
                file.write((json.dumps(record, ensure_ascii=False) + "\n").encode("utf-8"))
        temporary.replace(path)
    finally:
        if temporary.exists():
            temporary.unlink()


def load_links(path, limit, contact, settings):
    if not path.exists():
        links = list_articles(limit, contact, settings)
        save_lines(path, links)
        return links

    links = list(read_lines(path))
    required = {"id", "title", "url", "revision", "revision_url", "candidate_title", "selection_status"}
    if (
        len(links) != limit
        or any(not isinstance(link, dict) or not required <= link.keys() for link in links)
        or len({link["id"] for link in links}) != len(links)
        or any(link["selection_status"] != "provisional" for link in links)
    ):
        raise SystemExit(f"Existing {path} does not match this collection. Use a new folder.")
    print(f"Reusing {len(links)} pinned article revisions from {path}")
    return links


def completed_ids(path, links):
    """Check existing records against the pinned list before resuming."""
    expected = {link["id"]: link for link in links}
    done = set()
    if not path.exists():
        return done
    for record in read_lines(path):
        link = expected.get(record.get("id")) if isinstance(record, dict) else None
        if (
            link is None
            or record["id"] in done
            or record.get("revision") != link["revision"]
            or record.get("content_model") != "wikitext"
            or not isinstance(record.get("content"), str)
            or not record["content"].strip()
            or not record.get("revision_timestamp")
            or any(record.get(key) != value for key, value in link.items())
        ):
            raise SystemExit(f"Existing {path} has incompatible records. Use a new folder.")
        done.add(record["id"])
    return done


def collect(folder, limit, contact, settings):
    folder.mkdir(parents=True, exist_ok=True)
    links_file = folder / "links.jsonl"
    articles_file = folder / "articles.jsonl"
    if articles_file.exists() and not links_file.exists():
        raise SystemExit("Existing articles have no pinned title list. Use a new folder.")
    links = load_links(links_file, limit, contact, settings)
    done = completed_ids(articles_file, links)
    pending = [link for link in links if link["id"] not in done]
    for group in batches(pending, settings["batch_size"]):
        records = fetch_articles(group, contact, settings)
        save_lines(articles_file, records, append=True)
        done.update(record["id"] for record in records)
        print(f"{len(done)} of {len(links)} full articles saved")
    print(f"Done: {len(done)} provisional articles in {articles_file}")


def main():
    settings = load_settings()
    parser = argparse.ArgumentParser(description="Collect provisional step 1 Wikipedia articles.")
    parser.add_argument("--contact", required=True, help="contact e-mail or website sent to Wikipedia")
    parser.add_argument("--max-articles", type=int, default=settings["max_articles"])
    parser.add_argument("--folder", type=Path, default=Path(settings["output_dir"]))
    options = parser.parse_args()
    if options.max_articles < 1 or options.max_articles > len(set(settings["candidate_titles"])):
        parser.error("--max-articles must be positive and no larger than the candidate list")
    if not 1 <= settings["batch_size"] <= 50:
        parser.error("collection.batch_size must be between 1 and 50")
    if not options.contact.strip():
        parser.error("--contact must not be empty")
    raw_root = (PROJECT_ROOT / "data/raw").resolve()
    folder = (PROJECT_ROOT / options.folder).resolve()
    if not raw_root.is_relative_to(PROJECT_ROOT) or not folder.is_relative_to(raw_root):
        parser.error("--folder must be inside the project's ignored data/raw directory")
    collect(folder, options.max_articles, options.contact, settings)


if __name__ == "__main__":
    main()
