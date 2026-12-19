#!/usr/bin/env python3
"""Builds the media pack files that don't need a browser. Standard library only.

Usage:
  python3 tools/mediapack.py logos     # logo SVGs (from site/assets/img/logo.svg) and font copies
  python3 tools/mediapack.py letters   # letter.docx and letter.odt, with the name, domain, and
                                       # email from site/index.html (needs letter/letterhead.png)

tools/check-site.py imports it to check the logo SVGs and fonts.
"""
from __future__ import annotations

import os
import re
import shutil
import struct
import sys
import zipfile
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
MEDIA = os.path.join(ROOT, "media-pack")
OUT = os.path.join(MEDIA, "letter")
IMAGE = os.path.join(OUT, "letterhead.png")
DATE = (2026, 1, 1, 0, 0, 0)  # Fixed zip timestamps.

PAGE_W, MARGIN = 210, 20  # mm
TEXT_W = PAGE_W - 2 * MARGIN
LOGO_W = 80  # mm
SAMPLE = [  # (lines, gap after)
    (["Recipient name", "Address line 1", "Address line 2", "Town", "Postcode"], True),
    (["1 January 2027"], True),
    (["Dear Recipient name,"], False),
    (["Write your letter here. Replace this text, then print the letter or save it as a PDF."], False),
    (["Keep it short and friendly, and say how the reader can get in touch or join in."], False),
    (["Yours sincerely,"], True),
    (["Your name", "{name}"], False),
]


def site_details() -> tuple[str, str, str]:
    with open(os.path.join(ROOT, "site", "index.html"), encoding="utf-8") as f:
        home = f.read()
    name = re.search(r'<meta property="og:site_name" content="([^"]+)"', home).group(1)
    # Printed material shows the domain without 'www.'.
    domain = re.search(r'<link rel="canonical" href="https?://([^/"]+)', home).group(1).removeprefix("www.")
    email = re.search(r'"email":\s*"([^"]+)"', home).group(1)
    return name, domain, email


def png_size(path: str) -> tuple[int, int]:
    with open(path, "rb") as f:
        return struct.unpack(">II", f.read(24)[16:24])


def write_zip(path: str, files: list[tuple[str, bytes | str]], stored_first: bool = False) -> None:
    with zipfile.ZipFile(path, "w") as z:
        for i, (name, data) in enumerate(files):
            info = zipfile.ZipInfo(name, DATE)
            info.compress_type = zipfile.ZIP_STORED if stored_first and i == 0 else zipfile.ZIP_DEFLATED
            z.writestr(info, data)


# --- Logo and fonts -------------------------------------------------------

# Light-background logo colours: white to background, violet to deep violet.
LIGHT_LOGO = (("#f4f4f5", "#18181b"), ("#b794ff", "#5b21b6"))


def logo_versions(master: str) -> tuple[str, str]:
    """The master logo without comments, and its light-background version."""
    dark = re.sub(r"[ \t]*<!--.*?-->[ \t]*\n?", "", master, flags=re.S)
    light = dark
    for old, new in LIGHT_LOGO:
        light = re.sub(re.escape(old), new, light, flags=re.I)
    return dark, light


def font_files(folder: str) -> set[str]:
    """The font and licence files in a folder."""
    if not os.path.isdir(folder):
        return set()
    return {n for n in os.listdir(folder) if n.endswith(".woff2") or (n.startswith("OFL-") and n.endswith(".txt"))}


def build_logos() -> None:
    with open(os.path.join(SITE, "assets", "img", "logo.svg"), encoding="utf-8") as f:
        dark, light = logo_versions(f.read())
    os.makedirs(os.path.join(MEDIA, "logo"), exist_ok=True)
    for name, svg in (("logo-on-dark.svg", dark), ("logo-on-light.svg", light)):
        with open(os.path.join(MEDIA, "logo", name), "w", encoding="utf-8") as f:
            f.write(svg)
    src, dst = os.path.join(SITE, "assets", "fonts"), os.path.join(MEDIA, "fonts")
    os.makedirs(dst, exist_ok=True)
    for name in font_files(dst) - font_files(src):
        os.remove(os.path.join(dst, name))
    for name in font_files(src):
        shutil.copyfile(os.path.join(src, name), os.path.join(dst, name))
    print("logos: media-pack/logo/*.svg, media-pack/fonts/")


# --- Word -----------------------------------------------------------------

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'


def twips(mm: float) -> int:
    return round(mm / 25.4 * 1440)


def emu(mm: float) -> int:
    return round(mm * 36000)


def docx(name: str, domain: str, email: str, image: bytes, logo_h: float) -> list[tuple[str, str | bytes]]:
    def para(lines: list[str], gap: bool) -> str:
        runs = "<w:r><w:br/></w:r>".join(f"<w:r><w:t xml:space=\"preserve\">{escape(t.format(name=name))}</w:t></w:r>" for t in lines)
        spacing = '<w:pPr><w:spacing w:after="480"/></w:pPr>' if gap else ""
        return f"<w:p>{spacing}{runs}</w:p>"

    cx, cy = emu(LOGO_W), emu(logo_h)
    logo = f"""<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="1" name="Logo" descr="{escape(name)}"/><a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="0" name="letterhead.png"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="rId1"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>"""
    left_w, right_w = twips(LOGO_W + 10), twips(TEXT_W - LOGO_W - 10)
    contact = '<w:pPr><w:pStyle w:val="Header"/><w:jc w:val="right"/></w:pPr>'
    small = '<w:sz w:val="19"/><w:szCs w:val="19"/>'
    header = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:hdr {W} xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"><w:tbl><w:tblPr><w:tblW w:w="{left_w + right_w}" w:type="dxa"/><w:tblBorders><w:top w:val="nil"/><w:left w:val="nil"/><w:bottom w:val="nil"/><w:right w:val="nil"/><w:insideH w:val="nil"/><w:insideV w:val="nil"/></w:tblBorders><w:tblLayout w:type="fixed"/><w:tblLook w:val="0000"/></w:tblPr><w:tblGrid><w:gridCol w:w="{left_w}"/><w:gridCol w:w="{right_w}"/></w:tblGrid><w:tr><w:tc><w:tcPr><w:tcW w:w="{left_w}" w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr><w:p><w:pPr><w:pStyle w:val="Header"/></w:pPr>{logo}</w:p></w:tc><w:tc><w:tcPr><w:tcW w:w="{right_w}" w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr><w:p>{contact}<w:r><w:rPr><w:b/><w:color w:val="5B21B6"/>{small}</w:rPr><w:t>{escape(domain)}</w:t></w:r></w:p><w:p>{contact}<w:r><w:rPr>{small}</w:rPr><w:t>{escape(email)}</w:t></w:r></w:p></w:tc></w:tr></w:tbl><w:p><w:pPr><w:pStyle w:val="Header"/><w:pBdr><w:bottom w:val="single" w:sz="8" w:space="1" w:color="B794FF"/></w:pBdr><w:rPr><w:sz w:val="8"/><w:szCs w:val="8"/></w:rPr></w:pPr></w:p></w:hdr>"""
    body = "".join(para(lines, gap) for lines, gap in SAMPLE)
    document = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document {W}><w:body>{body}<w:sectPr><w:headerReference w:type="default" r:id="rId3"/><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="{twips(45)}" w:right="{twips(MARGIN)}" w:bottom="{twips(MARGIN)}" w:left="{twips(MARGIN)}" w:header="{twips(15)}" w:footer="{twips(10)}" w:gutter="0"/></w:sectPr></w:body></w:document>"""
    font = '<w:rFonts w:ascii="IBM Plex Sans" w:hAnsi="IBM Plex Sans" w:eastAsia="IBM Plex Sans" w:cs="IBM Plex Sans"/>'
    styles = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles {W}><w:docDefaults><w:rPrDefault><w:rPr>{font}<w:color w:val="18181b"/><w:sz w:val="22"/><w:szCs w:val="22"/><w:lang w:val="en-GB"/></w:rPr></w:rPrDefault><w:pPrDefault><w:pPr><w:spacing w:after="200" w:line="324" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults><w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style><w:style w:type="paragraph" w:styleId="Header"><w:name w:val="header"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/></w:pPr></w:style><w:style w:type="table" w:default="1" w:styleId="TableNormal"><w:name w:val="Normal Table"/><w:tblPr><w:tblInd w:w="0" w:type="dxa"/><w:tblCellMar><w:top w:w="0" w:type="dxa"/><w:left w:w="0" w:type="dxa"/><w:bottom w:w="0" w:type="dxa"/><w:right w:w="0" w:type="dxa"/></w:tblCellMar></w:tblPr></w:style></w:styles>"""
    return [
        ("[Content_Types].xml", """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/><Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/><Override PartName="/word/fontTable.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.fontTable+xml"/><Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/><Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/><Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/></Types>"""),
        ("_rels/.rels", """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/><Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/></Relationships>"""),
        ("docProps/core.xml", f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>Letter</dc:title><dc:creator>{escape(name)}</dc:creator></cp:coreProperties>"""),
        ("docProps/app.xml", """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"><Application>tools/mediapack.py</Application></Properties>"""),
        ("word/_rels/document.xml.rels", """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/><Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/><Relationship Id="rId4" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/fontTable" Target="fontTable.xml"/></Relationships>"""),
        ("word/_rels/header1.xml.rels", """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/letterhead.png"/></Relationships>"""),
        ("word/document.xml", document),
        ("word/header1.xml", header),
        ("word/styles.xml", styles),
        ("word/settings.xml", f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:settings {W}><w:defaultTabStop w:val="720"/><w:compat><w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat></w:settings>"""),
        # IBM Plex Sans, with Arial where it isn't installed.
        ("word/fontTable.xml", f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:fonts {W}><w:font w:name="IBM Plex Sans"><w:altName w:val="Arial"/><w:panose1 w:val="020B0503050203000203"/><w:charset w:val="00"/><w:family w:val="swiss"/><w:pitch w:val="variable"/></w:font></w:fonts>"""),
        ("word/media/letterhead.png", image),
    ]


# --- OpenDocument ---------------------------------------------------------

NS = ('xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
      'xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0" '
      'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" '
      'xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" '
      'xmlns:draw="urn:oasis:names:tc:opendocument:xmlns:drawing:1.0" '
      'xmlns:fo="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0" '
      'xmlns:xlink="http://www.w3.org/1999/xlink" '
      'xmlns:svg="urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0" '
      'xmlns:dc="http://purl.org/dc/elements/1.1/" '
      'xmlns:meta="urn:oasis:names:tc:opendocument:xmlns:meta:1.0" '
      'office:version="1.3"')


def odt(name: str, domain: str, email: str, image: bytes, logo_h: float) -> list[tuple[str, str | bytes]]:
    def para(i: int, lines: list[str], gap: bool) -> str:
        style = "First" if i == 0 else ("Gap" if gap else "Standard")
        text = "<text:line-break/>".join(escape(t.format(name=name)) for t in lines)
        return f'<text:p text:style-name="{style}">{text}</text:p>'

    left_w = LOGO_W + 10
    styles = f"""<?xml version="1.0" encoding="UTF-8"?>
<office:document-styles {NS}><office:font-face-decls><style:font-face style:name="IBM Plex Sans" svg:font-family="'IBM Plex Sans'" style:font-family-generic="swiss"/></office:font-face-decls><office:styles><style:default-style style:family="paragraph"><style:paragraph-properties fo:margin-top="0mm" fo:margin-bottom="3.5mm" fo:line-height="135%"/><style:text-properties style:font-name="IBM Plex Sans" fo:font-size="11pt" fo:color="#18181b" fo:language="en" fo:country="GB"/></style:default-style><style:style style:name="Standard" style:family="paragraph" style:class="text"/><style:style style:name="Header" style:family="paragraph" style:parent-style-name="Standard"><style:paragraph-properties fo:margin-bottom="0mm" fo:line-height="100%"/></style:style><style:style style:name="Contact" style:family="paragraph" style:parent-style-name="Header"><style:paragraph-properties fo:text-align="end"/><style:text-properties fo:font-size="9.5pt"/></style:style><style:style style:name="Rule" style:family="paragraph" style:parent-style-name="Header"><style:paragraph-properties fo:margin-top="3mm" fo:border-bottom="0.35mm solid #b794ff" fo:padding="0mm"/><style:text-properties fo:font-size="2pt"/></style:style><style:style style:name="Site" style:family="text"><style:text-properties fo:color="#5b21b6" fo:font-weight="bold"/></style:style></office:styles><office:automatic-styles><style:page-layout style:name="Page"><style:page-layout-properties fo:page-width="{PAGE_W}mm" fo:page-height="297mm" style:print-orientation="portrait" fo:margin-top="15mm" fo:margin-bottom="{MARGIN}mm" fo:margin-left="{MARGIN}mm" fo:margin-right="{MARGIN}mm"/><style:header-style><style:header-footer-properties fo:min-height="0mm" fo:margin-bottom="16mm"/></style:header-style></style:page-layout><style:style style:name="Letterhead" style:family="table"><style:table-properties style:width="{TEXT_W}mm" table:align="margins"/></style:style><style:style style:name="Letterhead.A" style:family="table-column"><style:table-column-properties style:column-width="{left_w}mm"/></style:style><style:style style:name="Letterhead.B" style:family="table-column"><style:table-column-properties style:column-width="{TEXT_W - left_w}mm"/></style:style><style:style style:name="Letterhead.Cell" style:family="table-cell"><style:table-cell-properties style:vertical-align="middle" fo:padding="0mm" fo:border="none"/></style:style><style:style style:name="Logo" style:family="graphic"><style:graphic-properties style:vertical-pos="middle" style:vertical-rel="text"/></style:style></office:automatic-styles><office:master-styles><style:master-page style:name="Standard" style:page-layout-name="Page"><style:header><table:table table:name="Letterhead" table:style-name="Letterhead"><table:table-column table:style-name="Letterhead.A"/><table:table-column table:style-name="Letterhead.B"/><table:table-row><table:table-cell table:style-name="Letterhead.Cell" office:value-type="string"><text:p text:style-name="Header"><draw:frame draw:style-name="Logo" draw:name="Logo" text:anchor-type="as-char" svg:width="{LOGO_W}mm" svg:height="{logo_h:.2f}mm"><draw:image xlink:href="Pictures/letterhead.png" xlink:type="simple" xlink:show="embed" xlink:actuate="onLoad"/><svg:title>{escape(name)}</svg:title></draw:frame></text:p></table:table-cell><table:table-cell table:style-name="Letterhead.Cell" office:value-type="string"><text:p text:style-name="Contact"><text:span text:style-name="Site">{escape(domain)}</text:span></text:p><text:p text:style-name="Contact">{escape(email)}</text:p></table:table-cell></table:table-row></table:table><text:p text:style-name="Rule"/></style:header></style:master-page></office:master-styles></office:document-styles>"""
    body = "".join(para(i, lines, gap) for i, (lines, gap) in enumerate(SAMPLE))
    content = f"""<?xml version="1.0" encoding="UTF-8"?>
<office:document-content {NS}><office:automatic-styles><style:style style:name="Gap" style:family="paragraph" style:parent-style-name="Standard"><style:paragraph-properties fo:margin-bottom="8.5mm"/></style:style><style:style style:name="First" style:family="paragraph" style:parent-style-name="Standard" style:master-page-name="Standard"><style:paragraph-properties fo:margin-bottom="8.5mm"/></style:style></office:automatic-styles><office:body><office:text>{body}</office:text></office:body></office:document-content>"""
    return [
        ("mimetype", "application/vnd.oasis.opendocument.text"),
        ("META-INF/manifest.xml", """<?xml version="1.0" encoding="UTF-8"?>
<manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0" manifest:version="1.3"><manifest:file-entry manifest:full-path="/" manifest:version="1.3" manifest:media-type="application/vnd.oasis.opendocument.text"/><manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/><manifest:file-entry manifest:full-path="styles.xml" manifest:media-type="text/xml"/><manifest:file-entry manifest:full-path="meta.xml" manifest:media-type="text/xml"/><manifest:file-entry manifest:full-path="Pictures/letterhead.png" manifest:media-type="image/png"/></manifest:manifest>"""),
        ("meta.xml", f"""<?xml version="1.0" encoding="UTF-8"?>
<office:document-meta {NS}><office:meta><dc:title>Letter</dc:title><meta:initial-creator>{escape(name)}</meta:initial-creator><meta:generator>tools/mediapack.py</meta:generator></office:meta></office:document-meta>"""),
        ("styles.xml", styles),
        ("content.xml", content),
        ("Pictures/letterhead.png", image),
    ]


def build_letters() -> None:
    name, domain, email = site_details()
    w, h = png_size(IMAGE)
    logo_h = LOGO_W * h / w
    with open(IMAGE, "rb") as f:
        image = f.read()
    write_zip(os.path.join(OUT, "letter.docx"), docx(name, domain, email, image, logo_h))
    write_zip(os.path.join(OUT, "letter.odt"), odt(name, domain, email, image, logo_h), stored_first=True)
    print("letter: media-pack/letter/letter.docx, media-pack/letter/letter.odt")


def main() -> None:
    jobs = {"logos": build_logos, "letters": build_letters}
    if len(sys.argv) != 2 or sys.argv[1] not in jobs:
        sys.exit(__doc__)
    jobs[sys.argv[1]]()


if __name__ == "__main__":
    main()
