# Design

## The vibe

**Technical, not corporate, but not 'code-themed'.** It should feel like something a friendly local radio nerd made: dark, monospace headings, square corners, honest copy. Avoid anything that imitates a terminal or code editor: no `$` prompts, no `#` heading markers, no blinking cursors, no `0:`-style menu numbers, no `//` taglines, no bracketed labels (`[ ok ]`, `[01]`, `[+]`, `[ title ]`), no `>` button prefixes, no file-listing layouts, no `lower-case-code` labels, no ASCII art. Normal headings, menus, lists, and buttons, in sentence case. Real commands people type go in code blocks: that's the one place code-style text belongs. It should never look like a company or an official body. No stock photos, no gradients-on-everything, no rounded 'SaaS' cards, no hero illustrations of smiling people.

Fun is fine, but it must never get in the way of readability or accessibility.

## Colour

Dark theme only. The greys are Tailwind's zinc scale, a neutral grey with no blue tint; the accents are purples from Tailwind's violet scale plus our own light violet. Pink was dropped in November 2026, and blue soon after: don't bring either back. In December 2026 the palette moved from Tailwind's blue-tinted gray scale to these, for more purple and less blue. It isn't an official MeshCore palette, and the site shouldn't claim it is.

The logo, `favicon.svg`, the PNG and ICO icons, the social cards, and `media-pack/` all use this palette.

| Token | Value | Use | Contrast on `--bg` |
|---|---|---|---|
| `--bg` | `#18181b` | Page background (zinc-900), `theme-color`, the manifest, the title's shadow, the discs behind the mesh animation's icons | |
| `--bg-deep` | `#0f0f11` | Header (92% opaque), footer, code blocks | |
| `--surface` | `#27272a` | Inline code, menu hover, table heads (zinc-800). Panels use it at 45% | |
| `--line` | `#3f3f46` | Thin dividers: under the header, above the footer, between FAQ items, around code and tables, the current-page bar in the menu, and the bar beside the mesh animation's steps (zinc-700) | 1.7:1, decoration only |
| `--line-strong` | `#52525b` | Panel borders, the Menu button, the mesh animation's links (zinc-600) | 2.3:1, decoration only |
| `--text` | `#f4f4f5` | Body text, headings, bullets, the current menu item, footer links (zinc-100) | 16.1:1 |
| `--muted` | `#a1a1aa` | Other menu items, link descriptions, `.kv` labels, captions, table heads, the footer text (zinc-400) | 6.9:1 |
| `--violet` | `#b794ff` | The main accent: links, inline code, the left edge of code blocks, step numbers, FAQ markers, button hover, the top of the home title, the mesh animation's users, flood packets, and current step | 7.3:1 (6.2:1 on `--surface`) |
| `--violet-deep` | `#5b21b6` | Button fill, with white text (9.0:1) (violet-800) | 2.0:1, fills only, never text or thin lines |
| `--purple` | `#8b5cf6` | The focus ring, the bottom of the home title, the dot on the mesh animation's repeater icon, the mesh animation's path highlight and direct messages, and the left end of the glow (violet-500) | 4.2:1 (3.5:1 on `--surface`), large text and shapes only |
| `--gradient` | purple → violet | The glow behind the home title | |

Rules:

- Text uses `--text`, `--muted`, or `--violet`. These all pass AA on `--bg`, `--bg-deep`, and `--surface`. `--purple` is only for large text (the home title) and non-text shapes, which need 3:1.
- The one hard-coded text colour is `#fff` on buttons (9.0:1).
- `--line` and `--line-strong` are **never** for text a reader needs. They're for borders and decoration only.
- Dark text (`--bg`) on `--violet` (7.3:1) is used for link and button hover.
- Tints are mixed from a token with `color-mix()` (panels: 45% `--surface`), never typed in as new `rgb()` values.
- Don't add new colours. If you really need one, add a token in `:root`, check its contrast and document it here.

## Type

Two fonts, both from Google Fonts and self-hosted:

| Font | Token | Used for |
|---|---|---|
| **JetBrains Mono** (variable 100-800) | `--mono` | Headings, the brand, the menu, buttons, panel titles, table headers, code labels, and code itself (`code`, `pre`, `kbd`) |
| **IBM Plex Sans** (variable 400-700) | `--sans` | Everything people read: paragraphs, all regular lists, table cells, link descriptions, FAQ questions and answers, footer |

Why: IBM Plex Sans is clear and very readable for long guides, with distinct letter shapes, and JetBrains Mono gives headings, the menu, and code a clear technical character. History, November 2026: IBM Plex Mono was the first monospace font; Atkinson Hyperlegible Next and Mono were then tried for dyslexia-friendliness and reverted, keeping the readability rules below.

The list of mono elements lives in one selector group near the top of `style.css`. Add to it rather than setting `font-family` all over the place. Never set `font: inherit` on a mono element, because it pulls the sans back in.

Headings (`h1`-`h4`, and the social card titles) have `word-spacing: -0.2em`. A monospace space is as wide as a letter, so this trims the gaps between words to about two-thirds. Only the word gaps change; letter spacing stays as the font designed it.

### Readability rules (British Dyslexia Association style guide)

- **No italics:** `em`, `i`, `cite`, and `dfn` display as **bold**, not italic. Italics make words run together for many dyslexic readers. Use `<strong>` for emphasis.
- **No block capitals:** don't use `text-transform: uppercase` or write words in capitals for style.
- **Size:** body text is `1.0625rem` (17px). Running text, like the footer and link descriptions, is at least `0.9375rem` (15px). Only labels and captions go smaller, and never below `0.8125rem`.
- **Line spacing:** `line-height: 1.65` for body text (the guide asks for at least 1.5).
- **Left-aligned, ragged right.** Never justify text. Only the footer and the 404 page are centred, because their lines are short.
- **No pure white text:** `strong` uses `--text` (`#f3f4f6`), not `#fff`, to avoid glare on the dark background. Button text is the one exception (see [Colour](#colour)).
- Known differences from the guide, kept on purpose: text uses the full 800px column (about 90 characters per line; the guide suggests 60-70). A 70-character cap was tried and reverted, so keep text full width (see [Layout](#layout)). The site is dark (the guide prefers dark text on a light, not white, background), and links are violet and underlined (the guide advises against underlining for emphasis, but underlined links are an accessibility requirement).

### Technical rules

- `ch` units are only reliable inside mono elements. Next to sans text, use `em` or `rem`.
- Inline `code` is `0.92em`, so wider mono glyphs don't look bigger than the text around it.
- **Ligatures are off** (`font-variant-ligatures: none`) on every mono element. JetBrains Mono would otherwise merge pairs like `->` or `!=` into single symbols. Commands must look exactly as typed.
- Files live in `assets/fonts/` as woff2, Latin subset only (it covers £, ×, °, and ·). Characters outside it, like the ↗ external-link arrow, fall back to a system font automatically.
- `font-display: swap`, and each page preloads the two fonts it needs first (`ibm-plex-sans-var.woff2`, `jetbrains-mono-var.woff2`).
- Both fonts are under the SIL Open Font License 1.1: `OFL-IBM-Plex.txt` and `OFL-JetBrains-Mono.txt`, next to the font files. There's no italic font file: italics display as bold (see the readability rules).
- Adding a weight or a font means another download for every visitor. Don't, unless there's a real need.
- Headings: `h1` is fluid (`clamp`). Plain headings, with no prefixes or cursors.

## Motifs and components

All of these exist in `style.css`. Reuse them before inventing new ones.

| Component | Class | Looks like | Use for |
|---|---|---|---|
| Feature list | `.features` | normal bullets in the text colour | The short list in the home hero |
| Buttons | `.btn` in an `.actions` list | deep violet fill, white text, no border; violet with dark text on hover | Calls to action, sentence case. Links styled as buttons, max two per group. There's one style only: no outline or grey buttons |
| Panel | `.panel` + `.panel__title` | box with its title sitting on the top border | Key facts and summaries, like the host page's closing 'Get in touch' box |
| Key/value | `.kv` | 'Frequency   869.618 MHz' (sans, sentence-case labels in grey, values bold) | Settings, specs, usually inside a panel |
| Code block | `.code` > `pre` | dark block with a violet left edge, no label or copy button | Commands people will type. Any instruction ('Send the commands one line at a time.') goes in the text above |
| Link list | `.link-list` (two columns inside `.link-groups`) | bold link, a few muted words under it | The home page links, the contact page's community links, the apps page's download links, the sitemap. Keep descriptions to a few words |
| Steps | `.steps` | normal numbered list, violet bold numbers | Ordered procedures |
| Table | `.table-wrap` > `table` | bordered, scrolls inside its own box | Real tabular data only. The wrapper gets `role="region"`, `aria-labelledby` (the caption) and `tabindex="0"` |
| FAQ | `details` / `summary` | browser disclosure arrow (violet) and a bold question | Questions and answers, and detail most readers can skip (the Get started page's full 'Companions' and 'Repeaters' settings) |
| Star | `.star` (an inline `svg`) | a small violet five-pointed star before a heading | Marking the one recommended choice: the official app on the apps page, and the official firmware on the firmware page. It's decorative (`aria-hidden`), so the heading reads the same to screen readers. An SVG, not a ★ character, because the self-hosted fonts don't include one |
| Map | `.map` (a box, then an `iframe`) | full column width, portrait 4:5 on phones (at most 75% of the screen height, so the page can still be scrolled past it) 4:3 from `40rem`, and 3:2 from `52rem` (where the desktop menu starts), thin `--line-strong` border. Before loading (`.map--waiting`), a 'Load coverage map' button (`.btn` with a map-pin icon) and a short note, centred over a faded screenshot of the map (`assets/img/coverage-preview.jpg`, darkened to 86% `--bg` so the button stands out) | The home page's coverage map from MeshMapper, the site's only embed, loaded only when the button is pressed (see [development.md](development.md#principles)). A link to the full map sits under it, and it's hidden in print |
| Gallery | `.gallery` (a `ul` of linked images) | one photo per row on phones, three across from `40rem`, each cropped to 3:4 with a thin `--line-strong` border (violet on hover) | Photos, like the host page's repeater pictures. Each preview (`*-small.jpg`, 700px wide, sharp on high-resolution screens) links to the full-size photo (about 2000px tall) in a new tab, with hidden text saying so, instead of the ↗. Real `alt` text on every photo, and strip camera metadata (location) before adding one: `exiftool -all= file.jpg` |
| Photos | `.photos` (a `ul` of linked images) | one photo fills the column and two share it, each left at its natural shape (not cropped) and as large as fits, with a thin `--line-strong` border (violet on hover, with no link background, which would show beside narrow photos). Tall photos are limited to `38rem` high and centred. Use `.gallery` instead for a row of equal, cropped photos | The solar guide's parts and build photos. Each preview (`*-small.jpg`, 1400px wide, or 1000px for tall photos, so they stay sharp on high-resolution screens) links to the full-size photo in a new tab, with hidden text saying so, instead of the ↗. Photos narrower than the preview size are used as they are. Real `alt` text on every photo, and strip camera metadata (location) before adding one: `exiftool -all= file.jpg`. Name them `solar-NN-short-name.jpg`, with the picture's number |
| TOC | `.toc` | normal numbered list of links, grey numbers | Long pages, directly after the intro inside `.page-hero` |
| Divider | `hr` | a thin line, `2rem` above and below | Not used on any page right now (the base style stays) |

## Mesh animation (FAQ page, 'How does it work?')

The FAQ answer 'How does it work?' (`/faq/#faq-how`) has a short numbered list of four steps, then a small mesh diagram: three users (person icons, 'User 1' to 'User 3') and four repeaters (the logo's mast, 'R1' to 'R4'), with dashed lines for which radios can hear each other. `assets/js/meshsim.js` animates packets across the diagram, one step at a time, and highlights the step being played in the list. Selecting a step plays it from its start:

1. **Flood:** User 1's first message to User 2, with no known path. Every repeater passes it on once. Two copies reach User 2, and the later one is dropped.
2. **Path found:** User 2's radio floods back a confirmation (ack) carrying the path the first copy took. When it reaches User 1, the path is highlighted.
3. **Direct:** the next message follows the path, and the other repeaters hear it but don't pass it on. The ack comes back direct.
4. **Channel:** User 3's channel message floods, with no ack. Every repeater passes it on, and the other two users get it.

How it works and what to keep true:

- **The steps are plain HTML above the diagram** (`.meshsim__steps`), one `li` per step in the script, in the same order. They're always visible, so nobody has to read against the clock, and they still explain the idea without JS. Keep each to about two lines on a wide screen and three on a phone, so the list and the diagram fit on one phone screen. Flood and direct are the two that matter most.
- **The network lives in the SVG markup** in `faq/index.html`: `.ms-node` groups (`data-id`, `transform="translate(x y)"`) and `.ms-link` lines (`data-a`, `data-b`). The script reads it from there, so moving or adding a node is a markup change. Keep to 3 users and at most 4 repeaters, and keep the viewBox `0 0 360 260`. It has two routes between User 1 and User 2 (R1 → R2 and R3 → R4), and one link between them (R1 to R3), so the channel message in step 4 reaches every repeater. Keep the links few: fewer links means fewer packets on screen, which is easier to follow.
- **The icons are two `<symbol>`s** in the SVG's `<defs>`. The user icon (`#ms-icon-user`) is a person in violet. The repeater icon (`#ms-icon-rpt`) copies the shapes and colours of the logo, so update it when the logo changes. Each node has a `--bg` disc behind its icon, which hides the lines passing under it.
- **The behaviour must match MeshCore.** It was checked against MeshCore's source (`src/Mesh.cpp`, `src/helpers/BaseChatMesh.cpp`) and `docs/faq.md`. Don't change the story without checking the source again. Companions never repeat, and repeaters are the only ones that forward.
- **Some things are simplified**, and all of them are real:
  - After the ack arrives in step 2, the sender's radio sends its own path back direct, so the other side learns the way too. That's why the ack in step 3 can come back direct. The animation doesn't show this packet.
  - Every radio also hears the next repeater pass its packet on, and drops that copy. The animation doesn't show packets going back the way they came.
  - The step 2 'ack' is really a path packet with the ack inside it. MeshCore's own FAQ calls it a delivery report.
  - Repeaters pass direct packets on straight away, but the animation uses the same delays as for floods.
  - A channel message only shows up on radios that have that channel set up.
- Repeater rebroadcast delays are random in real life but fixed here (`DELAY` in the script), so the story is the same every time. Which path wins depends on them.
- **If the network or delays change, the steps list in `faq/index.html` must be updated**, because it names the path (currently R3, then R4), and so must the SVG `<desc>`, which describes the network.
- Packet types differ by **shape as well as colour**: messages are small envelopes, filled violet for flood and outlined in purple for direct, and a confirmation (ack) is a white tick, which is different from the violet ✓ that marks a delivery at a radio. Faint means heard but not passed on. A ✓ means delivered, shown to the right of the node, and a × means a duplicate was dropped, shown to the left. The legend under the diagram explains this.
- **Each step is a button.** The script wraps each step's text in a `button` (`.meshsim__jump`) that plays that step from its start, and starts the animation if it was paused. The button fills the whole row, including the number, and is at least 44px tall. A hint beside the pause/play button ('Select a step to replay it.') says so, because touch screens have no hover. The path highlight is set at the start of every step, so jumping to 'Direct' shows it straight away.
- **The current step** has a violet bar and a bold violet number, and its button has `aria-current="step"`. Once the animation has started, the other steps are dimmed, apart from their bold names (`:has()`, so older browsers just don't dim them).
- **Labels in the diagram are 15px** in the SVG's units, plain grey (`--muted`) like the host page's hop animation. Both drawings are 360 units wide and at most `30rem` across, so their labels come out the same size: about 20px on desktop, and about 13px on a 360px phone, the smallest size allowed. Keep the two widths the same.
- Without JS, it's the steps list as plain text and a static diagram, with no legend, hint, or button. The figure has no `figcaption`: the steps come first as ordinary content, and the legend and button sit in `.meshsim__foot`.

## Diagrams

- No ASCII art. Draw diagrams with HTML and CSS or inline SVG (the mesh animation on the FAQ page, the hop animation on the host page, the power animation on the solar page).
- **Power animation (solar page, `.power`):** straight after the intro, with no heading of its own, a short inline SVG (viewBox `0 0 360 145`, up to `30rem` wide, centred) showing a sun (and a moon), the solar panel, the CN3163 charge controller, the battery, and the LoRa radio. CSS only, with no JavaScript. It runs a 12 second loop of day then night. The battery and the radio are always powered, so the radio is always working: a stream of three lightning bolts (3 second trips, spaced evenly) always travels from the battery back through the controller to the radio (the radio is wired to the controller, as on the real board), and signal rings spread out from the radio all the time (a new one every 1.5 seconds). In the day (first half) the sun's rays pulse, the panel's link is violet, a stream of three lightning bolts (4 second trips) travels from the panel through the controller into the battery, and the battery level rises. At night (second half) the sun fades out and a moon fades in, the panel's link and its bolts fade out, and the battery level falls slowly, but never gets low. The controller-to-battery and controller-to-radio links stay violet, because they always carry power. It uses the host animation's pause control (`.anim-toggle`: the whole diagram is a hidden 'Pause animation' tick box) and the same reduced-motion rule: nothing moves, and the diagram shows the sun, the parts, and a part-full battery. The animated parts (the sun's rays, the battery level) are drawn inline, not in `<symbol>`s, because CSS can't reach inside a `<use>`. The radio icon is the logo's mast again (`#ms-icon-rpt`). The loops (3s, 4s, 12s) all restart together every 12 seconds, so keep their durations whole divisors of 12.
- **Hop animation (host page, `.hop`):** a row of four radios labelled User, Repeater, Repeater, User, in a short inline SVG (viewBox `0 0 360 80`, up to `30rem` wide, centred) between the two intro paragraphs. A small violet envelope (`.hop__packet`) travels from radio to radio, each radio sends a ripple as it passes the message on, and a ✓ appears at the far companion. Then a reply travels back the same way to the first companion, which gets its own ✓, and after a pause the round starts again (10 seconds a round). The envelope is drawn behind the radios' icons, so it disappears into each radio as it passes through. It's CSS only, with no JavaScript. Because it keeps moving, it has to be pausable (WCAG 2.2.2). There's no visible button: the whole diagram is a `label` (`.anim-toggle`) for a visually hidden tick box named 'Pause animation', so clicking or tapping the diagram pauses it, and keyboard users can tab to it (a focus ring goes round the diagram) and press Space. CSS does the pausing (`:has(input:checked)`), so it works without JavaScript. With reduced motion nothing moves, the tick box is removed, and the row shows with the far companion's ✓. It reuses the mesh animation's icons (a copy of the `#ms-icon-user` and `#ms-icon-rpt` symbols in its own `<defs>`) and label and link classes. The envelope's stops (`translateX` of 90px per hop) match the radios' spacing, and each radio's ripple has its own keyframes timed to the envelope, so keep them in step if you change the timing or move the radios.
- Prefer real HTML structure where it fits: the steps above the FAQ's mesh animation are an `<ol>`, so they read as a list.
- An SVG diagram gets `role="img"` with a `<title>` and a `<desc>` that says what it shows.
- Keep them readable at 360px wide without scrolling.

## Social cards and icons

- Social cards are 1200×630, one per page, generated from `tools/og-card.html`. They're kept simple: the logo and site name at the top, then the title in the home title's look (violet to purple from top to bottom, with the tiny shadow and tighter word spacing) and a subtitle, both using the full width, on the dotted page background with a purple → violet glow and top bar. No diagram and no footer. To change one, edit the `cards` object in that file and run `./tools/render-images.sh`. Check the result by eye: titles must fit in two lines.
- **The logo** is a radio mast broadcasting: a single white pole, wide at the base and narrowing to the top, a purple (`#8b5cf6`) dot, violet (`#b794ff`) inner waves, and white outer waves, so it gets lighter from the middle out. Each part is one flat colour, no gradients. It's deliberately about radio and repeaters, not code, so no `>_` prompts or brackets in the logo itself.
  - `assets/img/logo.svg` is the master (transparent background, 32×32 grid). The header (`.brand__mark`), the social cards, and `tools/icon.html` all load it.
  - `favicon.svg` repeats the same shapes on a dark tile with rounded corners, because SVG favicons can't load other files. Change both together. The shapes sit in a group scaled to 80% and centred, so there's a gap between the mark and the tile's edge. Keep the shapes themselves identical to the logo and adjust the group's `transform` if the mark's size changes. Below about 80% the waves merge at 16px.
  - The animations' repeater icon (`#ms-icon-rpt`, in `faq/index.html`, `host/index.html`, and `solar/index.html`) repeats the same shapes too, with its colours set in `style.css`. Change it with the logo.
  - `tools/icon.html` renders the full-bleed PNG icons with the mark scaled to 82%, so the arc tips stay inside the maskable safe zone (the central 80% circle).
  - On light backgrounds (the media pack's `logo-on-light.svg`, the letter, the light card), white parts become `--bg` and violet becomes `--violet-deep`, so every part has at least 3:1 contrast on white. `tools/mediapack.py` generates it from the master.
  - Check any change at 16px and 32px. Thin details vanish at favicon size.
  - In the header, the logo is decorative (`alt=""`): the link's accessible name comes from the wordmark text.

## Page structure

- **Every page** has the same header and footer (only `aria-current` changes), with the content in `main` > `.wrap`. The one exception is the 404 page.
- **404 page:** deliberately minimal. Just the logo, the `h1`, one line, and a link to the home page, centred in the middle of the screen, with no header, nav, or footer. It carries its own small inline stylesheet (see [development.md](development.md#structure)), whose colours, fonts, link styles, focus ring, and `h1` match `style.css`: keep them in step. Its column is the usual `50rem` with a `1rem` gutter.
- **Home:** `.hero` (the `h1`, one intro paragraph, the `.features` list, and an `.actions` row of buttons), then `.section`s, each opening with an `h2`.
- **Text pages:** `<article class="prose">`, starting with `<header class="page-hero">`: the `h1`, one short intro paragraph (two on the host page), then a `.toc` on long pages. Summary panels come straight after the header, before the first section. Then `<section>`s, each opening with an `h2`.
- **Only the home `h1` is coloured:** violet at the top of each line to deep violet at the bottom (`background-size: 100% 1lh` repeats it for each line), starting at 20% so the bottoms of the letters stay above 3:1, with a tiny `--bg` drop-shadow (`0 1px 1.5px`, a `filter`, because `text-shadow` would paint over the gradient). Print and forced-colours mode show it plain. Every other `h1` is plain `--text`.
- **Endings:** the solar page ends with the last of its build notes. The start page ends with its last section, 'Pearls of wisdom'. The host page ends with a 'Get in touch' panel with a button to the contact page. The FAQs page ends with a line pointing to the contact page for other questions. It has no `hr`, because the last question's bottom border already divides it. Home and contact have no closing element.
- **Page names:** menu labels and link text use short names ('Get started', 'FAQs', 'Contact', 'Host a repeater'). A page's heading and browser tab can be friendlier ('Get on the mesh', 'Contact and community'). This is deliberate: don't rename pages to make them match without asking.
- **The glow** behind the home title is `--gradient` at 14% opacity, blurred, and centred in the column. It never goes past the column's edges, so phones don't scroll sideways.

## Layout

- **One compact column, used in full.** Everything (header, content, footer) sits in `.wrap`: max `50rem` (800px), with a `1rem` gutter. Paragraphs, lists, boxes, tables, and code all fill the full 800px. **Don't add a `max-width` to text** to narrow it (a 70-character cap was tried and reverted), and don't add wider layouts or sidebars. The only narrower items are diagrams, which are capped so they don't get oversized: the FAQ's mesh animation and the host page's hop animation (both `30rem`, centred).
- **Even vertical gaps.** Each gap comes from one value, never padding plus margin stacked on top of each other:
  - Blocks: text blocks (`p`, lists, `dl`, `details`, `.steps`) leave `1.25rem` below; boxed components (`.panel`, `.code`, `.table-wrap`) leave `1.5rem`. A panel has `2rem` above (`1.75rem` straight after a heading), because its title pokes `0.75rem` above the box. `hr` is `2rem` above and below.
  - Grid layouts (`.link-groups`) don't collapse margins, so they set their own gaps and zero their children's last margins.
  - Home page: each `.section` is spaced by its top padding only (`2.5rem`, `3rem` from `46rem` up), with no bottom padding, and its last child has no bottom margin. The hero has no bottom padding, so hero-to-first-section matches section-to-section.
  - Text pages: headings carry the gap (`h2` `2rem` above, `h3`/`h4` `1.75rem`). `.page-hero` has no bottom padding, so the intro's margin overlaps the first heading's and that gap matches the others.
- **Footer**, identical on every page except for `aria-current`, centred, and kept short:
  - heading 'Crawley Mesh Community', with 'Since 2025' on a second line in small, spaced-out capitals between two hairlines (`.footer__since`)
  - a short paragraph: what the site is for (helping people get on the mesh, improving coverage in and around Crawley), who maintains it, and 'Not affiliated with the MeshCore project.' Keep that last part, so nobody mistakes this for the official project.
  - three links, 'Contact', 'Sitemap', and 'Privacy' (white and underlined, with the usual violet highlight on hover; bold with no underline on the current page)
- **Contact page** (`contact/`), titled 'Contact and community', is linked from the main nav ('Contact') and the footer. In order: the `#crawley` channel on the mesh, email, the Delta Chat group (invite by email only, never published), and links to the wider MeshCore community (the MeshCore UK Facebook group, the official Discord and subreddit, and r/MeshCoreUK).
- Inside the column, side-by-side boxes are fine where they help (the two-column links), but most content is a single stack.
- **FAQs:** the FAQ page (`/faq/`) is for everyday users, in five groups: 'The basics' (`#basics`), 'Getting set up' (`#setup`), 'Coverage and range' (`#coverage`), 'Sending messages' (`#messages`), and 'Everyday use' (`#everyday`), with no `.toc` at the top. A few questions touch on repeaters from a user's point of view (do I need one near me?), but **everything about hosting a repeater lives on the host page** (`/host/#faq`), not the FAQ page. Answers stay short (two or three sentences), in plain words, and link to the guide pages, or to the official MeshCore docs for advanced topics, rather than explaining them. Don't repeat a question that a section on the same page already answers.
- The home hero is text only (title, intro, feature list, two short paragraphs about who we are, buttons). Then the Current coverage section (`#coverage`, the MeshMapper map) and Links. The mesh animation lives in the FAQ answer 'How does it work?', centred at up to `30rem` wide. It stays paused while the answer is closed (it pauses whenever it's off-screen) and starts when someone opens it.
- Header: stays at the top of the screen while the page scrolls under it (`position: sticky`), on a solid `--bg-deep` background, so nothing shows through it. It's only sticky when the screen is at least `30rem` tall: on short screens (phones on their side, heavy zoom) it would take up too much room, so it scrolls away as normal. `scroll-padding-top` on `html` keeps in-page links and focused elements from landing under it: `6.25rem` below `52rem` wide, `5rem` above, which is the header's height plus `1.5rem`. If the header's height changes, change those too. A thin `--line` along the bottom only. Desktop menu links are `3.5rem` (56px) tall, which sets the header's height; on phones the header has `0.75rem` of padding. The logo and site name have no hover effect. Logo and site name ('Crawley Mesh Community') on the left. Below `52rem` the Menu button sits beside them, and the name wraps onto two lines if needed, so the button never drops to its own row. From `52rem` the name stays on one line with the nav beside it.
- **Nav:** four items: Home, Get started, More, Contact. Labels short and in sentence case. 'Get started' and 'More' each open a short list of links: Guide, FAQs, Apps, Firmware, Other tools, and Build a repeater, Host a repeater, Sitemap. Every page is in the menu, and the sitemap is in the footer too. Other items are grey (`--muted`); the current page is white (`--text`) and bold, with a 3px grey (`--line`) bar underneath, sitting on the header's bottom line (a bar on the left in the small-screen menu). When the current page is in a list, its link there gets a bar on the left, and the item that opens the list looks current too.
  - **The lists (`.site-nav__group`, built by `site.js`):** in the HTML, each of the two items is a link (`.site-nav__parent`, to the start page and to the sitemap page, which lists every page) followed by its list (`.site-nav__sub`, with an `id`). The script swaps the link for a `button` (`.site-nav__toggle`, with a small chevron, `aria-expanded` and `aria-controls`) and hides the list until it's opened. A click or tap toggles it. From `52rem` up, on screens with a mouse, hovering opens it too, and it closes 300ms after the pointer leaves, so there's time to move down into the list; a click keeps a hover-opened list open, and so does keyboard focus inside it. Escape closes an open list (before the small-screen menu), and so do a click elsewhere and tabbing out of it. From `52rem` up the list drops down in a box under its item, one link per row with no wrapping; the 'More' group has `.site-nav__group--end`, so its box lines up with the item's right side and doesn't run off narrow screens. In the small-screen menu the list opens in place, indented, and while that menu is open the header stops being sticky, so the whole menu can scroll. Without JS the lists stay hidden and the two items are plain links to the start and sitemap pages, which link to the rest.
  - From `52rem` up, all items sit in one row next to the brand, and the lists drop down under them.
  - Below `52rem`, a 'Menu' button (three bars, turning into a cross when open) shows the items as full-width rows under the header. With JavaScript on, CSS (`@media (scripting: enabled)`) shows the button and hides the items from the first paint, so the full row of links never flashes up before `site.js` runs. With JavaScript off, the items show as a row of links instead, and there's no button.
  - The button ships with `hidden` and `site.js` reveals it. Without JS, the full nav shows and wraps, so nobody gets locked out of navigation.
- Touch targets at least `2.75rem` (44px) tall for nav and buttons.
