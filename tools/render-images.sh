#!/bin/sh
# Regenerates the social cards (site/assets/img/og/*.png), the PNG/ICO icons
# in site/, and the generated files in media-pack/ (logo SVGs and PNGs, fonts,
# the Word and OpenDocument letters, and PDFs of the cards, letter, and brand
# guide).
#
# Needs: Firefox, sips (macOS), and python3.
# Set FIREFOX=/path/to/firefox to use another Firefox binary.
set -eu

cd "$(dirname "$0")/.."
ROOT=$(pwd)
FIREFOX=${FIREFOX:-/Applications/Firefox.app/Contents/MacOS/firefox}
PROFILE=$(mktemp -d)
TMP=$(mktemp -d)
PORT=${PORT:-8799}
python3 -m http.server "$PORT" --bind 127.0.0.1 --directory "$ROOT" >/dev/null 2>&1 &
SERVER=$!
trap '{ kill "$SERVER"; wait "$SERVER"; } 2>/dev/null || true; rm -rf "$PROFILE" "$TMP"' EXIT
curl -s -o /dev/null --retry 20 --retry-connrefused --retry-delay 1 "http://127.0.0.1:$PORT/"
BASE="http://127.0.0.1:$PORT"

# shot <url> <width,height> <output.png>
shot() {
  "$FIREFOX" --headless --no-remote --profile "$PROFILE" \
    --window-size="$2" --screenshot "$3" "$1" >/dev/null 2>&1
}

mkdir -p site/assets/img/og
for page in home start apps firmware tools solar host faq contact privacy sitemap; do
  echo "card: $page"
  shot "$BASE/tools/og-card.html#$page" 1200,630 "$ROOT/site/assets/img/og/$page.png"
done

echo "icons"
shot "$BASE/tools/icon.html" 512,512 "$ROOT/site/icon-512.png"
sips -z 192 192 site/icon-512.png --out site/icon-192.png >/dev/null
sips -z 180 180 site/icon-512.png --out site/apple-touch-icon.png >/dev/null
for size in 16 32 48; do
  sips -z "$size" "$size" site/icon-512.png --out "$TMP/icon-$size.png" >/dev/null
done
python3 tools/make-ico.py site/favicon.ico "$TMP/icon-16.png" "$TMP/icon-32.png" "$TMP/icon-48.png"

echo "media pack"
M=media-pack
mkdir -p "$M/logo/png"
python3 tools/mediapack.py logos
for bg in dark white; do
  shot "$BASE/tools/media-logo.html#mark-$bg" 1024,1024 "$ROOT/$M/logo/png/logo-on-$bg-1024.png"
  for size in 512 256 128; do
    sips -z "$size" "$size" "$M/logo/png/logo-on-$bg-1024.png" --out "$M/logo/png/logo-on-$bg-$size.png" >/dev/null
  done
  shot "$BASE/tools/media-logo.html#name-$bg" 2400,600 "$ROOT/$M/logo/png/logo-name-on-$bg-2400.png"
  for width in 1200 600; do
    sips --resampleWidth "$width" "$M/logo/png/logo-name-on-$bg-2400.png" --out "$M/logo/png/logo-name-on-$bg-$width.png" >/dev/null
  done
done
shot "$BASE/tools/media-logo.html#name-white" 2040,260 "$ROOT/$M/letter/letterhead.png"
python3 tools/mediapack.py letters
HOST="$M/card - host a repeater"
HOST_URL="$BASE/$M/card%20-%20host%20a%20repeater"
python3 tools/print-pdf.py \
  "$BASE/$M/card/card.html" 91 61 1 "$M/card/card-dark.pdf" \
  "$BASE/$M/card/card.html" 91 61 2 "$M/card/card-light.pdf" \
  "$BASE/$M/card/card-sheet.html" 210 297 1 "$M/card/card-sheet-dark.pdf" \
  "$BASE/$M/card/card-sheet.html" 210 297 2 "$M/card/card-sheet-light.pdf" \
  "$HOST_URL/card.html" 91 61 1 "$HOST/card-dark.pdf" \
  "$HOST_URL/card.html" 91 61 2 "$HOST/card-light.pdf" \
  "$HOST_URL/card-sheet.html" 210 297 1 "$HOST/card-sheet-dark.pdf" \
  "$HOST_URL/card-sheet.html" 210 297 2 "$HOST/card-sheet-light.pdf" \
  "$BASE/$M/letter/letter.html" 210 297 all "$M/letter/letter.pdf" \
  "$BASE/$M/brand.html" 210 297 all "$M/brand.pdf" \
  "$BASE/tools/media-logo.html#name-dark" 635 158.75 all "$M/logo/logo-name-on-dark.pdf" \
  "$BASE/tools/media-logo.html#name-white" 635 158.75 all "$M/logo/logo-name-on-white.pdf"

echo "done"
