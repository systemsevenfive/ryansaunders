#!/usr/bin/env bash
# Local preview with drafts, reloading the browser on save: http://127.0.0.1:4000/
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="/opt/homebrew/opt/ruby/bin:$PATH"
export RUBYOPT="-W0 -r$PWD/scripts/ruby4_shim.rb"
exec bundle exec jekyll serve --unpublished --livereload --config _config.yml,_config.dev.yml -d _site_serve
