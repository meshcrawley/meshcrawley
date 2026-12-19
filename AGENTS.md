# AGENTS.md

Brief for anyone, human or AI agent, working on this repo. Read this first, then the relevant file in [`docs/`](docs/README.md).

## What this is

The website for the **Crawley Mesh Community**, a small volunteer community running MeshCore LoRa mesh radios in Crawley and surrounding areas in Sussex. The focus is Crawley. It is not the site for Sussex as a whole.

The site has eleven public pages (home, start, apps, firmware, tools, solar, host, faq, contact, privacy, sitemap) plus a 404. **Every page must be listed on the sitemap page (`sitemap/`, which doesn't list itself or the privacy page) and in `sitemap.xml`**; the checker enforces both. The main nav is Home, Get started (a list: Guide, FAQs, Apps, Firmware, Other tools), More (a list: Build a repeater, Host a repeater, Sitemap), and Contact (`contact/`), so every page except privacy is in it. The footer links to Contact, Sitemap, and Privacy (`privacy/`), which is only linked from there. The apps and firmware pages are also linked from the get started page, and host from the home page links. It's static, hand-written HTML and CSS.

The public site lives in `site/`, and only that folder is published: on every push to `main`, a GitHub Actions workflow runs the checker and publishes `site/` to GitHub Pages, at `www.crawleymesh.uk` (see [Deploy](README.md#deploy)). Everything else (`docs/`, `tools/`, `media-pack/`, this file) stays in the repo. **Paths to site files in these docs, like `index.html` or `assets/css/style.css`, are inside `site/`.**

## Maintained with AI

This repo is made to be maintained by AI agents, often working for someone who isn't a web developer. So:

- **The docs are the project's memory.** Follow this file and [`docs/`](docs/README.md), and when a change makes them wrong or incomplete (a page, a rule, a tool, a process), update them in the same change. Nothing important should live only in a commit message or a chat.
- **Explain in plain English.** Say what you changed, what the person should look at, and what happens next. Ask before anything public or hard to undo: deleting pages, changing the domain, or pushing to `main`, which publishes the site.
- **Don't assume the original computer.** The scripts in `tools/` were written on one machine, and some expect programs at fixed paths (see [The tools were set up on one computer](README.md#the-tools-were-set-up-on-one-computer)). If one fails, find out why, offer to install what's missing or adapt the script, and update the docs to match.
- **With a new person or on a new computer, start with a review:** read the whole repo, run `python3 tools/test.py`, and report what works and what doesn't before changing anything.

## Hard rules

1. **HTML + CSS first. JavaScript only when there's no HTML/CSS way**, and only as progressive enhancement: every page must work fully with JS off. No frameworks, no build step, no npm dependencies in the site itself. Nothing is built: the publishing workflow only runs the checker, and `site/` goes live as it is.
2. **No third-party requests from the site:** no CDNs, hosted web fonts, analytics, trackers, embeds, or cookies. **The one exception** is the MeshMapper coverage map on the home page, and it only loads when a visitor presses its 'Load coverage map' button: until then nothing is fetched from MeshMapper. Once loaded, MeshMapper sets a cookie of its own. The checker allows an embed from that site only, and only as a button-loaded box. Fonts (IBM Plex Sans for reading, JetBrains Mono for headings and code, both from Google Fonts) are self-hosted in `site/assets/fonts/`.
3. **Dark theme only** (print is the one exception), using the palette tokens in `site/assets/css/style.css`: Tailwind's neutral zinc greys plus three purples (violet, deep violet, and purple), no pink and no blue. Not an official MeshCore palette. Don't add colours outside the tokens.
4. **Browsers: Chrome and Firefox** (current stable, desktop and Android). Any HTML/CSS/JS feature from the last 5 years is fine if it has shipped in both, and anything in only one must have a fallback. No polyfills for old browsers. See [docs/development.md](docs/development.md#browser-support).
5. **Mobile first, one 800px column.** Base styles target ~360px screens, and `min-width` media queries add layout above that. On wider screens everything sits in a single 800px column, and text uses its full width: don't narrow paragraphs with a `max-width`. See [docs/design.md](docs/design.md#layout).
6. **Accessibility is not optional.** WCAG 2.2 AA minimum. See [docs/accessibility.md](docs/accessibility.md).
7. **Technical, not corporate, but not 'code-themed'.** Dark palette, monospace for headings, the menu, and technical bits, sans for reading. Nothing that imitates a terminal or code editor: no `$` prompts, `#` heading markers, blinking cursors, `0:`-style menu numbers, `//` taglines, bracketed labels like `[ ok ]` or `[ title ]`, `>` button prefixes, file-listing layouts, or ASCII art. Real commands people type go in code blocks, and that's the only place code-style text belongs. Use plain friendly English in **Oxford spelling** (British, with `-ize`), with the serial comma, single quotation marks, and plain hyphens only (no em or en dashes). See [docs/design.md](docs/design.md) and [docs/content.md](docs/content.md).
8. **Don't invent technical facts.** Radio settings, CLI commands, hardware claims, and prices must come from a checked source. See [docs/content.md](docs/content.md). **The Get started page's 'Set the radio settings' section (`start/#settings`) is the source of truth for radio settings:** change it first, then every copy (the checker fails if any copy differs). See [docs/updating.md](docs/updating.md#radio-preset-changed).
9. **Only `site/` is published.** Nothing in `docs/` or `tools/` is linked from the public site, and nothing in `site/` links outside it (the checker fails if a link does). The repo is public, so never put passwords, keys, or anything private in it. That includes maintainers' personal details: no names, usernames, home folder paths, or lists of what's installed on someone's computer. Commits are made as `Crawley Mesh Community <contact@crawleymesh.uk>`, never with a maintainer's own name or email: on a new computer, run `git config user.name "Crawley Mesh Community"` and `git config user.email "contact@crawleymesh.uk"` in the repo first. Don't add AI attribution lines (`Co-Authored-By`) to commit messages.
10. **Every heading and FAQ item is linkable:** each `h2`-`h4` and `<details>` in `<main>` has an `id` like `links` or `faq-coverage`. See [docs/development.md](docs/development.md#linkable-headings-and-faq-items).
11. **Remove what you don't use.** When a feature, component, or page goes, delete its CSS, JS, assets, and doc references in the same change. See [docs/development.md](docs/development.md#remove-unused-code).
12. **External links open in a new tab:** `target="_blank" rel="noopener"` on every link to another site. The CSS marks them with a ↗ announced as '(opens in a new tab)'. See [docs/development.md](docs/development.md#external-links).
13. **Code comments are short and say what the code does**, not how it got there or why. Reasoning goes in the docs or the commit message. See [docs/development.md](docs/development.md#code-comments).

## Before you finish any change

Follow the checklists in [docs/updating.md](docs/updating.md). If you changed `style.css` or a script, run `python3 tools/cachebust.py` to update the pages' `?v=` versions (see [Cache busting](docs/development.md#cache-busting)). Then run the tests (they run `tools/check-site.py` too):

```sh
python3 tools/test.py
```

It must say `all good`. After changing the logo, name, domain, email, fonts, palette, `media-pack/`, or `tools/`, run `python3 tools/test.py --render` as well. See [Testing](docs/updating.md#testing).

## Map

| Path | Purpose |
|---|---|
| `site/` | The public site, and the only folder that's published |
| `site/index.html`, `site/*/index.html`, `site/404.html` | Public pages |
| `site/assets/css/style.css` | The only stylesheet |
| `site/assets/js/site.js` | Site-wide script (small-screen menu button, the menu's dropdown lists, opens a linked FAQ item, the home page's 'Load coverage map' button) |
| `site/assets/js/meshsim.js` | FAQ page only: the animated mesh in the 'How does it work?' answer |
| `site/assets/fonts/` | Self-hosted IBM Plex Sans and JetBrains Mono (woff2, Latin subset) and their licences |
| `site/assets/img/og/` | Generated social cards. Don't edit by hand |
| `site/assets/img/logo.svg` | Master logo (radio mast). Header, social cards, and PNG/ICO icons use it. The FAQ animation's repeater icon copies its shapes |
| `site/favicon.svg` | The logo on a dark rounded tile. A copy of the logo's shapes, so keep the two in sync |
| `site/sitemap.xml`, `site/robots.txt`, `site/site.webmanifest` | SEO / install metadata |
| `media-pack/` | Logo files, card and letter templates, and a short brand guide. Not published. See [docs/updating.md](docs/updating.md#media-pack) |
| `.github/workflows/pages.yml` | Publishes `site/` to GitHub Pages on every push to `main`, after the checker passes. See [Deploy](README.md#deploy) |
| `site/CNAME` | The site's domain, for GitHub Pages |
| `tools/` | Image templates, render scripts, the cache-busting script (`cachebust.py`), the site checker, and the tests (`test.py`). Not published |
| `docs/` | Internal documentation. Not published |
