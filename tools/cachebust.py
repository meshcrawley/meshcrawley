#!/usr/bin/env python3
"""Cache busting for the site's stylesheet and scripts. Standard library only.

Usage:
  python3 tools/cachebust.py   # set every page's ?v= versions to the files' current hashes

Pages load each local stylesheet and script as `file?v=<hash>`, where <hash>
is the first 8 hex digits of the file's SHA-256. When a file changes, so does
its URL, and browsers and caches fetch the new file.

tools/check-site.py imports it to check that every page's versions are current.
"""
from __future__ import annotations

import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
# A <link href> or <script src> to a local .css or .js file, with any query.
REF = re.compile(r'(<(?:link|script)\b[^>]*?\s(?:href|src)=")([^":?#]+\.(?:css|js)(?:\?[^"]*)?)"')


def version(path: str) -> str:
    """First 8 hex digits of the file's SHA-256."""
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:8]


def refs(src: str) -> list[str]:
    """Every local stylesheet and script URL in the HTML."""
    return [m.group(2) for m in REF.finditer(src)]


def wanted(page: str, url: str) -> str:
    """The URL with ?v= set to its file's hash (unchanged if the file is missing).
    page is the page's path inside site/."""
    path = url.split("?")[0]
    full = os.path.join(SITE, os.path.dirname(page), path)
    return f"{path}?v={version(full)}" if os.path.isfile(full) else url


def stamp(page: str, src: str) -> str:
    """The page's HTML with every stylesheet and script URL versioned."""
    return REF.sub(lambda m: f'{m.group(1)}{wanted(page, m.group(2))}"', src)


def pages() -> list[str]:
    """Every HTML file in site/, as paths inside site/."""
    out = []
    for dirpath, _, names in os.walk(SITE):
        out += [os.path.relpath(os.path.join(dirpath, n), SITE) for n in names if n.endswith(".html")]
    return sorted(out)


def main() -> None:
    if len(sys.argv) != 1:
        sys.exit(__doc__)
    changed = 0
    for page in pages():
        path = os.path.join(SITE, page)
        with open(path, encoding="utf-8", newline="") as f:
            src = f.read()
        new = stamp(page, src)
        if new != src:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(new)
            print(f"updated site/{page}")
            changed += 1
    print(f"{changed} page(s) updated" if changed else "all versions current")


if __name__ == "__main__":
    main()
