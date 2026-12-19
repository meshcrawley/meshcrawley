# Crawley Mesh Community media pack

Logos, print templates, and a brand guide. [`README.html`](README.html) is this page with previews and links to the files.

- Website: [crawleymesh.uk](https://www.crawleymesh.uk)
- Email: contact@crawleymesh.uk

## Brand guide

The name, logo rules, colours, and fonts: [`brand.md`](brand.md), or on one page as [`brand.html`](brand.html) and [`brand.pdf`](brand.pdf).

## Logo files

| File | What |
|---|---|
| `logo/logo-on-dark.svg` | Logo for dark backgrounds (transparent, vector) |
| `logo/logo-on-light.svg` | Logo for light backgrounds (transparent, vector) |
| `logo/logo-name-on-dark.pdf` | Logo and name on the background colour (vector) |
| `logo/logo-name-on-white.pdf` | Logo and name on white (vector) |
| `logo/png/logo-on-dark-128.png` to `-1024.png` | Logo on the background colour, square, 128 to 1024 px |
| `logo/png/logo-on-white-128.png` to `-1024.png` | Logo on white, square, 128 to 1024 px |
| `logo/png/logo-name-on-dark-600.png` to `-2400.png` | Logo and name on the background colour, 600 to 2400 px wide |
| `logo/png/logo-name-on-white-600.png` to `-2400.png` | Logo and name on white, 600 to 2400 px wide |

For print, use the SVG and PDF files: they stay sharp at any size.

## Templates

All PDFs are vector, so they print sharply. Print them at actual size (100%), not 'fit to page'. When printing an HTML file from Firefox or Chrome, also turn off headers and footers, and turn on background graphics.

- **Card**, 85 × 55 mm, dark or light:
  - For a print shop: `card/card-dark.pdf` and `card/card-light.pdf`, with 3 mm bleed on each side (91 × 61 mm).
  - At home: `card/card-sheet-dark.pdf` and `card/card-sheet-light.pdf`, 8 cards on A4, each with 3 mm bleed. Cut along the marks.
  - To change them, edit `card/card.html` (print shop) or `card/card-sheet.html` (home sheet), which share `card/card.css`.
- **Host a repeater card**, the same card with 'Host a repeater:' and a link to the website's host page, to give to people who could host a repeater. The files have the same names, in `card - host a repeater/`:
  - For a print shop: `card-dark.pdf` and `card-light.pdf`.
  - At home: `card-sheet-dark.pdf` and `card-sheet-light.pdf`.
  - To change them, edit `card.html` or `card-sheet.html` in that folder. They use `card/card.css` too.
- **Letter**, A4, with the logo, name, website, and email at the top:
  - `letter/letter.docx` (Word) and `letter/letter.odt` (OpenDocument, for LibreOffice and others): open one, replace the sample text, then print or save as PDF. Google Docs opens both. Install IBM Plex Sans for the intended look; without it, the text falls back to a similar font.
  - `letter/letter.html`: open it in a browser, click the text to edit it, then print or save as PDF. `letter/letter.pdf` shows it with sample text.
  - `letter/letterhead.png`: the logo and name image used at the top, for other documents.

`fonts/` has the web versions of the fonts the templates use, with their licences.

## For maintainers

Everything except `README.md`, `README.html`, `brand.md`, `brand.html`, `card/card.css`, and the cards' and letter's HTML is generated from the site by `./tools/render-images.sh`. See `docs/updating.md` in the site's repo.
