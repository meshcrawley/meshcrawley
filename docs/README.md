# Internal docs

Rules and how-tos for maintaining the Crawley Mesh Community site. These are for maintainers and AI agents, not visitors: **never link to anything in `docs/` from the public site.**

| File | Read it when |
|---|---|
| [development.md](development.md) | Writing HTML, CSS, or JS; adding a page |
| [design.md](design.md) | Touching anything visual: colours, components, diagrams |
| [accessibility.md](accessibility.md) | Always. It's the checklist every change must pass |
| [content.md](content.md) | Writing or editing words, facts, prices, links |
| [updating.md](updating.md) | Before finishing *any* change: what else needs updating, and how to test |

The short version lives in [`../AGENTS.md`](../AGENTS.md).

**Paths to site files in these docs, like `index.html`, `start/index.html`, or `assets/css/style.css`, are inside `site/`.** Paths to `docs/`, `tools/`, and `media-pack/` are from the repo root.

## A note on deployment

Only `site/` is published (see [Deploy](../README.md#deploy) in the README), so these files never reach the website. The repo is public, though, so **never put passwords, keys, addresses of repeater hosts, or anything private in here**: anyone can read it, including its history. That includes maintainers' personal details: no names, usernames, home folder paths, or lists of what's installed on someone's computer.
