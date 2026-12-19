# Crawley Mesh Community

Website for the MeshCore community in Crawley and surrounding areas, Sussex.

Plain HTML and CSS, with two small optional scripts. No build step, no frameworks, no trackers, and no third-party requests (the fonts are self-hosted), apart from one coverage map from MeshMapper on the home page, which only loads when a visitor presses its button.

## New here? Read this first

This site is made to be looked after with an AI coding assistant: a program that can open this folder, read and edit its files, and run commands in it (not just a chat window you paste text into). You don't need to know web development, but you do need one of those, and it needs to follow the rules written down here.

1. **Start with a full review.** Before changing anything, open the whole folder in the assistant and ask it to read all of it. For example:

   > Read AGENTS.md, README.md, and everything in docs/, then look through the rest of this folder. Explain how the site works, check whether the tools in tools/ will run on this computer, and run the tests. Don't change anything yet.

2. **Always follow the docs.** [`AGENTS.md`](AGENTS.md) has the hard rules, and [`docs/`](docs/README.md) has the details and a checklist for each kind of change. They keep the site accessible, consistent, and accurate. Most assistants read `AGENTS.md` by themselves (`CLAUDE.md` points to it, for those that look for that name, and adds a few Claude-only rules about delegating work), but remind them anyway.
3. **Always update the docs.** When a change makes something in the docs wrong or incomplete (a new page, a new rule, a tool that works differently), the docs get fixed in the same change. They're how the next person, and the next AI, find out how things work. Ask for it every time: '...and update the docs to match.'
4. **Run the tests before publishing.** `python3 tools/test.py` must say `all good`. The assistant can run it for you.
5. **Check facts yourself.** AI assistants sometimes make things up. Radio settings, commands, prices, and links must come from a real source (see [docs/content.md](docs/content.md#accuracy)), so ask where each one came from.

### The tools were set up on one computer

The website itself needs no software: it's plain files. The scripts in `tools/`, which check the site and regenerate its images, PDFs, and letters, are different. They were written and tested on one particular computer, so on yours some of the programs they use may be missing, or installed somewhere else.

- `tools/check-site.py` and `tools/cachebust.py` only need Python 3.10 or later, so they should work anywhere.
- `tools/render-images.sh`, which runs the other scripts in `tools/`, needs Python, Firefox, `sips` (an image tool that only comes with macOS), and a few standard command-line tools. It and `tools/print-pdf.py` look for Firefox where macOS installs it: set `FIREFOX=/path/to/firefox` to use another copy.
- `tools/test.py` needs Python. Its pixel tests use `sips` and are skipped without it, and `--render` needs everything `render-images.sh` does.

If a script fails, ask your AI assistant to find out why, then to install what's missing or adapt the script to your computer. Afterwards, have it update this section and the docs to describe the new setup.

### Putting the site online

**Only the `site/` folder is the website.** Everything else here (`docs/`, `tools/`, `media-pack/`, and these notes) is for maintaining it and never goes online. To publish the site on any web host, upload what's inside `site/`, so that `index.html` ends up at the top level. Nothing needs installing, building, or running on the server: any host that serves plain files will do. See [Deploy](#deploy) for the current setup, and for what to change on a new domain.

## Pages

The public site lives in `site/`, and only that folder is published. The rest of the repo (`docs/`, `tools/`, `media-pack/`) isn't published.

| Path (in `site/`) | What |
|---|---|
| `index.html` | Home: what MeshCore is, who we are, and links |
| `start/` | Beginner guide: how it works, the radio settings (the source of truth for them), then radio, firmware, app, first message |
| `apps/` | The MeshCore apps we recommend (official app, MeshCore Open, MeshCore One, KiekR), with download links |
| `tools/` | Other tools: sites that show mesh messages online, the MeshCore docs, and coverage maps |
| `firmware/` | MeshCore firmware: the official firmware, and community versions (MishMesh, MeshCore Solo, sosprz's L1 firmware, Cairn, WADAMESH, ZephCore, EasySkyMesh PowerSaving, dt267 low power, jhuebert's repeater firmware, KeyMind Cascade), plus the OTAFIX bootloader for nRF52 radios, with links |
| `solar/` | Example repeater build: an animation of how it's powered, then the build guide with photos (its text is as supplied, to be rewritten) |
| `host/` | For people offering a high spot |
| `faq/` | Frequent questions about using the mesh (hosting questions are on `host/`) |
| `sitemap/` | Every other page on the site except privacy, linked from the footer. Every new page must be added here |
| `contact/` | 'Contact and community': the `#crawley` channel, email, the Delta Chat group (invite by email), and the wider MeshCore community (in the main nav and footer) |
| `privacy/` | 'Privacy': the site collects no data, GitHub Pages logs visitors' IP addresses, and the coverage map loads from MeshMapper only when asked (in the footer only: not the main nav or the sitemap page) |
| `404.html` | Not-found page (self-contained, absolute URLs) |

## Domain

The site lives at `https://www.crawleymesh.uk`, and its email is `contact@crawleymesh.uk`. Printed and shared material (the media pack's cards, letter, and guides) shows the shorter `crawleymesh.uk`, which sends visitors on to the `www` address. The full address is written out in the canonical URLs, the social card URLs, the home page's structured data, `sitemap.xml`, `robots.txt`, `404.html`, and `site/CNAME` (which tells GitHub Pages the domain). To change it, follow [Domain set or changed](docs/updating.md#domain-set-or-changed).

## Maintaining

Rules for design, development, accessibility, and content, plus checklists for what to update when things change, live in [`docs/`](docs/README.md). The short version for AI agents is [`AGENTS.md`](AGENTS.md) (`CLAUDE.md` imports it, and adds which Claude models and effort levels to use for subagents). Before committing any change, update the cache-busting versions if you changed the CSS or JS, then run the tests:

```sh
python3 tools/cachebust.py       # after changing style.css or a script
python3 tools/test.py            # add --render after changing the logo, name, domain, email, or media pack
```

## Run locally

Links are relative and folder-based (`solar/`), so use a local server rather than opening files directly:

```sh
python3 -m http.server 8000 --directory site
# open http://localhost:8000
```

## Deploy

The site is hosted on **GitHub Pages**, from this public GitHub repo, at the custom domain `www.crawleymesh.uk`. Every push to `main` deploys it: the workflow in `.github/workflows/pages.yml` runs `tools/check-site.py`, so a failing check stops the deploy, and then publishes `site/` as it is. Nothing is built. Each run shows in the repo's **Actions** tab.

The repo's settings (GitHub > the repo > Settings > Pages):

| Setting | Value |
|---|---|
| Source | GitHub Actions |
| Custom domain | `www.crawleymesh.uk` (also in `site/CNAME`) |
| Enforce HTTPS | On |

The domain's DNS points at GitHub Pages: a `CNAME` record for `www` pointing to `meshcrawley.github.io`, and four `A` records for the bare `crawleymesh.uk` (`185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`), so GitHub sends visitors from `crawleymesh.uk` on to `www.crawleymesh.uk`. See GitHub's [custom domain guide](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site).

Only `site/` is published, so `docs/`, `tools/`, and `media-pack/` never reach the website (though anyone can read them in the public repo). GitHub Pages serves `site/404.html` for any missing page.

**Any other host works too:** upload what's inside `site/` (see [Putting the site online](#putting-the-site-online)). Links are relative, so the site even works from a sub-path. On a new domain, follow [Domain set or changed](docs/updating.md#domain-set-or-changed), because the canonical URLs, social card URLs, `sitemap.xml`, `robots.txt`, and `404.html` name the domain in full. Also set the host to show `404.html` for missing pages, if it doesn't by itself.

The stylesheet and scripts are loaded with a hash of their contents (`style.css?v=1a2b3c4d`, see [cache busting](docs/development.md#cache-busting)), so a changed file gets a new URL and browsers and caches fetch it instead of reusing an old copy. That works with any host, as long as its cache treats different query strings as different files. Most do by default (GitHub Pages does), but some caches, like Cloudflare's 'Ignore query string' level, don't. It also means a host can safely cache `/assets/css/` and `/assets/js/` for a long time.

## Social cards and icons

Each page has its own 1200×630 social card in `site/assets/img/og/`. To change the text, edit `tools/og-card.html`, then regenerate the cards and icons (needs Firefox and a few other programs, see [The tools were set up on one computer](#the-tools-were-set-up-on-one-computer)):

```sh
./tools/render-images.sh
```

The logo (a radio mast broadcasting) lives in `site/assets/img/logo.svg`. `site/favicon.svg` repeats its shapes on a dark tile, and the PNG and ICO icons are generated from `tools/icon.html`, which loads the logo.

## Media pack

[`media-pack/`](media-pack/README.md) has the logo (SVG and PDF, and PNGs with and without the name), two printable cards, a general one and one for possible repeater hosts (print shop and home sheets), a letter template (Word, OpenDocument, and HTML), and a brand guide (Markdown, HTML, and PDF). It isn't published with the site. `./tools/render-images.sh` rebuilds its generated files.

## Design notes

- **Colours:** Tailwind's neutral zinc greys (not an official MeshCore palette): zinc-900 `#18181b` background, zinc-800 `#27272a` surfaces, and purples: violet `#b794ff`, deep violet `#5b21b6`, and purple `#8b5cf6` (no pink, no blue). Every text colour passes WCAG AA on every background, and body text reaches AAA.
- **Mobile first.** The base CSS targets phones. `min-width` queries add layout for larger screens.
- **Accessibility:**
  - skip link and landmarks
  - visible focus rings and 44px touch targets
  - `aria-current` on the nav
  - captioned tables with header scopes
  - native `<details>` for FAQs
  - text alternatives for the diagrams (the FAQ's mesh animation and the host page's hop animation)
  - the cursor blinks for under 5 seconds and not at all with `prefers-reduced-motion`
  - support for forced-colours mode
- **Print.** Guides switch to black on white when printed, for build days.
