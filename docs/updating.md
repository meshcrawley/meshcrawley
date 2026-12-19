# Updating the site

The site has no templates, so one fact often lives in several files. Use the checklist for the kind of change you're making, then run the tests at the bottom.

## Any change

- [ ] Follow [development.md](development.md), [design.md](design.md) and [content.md](content.md)
- [ ] Walk through the [accessibility.md](accessibility.md) checklist for what you touched
- [ ] If you changed a page's content, update its `<lastmod>` in `sitemap.xml` to today's date (`YYYY-MM-DD`)
- [ ] Comments you added or changed are short and say what the code does (see [code comments](development.md#code-comments))
- [ ] New headings and FAQ items have an `id` (see [linkable headings](development.md#linkable-headings-and-faq-items))
- [ ] If you changed the header, nav, footer, or `<head>` boilerplate on one page, make the same change on **every** page (`404.html` has no header, nav, or footer)
- [ ] If you removed something, also remove its CSS, JS, assets, and doc mentions (see [remove unused code](development.md#remove-unused-code))
- [ ] If you changed `style.css` or a script, run `python3 tools/cachebust.py` to update the pages' `?v=` versions (see [cache busting](development.md#cache-busting))
- [ ] Run `python3 tools/test.py` (and `--render` if you changed anything generated), which must say `all good` (see [Testing](#testing))
- [ ] Look at it at phone width (~390px) and desktop width

## Page added, removed, or renamed

- [ ] Page file created, or removed/moved (`site/folder/index.html`)
- [ ] Nav updated on every page, same order everywhere, `aria-current` correct
- [ ] The footer only links to Contact, Sitemap, and Privacy, so new pages don't go there. If one of those pages moves, update its link on every page
- [ ] Home page links updated, if it's a main destination
- [ ] `sitemap.xml` entry added, removed, or renamed
- [ ] Sitemap page (`sitemap/index.html`) entry added, removed, or renamed, with a one-line description
- [ ] Title, description, canonical, `og:url`, `og:title`, `og:description`, `og:image`, `og:image:alt`
- [ ] Social card: entry in `tools/og-card.html`, slug in `tools/render-images.sh`, then run `./tools/render-images.sh`. Delete the old PNG if renamed
- [ ] Links to it from other pages updated (search for the old path)
- [ ] If the host page moves: the [media pack](#media-pack)'s host card (`card - host a repeater/card.html` and `card-sheet.html`) links to it, then run `./tools/render-images.sh`. The checker fails if a card links to a page that doesn't exist
- [ ] The page lists in the docs, which the checker can't see:
  - `AGENTS.md`, 'What this is': the page count, the list of pages, and, for a page left out of the main nav, where it's linked from
  - `README.md`: the Pages table
  - `docs/development.md`: the Structure tree
- [ ] For a rename or removal, also search `docs/`, `tools/`, `README.md`, and `AGENTS.md` for the old path. Some checklists in this file, and the settings check in `tools/check-site.py`, name `start/`, `solar/`, and `faq/` directly
- [ ] For a rename, consider a redirect on the host, since external sites may link to the old URL

## Page title or description changed

- [ ] `<title>` and/or `<meta name="description">`
- [ ] `og:title` / `og:description` to match
- [ ] Social card text in `tools/og-card.html` if the headline changed, then re-render
- [ ] `og:image:alt` if the card text changed

## Radio preset changed

**The Get started page's 'Set the radio settings' section (`start/#settings`) is the source of truth.** Its full settings are in two expandable items, 'Companions' (`#settings-companions`) and 'Repeaters' (`#settings-repeaters`), which the checker reads by those ids. Change it first (the lists and the CLI commands together), then every copy below. `tools/check-site.py` compares the copies with it and fails on any difference:

- in that section itself: the Repeaters radio rows against Companions, and each CLI command against its row in the lists
- the FAQ answer 'What settings do I use?'
- every `#channel` written on any page (in `<code>`), against the section's local channel. Well-known channels that aren't ours, like `#test`, are listed in `OTHER_CHANNELS` in the checker

It can't read prose that only mentions settings in passing (like the preset instructions and the old-preset note at the top of that section), so still run the search at the end.

Check the new values against the official presets API first (see [content.md](content.md#accuracy)). Then update:

- [ ] `start/index.html`: the 'Set the radio settings' section: the preset named at the top, the note about the old preset, and both the Companions and Repeaters lists and the repeater console commands
- [ ] `faq/index.html`: the answer 'What settings do I use?'
- [ ] The 'Current facts in use' list in `docs/content.md`
- [ ] `sitemap.xml` lastmod for the pages touched

Search to catch stragglers:

```sh
grep -rn "869\.\|62\.5\|SF8\|CR8\|set radio" --include="*.html" .
```

## App links changed

Check each link against the app's own site or store listing (see [content.md](content.md#accuracy)). Then update:

- [ ] `apps/index.html`: the app's section (links, and the platforms under each link)
- [ ] `start/index.html`: 'Install the app and pair' links to the official app's stores and web app

The official app's offline installers link goes to the folder of all versions on purpose: per-version links go stale with every release.

## Firmware links changed

Check each link and fact against the project's own repository (see [content.md](content.md#accuracy)). Then update:

- [ ] `firmware/index.html`: the firmware's section (its link and a short description of its main features). Community projects don't list their supported radios on the page, because those change often: their GitHub pages have the current list
- [ ] `start/index.html`: 'Install the firmware' links to the official flasher

Each community project links only to its main GitHub page, which has its releases and install steps, so the page has fewer links to go stale. The official firmware and the OTAFIX bootloader keep their extra links (the flasher, the blog post, and the FAQ answer).

## Contact links changed (email, Delta Chat, etc.)

- [ ] `index.html`: the JSON-LD `email` (the home page links point to the contact page, so they don't change)
- [ ] `contact/index.html`: the email address, and the Delta Chat and wider-community links
- [ ] Placeholders table in `docs/content.md`
- [ ] For the email: the [media pack](#media-pack)'s `README.md`, `README.html`, `brand.md`, `brand.html`, `card/card.html`, `card/card-sheet.html`, the same two files in `card - host a repeater/`, and `letter/letter.html`, then run `./tools/render-images.sh` for its PDFs and letters. Without Firefox, `python3 tools/mediapack.py letters` rebuilds just the Word and OpenDocument letters
- [ ] The checker fails if any email address on the site differs from the JSON-LD `email`, or if the media pack has a different one

```sh
grep -rn "old@address.example" . --exclude-dir=.git   # the old address, to catch stragglers
grep -rn "delta.chat" --include="*.html" .
```

## Domain set or changed

- [ ] Point the new domain's DNS at GitHub Pages, set it in the repo's Settings > Pages > Custom domain, and put it in `site/CNAME` (see [Deploy](../README.md#deploy))
- [ ] Replace the old domain (currently `https://www.crawleymesh.uk`; the media pack shows it without `www.`) everywhere: canonicals, `og:url`, `og:image`, JSON-LD, `404.html`, `sitemap.xml`, `robots.txt`, the docs that name it (`README.md`, `docs/development.md`, and this checklist), and the [media pack](#media-pack)'s `README.md`, `README.html`, `brand.md`, `brand.html`, `card/card.html`, `card/card-sheet.html`, the same two files in `card - host a repeater/`, and `letter/letter.html`

```sh
grep -rln "crawleymesh.uk" . --exclude-dir=.git
```

- [ ] Run `./tools/render-images.sh` for the media pack's PDFs
- [ ] Run the checker, then test a page with a social preview tool (e.g. paste the URL into a Delta Chat or Signal message)

## Site name changed

The name ('Crawley Mesh Community') is written out in full in many places. The checker compares the media pack's page titles, logo-and-name pairings, and guide headings with the home page's `og:site_name`, but not every mention in running text: the grep below finds the rest.

- [ ] Every page: the `<title>` suffix, the header's brand name, the footer heading, `og:site_name`, and `og:image:alt`
- [ ] `index.html`: the JSON-LD `name` fields
- [ ] `site.webmanifest`: `name` and `short_name`
- [ ] `tools/og-card.html` and `tools/media-logo.html`
- [ ] The [media pack](#media-pack)'s `README.md`, `README.html`, `brand.md`, `brand.html`, `card/card.html`, `card/card-sheet.html`, the same two files in `card - host a repeater/`, and `letter/letter.html`
- [ ] The docs that name it (`README.md`, `AGENTS.md`, `docs/`), and comments that mention it
- [ ] Run `./tools/render-images.sh`, then check the name still fits on the social cards, the logo PNGs, and the card and letter PDFs. The logo-and-name images are captured at fixed sizes in `tools/render-images.sh` (2400 × 600 and, for the letterhead, 2040 × 260): change them if the name gets longer or shorter. `python3 tools/test.py` fails if the name touches an image's edge. On the card, `max-width: 12ch` in `card/card.css` breaks the name onto two lines after 'Mesh': adjust it for a new name

```sh
grep -rn "Crawley Mesh Community" . --exclude-dir=.git
```

## Logo changed

`assets/img/logo.svg` is the master. Everything else is a copy of it or generated from it.

- [ ] Edit `assets/img/logo.svg`. Write its colours as lower-case hex (`#b794ff`), or the light-background version won't be generated
- [ ] Copy its shapes into `favicon.svg`, inside the scaled group (see [design.md](design.md#social-cards-and-icons))
- [ ] Copy its shapes into the animations' repeater icon (`#ms-icon-rpt`, in `faq/index.html`, `host/index.html`, and `solar/index.html`), and its colours into `.ms-wave--inner`, `.ms-wave--outer`, `.ms-mast`, and `.ms-mast-top` in `style.css`
- [ ] If its colours changed: the light-background colour swap (`LIGHT_LOGO` in `tools/mediapack.py`), and the logo descriptions in [design.md](design.md#social-cards-and-icons) and the media pack's `brand.md` and `brand.html`
- [ ] Run `./tools/render-images.sh`. It rebuilds the icons, the social cards, and the media pack's logo files and PDFs
- [ ] Check it at 16px and 32px, and on white in `media-pack/logo/png/`

## Media pack

`media-pack/` is in the repo but not published. It has the logo files, two card templates (the general card, and the host card that links to the host page), a letter template, and a short brand guide (see its [README](../media-pack/README.md)).

- Edited by hand: `README.md`, `README.html`, `brand.md`, `brand.html`, `card/card.css` (shared by both cards), `card/card.html`, `card/card-sheet.html`, `card - host a repeater/card.html`, `card - host a repeater/card-sheet.html`, and `letter/letter.html`. After changing one, run `./tools/render-images.sh` so the PDFs match.
- Generated by `./tools/render-images.sh`, never edited by hand: the logo SVGs and `fonts/` (copied by `tools/mediapack.py logos` from `assets/img/logo.svg` and `assets/fonts/`), the logo PNGs and `letter/letterhead.png` (from `tools/media-logo.html`), `letter/letter.docx` and `letter/letter.odt` (built by `tools/mediapack.py letters`, which reads the name, domain, and email from the home page), and the PDFs (printed by `tools/print-pdf.py`: both cards with bleed, their card sheets, the letter, the brand guide, and the logo with the name).
- The checker fails if a logo SVG or font copy is out of date, a generated file is missing, a template or guide doesn't have the home page's site name, domain, and email (or has any other domain or email), a card links to a page that doesn't exist, or a guide doesn't list the palette from `style.css`. `python3 tools/test.py` also checks the generated files themselves (see [Testing](#testing)).
- Adding a file to the pack: if it's edited by hand, add it to `HAND_EDITED` in `tools/test.py`, and to `MEDIA_HAND_EDITED` in `tools/check-site.py` if it shows the name, domain, or email. If it's generated, add it to `tools/render-images.sh`, the checker's `generated` list, and the size lists at the top of `tools/test.py`. Then list it in `README.md` and `README.html`.

## Repeater setup advice changed (transmit power, duty cycle, adverts, naming)

As with the preset, the Get started page's 'Set the radio settings' section is the source of truth, and the checker fails if a command doesn't match its row in the Repeaters list.

- [ ] `start/index.html`: the Repeaters list and console commands in 'Set the radio settings'
- [ ] The Get started block is the shared settings (`set radio` to `set multi.acks 1`, then `reboot`). If a page ever shows a fuller set of repeater commands again (the solar guide used to), keep these shared lines in it, identical and in the same order
- [ ] The 'Current facts in use' list in `docs/content.md`

## Prices, hardware, or firmware details changed

- [ ] Check the source (see [content.md](content.md#accuracy))
- [ ] Ranges stay rough. Keep the radio prices on `start/` and the `faq/index.html` answers that mention prices ('from about £20') in line, and the solar page's build cost ('around £40' in the intro, 'just under £40' in the guide) in line with each other

## Visual or CSS change

- [ ] Uses existing tokens, with no new hard-coded colours
- [ ] If you changed the colours, body text, links, focus ring, or `h1` in `style.css`, match them in the inline stylesheet in `404.html`
- [ ] Any new CSS feature is supported in stable Chrome **and** Firefox, or has a fallback (see [browser support](development.md#browser-support))
- [ ] Still works at 320px, 390px, and desktop, plus forced-colours and print
- [ ] If it's a new component, document it in [design.md](design.md)
- [ ] If the logo changed, see [Logo changed](#logo-changed)
- [ ] If the palette changed: `tools/og-card.html`, `tools/media-logo.html`, the colours in `tools/mediapack.py`, the [media pack](#media-pack)'s colour lists (`brand.md`, `brand.html`) and templates (`card/card.css`, `letter/letter.html`), then run `./tools/render-images.sh`

## Mesh animation changed

- [ ] Routing behaviour still matches MeshCore (see [design.md](design.md#mesh-animation-faq-page-how-does-it-work))
- [ ] The steps list above the diagram in `faq/index.html` still matches what each step plays, and names the right path
- [ ] The SVG `<desc>` still describes the network
- [ ] Steps are short: about three lines each on a phone
- [ ] Pause/play works, reduced motion doesn't autoplay, and nothing overflows at 360px
- [ ] Selecting a step plays it from its start, with the mouse and the keyboard, and when paused
- [ ] Checked in Chrome and Firefox

## Fonts changed

- [ ] New font files are woff2, Latin subset, downloaded from Google Fonts into `assets/fonts/` (never linked from `fonts.googleapis.com`)
- [ ] `@font-face` rules at the top of `style.css`, and the `--sans` / `--mono` tokens
- [ ] Preload links in the `<head>` of every page (they must match real files, which the checker verifies)
- [ ] The inline `@font-face` rules in `404.html` (absolute URLs)
- [ ] `tools/og-card.html` and `tools/media-logo.html`
- [ ] The [media pack](#media-pack): the font names in `brand.md` and `brand.html`, the `@font-face` rules in its templates (including `card/card.css`), the font in `tools/mediapack.py`, and `PDF_FONTS` in `tools/test.py`
- [ ] Run `./tools/render-images.sh` (it replaces the font copies in the media pack)
- [ ] The licence file in `assets/fonts/` covers every font in there
- [ ] The Type section of [design.md](design.md#type)

## JS change

- [ ] Page still works with JS disabled
- [ ] Feature-detected, no errors in the console in Chrome or Firefox
- [ ] Any new API is supported in stable Chrome **and** Firefox (see [browser support](development.md#browser-support))
- [ ] Announces state changes to screen readers if relevant

## Testing

### Automated

Run the tests before every commit. They must say `all good`:

```sh
python3 tools/test.py                    # the checker, plus tests of the generated images, PDFs, and letters
python3 tools/test.py --render           # also re-renders everything in a temporary copy and compares (about 15 seconds)
python3 tools/check-site.py --external   # every external link (slow, needs network)
```

- `tools/check-site.py` checks the site's pages and that the media pack matches the site. The GitHub Actions workflow runs it on every deploy, and `tools/test.py` runs it first.
- `tools/test.py` also checks the generated files: social card and icon sizes, the logo PNGs (right size, not blank, nothing cut off at the edges), the PDFs (size, page count, vector only, fonts embedded), the Word and OpenDocument letters (valid files, A4), and that every file the media pack's HTML points to is inside `media-pack/`.
- Add `--render` after changing the logo, the site name, the domain, the email, the fonts, the palette, or anything in `media-pack/` or `tools/`: it fails if a generated file is out of date (fix: run `./tools/render-images.sh`). After a Firefox or macOS update it may report every PNG and PDF as different, because the renderer changed: re-render, look at the results, and commit them.

### Manual

```sh
python3 -m http.server 8000 --directory site
```

Then open http://localhost:8000 in **both Chrome and Firefox** (see [browser support](development.md#browser-support)) and:

- [ ] Tab through with the keyboard
- [ ] Check at 390px wide (browser dev tools device mode) and at desktop width
- [ ] Zoom to 200%
- [ ] Turn JS off and reload
- [ ] Optional: screen reader pass, axe DevTools, or a Lighthouse accessibility audit

### Screenshots without a browser window (macOS, agents)

Headless Firefox can screenshot a page at a given viewport:

```sh
/Applications/Firefox.app/Contents/MacOS/firefox --headless --no-remote \
  --profile "$(mktemp -d)" --window-size=390,1300 \
  --screenshot /tmp/shot.png http://127.0.0.1:8000/solar/
```

It only captures the top of the page and ignores `#anchors`. To see further down, load the page in an iframe offset with a negative `top` inside a small local wrapper HTML file, and screenshot that.

## Regenerating images

```sh
./tools/render-images.sh
```

This rebuilds `site/assets/img/og/*.png`, `icon-192.png`, `icon-512.png`, `apple-touch-icon.png` and `favicon.ico` in `site/`, and the generated files in `media-pack/` (logo SVGs and PNGs, fonts, and the card, letter, and brand guide PDFs). It needs Firefox, `sips` (macOS) and Python 3. Look at the output: titles mustn't wrap badly, and each PDF should be one page.
