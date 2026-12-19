# Development

## Principles

- **HTML does the work.** Use the native element before reaching for anything else: `<details>` for disclosure, `<a>` for navigation, `<button>` for actions, `<table>` for tabular data, `<dl>` for key/value pairs.
- **CSS for presentation and decoration.** The one decorative glyph (the ↗ on external links) is CSS-generated content, not text in the HTML. See [accessibility.md](accessibility.md) for the alt-text syntax.
- **JavaScript only when HTML and CSS can't do it**, and always as progressive enhancement: the page must be complete and usable with JS disabled or failing. There are two scripts: `assets/js/site.js` on every page (the small-screen menu button, the menu's dropdown lists, opening a linked FAQ item, and the home page's 'Load coverage map' button), and `assets/js/meshsim.js` on the FAQ page only (the animated mesh in 'How does it work?').
  - Before adding JS, ask: is there a CSS or HTML way? Is the feature needed at all?
  - New behaviour goes in `site.js`, not a new file, unless it's large and page-specific.
  - No libraries, no inline `<script>` blocks (JSON-LD excepted), no `onclick=` attributes.
  - Feature-detect, and bail out quietly when unsupported.
- **No build step.** What's in the repo is what gets served. No preprocessors, bundlers, or npm packages in the site.
- **No third-party requests.** No CDNs, hosted web fonts, analytics, embeds, or cookies. External sites are *linked*, never *loaded*. **The one exception is the coverage map on the home page**, from MeshMapper (`gbr.meshmapper.net`), and it only loads when the visitor asks. The HTML has a box (`div.map.map--waiting`, `hidden`, with `data-embed-src` and `data-embed-title`) holding a 'Load coverage map' button. `site.js` shows the box, and when the button is pressed, swaps it for an `iframe` with that address, the title, and `referrerpolicy="no-referrer"`, and moves focus to it without scrolling the page (`preventScroll`), so the page doesn't jump. Until then nothing is fetched from MeshMapper; after that, MeshMapper sets its own cookie. Behind the button is a faded screenshot of the map, self-hosted at `assets/img/coverage-preview.jpg` (1200×750, about 80 KB, cropped 16:10 around Crawley). It's decoration, kept faint so the button stands out, set in the CSS, and goes out of date as coverage grows: replace it with a new screenshot now and then, under a new file name if you want every visitor to see it straight away (see [cache busting](#cache-busting)). Without JavaScript the box stays hidden and the 'Open map on MeshMapper' link under it is all there is. `tools/check-site.py` fails on an embed from any other site (`EMBED_HOSTS`), on a plain `iframe` (which would load with the page), and on a box without `data-embed-title`. Don't add other embeds without the maintainer agreeing to widen the rule. The privacy page (`privacy/`) describes all this (no data collected, the host's IP logging, the map), so update it if the host, the map, or anything else that touches visitors' data changes. Fonts come from Google Fonts but are **self-hosted** in `assets/fonts/` (see [design.md](design.md#type)), so visitors' browsers never contact Google.
- **Small and fast.** No images in pages except where they add real information. Diagrams are HTML/CSS or inline SVG (like the mesh animation on the FAQ page), not image files, and never ASCII art.

## Browser support

**Chrome and Firefox**, desktop and Android, current stable versions. Those are the browsers we can test with. Edge, Brave, and other Chromium browsers come along with Chrome.

- **Features from the last 5 years are fair game**, as long as they've shipped in stable **both** Chrome and Firefox. Modern CSS (`:focus-visible`, `aspect-ratio`, `inset`, `min()`/`clamp()`, `text-wrap: balance`, `forced-colors`) and modern JS (arrow functions, `async`/`await`, optional catch binding, the Clipboard API) are all fine.
- **Shipped in only one of the two?** Only as progressive enhancement: the page must still look right and work in the other. Example: the CSS alt-text syntax `content: "↓" / ""` is declared after a plain `content: "↓"` fallback.
- **Older than 5 years** is obviously fine too. The point is: don't avoid a modern feature just because some old browser lacks it, and don't add polyfills or legacy hacks for old browsers.
- **Vendor prefixes** only when Chrome or Firefox still need one (e.g. `-webkit-background-clip: text`), or when a harmless one-liner stops Safari breaking (`-webkit-text-size-adjust`, `summary::-webkit-details-marker`). Put the unprefixed property after it.
- **Safari and others aren't tested, but mustn't be broken on purpose.** Because the site is HTML and CSS first, they get a working page. Fix a reported Safari problem if it's cheap, without compromising the Chrome/Firefox version.
- **How to check a feature:** look at the browser compatibility table on [MDN](https://developer.mozilla.org) (or [caniuse.com](https://caniuse.com)) and confirm the Chrome **and** Firefox versions. A feature marked 'Baseline' on MDN is in both.

## Structure

```
site/                        the public site: the only folder that's published
  index.html                 home, plus 404.html, icons, sitemap.xml, robots.txt, manifest
  start/                     one folder per page, each with an index.html
  apps/                      in the main nav under 'Get started'; also linked from the get started page
  firmware/                  in the main nav under 'Get started'; also linked from the get started page
  tools/                     in the main nav under 'Get started' ('Other tools'). Not the repo's top-level tools/ folder
  solar/                     in the main nav under 'More' ('Build a repeater')
  host/                      in the main nav under 'More' ('Host a repeater'); also in the home page links
  faq/                       frequent questions ('FAQs' in the main nav, under 'Get started')
  sitemap/                   lists every other page except privacy (in the main nav under 'More', and the footer)
  contact/                   contact and community ('Contact' in the main nav, and the footer)
  privacy/                   privacy page (the footer only: not the main nav or the sitemap page)
  assets/css/style.css       the only stylesheet
  assets/js/site.js          site-wide script (menu button, dropdown lists, linked FAQ opening, coverage map button)
  assets/js/meshsim.js       FAQ page only: the mesh animation
  assets/img/og/             generated social cards (1200×630)
media-pack/                  not published: logo files, card and letter templates, brand guide
tools/                       not published: templates, render scripts, checker
docs/                        not published: these docs
```

- Paths to site files in these docs (`index.html`, `assets/css/style.css`) are inside `site/`.
- **Only `site/` is published.** Pages never link outside it (the checker fails if one does), and nothing in `site/` is built or generated at deploy time: what's in the folder is what goes live.
- Pages live at `folder/index.html` so URLs are clean (`/solar/`).
- **All internal links are relative** (`../solar/`, `../assets/css/style.css`) so the site works at a domain root *or* in a sub-path. The exception is `404.html`, which can be served at any depth, so it uses absolute URLs and inline CSS.
- **Canonical, `og:url`, `og:image`, sitemap and robots URLs are absolute.** They use the site's domain, currently `https://www.crawleymesh.uk`.

## Shared markup is duplicated

There are no templates or includes. The `<head>` boilerplate, header/nav, and footer are copied into every page. When you change one, change all of them (every page except `404.html`). `tools/check-site.py` verifies the main nav matches everywhere. The footer and the head you have to diff yourself.

Differences between pages:

- the home page uses `href="./"`-style paths, and subpages use `../`
- `aria-current="page"` sits on the current page's nav link. For a page in a dropdown list, that's its link in the list. The 'Get started' and 'More' links that lead the lists carry it too on the start and sitemap pages; those links are only shown without JavaScript
- the home page carries the JSON-LD block, and subpages use `og:type` `article`

## Cache busting

Pages load the stylesheet and scripts with a version on the end, like `../assets/css/style.css?v=1a2b3c4d`. The version is the first 8 hex digits of the file's SHA-256, so it changes only when the file does. A changed file then has a new URL, so browsers and caches fetch it instead of reusing an old copy, whatever caching the host sets up.

- **After changing `style.css` or a script, run `python3 tools/cachebust.py`**, and commit the pages it updates along with the file. It sets the `?v=` on every page that loads the file.
- The checker fails if a `?v=` is missing or out of date, so a forgotten run stops the deploy.
- It isn't a build step: the versions are in the committed HTML, so `site/` still goes live as it is, on any host.
- When adding a stylesheet or script to a page, write the plain path and run the script.
- Fonts, images, and icons aren't versioned. They rarely change, and the font preload links must match the URLs in `style.css` exactly, or browsers download the fonts twice. For a changed one to reach every visitor straight away, give it a new file name.

## Page skeleton

Copy an existing subpage (e.g. `host/index.html`) rather than starting from scratch. Every page needs:

- `<html lang="en-GB">`, charset, viewport
- a unique `<title>` in the form `Page name - Crawley Mesh Community` (the home page is just `Crawley Mesh Community`)
- a unique `<meta name="description">` (roughly 120-160 characters)
- `<link rel="canonical">` (absolute, trailing slash)
- `theme-color` `#18181b`, `color-scheme` `dark`
- icon links, manifest, stylesheet, `site.js` with `defer` (the last two with a `?v=` version, see [cache busting](#cache-busting))
- the speculation rules block after the scripts (`<script type="speculationrules">`, copied as it is), which tells the browser to fetch a page on this site in the background when its link is hovered for a moment or pressed (`prefetch`, `moderate` eagerness). It matches internal links only (`/*`, not `target="_blank"`), contains settings rather than code, and is ignored by browsers without support (Firefox, for now). `404.html` has it too
- Open Graph: `og:type`, `og:site_name`, `og:locale` (`en_GB`), `og:title`, `og:description`, `og:url`, `og:image` (+ type, width, height, alt), plus `twitter:card` = `summary_large_image`
- skip link → `<header class="site-header">` → `<main id="main" tabindex="-1">` → `<footer class="site-footer">`
- exactly one `<h1>`

Guide pages wrap content in `<article class="prose">` with a `<header class="page-hero">` holding the `h1`, one intro paragraph (two at most) and, for long pages, a `toc` nav (see [design.md](design.md#page-structure)).

## External links

**Every external link opens in a new tab:** `<a href="https://..." target="_blank" rel="noopener">`. 'External' means any `http(s)` link that isn't to the site's own domain. `mailto:` links and links between our own pages stay in the same tab, including the 404 page's absolute links to our domain.

- The CSS puts a ↗ after every `a[target="_blank"]`, announced to screen readers as '(opens in a new tab)', so the new tab never comes as a surprise. Don't add your own icons or '(opens in new tab)' text.
- In print, the arrow is replaced by the link's address.
- `tools/check-site.py` fails if an external link is missing `target="_blank"` or `rel="noopener"`.

## Linkable headings and FAQ items

Every part of a page should be linkable, so people can share a link straight to it (`/start/#settings`, `/host/#faq-legal`, `/#links`).

- **Every `h2`, `h3`, `h4` and `<details>` inside `<main>` has an `id`.** `tools/check-site.py` fails if one is missing.
- **Ids are short, lower-case words joined by hyphens**, describing the content: `links`, `power`, `steps`.
- **FAQ items start with `faq-`**: `faq-coverage`, `faq-licence`. Ids only need to be unique within a page: the host page's `faq-coverage` and the FAQ page's `faq-coverage` are different questions. Use words, not numbers (`faq1`): numbers change when questions are added or reordered, and that breaks links people have shared.
- **The FAQ id goes on the `<details>` element**, so the link lands on the question. `site.js` then opens it (and any `<details>` containing a linked id), on page load and on in-page links. Without JavaScript the browser still scrolls to the question; it just stays closed.
- **Sections reuse their heading's id** in `aria-labelledby`.
- **Don't rename an id once the site is live.** Shared links to the old one would silently stop working. If you must, search the site for links to it first.

## Remove unused code

When a feature, component, or page is removed, remove everything that only existed for it, **in the same change**:

- its CSS rules (and its entries in shared selector groups, like the monospace list or the print rules)
- its JavaScript, and any comments describing it
- its assets (images, fonts) and generated files (social cards)
- its mentions in the docs, `README.md`, and `AGENTS.md`

To find leftovers, search the repo for the class name or file name (`grep -rn "copy-btn" .`). For CSS, check that every class in `style.css` is still used by a page or a script. Classes built by JavaScript at runtime, like the animation's `ms-ripple--flood`, count as used.

Two things stay even when nothing uses them right now:

- **base styles for plain HTML elements** (`kbd`, `abbr`, `samp`, `h4` and so on), which define how the site looks when someone writes one
- **`.sr-only`**, the standard helper for text only screen readers should hear

## Code comments

For all code, and especially what's public (the HTML, CSS, JS, and SVG in `site/`), comments are short and to the point:

- **Say what the code does or is**, in one short line where possible ('Violet highlight on hover.', 'Small-screen menu.'). Two lines at most.
- **No history or reasoning:** don't explain how the code got this way, what was tried before, or why a decision was made. That goes in the docs or the commit message.
- **Skip comments that only repeat the code.**
- `TODO` comments for open decisions are fine, in one line.
- The usual writing rules apply: Oxford spelling and plain hyphens (see [content.md](content.md#voice)).

## Adding a page

1. Create `new-page/index.html` from an existing subpage.
2. Update its title, description, canonical, OG tags, and `aria-current`.
3. Add it to the nav on **every** page, in the same position: as a top-level item, or in the 'Get started' or 'More' list (see [design.md](design.md#layout)).
4. Add it to the home page links if it's a main destination.
5. Add it to **both** sitemaps: `sitemap.xml` (for search engines) and the sitemap page, `sitemap/index.html` (for people), with a one-line description. The checker fails if either is missing a page.
6. Add a card entry in `tools/og-card.html`, add the slug to the loop in `tools/render-images.sh`, and run the script.
7. Add it to the page lists in the docs: the 'What this is' paragraph in `AGENTS.md` (page count and list), the Pages table in `README.md`, and the [Structure](#structure) tree above. The checker can't catch these.
8. Go through the [page checklist](updating.md#page-added-removed-or-renamed) and run `python3 tools/test.py`.

## CSS conventions

- One file: `assets/css/style.css`, organized by section with banner comments. Add new components in their own section.
- **Use the custom properties** (`--bg`, `--surface`, `--violet`, …). Never hard-code colours outside `:root` (and the print block).
- Mobile first: write the base rule for small screens, then `@media (min-width: …)` for larger. Breakpoints in use: `40rem`, `46rem`, `52rem`.
- Use `rem`/`em`/`ch`, not `px`, for type and spacing (borders and blur are fine in px).
- Class names are flat BEM-ish: `.block`, `.block__element`, `.block--modifier`.
- Keep the `@media (forced-colors: active)` and `@media print` blocks working when you add components.

## Local preview

```sh
python3 -m http.server 8000 --directory site   # then open http://localhost:8000
```
