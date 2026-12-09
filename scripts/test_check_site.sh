#!/usr/bin/env bash
# End-to-end: a real (published) piece must pass the build; a reserved slug must fail it.
set -uo pipefail
cd "$(dirname "$0")/.."
SRC=.superpowers/brainstorm/redesign-80s/img
TMP=$(mktemp -d)
cleanup() {
  rm -rf "$TMP" _pieces/zz-real-test.md _pieces/kitchensynk.md assets/pieces/zz-real-test assets/pieces/kitchensynk \
    _data/images/zz-real-test.yml _data/images/kitchensynk.yml
  rmdir assets/pieces 2>/dev/null || true
}
trap cleanup EXIT
fail=0
mkdir -p "$TMP/renders"
cp "$SRC/bridge-traced.jpg" "$TMP/renders/0036.jpg"

piece() {
  cat > "_pieces/$1.md" <<EOF
---
title: Real piece test
kind: article
section: gaming
date: 2026-12-09
credit: test credit
hero: 0036.jpg
hero_alt: Test hero
---
Body.
EOF
}

bash scripts/images.sh "$TMP/renders" zz-real-test >/dev/null
piece zz-real-test
if bash scripts/build.sh > "$TMP/real.log" 2>&1; then
  grep -q '<html' _site/zz-real-test/index.html || { echo "FAIL real piece without a layout line has no <html>"; fail=1; }
  grep -q 'href="/zz-real-test/"' _site/index.html || { echo "FAIL real piece missing from the production reel"; fail=1; }
else
  echo "FAIL build rejects a real published piece:"; grep -E '^FAIL' "$TMP/real.log" | head -5; fail=1
fi
rm -f _pieces/zz-real-test.md

bash scripts/images.sh "$TMP/renders" kitchensynk >/dev/null
piece kitchensynk
if bash scripts/build.sh > "$TMP/reserved.log" 2>&1; then
  echo "FAIL build accepts a piece slug that overwrites /kitchensynk/"; fail=1
fi

[ $fail -eq 0 ] && echo PASS || echo FAIL
exit $fail
