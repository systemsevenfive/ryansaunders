#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="/opt/homebrew/opt/ruby/bin:$PATH"
# Ruby 4 warns about Jekyll 3 internals; GitHub's own build is unaffected.
export RUBYOPT="-W0 -r$PWD/scripts/ruby4_shim.rb"
mkdir -p .build

bundle exec jekyll build -d _site 2>&1 | tee .build/build.log
bundle exec jekyll build --unpublished --config _config.yml,_config.dev.yml -d _site_preview 2>&1 | tee .build/build-preview.log

if grep -iE 'warn|error|deprecat' .build/build.log .build/build-preview.log; then
  echo "FAIL build printed warnings"
  exit 1
fi

python3 scripts/check_site.py _site
python3 scripts/check_site.py _site_preview --preview
