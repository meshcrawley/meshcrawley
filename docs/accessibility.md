# Accessibility

Target: **WCAG 2.2 AA**, and AAA where it's cheap. Every change must pass this list. If a design idea conflicts with it, accessibility wins.

## Structure

- [ ] `<html lang="en-GB">`
- [ ] Skip link is the first focusable element and targets `#main`
- [ ] Landmarks: one `header`, one `nav aria-label="Main"`, one `main id="main"`, one `footer`. Extra navs (like the TOC) get their own `aria-label`. The minimal 404 page is the exception: it has only `main`, so it needs no skip link
- [ ] Exactly **one `h1`** per page, and headings never skip a level (h2 → h4 is a fail)
- [ ] Sections that have a heading use `aria-labelledby` pointing at it
- [ ] `aria-current="page"` on the current nav link

## Decorative characters

Only one decorative character remains: the ↗ on external links. Rules:

- Generate them in CSS with **alt text for generated content**, declaring the plain version first as a fallback:
  ```css
  .example::before {
    content: "↓";
    content: "↓" / "";
  }
  ```
  (The external-link ↗ uses the alt text to say '(opens in a new tab)' instead of nothing.)
- Any decorative text that has to live in the HTML gets `aria-hidden="true"`.

## Text and colour

- [ ] Text uses only the text tokens in [design.md](design.md#colour), all AA or better (most are 6:1 or more; violet on `--surface` is 5.5:1 and white button text 5.4:1)
- [ ] Colour is never the only signal: the current menu item is bold with a bar underneath, as well as being white instead of grey
- [ ] Body text is `1.0625rem` (17px), and other running text (footer, link descriptions) at least `0.9375rem` (15px). Labels, captions, and tables on mobile can go to `0.875rem`; nothing below `0.8125rem`
- [ ] Nothing is justified: text is left-aligned with a ragged right edge (only the footer and the 404 page are centred)
- [ ] No italics (they display as bold) and no block capitals; see the readability rules in [design.md](design.md#readability-rules-british-dyslexia-association-style-guide)
- [ ] Everything still works at 200% zoom and 320px width with no horizontal page scroll (tables and code may scroll inside their own box)

## Links and controls

- [ ] Link text makes sense out of context. No 'click here'
- [ ] Links in prose are underlined
- [ ] External links open in a new tab (`target="_blank" rel="noopener"`, a site rule), and the CSS gives every one a ↗ announced as '(opens in a new tab)', so the new tab is never a surprise (WCAG technique G201). Links to our own pages and `mailto:` links stay in the same tab
- [ ] Actions are `<button>`, navigation is `<a>`
- [ ] The small-screen menu is a disclosure button: a real `<button>` with a visible 'Menu' label, `aria-expanded`, and `aria-controls="site-nav"`. Escape closes it and returns focus to the button. Without JS the nav is always visible
- [ ] The menu's dropdown lists are disclosure buttons too (`aria-expanded`, `aria-controls`), not ARIA menus: Tab moves through their links as usual. A list opened by hover can be closed with Escape without moving the mouse, stays open while the pointer moves into it, and doesn't close on its own (WCAG 1.4.13). Keyboard focus inside a list keeps it open, even one the mouse opened. Escape returns focus to the button if focus was in the list
- [ ] Visible focus on everything: the global `:focus-visible` purple (`--purple`) ring. Never `outline: none` without a replacement
- [ ] Nothing focused or linked to hides under the sticky header (WCAG 2.4.11): `scroll-padding-top` on `html` must stay at least the header's height. While the small-screen menu is open the header isn't sticky, so a long menu can scroll
- [ ] Touch targets at least 44×44px for nav and buttons
- [ ] An `aria-label` must contain the visible label text (e.g. visible 'Copy' → `aria-label="Copy radio settings command"`)

## Images and art

- [ ] `<img>` always has `alt` (empty `alt=""` if decorative)
- [ ] The coverage map loads from a real `<button>`, and its `iframe` gets a `title` saying what it is (`data-embed-title`, which the checker requires); focus moves to the map once it's loaded. The map is another site's page, so we can't vouch for its accessibility: keep the link to the full map next to it
- [ ] Diagrams carry their meaning in text: the mesh animation has its steps in a list above it, and its SVG has a `<title>` and a `<desc>` describing the network.
- [ ] `og:image:alt` set on every page

## Tables

- [ ] Only for real tabular data, never for layout or unrelated side-by-side lists (use lists instead)
- [ ] `<caption>`, `<th scope="col">` for columns, `<th scope="row">` for row labels
- [ ] Wrapped in `<div class="table-wrap" role="region" aria-labelledby="caption-id" tabindex="0">` so it can be scrolled by keyboard

## Motion

- [ ] CSS animations only inside `@media (prefers-reduced-motion: no-preference)`
- [ ] JS animations (the mesh on the FAQ page) don't autoplay when `prefers-reduced-motion: reduce` matches, always have a visible pause/play button, and pause when off-screen or the tab is hidden
- [ ] A CSS animation that plays by itself either stops within 5 seconds or has a pause control (WCAG 2.2.2). The host page's hop animation and the solar page's power animation loop, so each diagram itself is a hidden 'Pause animation' tick box: click, tap, or Space pauses it, without JavaScript
- [ ] An animation that explains something has a text equivalent (the steps list above the mesh diagram describes every step, and the SVG's `<desc>` describes the network)
- [ ] Nothing blinks or moves for more than 5 seconds without a way to pause it, and nothing flashes more than 3 times a second. No blinking cursors
- [ ] Smooth scrolling only with no reduced-motion preference

## Dynamic content (JS)

- [ ] The page works fully with JS disabled
- [ ] If a script changes something on the page without moving focus, announce it through a `role="status"` live region (use the `.sr-only` class to hide it visually)

## Other modes

- [ ] `@media (forced-colors: active)` still shows borders, the current nav item, and the heading text
- [ ] Print stylesheet produces black on white

## How to check

1. `python3 tools/test.py` (it runs `tools/check-site.py`): headings, ids, ARIA references, alt, links.
2. Keyboard only: Tab through the page. Everything reachable, focus always visible, skip link works.
3. VoiceOver (macOS: <kbd>Cmd</kbd>+<kbd>F5</kbd>) or NVDA: read a page. No 'hash hash', no 'dollar', headings make sense.
4. Zoom to 200% and narrow the window to 320px.
5. If you have it, run axe DevTools or Lighthouse's accessibility audit in a browser.
