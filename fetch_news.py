"""
fetch_news.py — SRE Pulse news aggregator
https://github.com/TejendraSinghDhiman/SRE-News-and-updates

Run locally:
    python fetch_news.py

Or double-click run.bat on Windows.
"""

import logging
import os
import sys
import urllib.robotparser
from datetime import datetime, timezone
from pathlib import Path

import feedparser
import requests
from bs4 import BeautifulSoup
from dateutil import parser as dateparser

from sources import (
    RSS_FEEDS,
    SCRAPED_SOURCES,
    RELEVANCE_KEYWORDS,
    MAX_ARTICLES,
    MAX_DESCRIPTION_LENGTH,
    REQUEST_TIMEOUT,
    BOT_UA,
)
from template import render

# ── Logging setup ─────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("sre-pulse")

# ── Output path: ALWAYS next to this script, not the working directory ─────────
ROOT = Path(__file__).parent
HEADERS = {"User-Agent": BOT_UA}


# ── Helpers ───────────────────────────────────────────────────────────────────

def clean_html(text: str) -> str:
    """Strip HTML tags from a string."""
    if not text:
        return ""
    return BeautifulSoup(text, "html.parser").get_text(separator=" ").strip()


def truncate(text: str) -> str:
    """Trim to MAX_DESCRIPTION_LENGTH characters on a word boundary."""
    text = " ".join(text.split())
    if len(text) <= MAX_DESCRIPTION_LENGTH:
        return text
    return text[:MAX_DESCRIPTION_LENGTH].rsplit(" ", 1)[0] + "…"


def is_relevant(title: str, desc: str) -> bool:
    """Return True if title or description contains a relevance keyword."""
    haystack = (title + " " + desc).lower()
    return any(kw in haystack for kw in RELEVANCE_KEYWORDS)


def parse_date(entry) -> datetime:
    """Extract publish date from a feedparser entry."""
    for field in ("published", "updated", "created"):
        raw = getattr(entry, field, None)
        if raw:
            try:
                return dateparser.parse(raw)
            except Exception:
                pass
    return datetime.now(timezone.utc)


def fmt_date(dt: datetime) -> str:
    """Format datetime as '12 Jun 2025'."""
    try:
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.strftime("%d %b %Y")
    except Exception:
        return "—"


def sort_key(a: dict) -> datetime:
    dt = a.get("_dt") or datetime.min
    if hasattr(dt, "tzinfo") and dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def robots_ok(url: str) -> bool:
    """Return True if robots.txt allows fetching this URL."""
    try:
        from urllib.parse import urlparse
        p = urlparse(url)
        rp = urllib.robotparser.RobotFileParser()
        rp.set_url(f"{p.scheme}://{p.netloc}/robots.txt")
        rp.read()
        return rp.can_fetch("*", url)
    except Exception:
        return True


def dedup(articles: list) -> list:
    """Remove duplicate articles by URL."""
    seen, out = set(), []
    for a in articles:
        key = a["url"].rstrip("/").lower()
        if key not in seen:
            seen.add(key)
            out.append(a)
    return out


# ── Fetchers ──────────────────────────────────────────────────────────────────

def fetch_rss(source: dict) -> list:
    """Fetch and parse one RSS feed. Returns list of article dicts."""
    results = []
    name = source["name"]
    try:
        log.info(f"  Fetching  {name}")
        r = requests.get(
            source["url"], headers=HEADERS,
            timeout=REQUEST_TIMEOUT
        )
        r.raise_for_status()
        feed = feedparser.parse(r.content)

        for entry in feed.entries:
            title = clean_html(getattr(entry, "title", "")) or "Untitled"
            link  = getattr(entry, "link", "")
            if not link:
                continue

            # Get description from whichever field is available
            desc = clean_html(
                getattr(entry, "summary", "")
                or getattr(entry, "description", "")
                or (
                    entry.content[0].get("value", "")
                    if getattr(entry, "content", None)
                    else ""
                )
            )

            if not is_relevant(title, desc):
                continue

            dt = parse_date(entry)
            results.append({
                "title":       title,
                "url":         link,
                "description": truncate(desc),
                "source":      name,
                "category":    source["category"],
                "favicon":     source.get("favicon", ""),
                "date":        fmt_date(dt),
                "_dt":         dt,
            })

        log.info(f"            → {len(results)} relevant articles")

    except requests.RequestException as e:
        log.warning(f"            ✗ Network error ({name}): {e}")
    except Exception as e:
        log.warning(f"            ✗ Error ({name}): {e}")

    return results


def scrape_source(source: dict) -> list:
    """Scrape a web page for SRE-relevant links."""
    results = []
    name = source["name"]
    url  = source["url"]
    base = source.get("base_url", "")
    now  = datetime.now(timezone.utc)

    if not robots_ok(url):
        log.warning(f"  Skipping  {name} — robots.txt disallows")
        return []

    try:
        log.info(f"  Scraping  {name}")
        r = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")

        # Try structured selectors first, then fall back to all links
        tags = (
            soup.select("article a[href]")
            or soup.select("h2 a[href], h3 a[href]")
            or soup.select("a[href]")
        )

        seen = set()
        for tag in tags[:50]:
            title = tag.get_text(strip=True)
            href  = tag.get("href", "")
            if not title or len(title) < 12 or not href:
                continue
            if not href.startswith("http"):
                href = base + href
            if href in seen:
                continue
            seen.add(href)
            if not is_relevant(title, ""):
                continue
            results.append({
                "title":       title[:220],
                "url":         href,
                "description": f"From {name}.",
                "source":      name,
                "category":    source["category"],
                "favicon":     source.get("favicon", ""),
                "date":        fmt_date(now),
                "_dt":         now,
            })

        log.info(f"            → {len(results)} relevant links")

    except requests.RequestException as e:
        log.warning(f"            ✗ Network error ({name}): {e}")
    except Exception as e:
        log.warning(f"            ✗ Error ({name}): {e}")

    return results


def fetch_newsapi() -> list:
    """Optional: fetch from NewsAPI if NEWSAPI_KEY env var is set."""
    key = os.environ.get("NEWSAPI_KEY", "")
    if not key:
        log.info("  NewsAPI   skipped (NEWSAPI_KEY not set)")
        return []

    results = []
    queries = ["site reliability engineering", "SRE maturity 2025"]
    now = datetime.now(timezone.utc)

    for q in queries:
        try:
            log.info(f"  NewsAPI   query: {q!r}")
            r = requests.get(
                "https://newsapi.org/v2/everything",
                params={
                    "q": q, "sortBy": "publishedAt",
                    "pageSize": 15, "language": "en", "apiKey": key,
                },
                timeout=REQUEST_TIMEOUT,
            )
            r.raise_for_status()
            for item in r.json().get("articles", []):
                title = item.get("title", "") or ""
                desc  = item.get("description", "") or ""
                href  = item.get("url", "") or ""
                src   = item.get("source", {}).get("name", "NewsAPI")
                pub   = item.get("publishedAt", "")
                if not href or not is_relevant(title, desc):
                    continue
                try:
                    dt = dateparser.parse(pub) if pub else now
                except Exception:
                    dt = now
                results.append({
                    "title":       clean_html(title),
                    "url":         href,
                    "description": truncate(clean_html(desc)),
                    "source":      src,
                    "category":    "Industry News",
                    "favicon":     "",
                    "date":        fmt_date(dt),
                    "_dt":         dt,
                })
        except Exception as e:
            log.warning(f"            ✗ NewsAPI error: {e}")

    log.info(f"            → {len(results)} from NewsAPI")
    return results


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    log.info("=" * 52)
    log.info("SRE Pulse — starting news collection")
    log.info("=" * 52)

    all_articles: list = []

    # RSS feeds
    log.info("\n── RSS Feeds ──────────────────────────────────────")
    for src in RSS_FEEDS:
        all_articles.extend(fetch_rss(src))

    # Scraped pages
    log.info("\n── Scraped Pages ──────────────────────────────────")
    for src in SCRAPED_SOURCES:
        all_articles.extend(scrape_source(src))

    # Optional NewsAPI
    log.info("\n── NewsAPI (optional) ─────────────────────────────")
    all_articles.extend(fetch_newsapi())

    log.info(f"\nRaw collected : {len(all_articles)}")

    # Deduplicate, sort newest-first, cap
    all_articles = dedup(all_articles)
    all_articles.sort(key=sort_key, reverse=True)
    all_articles = all_articles[:MAX_ARTICLES]

    log.info(f"After dedup   : {len(all_articles)}")

    if len(all_articles) < 3:
        raise RuntimeError(
            f"Only {len(all_articles)} articles collected — expected at least 3. "
            "Check your internet connection and try again."
        )

    # Build HTML
    last_updated = datetime.now(timezone.utc).strftime("%d %b %Y, %H:%M UTC")
    html = render(all_articles, last_updated, len(all_articles))

    # ── Write files to repo root (next to this script) ────────────────────────
    out_html    = ROOT / "index.html"
    out_jekyll  = ROOT / ".nojekyll"

    out_html.write_text(html, encoding="utf-8")
    out_jekyll.touch()
    # ─────────────────────────────────────────────────────────────────────────

    # Build the local file:// URL for easy clicking
    local_url = out_html.resolve().as_uri()

    log.info("\n" + "=" * 52)
    log.info(f"✅  Website built!  {len(all_articles)} articles collected.")
    log.info(f"📂  Local file  : {local_url}")
    log.info(f"🌐  GitHub Pages: https://tejendraSinghDhiman.github.io/SRE-News-and-updates")
    log.info("=" * 52)

    # Also print to stdout cleanly for run.bat to display
    print()
    print(f"✅  Done! {len(all_articles)} articles collected.")
    print(f"📂  Open in browser: {local_url}")
    print(f"🌐  GitHub Pages   : https://tejendraSinghDhiman.github.io/SRE-News-and-updates")


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as e:
        log.error(f"\n❌  {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nStopped.")
        sys.exit(0)
