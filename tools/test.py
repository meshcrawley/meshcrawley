#!/usr/bin/env python3
"""Local tests for the site and the media pack. Standard library only, plus
sips (macOS) for reading pixels.

Usage:
  python3 tools/test.py            # the checker, plus tests of the generated files
  python3 tools/test.py --render   # also re-renders everything in a temporary copy
                                   # and compares (needs Firefox, about 15 seconds)

Tests:
  - tools/check-site.py passes
  - each page's social card exists and is 1200 x 630; the icons, favicon.ico,
    and the web manifest's icons have the right sizes
  - media pack logo PNGs: the right sizes, not blank, and nothing touching the
    edges (a long name would be cut off)
  - PDFs: page size, page count, vector only (no images), and only the brand
    fonts embedded (no fallback fonts)
  - letter.docx and letter.odt: valid zips, well-formed XML, parts and links
    that resolve, A4 pages
  - every file the media pack's HTML and CSS point to exists inside media-pack/
  - with --render: committed generated files match a fresh render

Exits non-zero if anything fails.
"""
from __future__ import annotations

import json
import os
import posixpath
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile
import zlib
from urllib.parse import unquote
from xml.etree import ElementTree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
MEDIA = os.path.join(ROOT, "media-pack")
DARK, WHITE = (0x18, 0x18, 0x1B), (0xFF, 0xFF, 0xFF)
A4 = (210, 297)

# Media pack images: (path, width, height, background).
PNGS = [(f"logo/png/logo-on-{bg}-{s}.png", s, s, c) for bg, c in (("dark", DARK), ("white", WHITE)) for s in (128, 256, 512, 1024)]
PNGS += [(f"logo/png/logo-name-on-{bg}-{w}.png", w, w // 4, c) for bg, c in (("dark", DARK), ("white", WHITE)) for w in (600, 1200, 2400)]
PNGS += [("letter/letterhead.png", 2040, 260, WHITE)]
# Images whose pixels are tested: the largest of each kind (the rest are scaled from them).
PIXEL_TESTS = {"logo/png/logo-on-dark-1024.png", "logo/png/logo-on-white-1024.png",
               "logo/png/logo-name-on-dark-2400.png", "logo/png/logo-name-on-white-2400.png", "letter/letterhead.png"}
# PDFs: (path, width mm, height mm, pages).
HOST_CARD = "card - host a repeater"
PDFS = [("card/card-dark.pdf", 91, 61, 1), ("card/card-light.pdf", 91, 61, 1),
        ("card/card-sheet-dark.pdf", *A4, 1), ("card/card-sheet-light.pdf", *A4, 1),
        (f"{HOST_CARD}/card-dark.pdf", 91, 61, 1), (f"{HOST_CARD}/card-light.pdf", 91, 61, 1),
        (f"{HOST_CARD}/card-sheet-dark.pdf", *A4, 1), (f"{HOST_CARD}/card-sheet-light.pdf", *A4, 1),
        ("letter/letter.pdf", *A4, 1), ("brand.pdf", *A4, 1),
        ("logo/logo-name-on-dark.pdf", 635, 158.75, 1), ("logo/logo-name-on-white.pdf", 635, 158.75, 1)]

# Fonts allowed in the PDFs: the brand fonts, and Firefox's list bullets.
PDF_FONTS = ("JetBrainsMono", "IBMPlexSans", "Mozilla_Bullet")

failures: list[str] = []


def fail(where: str, msg: str) -> None:
    failures.append(f"{where}: {msg}")


def rel(path: str) -> str:
    return os.path.relpath(path, ROOT)


def png_size(path: str) -> tuple[int, int]:
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    return struct.unpack(">II", head[16:24])


def edge_and_middle(path: str) -> tuple[list[tuple[int, int, int]], list[tuple[int, int, int]]]:
    """Pixels on the image's edges, and along its middle row (via a BMP from sips)."""
    with tempfile.TemporaryDirectory() as tmp:
        bmp = os.path.join(tmp, "x.bmp")
        subprocess.run(["sips", "-s", "format", "bmp", path, "--out", bmp], check=True, capture_output=True)
        with open(bmp, "rb") as f:
            data = f.read()
    offset, = struct.unpack("<I", data[10:14])
    w, h = struct.unpack("<ii", data[18:26])
    bpp, = struct.unpack("<H", data[28:30])
    step, stride = bpp // 8, ((w * bpp + 31) // 32) * 4

    def px(x: int, y: int) -> tuple[int, int, int]:
        row = (h - 1 - y) if h > 0 else y  # Bottom-up unless the height is negative.
        i = offset + row * stride + x * step
        b, g, r = data[i:i + 3]
        return r, g, b

    h = abs(h)
    edges = [px(x, y) for x in range(w) for y in (0, h - 1)] + [px(x, y) for y in range(h) for x in (0, w - 1)]
    middle = [px(x, h // 2) for x in range(w)]
    return edges, middle


def near(a: tuple[int, int, int], b: tuple[int, int, int], tolerance: int = 6) -> bool:
    return all(abs(x - y) <= tolerance for x, y in zip(a, b))


def pdf_streams(data: bytes) -> bytes:
    out = [data]
    for m in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S):
        try:
            out.append(zlib.decompress(m.group(1)))
        except zlib.error:
            pass
    return b"\n".join(out)


def test_checker() -> None:
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "check-site.py")], capture_output=True, text=True)
    if r.returncode != 0:
        fail("tools/check-site.py", "failed:\n" + "\n".join(ln for ln in r.stdout.splitlines() if "FAIL" in ln))


def test_site_images() -> None:
    for dirpath, _, files in os.walk(SITE):
        for name in files:
            if name not in ("index.html", "404.html"):
                continue
            path = os.path.join(dirpath, name)
            with open(path, encoding="utf-8") as f:
                m = re.search(r'<meta property="og:image" content="https?://[^/]+/([^"]+)"', f.read())
            if not m:
                continue
            img = os.path.join(SITE, m.group(1))
            if not os.path.exists(img):
                fail(rel(path), f"social card {m.group(1)} is missing")
            elif png_size(img) != (1200, 630):
                fail(rel(img), f"is {png_size(img)}, expected (1200, 630)")
    for name, size in (("icon-192.png", 192), ("icon-512.png", 512), ("apple-touch-icon.png", 180)):
        path = os.path.join(SITE, name)
        if not os.path.exists(path) or png_size(path) != (size, size):
            fail(f"site/{name}", f"missing or not {size} x {size}")
    with open(os.path.join(SITE, "favicon.ico"), "rb") as f:
        ico = f.read()
    count, = struct.unpack("<H", ico[4:6])
    sizes = sorted((ico[6 + 16 * i] or 256) for i in range(count))
    if sizes != [16, 32, 48]:
        fail("site/favicon.ico", f"has sizes {sizes}, expected [16, 32, 48]")
    with open(os.path.join(SITE, "site.webmanifest"), encoding="utf-8") as f:
        for icon in json.load(f)["icons"]:
            path = os.path.join(SITE, icon["src"])
            w, h = (int(n) for n in icon["sizes"].split("x"))
            if not os.path.exists(path) or png_size(path) != (w, h):
                fail("site/site.webmanifest", f"icon {icon['src']} missing or not {icon['sizes']}")
    try:
        ElementTree.parse(os.path.join(SITE, "favicon.svg"))
    except ElementTree.ParseError as e:
        fail("site/favicon.svg", f"isn't valid XML: {e}")


def test_media_images() -> None:
    for name in ("logo/logo-on-dark.svg", "logo/logo-on-light.svg"):
        try:
            ElementTree.parse(os.path.join(MEDIA, name))
        except (ElementTree.ParseError, FileNotFoundError) as e:
            fail(f"media-pack/{name}", f"isn't valid SVG: {e}")
    has_sips = shutil.which("sips") is not None
    for name, w, h, bg in PNGS:
        path = os.path.join(MEDIA, name)
        if not os.path.exists(path):
            fail(f"media-pack/{name}", "missing")
            continue
        if png_size(path) != (w, h):
            fail(f"media-pack/{name}", f"is {png_size(path)}, expected {(w, h)}")
        if has_sips and name in PIXEL_TESTS:
            edges, middle = edge_and_middle(path)
            if not all(near(p, bg) for p in edges):
                fail(f"media-pack/{name}", "something touches the edge: make the capture bigger in tools/render-images.sh")
            if all(near(p, bg) for p in middle):
                fail(f"media-pack/{name}", "looks blank")
    if not has_sips:
        print("  note: sips not found, skipped the pixel tests")


def test_pdfs() -> None:
    for name, w, h, pages in PDFS:
        path = os.path.join(MEDIA, name)
        if not os.path.exists(path):
            fail(f"media-pack/{name}", "missing")
            continue
        with open(path, "rb") as f:
            data = f.read()
        where = f"media-pack/{name}"
        if not data.startswith(b"%PDF-") or b"%%EOF" not in data[-1024:]:
            fail(where, "isn't a complete PDF")
            continue
        n = len(re.findall(rb"/Type\s*/Page\b(?!s)", data))
        if n != pages:
            fail(where, f"has {n} pages, expected {pages}")
        box = re.search(rb"/MediaBox\s*\[\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)", data)
        if box:
            mm = [float(x) / 72 * 25.4 for x in box.groups()[2:]]
            if abs(mm[0] - w) > 0.6 or abs(mm[1] - h) > 0.6:
                fail(where, f"is {mm[0]:.1f} x {mm[1]:.1f} mm, expected {w} x {h}")
        all_data = pdf_streams(data)
        if re.search(rb"/Subtype\s*/Image", all_data):
            fail(where, "has a raster image: it should be vector only")
        fonts = {n.split(b"+")[-1].decode() for n in re.findall(rb"/(?:FontName|BaseFont)\s*/([\w+.-]+)", all_data)}
        if not fonts:
            fail(where, "has no embedded fonts")
        for font in sorted(fonts):
            if not font.startswith(PDF_FONTS):
                fail(where, f"uses {font}: a brand font didn't load (check the @font-face rules)")


def test_letters() -> None:
    path = os.path.join(MEDIA, "letter", "letter.docx")
    try:
        with zipfile.ZipFile(path) as z:
            names = set(z.namelist())
            if z.testzip():
                fail("media-pack/letter/letter.docx", "has a corrupt entry")
            xml = {n: z.read(n) for n in names if n.endswith((".xml", ".rels"))}
    except (zipfile.BadZipFile, FileNotFoundError) as e:
        fail("media-pack/letter/letter.docx", f"can't be opened: {e}")
    else:
        parsed = {}
        for n, data in xml.items():
            try:
                parsed[n] = ElementTree.fromstring(data)
            except ElementTree.ParseError as e:
                fail(f"media-pack/letter/letter.docx: {n}", f"isn't well-formed XML: {e}")
        ct = parsed.get("[Content_Types].xml")
        if ct is not None:
            defaults = {e.get("Extension") for e in ct if e.tag.endswith("Default")}
            overrides = {e.get("PartName").lstrip("/") for e in ct if e.tag.endswith("Override")}
            for n in names - {"[Content_Types].xml"}:
                if n not in overrides and n.rsplit(".", 1)[-1] not in defaults:
                    fail("media-pack/letter/letter.docx", f"{n} has no content type")
        for n, root in parsed.items():
            if not n.endswith(".rels"):
                continue
            base = posixpath.dirname(posixpath.dirname(n))
            for r in root:
                if r.get("TargetMode") == "External":
                    continue
                target = posixpath.normpath(posixpath.join(base, r.get("Target")))
                if target not in names:
                    fail("media-pack/letter/letter.docx", f"{n} points to missing {target}")
        doc = xml.get("word/document.xml", b"")
        if b'w:w="11906"' not in doc or b'w:h="16838"' not in doc:
            fail("media-pack/letter/letter.docx", "page isn't A4")

    path = os.path.join(MEDIA, "letter", "letter.odt")
    try:
        with zipfile.ZipFile(path) as z:
            infos = z.infolist()
            names = {i.filename for i in infos}
            first = infos[0]
            if first.filename != "mimetype" or first.compress_type != zipfile.ZIP_STORED or z.read("mimetype") != b"application/vnd.oasis.opendocument.text":
                fail("media-pack/letter/letter.odt", "mimetype must be the first entry, stored, and say opendocument.text")
            for n in names:
                if n.endswith(".xml"):
                    try:
                        ElementTree.fromstring(z.read(n))
                    except ElementTree.ParseError as e:
                        fail(f"media-pack/letter/letter.odt: {n}", f"isn't well-formed XML: {e}")
            manifest = ElementTree.fromstring(z.read("META-INF/manifest.xml"))
            listed = {e.get("{urn:oasis:names:tc:opendocument:xmlns:manifest:1.0}full-path") for e in manifest}
            for n in names - {"mimetype", "META-INF/manifest.xml"} - listed:
                fail("media-pack/letter/letter.odt", f"{n} isn't in the manifest")
            for n in listed - names - {"/"}:
                fail("media-pack/letter/letter.odt", f"manifest lists missing {n}")
            if b'fo:page-width="210mm"' not in z.read("styles.xml") or b'fo:page-height="297mm"' not in z.read("styles.xml"):
                fail("media-pack/letter/letter.odt", "page isn't A4")
    except (zipfile.BadZipFile, FileNotFoundError, KeyError) as e:
        fail("media-pack/letter/letter.odt", f"can't be opened: {e}")


def test_media_paths() -> None:
    ref = re.compile(r"""(?:src|href)\s*=\s*["']([^"'#]+)|url\(\s*["']?([^"')]+)|["']((?:\.\./)+[\w./-]+\.\w+)["']""")
    for dirpath, _, files in os.walk(MEDIA):
        for name in files:
            if not name.endswith((".html", ".css")):
                continue
            path = os.path.join(dirpath, name)
            with open(path, encoding="utf-8") as f:
                src = f.read()
            for m in ref.finditer(src):
                target = next(g for g in m.groups() if g)
                if re.match(r"[a-z]+:", target):
                    continue  # http(s):, mailto:, data:
                full = os.path.normpath(os.path.join(dirpath, unquote(target)))
                if not full.startswith(MEDIA + os.sep):
                    fail(rel(path), f"points outside media-pack/: {target}")
                elif not os.path.exists(full):
                    fail(rel(path), f"points to a missing file: {target}")


# Media pack files edited by hand; everything else in media-pack/ is generated.
HAND_EDITED = {"README.md", "README.html", "brand.md", "brand.html", "card/card.css", "card/card.html",
               "card/card-sheet.html", f"{HOST_CARD}/card.html", f"{HOST_CARD}/card-sheet.html", "letter/letter.html"}
SITE_GENERATED = ("icon-192.png", "icon-512.png", "apple-touch-icon.png", "favicon.ico")


def files_under(top: str) -> dict[str, str]:
    out = {}
    for dirpath, _, names in os.walk(top):
        for name in names:
            if not name.startswith("."):
                full = os.path.join(dirpath, name)
                out[os.path.relpath(full, top)] = full
    return out


def test_render() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        copy = os.path.join(tmp, "repo")
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", ".DS_Store", "__pycache__"))
        # Delete the generated files, so the render must make every one again.
        for name, full in files_under(os.path.join(copy, "media-pack")).items():
            if name not in HAND_EDITED:
                os.remove(full)
        for name, full in files_under(os.path.join(copy, "site")).items():
            if name in SITE_GENERATED or name.startswith(os.path.join("assets", "img", "og") + os.sep):
                os.remove(full)
        env = dict(os.environ, PORT="8797", MARIONETTE_PORT="2831")
        r = subprocess.run(["sh", os.path.join(copy, "tools", "render-images.sh")], env=env, capture_output=True, text=True)
        if r.returncode != 0:
            fail("tools/render-images.sh", f"failed:\n{r.stdout[-500:]}{r.stderr[-500:]}")
            return
        for top in ("site", "media-pack"):
            fresh, committed = files_under(os.path.join(copy, top)), files_under(os.path.join(ROOT, top))
            for name in sorted(committed.keys() | fresh.keys()):
                where = f"{top}/{name}"
                if name not in fresh:
                    fail(where, "isn't made by a fresh render: delete it, or check tools/render-images.sh")
                elif name not in committed:
                    fail(where, "is made by a fresh render but missing: run ./tools/render-images.sh")
                else:
                    with open(fresh[name], "rb") as a, open(committed[name], "rb") as b:
                        if a.read() != b.read():
                            fail(where, "differs from a fresh render: run ./tools/render-images.sh")


def main() -> int:
    tests = [test_checker, test_site_images, test_media_images, test_pdfs, test_letters, test_media_paths]
    if "--render" in sys.argv:
        tests.append(test_render)
    for test in tests:
        before = len(failures)
        test()
        print(f"  {'ok  ' if len(failures) == before else 'FAIL'} {test.__name__[5:].replace('_', ' ')}")
    for f in failures:
        print(f"  FAIL {f}")
    if not failures:
        print("all good")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
