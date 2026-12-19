# Content

## Scope: Crawley first

This is the site for the **Crawley Mesh Community**, in **Crawley and surrounding areas in Sussex**. The focus is Crawley.

- The community is called 'Crawley Mesh Community', but **the content is about MeshCore only, for now**. Use 'MeshCore' when you mean the technology (for example, the home page title 'MeshCore in Crawley'), and 'Crawley Mesh Community' when you mean the group or the site.

- It's fine to mention Sussex as context: 'Crawley and surrounding areas, Sussex', or 'around Crawley, Sussex'.
- **Don't** present the site as the site for Sussex or West Sussex as a whole. No 'Sussex MeshCore', no 'serving West Sussex', no county-wide claims in titles, descriptions, or structured data.
- Local references (Tilgate, Southgate, the town centre) are good, as long as they're real.
- Map links open centred on Crawley: the [MeshCore map](https://map.meshcore.io/?lat=51.1156&lon=-0.1767&zoom=12.69) and [MeshMapper](https://gbr.meshmapper.net/?preset=all&m=std&l=rep.rcov.nz&cm=std&lat=51.11865&lon=-0.18132&zoom=11.79). Keep their `lat`/`lon`/`zoom` settings when adding or editing map links.

## Voice

- **Oxford spelling and punctuation** (the Oxford University Press house style). This applies to the site, the docs, alt text, meta descriptions, and the social cards.
  - British spelling, with **`-ize`** for verbs from the Greek *-izein*: organize, recognize, realize, prioritize, polarized, recognizable.
  - These **keep `-ise`**, because the ending isn't that suffix: advertise, advise, compromise, devise, exercise, expertise, promise, revise, supervise, surprise, otherwise.
  - These **keep `-yse`**: analyse, paralyse, catalyse.
  - Everything else is standard British: colour, neighbour, behaviour, metre, centre, programme (but *program* for software), aluminium, grey, licence (noun) / license (verb), practice (noun) / practise (verb).
  - **Serial (Oxford) comma** in lists of three or more: 'a radio, a phone, and a computer'; 'Samsung, LG, or Molicel'. Not in two-item lists ('Chrome or Edge').
  - Single quotation marks for quotes in running text, double for a quote inside a quote. Punctuation goes outside the quote marks unless it belongs to the quoted text.
  - **No em dashes** (the long dash, U+2014) **or en dashes** (U+2013), anywhere: site, docs, code comments. Use a plain hyphen. Between clauses, use a spaced hyphen ( - ), or better, rewrite with a comma, colon, full stop, or brackets. Number ranges use an unspaced hyphen: '£20-30', '5-15 mA'.
  - Abbreviations: 'e.g.' and 'i.e.' with stops, no comma after. Dates as 29 November 2026.
  - When unsure about a word, check the Oxford English Dictionary or the *New Oxford Style Manual*.
- Plain, friendly, and a bit nerdy. Write like a helpful neighbour, not a company. Contractions are fine.
- 'We' are the community volunteers. 'You' is the reader.
- Short sentences and short paragraphs. Lead with what the reader needs to do.
- Honest: say when coverage is patchy, when prices are rough, when something is a compromise.
- No marketing words ('revolutionary', 'seamless', 'cutting-edge'). No emoji in page content.
- Headings and menu items are sentence case: 'Get started', 'Host a repeater'. Buttons are short and sentence case too: 'Get started'. Labels in boxes and lists ('Spreading factor', 'Get in touch') are sentence case, never `lower-case-code-style`.

## Accuracy

People will copy commands into real radios and buy real parts, so facts matter.

- **Never invent technical details.** Radio settings, CLI commands, firmware behaviour, hardware specs, and legal limits must be checked against a source before they go on the site.
- Where to check:
  | What | Source |
  |---|---|
  | Official radio presets | `https://api.meshcore.nz/api/v1/config` (`suggested_radio_settings`) |
  | Repeater CLI commands | [MeshCore CLI docs](https://github.com/meshcore-dev/MeshCore/blob/main/docs/cli_commands.md) |
  | General behaviour, Bluetooth PIN, OTA updates | [MeshCore FAQ](https://docs.meshcore.io/faq/) |
  | Supported boards and flasher role names | [flasher.meshcore.io](https://flasher.meshcore.io) (`/config.json`) |
  | Board-specific limits | The manufacturer's datasheet (e.g. RAK19007 solar input max 5.5 V) |
  | App download links (apps page) | Each app's own site or store listing: [meshcore.io](https://meshcore.io) for the official app, [meshcoreopen.org/install](https://meshcoreopen.org/install/) for MeshCore Open, [meshcoreone.com](https://meshcoreone.com/) for MeshCore One, [kiekr.app](https://kiekr.app/) for KiekR |
  | Firmware links and details (firmware page) | Each project's own repository: [meshcore-dev/MeshCore](https://github.com/meshcore-dev/MeshCore) and [flasher.meshcore.io](https://flasher.meshcore.io) for the official firmware, and each community project's own README or site for the rest: [MishMesh](https://github.com/burakcan/MeshCore-mishmesh), [MeshCore Solo](https://github.com/MarekZegare4/MeshCore-Solo), [sosprz's L1 firmware](https://github.com/sosprz/Meshcore-Wio-Tracker-L1-Pro), [Cairn](https://github.com/cvhviz/CAIRN), [WADAMESH](https://www.wadamesh.com/), [ZephCore](https://github.com/liquidraver/ZephCore), [EasySkyMesh](https://github.com/IoTThinks/EasySkyMesh), [dt267 low power](https://github.com/dt267/MeshCore-Low-Power-Firmware), [jhuebert's repeater firmware](https://github.com/jhuebert/MeshCore), and [KeyMind Cascade](https://mikecarper.github.io/MeshCore/) (their supported radios and how to install them). For the OTAFIX bootloader: its [repository](https://github.com/oltaco/Adafruit_nRF52_Bootloader_OTAFIX), the [MeshCore FAQ](https://docs.meshcore.io/faq/) (7.1 and 7.3), and the [MeshCore blog post](https://blog.meshcore.io/2026/04/06/otafix-bootloader) |
  | UK legal limits (power, duty cycle) | Ofcom's [short-range devices](https://www.ofcom.org.uk/spectrum/radio-equipment/short-range-devices) page and [IR 2030](https://www.ofcom.org.uk/siteassets/resources/documents/spectrum/interface-requirements/ir-2030.pdf), entry IR2030/1/19 (869.40-869.65 MHz: 500 mW e.r.p., 10% duty cycle) |
- **Prices** are always rough: a range in £ ('£20-30'), or a rounded figure with 'around' or 'about' ('around £35', meaning roughly £30-40). Never an exact price ('£34.99').
- **Shops and brands:** name a shop, seller, or brand (AliExpress, eBay, a particular antenna maker) only when the maintainer asks for it, as on the solar page and in 'Pearls of wisdom'. When you're writing new text yourself, leave them out. Naming a radio by its maker and model (Heltec V3, Seeed T1000-E) is fine, since that's how people find it.
- **Estimates** (power draw, autonomy, solar yield) show the working, so readers can redo the maths for their own build.
- If you're not sure something is true, leave it out or ask. A vague true statement beats a precise wrong one.

### Current facts in use

These appear in several places. The Get started page's 'Set the radio settings' section (`start/#settings`, its 'Companions' and 'Repeaters' items) is the source of truth: change it first, then every location listed in [updating.md](updating.md#radio-preset-changed). `tools/check-site.py` fails if a copy doesn't match.

- UK preset: **EU/UK (Narrow)**: 869.618 MHz, BW 62.5 kHz, SF8, CR8 (`set radio 869.618,62.5,8,8`)
- The firmware's own default is CR5, which is why the full `set radio` line is spelled out
- Old preset (don't recommend): 869.525 MHz / SF11 / BW250 / CR5
- UK duty cycle on this sub-band is 10%: `set dutycycle 10` (needs firmware 1.15+). The site doesn't mention older-firmware workarounds
- No custom settings or regions locally: just the default EU/UK (Narrow) preset
- Local channel: `#crawley` (companions)
- Agreed repeater settings, checked against MeshCore's CLI docs (November 2026). The Get started page ('Set the radio settings' > Repeaters) shows these shared lines. A full build guide would add `set tx 22`, `set name`, `set lat`/`set lon`, and `password` (so builders set the right power for their board and change the default admin password). Keep the shared lines identical and in the same order:
  - `set dutycycle 10` (and `set tx 22` for boards without an amplifier, when a build guide covers it)
  - `set path.hash.mode 2`: 3-byte path hashes. Note: `3` is reserved ('DO NOT USE'), so never publish mode 3
  - `set loop.detect minimal`, `set agc.reset.interval 8` (seconds, multiple of 4), `set multi.acks 1`
  - `set flood.advert.interval 161` (hours, range 3-168), `set advert.interval 0` (zero-hop adverts off)
- Optional repeater settings (Get started, 'Set the radio settings' > Repeaters > Optional): guest login with an empty password; location approximate (doesn't have to be exact); name short/descriptive, or `UK-CRW-<area>-<name>`
- Legal power limit is 500 mW ERP. Rule of thumb: tx (dBm) + antenna gain (dBi) − cable loss (dB) ≤ 29
- Default BLE PIN `123456`, default admin password `password`
- Companions don't repeat in MeshCore. Only repeaters do

## Privacy and safety

- **Never publish a repeater host's address**, name, or anything that pinpoints their home. Repeaters are named after areas (`CRW-Southgate`), and locations are rounded to about 100 m (3 decimal places).
- Don't publish personal contact details beyond the community email and group chat.
- Don't publish the Delta Chat invite link: it brought spam. The contact page tells people to ask to be added by email.
- Safety advice (lithium cells, working at height) stays prominent in build guides. Don't water it down.

## Placeholders and decisions still open

Open: the solar page's build guide ('Use case is all important' down to 'Putting it together') is the maintainer's text exactly as supplied, typos included ('our' for 'or', 'one top off the other', 'a tight as you can'), with a `TODO` comment in the page. Proofread it and check its facts (parts and ratings) before treating it as final. Its photos are in `assets/img/solar/`, numbered in the order of the original write-up.

When a community decision is still pending, list it here (what, where it appears, and its status), mark the spot in the page with a one-line `TODO` comment, and remove both once it's settled.

Settled so far: the local channel is `#crawley`, and repeaters are named short and descriptive, or `UK-CRW-<area>-<name>` (like `UK-CRW-Southgate-Solar`), as listed under 'Set the radio settings' > Repeaters > Optional on the Get started page.
