"""Run with Python 3 locally, or add --live after publishing on GitHub Pages."""
from argparse import ArgumentParser
from email.utils import parsedate_to_datetime
from http.client import IncompleteRead
import sys
import time
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlsplit
from urllib.request import urlopen
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://www.codefy.in/"
PUBLIC_NAMES = {"assets/css/style.css": "assets/css/codefy.min.css",
                "assets/js/active.js": "assets/js/codefy.min.js"}
PAGES = {"", "services.html", "pricing.html", "contact.html", "about.html",
         "work/bci.html", "website-development.html", "products/docfixer.html",
         "products/minty.html"}


def check(condition, issue):
    if not condition:
        raise SystemExit("Check failed • " + issue)


def fetch(url, *, destination=None, missing=False):
    """Retry transient GET failures only. Never substitute local content."""
    for attempt, delay in enumerate((2, 4, 0), 1):
        try:
            with urlopen(url, timeout=20) as response:
                check(not missing, "expected HTTP 404 for " + url)
                check(response.status == 200 and response.url == (destination or url),
                      f"{url} returned HTTP {response.status} at {response.url}")
                return response.read().decode("utf-8-sig")
        except HTTPError as error:
            error.close()
            if missing and error.code == 404:
                return
            reason = f"HTTP {error.code} {error.reason}"
            if error.code not in (408, 429, 500, 502, 503, 504):
                raise SystemExit(f"Check failed • {url} • {reason}") from None
            retry_after = error.headers.get("Retry-After") if error.headers else None
            if delay and retry_after:
                try:
                    seconds = (int(retry_after) if retry_after.isdecimal() else
                               parsedate_to_datetime(retry_after).timestamp() - time.time())
                    delay = max(delay, seconds)
                except (ValueError, TypeError, OverflowError):
                    pass
                if delay > 60:
                    raise SystemExit(f"Check incomplete • {url} • {reason} • Retry-After {retry_after}") from None
        except (URLError, TimeoutError, ConnectionError, IncompleteRead) as error:
            reason = str(error)
        if not delay:
            raise SystemExit(f"Check incomplete • {url} • {reason} after {attempt} attempts. Try again later.")
        print(f"Retry {attempt}/2 • {url} • {reason} • waiting {delay:.1f}s", file=sys.stderr)
        time.sleep(delay)


def read(path, live):
    if live:
        return fetch(ORIGIN + path)
    return (ROOT / (path or "index.html")).read_text(encoding="utf-8")


class Document(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.tags = []
        self.schema = ""
        self.in_schema = False
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append((tag, attrs))
        if tag == "script" and attrs.get("type") == "application/ld+json":
            self.in_schema = True

    def handle_data(self, data):
        if self.in_schema:
            self.schema += data

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_schema = False

    def all(self, name):
        return [attrs for tag, attrs in self.tags if tag == name]


def verify(live):
    check((ROOT / "CNAME").read_text().strip() == "www.codefy.in", "CNAME")
    check(read("robots.txt", live).strip() == read("robots.txt", False).strip(), "robots.txt")
    try:
        sitemap = ElementTree.fromstring(read("sitemap.xml", live))
    except ElementTree.ParseError as error:
        raise SystemExit(f"Invalid sitemap.xml • {error}") from None
    urls = [e.text for e in sitemap.findall(".//{*}loc")]
    check(len(urls) == len(PAGES) and set(urls) == {ORIGIN + p for p in PAGES}, "sitemap")
    print("OK sitemap.xml", len(urls), "URLs")
    seen = set()
    for path in sorted(PAGES):
        source = read(path, live)
        doc = Document(source)
        url = ORIGIN + path
        canonical = [a.get("href") for a in doc.all("link") if a.get("rel") == "canonical"]
        check(canonical == [url], "canonical on " + url)
        check(len(doc.all("h1")) == len(doc.all("main")) == 1, "headings on " + url)
        schema = json.loads(doc.schema)
        # The homepage groups its WebPage, organization and offers in a graph.
        page = schema
        if "@graph" in schema:
            pages = [node for node in schema["@graph"]
                     if node.get("@type") == "WebPage" and node.get("url") == url]
            check(len(pages) == 1, "WebPage in structured data on " + url)
            page = pages[0]
        check(page.get("url") == url, "structured data on " + url)
        meta = {a.get("property", a.get("name")): a.get("content") for a in doc.all("meta")}
        check(meta["og:url"] == url and meta["description"] == page["description"], url)
        check("noindex" not in meta.get("robots", "").lower(), "robots on " + url)
        for item in (page["name"], meta["description"], meta["og:image"]):
            check(item and item not in seen, "duplicate or missing metadata on " + url)
            seen.add(item)
        for tag, attrs in doc.tags:
            for key in ("src", "href", "data-background"):
                if key not in attrs:
                    continue
                value = attrs[key]
                check(value not in ("", "#"), "placeholder on " + url)
                target = urlsplit(urljoin(url, value))
                if target.hostname == "www.codefy.in":
                    local = target.path.lstrip("/") or "index.html"
                    if live:
                        local = next((src for src, public in PUBLIC_NAMES.items()
                                      if public == local), local)
                    check((ROOT / local).is_file(), value)
        if live:
            for public in PUBLIC_NAMES.values():
                check(public + "?v=" in source, "production asset " + public + " on " + url)
                if not path:
                    data = fetch(ORIGIN + public)
                    check(data and "sourceMappingURL" not in data and "<html" not in data[:200],
                          "production response for " + public)
        if path == "pricing.html":
            plans = {a["data-plan"]: a["href"] for a in doc.all("a") if "data-plan" in a}
            check(plans == {p: f"contact.html?plan={p}#quote" for p in
                            ("starter", "business", "premium")}, "plan links")
        if path in ("", "products/docfixer.html"):
            check(len({a["href"] for a in doc.all("a") if "docfixer.online/tools_" in a.get("href","")}) == 15, "tool links")
        if live:
            # Local text reads normalise CRLF. Compare JSON values, not formatting.
            expected = json.loads(Document(read(path, False)).schema)
            if schema != expected:
                changed = sorted(key for key in schema.keys() | expected.keys()
                                 if key not in schema or key not in expected
                                 or schema[key] != expected[key])
                check(False, f"published metadata on {url} (changed fields: {', '.join(changed)})")
        print("OK", url)
    if live:
        fetch("https://codefy.in/", destination=ORIGIN)
        fetch(ORIGIN + "missing-codefy-release-check.html", missing=True)
        for original in PUBLIC_NAMES:
            fetch(ORIGIN + original, missing=True)
        print("OK apex redirect, 404 response and retired source URLs")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Check public responses against this release")
    verify(parser.parse_args().live)
