# ryansaunders.ca

Jekyll 3.x site on GitHub Pages (legacy build from `main`, custom domain via `CNAME`). Owner-facing guide: `docs/editing-the-site.md`. Design spec: `docs/superpowers/specs/2026-12-08-title-card-redesign-design.md`.

## Gotchas

- Build and test with `bash scripts/build.sh` (both builds, then `scripts/check_site.py` over `_site/` and `_site_preview/`). Preview with `bash scripts/serve.sh`. Never call `jekyll` directly without the env those scripts set.
- Local Ruby is Homebrew Ruby 4; `github-pages` pins Liquid 4.0.3, which needs `scripts/ruby4_shim.rb` (loaded via `RUBYOPT` in both scripts). GitHub's own build doesn't use it.
- Jekyll 3 matches `exclude` entries as a raw string prefix. `_config.dev.yml` must equal `_config.yml`'s exclude list minus `assets/drafts` (the check enforces it). Any new root `.md` (README, CLAUDE) must be excluded, or github-pages' optional-front-matter plugin publishes it.
- App Store listings link these URLs; never move them: `/integenius/`, `/integenius/privacy/`, `/integenius/contact/`, `/privacy/integenius/`, `/kitchensynk/`, `/kitchensynk/privacy/`, `/kitchensynk/contact/`, `/solitairezero/`, `/solitairezero/privacy/`, `/solitairezero/contact/`, `/cardinal/`.
- Pieces: `_pieces/<slug>.md` + `assets/pieces/<slug>/` + `_data/images/<slug>.yml` (from `scripts/images.sh`). Layout defaults to `piece`. Drafts: `published: false` with images in `assets/drafts/` (excluded from production).
- Ryan writes all site copy. Don't polish it.
- Websites deploy live: get Ryan's OK before pushing; Ryan merges.
