#!/usr/bin/env bash
set -uo pipefail
cd "$(dirname "$0")/.."
SRC=.superpowers/brainstorm/redesign-80s/img
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/in"
sips --resampleWidth 3000 "$SRC/bridge-traced.jpg" --out "$TMP/in/wide.jpg" >/dev/null
sips --resampleWidth 1200 "$SRC/bridge-traced.jpg" --out "$TMP/in/small.jpg" >/dev/null
cp "$SRC/bridge-realtime.png" "$TMP/in/"

IMAGES_ROOT="$TMP/out" bash scripts/images.sh "$TMP/in" test-fixture --drafts >/dev/null
OUT="$TMP/out/assets/drafts/test-fixture"
DATA="$TMP/out/_data/images/test-fixture.yml"
fail=0
expect() { if ! eval "$1"; then echo "FAIL $2"; fail=1; fi; }

for f in wide-960 wide-1600 wide-2400 small-960 bridge-realtime-960 bridge-realtime-1600; do
  expect "[ -f '$OUT/$f.jpg' ]" "missing $f.jpg"
done
expect "[ ! -f '$OUT/small-1600.jpg' ]" "small was upscaled to 1600"
expect "grep -A1 '^\"small\":' '$DATA' | grep -q 'widths: \[960\]'" "small widths should be [960]"
expect "sips -g hasAlpha '$OUT/bridge-realtime-1600.jpg' | grep -q 'hasAlpha: no'" "bridge-realtime still has alpha"
W=$(sips -g pixelWidth "$OUT/wide-2400.jpg" 2>/dev/null | awk '/pixelWidth/{print $2}')
H=$(sips -g pixelHeight "$OUT/wide-2400.jpg" 2>/dev/null | awk '/pixelHeight/{print $2}')
expect "grep -A3 '^\"wide\":' '$DATA' | grep -q 'width: $W'" "wide width should be $W"
expect "grep -A3 '^\"wide\":' '$DATA' | grep -q 'height: $H'" "wide height should be $H"

[ $fail -eq 0 ] && echo PASS || echo FAIL
exit $fail
