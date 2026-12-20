"""Create only the approved static files in a NEW, empty directory."""
import argparse
import base64
import hashlib
from pathlib import Path
import re

import rcssmin
import rjsmin

import check_release as release

ROOT = release.ROOT
PAGES = {path or "index.html" for path in release.PAGES} | {
    "404.html", "project-details.html", "services-details.html"
}
STATIC = {"CNAME", "robots.txt", "sitemap.xml", "favicon.ico", "favicon.png",
          "apple-touch-icon.png"}
ASSET = re.compile(r"assets/(?:css/[\w.-]+\.css|js/[\w.-]+\.js|fonts/[\w-]+\.woff2|"
                   r"img/(?:[\w-]+/)*[\w.-]+\.(?:webp|png|jpe?g|svg))")
COMMENTS = re.compile(r"<!--(?!\!|\s*(?:copyright|license|@license)).*?-->", re.I | re.S)
MAP = re.compile(r"/\*[#@]\s*sourceMappingURL=.*?\*/|//[#@]\s*sourceMappingURL=[^\n]*")
# A last line of defence for common accidental credential pastes, not a secret scanner.
PRIVATE = re.compile(rb"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----|"
                     rb"\b(?:github_pat_[A-Za-z0-9_]{40,}|gh[pousr]_[A-Za-z0-9]{30,}|"
                     rb"AKIA[A-Z0-9]{16}|sk_live_[A-Za-z0-9]{20,})")


def require(ok, message):
    if not ok:
        raise SystemExit("Pages build stopped: " + message)


def read(name):
    path = ROOT / name
    require(path.is_file() and path.resolve() == path, "missing or linked input " + name)
    data = path.read_bytes()
    require(not PRIVATE.search(data), "possible confidential value in " + name)
    return data


def assets_in(text):
    # Includes social images, structured data, inline backgrounds and lazy assets.
    return set(re.findall(r"assets/[\w./-]+", text))


def compact(name, source):
    text = MAP.sub("", source)
    # Retain vendor notices, including headers that predate the /*! convention.
    if name not in release.PUBLIC_NAMES:
        text = re.sub(r"\A(\s*)/\*(?!!)", r"\1/*!", text, count=1)
    fn = rcssmin.cssmin if name.endswith(".css") else rjsmin.jsmin
    out = fn(text, keep_bang_comments=True)
    require(out and "sourceMappingURL" not in out, "empty asset or source map in " + name)
    return out


def render(name, text, versions):
    # Strip disabled template markup, without changing visible text or JSON-LD.
    for path, public in release.PUBLIC_NAMES.items():
        text = re.sub(re.escape(path) + r"(?:\?v=[\w.-]+)?",
                      public + "?v=" + versions[path], text)
    hashes = []
    for attrs, body in re.findall(r"<script\b([^>]*)>(.*?)</script>", text, re.I | re.S):
        if not body.strip() or "application/ld+json" in attrs:
            continue
        digest = hashlib.sha256(body.encode()).digest()
        hashes.append("'sha256-" + base64.b64encode(digest).decode() + "'")
    scripts = " ".join(["'self'", *hashes])
    policy = ("default-src 'self'; base-uri 'none'; object-src 'none'; "
              "form-action 'none'; script-src " + scripts + "; "
              "style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
              "font-src 'self' data:; frame-src https://www.google.com")
    meta = '<meta http-equiv="Content-Security-Policy" content="' + policy + '">'
    text, count = re.subn(r'(<meta charset="utf-8">)', r'\1\n    ' + meta, text,
                          count=1, flags=re.I)
    require(count == 1, "missing early charset in " + name)
    return text


def build(dest):
    require(not dest.exists() and not dest.is_symlink(), "output must be a new directory")
    allowed = set(read(".github/public-assets.txt").decode().splitlines())
    require(all(ASSET.fullmatch(path) for path in allowed), "invalid public asset path")
    files = {name: read(name) for name in STATIC}
    # Only accept Google's exact ownership proof. Never glob-copy arbitrary HTML.
    for path in ROOT.glob("google*.html"):
        require(re.fullmatch(r"google[a-f0-9]+\.html", path.name), "unknown verification filename")
        data = read(path.name)
        require(data.strip() == ("google-site-verification: " + path.name).encode(),
                "unrecognised verification file " + path.name)
        files[path.name] = data
    pages = {name: COMMENTS.sub("", read(name).decode().replace("\r\n", "\n"))
             for name in sorted(PAGES)}
    pending = set().union(*(assets_in(page) for page in pages.values()))
    unapproved = set()
    used = set()
    versions = {}
    while pending:
        path = pending.pop()
        if path in used:
            continue
        if path not in allowed:
            # Never read unapproved inputs. Report all discovered paths together.
            unapproved.add(path)
            continue
        used.add(path)
        data = read(path)
        if path.endswith((".css", ".js")):
            text = compact(path, data.decode())
            pending.update(assets_in(text))
            if path.endswith(".css"):
                pending.update("assets/" + ref for ref in
                               re.findall(r"\.\./((?:img|fonts)/[\w./-]+)", text))
            data = text.encode()
            versions[path] = hashlib.sha256(data).hexdigest()[:16]
        output = release.PUBLIC_NAMES.get(path, path)
        require(output not in files, "conflicting output " + output)
        files[output] = data
    require(not unapproved, "review references before updating .github/public-assets.txt: "
            + ", ".join(sorted(unapproved)))
    for name, page in pages.items():
        files[name] = render(name, page, versions).encode()
    dest.mkdir(parents=True)
    for path, data in files.items():
        target = dest / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    # Repeat the existing checks against exactly what will be uploaded.
    release.ROOT = dest
    try:
        release.verify(False)
    finally:
        release.ROOT = ROOT
    print(f"Ready: {len(files)} public files ({len(used)} assets), "
          f"{sum(map(len, files.values())):,} bytes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    build(parser.parse_args().destination.absolute())
