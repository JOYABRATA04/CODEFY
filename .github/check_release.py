"""Run with Python 3 locally, or add --live after publishing on GitHub Pages."""
from argparse import ArgumentParser
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urljoin, urlsplit
from urllib.request import urlopen
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://www.codefy.in/"
PAGES = {"", "services.html", "pricing.html", "contact.html", "about.html",
         "work/bci.html", "website-development.html", "products/docfixer.html",
         "products/minty.html"}


def check(condition, issue):
    if not condition:
        raise SystemExit("Check failed • " + issue)


def read(path, live):
    if live:
        with urlopen(ORIGIN + path, timeout=20) as response:
            check(response.status == 200 and response.url == ORIGIN + path, path or "/")
            return response.read().decode("utf-8-sig")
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
    sitemap = ElementTree.fromstring(read("sitemap.xml", live))
    urls = [e.text for e in sitemap.findall(".//{*}loc")]
    check(len(urls) == len(PAGES) and set(urls) == {ORIGIN + p for p in PAGES}, "sitemap")
    seen = set()
    for path in sorted(PAGES):
        source = read(path, live)
        doc = Document(source)
        url = ORIGIN + path
        canonical = [a.get("href") for a in doc.all("link") if a.get("rel") == "canonical"]
        check(canonical == [url], "canonical on " + url)
        check(len(doc.all("h1")) == len(doc.all("main")) == 1, "headings on " + url)
        schema = json.loads(doc.schema)
        check(schema["url"] == url, "structured data on " + url)
        meta = {a.get("property", a.get("name")): a.get("content") for a in doc.all("meta")}
        check(meta["og:url"] == url and meta["description"] == schema["description"], url)
        check("noindex" not in meta.get("robots", "").lower(), "robots on " + url)
        for item in (schema["name"], meta["description"], meta["og:image"]):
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
                    check((ROOT / (target.path.lstrip("/") or "index.html")).is_file(), value)
        if path == "pricing.html":
            plans = {a["data-plan"]: a["href"] for a in doc.all("a") if "data-plan" in a}
            check(plans == {p: f"contact.html?plan={p}#quote" for p in
                            ("starter", "business", "premium")}, "plan links")
        if path in ("", "products/docfixer.html"):
            check(len({a["href"] for a in doc.all("a") if "docfixer.online/tools_" in a.get("href","")}) == 15, "tool links")
        if live:
            check(doc.schema == Document(read(path, False)).schema, "published metadata on " + url)
        print("OK", url)
    if live:
        with urlopen("https://codefy.in/", timeout=20) as response:
            check(response.url == ORIGIN, "apex redirect")
        try:
            urlopen(ORIGIN + "missing-codefy-release-check.html", timeout=20).close()
        except HTTPError as error:
            check(error.code == 404, "404 status")
        else:
            raise SystemExit("Unexpected success for missing URL")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Check public responses against this release")
    verify(parser.parse_args().live)
