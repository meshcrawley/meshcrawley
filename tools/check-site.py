#!/usr/bin/env python3
"""Sanity checks for the static site. No dependencies beyond Python 3.10+.

Usage:
  python3 tools/check-site.py             # local checks only
  python3 tools/check-site.py --external  # also check external links (slow)

Checks every public page (the index.html files and 404.html in site/) for:
  - exactly one <h1> and no skipped heading levels
  - duplicate ids, and aria-labelledby/describedby pointing at missing ids
  - <img> without alt
  - a lower-case-hyphen id on every h2-h4 and <details> in <main>
  - title, meta tags, and a canonical and og:url that match the file's path
  - broken internal links, assets, and #anchors, and links outside site/
  - every stylesheet and script URL ends in ?v= and the file's current hash
  - every page except 404 in sitemap.xml, and no stale sitemap entries
  - every page except 404, privacy, and itself linked from the sitemap page
  - the same main nav on every page (pages not in it are noted)
  - no em or en dashes in any text file in the repo
  - target="_blank" rel="noopener" on every external link
  - no embeds except the MeshMapper map, loaded only when its button is pressed
  - radio settings: the Get started page's CLI commands match its lists,
    and faq/ and every #channel name match the Get started page

And that media-pack/ matches the site: its logo SVGs and fonts are current
copies, its generated files exist, and its templates and guides use the home
page's site name, domain, and email.

Exits non-zero if anything fails.
"""
from __future__ import annotations

import html.parser
import os
import re
import sys
import urllib.parse
import urllib.request
import zipfile

from cachebust import refs, wanted
from mediapack import font_files, logo_versions

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# The public site. Page paths are relative to it; messages add 'site/'.
SITE = os.path.join(ROOT, "site")
MEDIA = os.path.join(ROOT, "media-pack")
# Sites allowed to be embedded in an iframe (AGENTS.md rule 2).
EMBED_HOSTS = {"gbr.meshmapper.net"}
# Well-known channels that aren't ours, allowed on any page besides the local one.
OTHER_CHANNELS = {"#test"}
# Other hosts the media pack may name.
MEDIA_HOSTS = {"fonts.google.com", "www.w3.org"}
# Media pack files edited by hand that show the name, domain, and email.
MEDIA_HAND_EDITED = ("README.md", "README.html", "brand.md", "brand.html",
                     "card/card.html", "card/card-sheet.html",
                     "card - host a repeater/card.html", "card - host a repeater/card-sheet.html",
                     "letter/letter.html")
EMAIL_RE = r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"
# Em and en dashes and their HTML entities, split so this file doesn't match them.
DASHES = ("\u2014", "\u2013", "&" "mdash;", "&" "ndash;", "&#" "8212;", "&#" "8211;")


class Page(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.links: list[tuple[str, str]] = []
        self.refs: list[str] = []
        self.headings: list[int] = []
        self.imgs_no_alt = 0
        self.meta: dict[str, str] = {}
        self.canonical = ""
        self.title = ""
        self.nav: list[str] = []  # main nav hrefs
        self.no_anchor: list[str] = []  # headings/details in <main> without an id
        self.bad_ids: list[str] = []  # ids not in lower-case-hyphen form
        self.ext_links: list[tuple[str, str, str]] = []  # (href, target, rel) of http(s) <a>
        self.iframes: list[dict[str, str]] = []  # attributes of each <iframe>
        self._in_main = False
        self._in_title = False
        self._in_nav = 0

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "main":
            self._in_main = True
        # Every h2-h4 and <details> in <main> needs a lower-case-hyphen id.
        if self._in_main and re.fullmatch(r"h[2-4]|details", tag):
            if not a.get("id"):
                self.no_anchor.append(tag)
            elif not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", a["id"]):
                self.bad_ids.append(a["id"])
        for key in ("aria-labelledby", "aria-describedby"):
            if key in a:
                self.refs += a[key].split()
        if re.fullmatch(r"h[1-6]", tag):
            self.headings.append(int(tag[1]))
        if tag == "img" and "alt" not in a:
            self.imgs_no_alt += 1
        if tag == "meta":
            name = a.get("name") or a.get("property")
            if name:
                self.meta[name] = a.get("content", "")
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical = a.get("href", "")
        if tag == "a" and a.get("href", "").startswith(("http://", "https://")):
            self.ext_links.append((a["href"], a.get("target", ""), a.get("rel", "")))
        if tag == "iframe" or "data-embed-src" in a:
            self.iframes.append(a)
        if tag in ("a", "link", "script", "img") and (a.get("href") or a.get("src")):
            self.links.append((tag, a.get("href") or a.get("src")))
        if tag == "title":
            self._in_title = True
        if tag == "nav" and a.get("aria-label") == "Main":
            self._in_nav += 1
        elif tag == "nav" and self._in_nav:
            self._in_nav += 1
        if tag == "a" and self._in_nav:
            self.nav.append(a.get("href", ""))

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag == "main":
            self._in_main = False
        if tag == "nav" and self._in_nav:
            self._in_nav -= 1

    def handle_data(self, data):
        if self._in_title:
            self.title += data


def public_pages() -> list[str]:
    pages = []
    for dirpath, dirnames, filenames in os.walk(SITE):
        for name in filenames:
            if name == "index.html" or (name == "404.html" and dirpath == SITE):
                pages.append(os.path.relpath(os.path.join(dirpath, name), SITE))
    return sorted(pages)


def parse(path: str) -> Page:
    page = Page()
    with open(os.path.join(SITE, path), encoding="utf-8") as f:
        page.feed(f.read())
    return page


def url_path(page: str) -> str:
    """index.html -> /, solar/index.html -> /solar/"""
    d = os.path.dirname(page)
    return "/" if not d else f"/{d}/"


def resolve(page: str, href: str) -> tuple[str, str]:
    u = urllib.parse.urlparse(href)
    if not u.path:
        return page, u.fragment
    target = os.path.normpath(os.path.join(os.path.dirname(page), u.path))
    if os.path.isdir(os.path.join(SITE, target)):
        target = os.path.join(target, "index.html")
    return target, u.fragment


def text(fragment: str) -> str:
    """HTML fragment -> plain text with collapsed whitespace."""
    return " ".join(html.unescape(re.sub(r"<[^>]+>", "", fragment)).split())


def kv_rows(fragment: str) -> dict[str, str]:
    return {text(dt): text(dd) for dt, dd in re.findall(r"<dt>(.*?)</dt>\s*<dd>(.*?)</dd>", fragment, re.S)}


def between(src: str, start: str, end: str) -> str:
    m = re.search(start + r"(.*?)" + end, src, re.S)
    return m.group(1) if m else ""


def commands(src: str) -> list[str]:
    """Lines of the code block that holds `set radio`."""
    for block in re.findall(r"<pre[^>]*>(.*?)</pre>", src, re.S):
        lines = [ln.strip() for ln in html.unescape(re.sub(r"<[^>]+>", "", block)).splitlines() if ln.strip()]
        if any(ln.startswith("set radio ") for ln in lines):
            return lines
    return []


def check_settings(pages: list[str], errors: list[str]) -> None:
    """Check radio settings against the Get started page's 'Set the radio settings' section."""
    def read(p: str) -> str:
        with open(os.path.join(SITE, p), encoding="utf-8") as f:
            return f.read()

    def fail(where: str, msg: str) -> None:
        errors.append(f"site/{where}: {msg} (the Get started page's Settings is the source of truth, see docs/updating.md#radio-preset-changed)")

    source = "start/index.html"
    start = read(source)
    comp = kv_rows(between(start, r'id="settings-companions"', r"</dl>"))
    reps = kv_rows(between(start, r'id="settings-repeaters"', r"</dl>"))
    cmds = commands(start)
    radio = ["Preset", "Frequency", "Bandwidth", "Spreading factor", "Coding rate"]
    if any(k not in comp for k in radio + ["Local channel"]) or not reps or not cmds:
        fail(source, "can't find the Companions and Repeaters lists or the CLI commands")
        return
    preset, freq, bw = comp["Preset"], comp["Frequency"].split()[0], comp["Bandwidth"].split()[0]
    sf, cr = comp["Spreading factor"].removeprefix("SF"), comp["Coding rate"].removeprefix("CR")
    channel = comp["Local channel"]

    # Get started: the Repeaters radio rows match Companions, and each command matches its row.
    for k in radio:
        if reps.get(k) != comp[k]:
            fail(source, f"Repeaters '{k}' is '{reps.get(k)}' but Companions says '{comp[k]}'")
    try:
        hash_mode = str(int(reps.get("Path hash size", "").split()[0]) - 1)  # mode = bytes - 1
    except (ValueError, IndexError):
        hash_mode = "?"
    expected = {
        "set radio": f"{freq},{bw},{sf},{cr}",
        "set dutycycle": reps.get("Duty cycle", "").rstrip("%"),
        "set advert.interval": reps.get("Zero-hop advert interval", ""),
        "set flood.advert.interval": reps.get("Flood advert interval", "").split(" ")[0],
        "set loop.detect": reps.get("Loop detection", "").lower(),
        "set path.hash.mode": hash_mode,
        "set agc.reset.interval": reps.get("AGC reset", "").split(" ")[0],
        "set multi.acks": {"On": "1", "Off": "0"}.get(reps.get("Multi-acks", ""), "?"),
    }
    actual = dict(m.groups() for ln in cmds if (m := re.match(r"(set \S+) (.+)", ln)))
    for key, value in expected.items():
        if actual.get(key) != value:
            fail(source, f"command '{key} {actual.get(key, '(missing)')}' doesn't match its row in the lists (expected '{key} {value}')")

    # FAQ answer 'What settings do I use?'.
    if "faq/index.html" in pages:
        answer = text(between(read("faq/index.html"), r'<details id="faq-settings">', r"</details>"))
        for want in (preset, f"{freq} MHz", f"{bw} kHz", f"spreading factor {sf}", f"coding rate {cr}"):
            if want not in answer:
                fail("faq/index.html", f"'What settings do I use?' doesn't say '{want}'")

    # Every hashtag channel written on a page is the Get started page's local channel.
    for p in pages:
        for name in set(re.findall(r"<code>(#[\w-]+)</code>", read(p))):
            if name != channel and name not in OTHER_CHANNELS:
                fail(p, f"channel '{name}' doesn't match the Get started page's local channel '{channel}'")


def check_emails(pages: list[str], errors: list[str]) -> None:
    """Every email address on the site is the home page's JSON-LD email."""
    with open(os.path.join(SITE, "index.html"), encoding="utf-8") as f:
        m = re.search(r'"email":\s*"([^"]+)"', f.read())
    if not m:
        errors.append("site/index.html: no JSON-LD email")
        return
    for p in pages:
        with open(os.path.join(SITE, p), encoding="utf-8") as f:
            for e in sorted(set(re.findall(EMAIL_RE, f.read())) - {m.group(1)}):
                errors.append(f"site/{p}: email '{e}' isn't the home page's JSON-LD email '{m.group(1)}' (see docs/updating.md#contact-links-changed-email-delta-chat-etc)")


def check_versions(pages: list[str], errors: list[str]) -> None:
    """Every stylesheet and script URL carries its file's current hash."""
    for p in pages:
        with open(os.path.join(SITE, p), encoding="utf-8") as f:
            for url in refs(f.read()):
                want = wanted(p, url)
                if url != want:
                    errors.append(f"site/{p}: {url} should be {want}: run python3 tools/cachebust.py (see docs/development.md#cache-busting)")


def check_media_pack(home: Page, errors: list[str]) -> None:
    """Check media-pack/ against the site."""
    def fail(where: str, msg: str, see: str = "media-pack") -> None:
        errors.append(f"{where}: {msg} (see docs/updating.md#{see})")

    def exists(path: str) -> bool:
        return os.path.exists(os.path.join(ROOT, path))

    def read(path: str) -> str:
        with open(os.path.join(ROOT, path), encoding="utf-8") as f:
            return f.read()

    def read_bytes(path: str) -> bytes:
        with open(os.path.join(ROOT, path), "rb") as f:
            return f.read()

    if not os.path.isdir(MEDIA):
        fail("media-pack/", "missing")
        return

    # Logo copies: the master without comments, and its light-background version.
    dark, light = logo_versions(read("site/assets/img/logo.svg"))
    for path, want in (("media-pack/logo/logo-on-dark.svg", dark), ("media-pack/logo/logo-on-light.svg", light)):
        if not exists(path) or read(path) != want:
            fail(path, "out of date with site/assets/img/logo.svg: run ./tools/render-images.sh")
    left = sorted(set(re.findall(r"#f4f4f5|#b794ff|#fff\b|#ffffff|\bwhite\b", light, re.I)))
    if left:
        fail("media-pack/logo/logo-on-light.svg", f"would still have {left}: use hex colours in the master logo", "logo-changed")

    # Font copies: the same woff2 and licence files as site/assets/fonts/, and no others.
    site_fonts = font_files(os.path.join(SITE, "assets", "fonts"))
    pack_fonts = font_files(os.path.join(MEDIA, "fonts"))
    for name in sorted(site_fonts):
        path = f"media-pack/fonts/{name}"
        if name not in pack_fonts or read_bytes(path) != read_bytes(f"site/assets/fonts/{name}"):
            fail(path, "out of date with site/assets/fonts/: run ./tools/render-images.sh")
    for name in sorted(pack_fonts - site_fonts):
        fail(f"media-pack/fonts/{name}", "not in site/assets/fonts/: run ./tools/render-images.sh")

    # Generated files.
    generated = [f"media-pack/logo/png/logo-on-{bg}-{s}.png" for bg in ("dark", "white") for s in (128, 256, 512, 1024)]
    generated += [f"media-pack/logo/png/logo-name-on-{bg}-{w}.png" for bg in ("dark", "white") for w in (600, 1200, 2400)]
    generated += ["media-pack/logo/logo-name-on-dark.pdf", "media-pack/logo/logo-name-on-white.pdf"]
    generated += [f"media-pack/{d}/{n}.pdf" for d in ("card", "card - host a repeater")
                  for n in ("card-dark", "card-light", "card-sheet-dark", "card-sheet-light")]
    generated += ["media-pack/letter/letter.pdf", "media-pack/brand.pdf"]
    generated += ["media-pack/letter/letterhead.png", "media-pack/letter/letter.docx", "media-pack/letter/letter.odt"]
    for path in generated:
        if not exists(path):
            fail(path, "missing: run ./tools/render-images.sh")

    # Name, domain, and email, as on the home page.
    name = home.meta.get("og:site_name", "")
    # The media pack shows the domain without 'www.', but may link to either.
    site_host = urllib.parse.urlparse(home.canonical).netloc
    domain = site_host.removeprefix("www.")
    m = re.search(r'"email":\s*"([^"]+)"', read("site/index.html"))
    email = m.group(1) if m else ""
    sources: dict[str, str] = {}
    for rel in MEDIA_HAND_EDITED:
        path = f"media-pack/{rel}"
        if exists(path):
            sources[path] = read(path)
        else:
            fail(path, "missing")
    for path, src in sources.items():
        # Every name slot: page titles, the brand next to the logo, and the guides' headings.
        slots = re.findall(r"<title>[^<]* - ([^<]+?)\s*</title>", src)
        slots += re.findall(r'class="brand"[^>]*>.*?<span[^>]*>([^<]+)</span>', src, re.S)
        slots += re.findall(r"^# (.+?) (?:media pack|brand guide)$", src, re.M)
        for slot in slots:
            if slot != name:
                fail(path, f"says '{slot}' where the site's name '{name}' should be", "site-name-changed")
        # No other email or domain: in URLs, the website fields, and anything that looks like a domain.
        for e in sorted(set(re.findall(EMAIL_RE, src)) - {email}):
            fail(path, f"has another email address '{e}'")
        text = re.sub(EMAIL_RE, "", src)
        hosts = set(re.findall(r"https?://([^/\s\"'<>)]+)", text))
        hosts |= {h.strip() for h in re.findall(r'<dt>Website</dt><dd>([^<]+)</dd>|>([^<\s]+\.[a-z]{2,})</a>', text) for h in h if h}
        # A card's website may add a page's path, like the host card's '/host'.
        for site in re.findall(r'<span class="site">([^<]+)</span>', text):
            host, _, page = site.strip().partition("/")
            hosts.add(host)
            if page and not os.path.exists(os.path.join(SITE, page.strip("/"), "index.html")):
                fail(path, f"links to '{site.strip()}', but site/{page.strip('/')}/index.html doesn't exist", "page-added-removed-or-renamed")
        hosts |= set(re.findall(r"\b(?:[a-z0-9-]+\.)+(?:dev|uk|com|org|net|io|app|co|eu|info|site|xyz|network|radio)\b", text, re.I))
        for h in sorted(hosts - {domain, site_host} - MEDIA_HOSTS):
            if not re.search(r"\.(?:html|md|pdf|svg|png|css|docx|odt)$", h):
                fail(path, f"has another domain '{h}'")
    for path, part, meta in (("media-pack/letter/letter.docx", "word/header1.xml", "docProps/core.xml"),
                             ("media-pack/letter/letter.odt", "styles.xml", "meta.xml")):
        if exists(path):
            with zipfile.ZipFile(os.path.join(ROOT, path)) as z:
                sources[path] = z.read(part).decode("utf-8") + z.read(meta).decode("utf-8")
    for path, src in sources.items():
        for label, value in (("name", name), ("domain", domain), ("email", email)):
            if value not in src:
                fail(path, f"doesn't have the site's {label} '{value}'")
    for path in ("tools/og-card.html", "tools/media-logo.html"):
        if not exists(path) or name not in read(path):
            fail(path, f"doesn't have the site's name '{name}'", "site-name-changed")

    # Colours: the guides list the palette, and the templates use only its colours (and white).
    css = read("site/assets/css/style.css")
    root = css[css.index(":root"):]
    root = root[:root.index("}")]
    tokens = {t: v.lower() for t, v in re.findall(r"--([\w-]+):\s*(#[0-9a-fA-F]{6})\b", root)}
    for token in ("bg", "text", "muted", "violet", "violet-deep", "purple"):
        for path in ("media-pack/brand.md", "media-pack/brand.html"):
            if token in tokens and path in sources and tokens[token] not in sources[path].lower():
                fail(path, f"doesn't list --{token} ({tokens[token]}) from style.css", "visual-or-css-change")
    allowed = set(tokens.values()) | {"#ffffff", "#fff"}
    templates = [f"media-pack/{p}" for p in ("README.html", "brand.html", "card/card.css", "card/card.html", "card/card-sheet.html",
                                             "card - host a repeater/card.html", "card - host a repeater/card-sheet.html", "letter/letter.html")]
    for path in templates + ["tools/media-logo.html", "tools/mediapack.py"]:
        if not exists(path):
            continue
        src = read(path)
        found = {c.lower() for c in re.findall(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b", src)}
        found |= {"#" + c.lower() for c in re.findall(r'w:(?:color|val)="([0-9A-Fa-f]{6})"', src)}
        for c in sorted(found - allowed):
            fail(path, f"uses {c}, which isn't in style.css's palette", "visual-or-css-change")


def main() -> int:
    external = "--external" in sys.argv
    errors: list[str] = []
    notes: list[str] = []
    pages = public_pages()
    parsed = {p: parse(p) for p in pages}
    navs: dict[str, list[str]] = {}
    external_urls: set[str] = set()
    canonical_base = ""
    # The site's own host (links to it aren't external).
    site_host = urllib.parse.urlparse(parsed["index.html"].canonical).netloc if "index.html" in parsed else ""

    for path, page in parsed.items():
        err = lambda msg: errors.append(f"site/{path}: {msg}")
        is_404 = path == "404.html"

        if page.headings.count(1) != 1:
            err(f"expected one <h1>, found {page.headings.count(1)}")
        for a, b in zip(page.headings, page.headings[1:]):
            if b > a + 1:
                err(f"heading level jumps from h{a} to h{b}")
        dupes = sorted({i for i in page.ids if page.ids.count(i) > 1})
        if dupes:
            err(f"duplicate ids: {dupes}")
        missing = [r for r in page.refs if r not in page.ids]
        if missing:
            err(f"aria references to missing ids: {missing}")
        if page.no_anchor:
            err(f"{len(page.no_anchor)} heading/FAQ item(s) without an id: {page.no_anchor}")
        if page.bad_ids:
            err(f"ids should be lower-case words joined by hyphens: {page.bad_ids}")
        if page.imgs_no_alt:
            err(f"{page.imgs_no_alt} <img> without alt")
        if not page.title.strip():
            err("missing <title>")

        if not is_404:
            for key in ("description", "og:title", "og:description", "og:url", "og:image", "twitter:card"):
                if not page.meta.get(key):
                    err(f"missing meta {key}")
            if not page.canonical:
                err("missing canonical link")
            else:
                u = urllib.parse.urlparse(page.canonical)
                canonical_base = canonical_base or f"{u.scheme}://{u.netloc}"
                if u.path != url_path(path):
                    err(f"canonical path {u.path} should be {url_path(path)}")
                if page.meta.get("og:url") != page.canonical:
                    err("og:url differs from canonical")
            navs[path] = [os.path.normpath(resolve(path, h)[0]) for h in page.nav]

        # The only embed allowed is the MeshMapper coverage map, loaded by site.js when its
        # button is pressed (data-embed-src). A plain iframe would load with the page.
        for frame in page.iframes:
            src = frame.get("data-embed-src") or frame.get("src", "")
            host = urllib.parse.urlparse(src).netloc
            if host not in EMBED_HOSTS:
                err(f"embed from '{host or src}' isn't allowed: the only embed is the MeshMapper map (see AGENTS.md rule 2)")
            if "data-embed-src" not in frame:
                err("embed must load on request: use a data-embed-src box with a button, not an iframe (see docs/development.md#principles)")
            elif not frame.get("data-embed-title", "").strip():
                err("embed box needs a data-embed-title")

        # External links open in a new tab.
        for href, target, rel in page.ext_links:
            if urllib.parse.urlparse(href).netloc == site_host:
                continue
            if target != "_blank" or "noopener" not in rel.split():
                err(f'external link should have target="_blank" rel="noopener": {href}')

        for tag, href in page.links:
            if href.startswith(("http://", "https://")):
                if tag == "a":
                    external_urls.add(href)
                continue
            if href.startswith(("mailto:", "tel:", "data:")):
                continue
            target, frag = resolve(path, href)
            if target == ".." or target.startswith(".." + os.sep):
                err(f"link points outside site/, which isn't published: {href}")
                continue
            if not os.path.exists(os.path.join(SITE, target)):
                err(f"broken link {href}")
                continue
            if frag and target.endswith(".html"):
                tp = parsed.get(target) or parse(target)
                if frag not in tp.ids:
                    err(f"anchor #{frag} not found ({href})")

    # Nav must match across pages.
    if navs:
        reference_page, reference = next(iter(navs.items()))
        for path, nav in navs.items():
            if nav != reference:
                errors.append(f"site/{path}: main nav differs from site/{reference_page}")
        listed = {os.path.normpath(p) for p in reference}
        for path in navs:
            if path not in listed:
                notes.append(f"site/{path}: not in the main nav (fine if intentional)")

    # The sitemap page links to every page except 404, privacy, and itself.
    if "sitemap/index.html" in parsed:
        listed = {
            os.path.normpath(resolve("sitemap/index.html", href)[0])
            for tag, href in parsed["sitemap/index.html"].links
            if tag == "a" and not href.startswith(("http", "mailto:"))
        }
        for p in pages:
            if p not in ("404.html", "sitemap/index.html", "privacy/index.html") and os.path.normpath(p) not in listed:
                errors.append(f"site/sitemap/index.html: doesn't list site/{p}")
    else:
        errors.append("site/sitemap/index.html is missing")

    # Sitemap must list every public page except 404, and nothing else.
    with open(os.path.join(SITE, "sitemap.xml"), encoding="utf-8") as f:
        locs = set(re.findall(r"<loc>([^<]+)</loc>", f.read()))
    expected = {canonical_base + url_path(p) for p in pages if p != "404.html"}
    for loc in sorted(expected - locs):
        errors.append(f"site/sitemap.xml: missing {loc}")
    for loc in sorted(locs - expected):
        errors.append(f"site/sitemap.xml: stale entry {loc}")

    check_settings(pages, errors)
    check_emails(pages, errors)
    check_versions(pages, errors)
    if "index.html" in parsed:
        check_media_pack(parsed["index.html"], errors)

    # No em or en dashes in any text file in the repo.
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in {".git", "node_modules"}]
        for name in filenames:
            if not name.endswith((".html", ".md", ".css", ".js", ".py", ".sh", ".xml", ".txt", ".webmanifest", ".yml")):
                continue
            rel = os.path.relpath(os.path.join(dirpath, name), ROOT)
            with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
                for n, line in enumerate(fh, 1):
                    if any(p in line for p in DASHES):
                        errors.append(f"{rel}:{n}: em or en dash (use a plain hyphen, see docs/content.md)")

    if external:
        for url in sorted(external_urls):
            if ".example" in url:
                print(f"  placeholder  {url}")
                continue
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (site link check)"})
                with urllib.request.urlopen(req, timeout=15) as r:
                    status = r.status
            except Exception as e:  # noqa: BLE001
                status = getattr(e, "code", None) or type(e).__name__
            ok = status == 200
            print(f"  {'ok ' if ok else 'BAD'} {status}  {url}")
            if not ok:
                errors.append(f"external link {url} returned {status}")

    print(f"checked {len(pages)} pages in site/")
    for n in notes:
        print(f"  note {n}")
    for e in errors:
        print(f"  FAIL {e}")
    if not errors:
        print("all good")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
