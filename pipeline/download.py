# SPDX-License-Identifier: GPL-3.0-only
"""Collect English Wikipedia articles about Japanese history.

Step 1 walks the category tree and saves the list of articles (links.jsonl).
Step 2 fetches the introduction of each article (articles.jsonl).
Both files have one record per line. Running it again resumes step 2.

Usage:
    python download.py --contact you@example.com --max-articles 100
    python download.py --contact you@example.com
"""

import argparse
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import deque
from pathlib import Path

API = "https://en.wikipedia.org/w/api.php"
START = "Category:History of Japan"

# Categories whose name contains one of these words are not visited (decision 0015).
EXCLUDE = (
    "fiction", "anime", "manga", "film", "video game", "novel", "television",
    "mythology", "legend", "tourism", "stub", "template", "wikipedia",
    "images", "historians", "establishments", "21st century", "2000s", "2010s", "2020s",
)

PAUSE = 1.0  # seconds between requests, to be gentle with Wikipedia
BATCH = 20   # the API returns at most 20 introductions per request


def call(params, contact, tries=6):
    """Make one API request, waiting and retrying when asked to slow down."""
    query = urllib.parse.urlencode(
        {"action": "query", "format": "json", "formatversion": 2, "maxlag": 5, **params}
    )
    request = urllib.request.Request(
        f"{API}?{query}", headers={"User-Agent": f"ShioriAI/0.1 ({contact})"}
    )
    for attempt in range(tries):
        wait = 5 * (attempt + 1)
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                data = json.load(response)
            if "error" not in data:
                time.sleep(PAUSE)
                return data
            if data["error"].get("code") not in ("maxlag", "ratelimited"):
                raise SystemExit(f"Wikipedia refused the request: {data['error']}")
        except urllib.error.HTTPError as error:
            if error.code != 429 and error.code < 500:
                raise SystemExit(f"Wikipedia refused the request: {error}")
            retry_after = error.headers.get("Retry-After", "")
            if retry_after.isdigit():
                wait = max(wait, int(retry_after))
        except (urllib.error.URLError, TimeoutError) as error:
            print(f"  connection problem: {error}")
        print(f"  waiting {wait}s before trying again")
        time.sleep(wait)
    raise SystemExit("Wikipedia did not answer. Try again later.")


def members(category, contact):
    """Yield every article and subcategory of a category."""
    params = {
        "list": "categorymembers", "cmtitle": category,
        "cmtype": "page|subcat", "cmnamespace": "0|14", "cmlimit": "max",
    }
    extra = {}
    while True:
        data = call({**params, **extra}, contact)
        yield from data["query"]["categorymembers"]
        if "continue" not in data:
            return
        extra = data["continue"]


def list_articles(depth, limit, contact):
    """Walk the category tree level by level, without visiting anything twice."""
    articles, seen, queue = {}, {START}, deque([(START, 0)])
    while queue:
        category, level = queue.popleft()
        print(f"[level {level}] {category} ({len(articles)} articles so far)")
        for item in members(category, contact):
            if item["ns"] == 0:
                articles.setdefault(item["pageid"], {
                    "id": item["pageid"], "title": item["title"], "found_in": category,
                })
                if limit and len(articles) >= limit:
                    return list(articles.values())
            elif level < depth and item["title"] not in seen:
                seen.add(item["title"])
                if not any(word in item["title"].lower() for word in EXCLUDE):
                    queue.append((item["title"], level + 1))
    return list(articles.values())


def fetch_introductions(ids, contact):
    """Return the introduction, link and revision of up to 20 articles."""
    params = {
        "pageids": "|".join(map(str, ids)), "prop": "extracts|info",
        "exintro": 1, "explaintext": 1, "exlimit": "max", "inprop": "url",
    }
    pages, extra = {}, {}
    while True:
        data = call({**params, **extra}, contact)
        for page in data["query"]["pages"]:
            pages.setdefault(page["pageid"], {}).update(page)
        if "continue" not in data:
            return pages.values()
        extra = data["continue"]


def save_lines(path, records, mode):
    with path.open(mode, encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")


def main():
    parser = argparse.ArgumentParser(description="Collect Japanese history articles.")
    parser.add_argument("--contact", required=True, help="e-mail or website, sent to Wikipedia")
    parser.add_argument("--depth", type=int, default=2, help="category levels to go down")
    parser.add_argument("--max-articles", type=int, default=0, help="0 means no limit")
    parser.add_argument("--folder", type=Path, default=Path("data/raw"))
    options = parser.parse_args()

    options.folder.mkdir(parents=True, exist_ok=True)
    links_file = options.folder / "links.jsonl"
    articles_file = options.folder / "articles.jsonl"

    articles = list_articles(options.depth, options.max_articles, options.contact)
    save_lines(links_file, articles, "w")
    print(f"{len(articles)} articles listed in {links_file}")

    done = set()
    if articles_file.exists():
        with articles_file.open(encoding="utf-8") as file:
            done = {json.loads(line)["id"] for line in file}
    pending = [article["id"] for article in articles if article["id"] not in done]

    for start in range(0, len(pending), BATCH):
        pages = fetch_introductions(pending[start:start + BATCH], options.contact)
        save_lines(articles_file, ({
            "id": page["pageid"], "title": page["title"], "url": page["fullurl"],
            "revision": page["lastrevid"], "introduction": page.get("extract", ""),
        } for page in pages if "missing" not in page), "a")
        print(f"{min(start + BATCH, len(pending))} of {len(pending)} introductions saved")

    print(f"Done: {articles_file}")


if __name__ == "__main__":
    main()
