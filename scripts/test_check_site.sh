#!/usr/bin/env bash
# End-to-end checks of scripts/check_site.py against real (non-draft) pieces, as Ryan would add them.
set -uo pipefail
cd "$(dirname "$0")/.."
SRC=.superpowers/brainstorm/redesign-80s/img/bridge-traced.jpg
if [ ! -f "$SRC" ]; then
  echo "FAIL fixture missing: $SRC"
  exit 1
fi
TMP=$(mktemp -d)
SLUGS="zz-real-a zz-real-b zz-wip kitchensynk"
cleanup() {
  rm -rf "$TMP"
  for s in $SLUGS; do rm -rf "_pieces/$s.md" "assets/pieces/$s" "assets/drafts/$s" "_data/images/$s.yml"; done
  rmdir assets/pieces 2>/dev/null || true
  bash scripts/build.sh >/dev/null 2>&1 || true
}
trap cleanup EXIT
fail=0
mkdir -p "$TMP/renders"
cp "$SRC" "$TMP/renders/0036.jpg"

piece() {
  local slug=$1 date=$2 extra=${3:-}
  bash scripts/images.sh "$TMP/renders" "$slug" ${4:-} >/dev/null
  cat > "_pieces/$slug.md" <<EOF
---
title: Test $slug
kind: article
section: gaming
date: $date
credit: test credit
hero: 0036.jpg
hero_alt: Test hero
$extra
---
Body.
EOF
}

build() { bash scripts/build.sh > "$TMP/$1.log" 2>&1; }

# 1. Two real pieces on the same date, no layout line, numeric image name: must pass and both appear.
piece zz-real-a 2026-12-09
piece zz-real-b 2026-12-09
if build same-date; then
  for s in zz-real-a zz-real-b; do
    grep -q '<html' "_site/$s/index.html" || { echo "FAIL $s rendered without a layout"; fail=1; }
    grep -q "href=\"/$s/\"" _site/index.html || { echo "FAIL $s missing from the production reel"; fail=1; }
  done
else
  echo "FAIL build rejects two real pieces on the same date:"; grep -E '^FAIL' "$TMP/same-date.log" | head -5; fail=1
fi
rm -rf _pieces/zz-real-a.md _pieces/zz-real-b.md assets/pieces/zz-real-a assets/pieces/zz-real-b _data/images/zz-real-a.yml _data/images/zz-real-b.yml

# 2. Work in progress done right (published: false, images made with --drafts): must pass and stay off the live site.
piece zz-wip 2026-12-10 "published: false
assets: drafts" --drafts
if build wip-ok; then
  [ ! -e _site/zz-wip ] || { echo "FAIL unpublished piece is in the production build"; fail=1; }
  [ -f _site_preview/zz-wip/index.html ] || { echo "FAIL unpublished piece missing from the preview"; fail=1; }
else
  echo "FAIL build rejects a correctly made draft:"; grep -E '^FAIL' "$TMP/wip-ok.log" | head -5; fail=1
fi
rm -rf _pieces/zz-wip.md assets/drafts/zz-wip _data/images/zz-wip.yml

# 3. Work in progress with images made without --drafts: must fail and say how to fix it.
piece zz-wip 2026-12-10 "published: false"
if build wip-bad; then
  echo "FAIL build accepts a draft whose images would go live"; fail=1
elif ! grep -q 'use scripts/images.sh .* --drafts' "$TMP/wip-bad.log"; then
  echo "FAIL draft-image failure doesn't explain the --drafts fix:"; grep -E '^FAIL' "$TMP/wip-bad.log" | head -3; fail=1
fi
rm -rf _pieces/zz-wip.md assets/pieces/zz-wip _data/images/zz-wip.yml

# 4. A reserved slug: must fail for that reason.
piece kitchensynk 2026-12-09
if build reserved; then
  echo "FAIL build accepts a piece slug that overwrites /kitchensynk/"; fail=1
elif ! grep -q 'reserved path' "$TMP/reserved.log"; then
  echo "FAIL reserved slug failed for another reason:"; grep -E '^FAIL' "$TMP/reserved.log" | head -3; fail=1
fi

[ $fail -eq 0 ] && echo PASS || echo FAIL
exit $fail
