#!/usr/bin/env bash
# Usage: scripts/images.sh <source-dir> <slug> [--drafts]
set -euo pipefail
REPO=$(cd "$(dirname "$0")/.." && pwd)
if [ $# -lt 2 ]; then
  echo "usage: scripts/images.sh <source-dir> <slug> [--drafts]" >&2
  exit 2
fi
SRC=$(cd "$1" && pwd)
SLUG=$2
DIR=pieces
if [ "${3:-}" = "--drafts" ]; then DIR=drafts; fi
ROOT=${IMAGES_ROOT:-$REPO}
OUT="$ROOT/assets/$DIR/$SLUG"
DATA="$ROOT/_data/images/$SLUG.yml"
mkdir -p "$OUT" "$(dirname "$DATA")"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

px() { sips -g "$1" "$2" | awk -v k="$1:" '$1 == k { print $2 }'; }

shopt -s nullglob nocaseglob
for f in "$SRC"/*.jpg "$SRC"/*.jpeg "$SRC"/*.png; do
  name=$(basename "$f")
  base=${name%.*}
  if ! [[ "$base" =~ ^[A-Za-z0-9_-]+$ ]]; then
    echo "rename $name: image names may only use letters, digits, - and _" >&2
    exit 1
  fi
  in=$f
  case "$name" in
    *.png|*.PNG)
      if sips -g hasAlpha "$f" | grep -q 'hasAlpha: yes'; then
        swift "$REPO/scripts/flatten.swift" "$f" "$TMP/$base.png"
        in="$TMP/$base.png"
      fi
      ;;
  esac
  source_width=$(px pixelWidth "$in")
  widths=()
  for w in 960 1600 2400; do
    if [ "$w" -le "$source_width" ]; then widths+=("$w"); fi
  done
  if [ ${#widths[@]} -eq 0 ]; then widths=("$source_width"); fi
  for w in "${widths[@]}"; do
    sips -s format jpeg -s formatOptions 82 --resampleWidth "$w" "$in" --out "$OUT/$base-$w.jpg" >/dev/null
  done
  largest="$OUT/$base-${widths[${#widths[@]}-1]}.jpg"
  list=$(printf '%s, ' "${widths[@]}")
  printf '"%s":\n  widths: [%s]\n  width: %s\n  height: %s\n' \
    "$base" "${list%, }" "$(px pixelWidth "$largest")" "$(px pixelHeight "$largest")" > "$TMP/$base.block"
  echo "$base: ${widths[*]}"
done

blocks=("$TMP"/*.block)
if [ ${#blocks[@]} -eq 0 ]; then
  echo "no .jpg, .jpeg or .png images in $SRC" >&2
  exit 1
fi
printf '%s\n' "${blocks[@]}" | sort | while IFS= read -r block; do cat "$block"; done > "$DATA"
echo "wrote $DATA"
