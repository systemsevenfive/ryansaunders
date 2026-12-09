# Title Card Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Rebuild ryansaunders.ca as a Jekyll site: a Blade Runner title-card reel of virtual cinematography and game pieces, article and photo-shoot piece pages, and restyled App Store support pages at unchanged URLs.

**Architecture:** GitHub Pages' native Jekyll 3.x (via the `github-pages` gem) builds a `pieces` collection, layouts and includes; four small vanilla JS files add the filter, compare wipe, lightbox and video facade. A Python check over the built site (`scripts/check_site.py`) is the test suite: each task adds its expectations there first, then builds to green. A `sips` + Swift script makes responsive image sets and the size data the templates read.

**Tech Stack:** Jekyll 3.x (`github-pages` gem), Liquid, Homebrew Ruby + Bundler, HTML/CSS, vanilla JS, Python 3 (stdlib only) for checks, macOS `sips` and `swift` for images.

**Spec:** `docs/superpowers/specs/2026-12-08-title-card-redesign-design.md`. Visual reference: `.superpowers/brainstorm/redesign-80s/c-title-card.html` (local, gitignored; palette, type and opening sequence are normative).

## Global Constraints

- Branch `feature/RYAN-26-title-card-redesign`; commits `<type>(<scope>): <desc> [RYAN-26]`, no attribution or Co-authored-by lines. Push and open the PR only with Ryan's OK (Websites deploy live); Ryan merges.
- Tokens: `--black #000`, `--screen #0f0f10`, `--silver #d8d4cc`, `--ash #8a857d`, `--crawl #d23a2a`. `--crawl` only on the opening lines, the active nav filter, and link hover.
- Type: Jost only, self-hosted woff2, weights 300 and 400 (500 only if needed). No Google Fonts requests from the site. Name tracking `0.42em`, piece titles `0.32em`, each with matching `padding-left`; credit lines `0.12em`, `--ash`; body 18px / 1.65, article column max ~60ch.
- No light mode. No analytics. No framework, no Node, no GitHub Actions.
- Motion: only the opening fade (once per browser session via `sessionStorage`; settled under `prefers-reduced-motion`). No scroll reveals; hover changes colour only.
- Frames: hero and reel 2.39:1, max 1600px wide, centred. Shoot shapes: `spread` full width 2.39:1, `wide` 2/3 width 4:3, `tall` 1/3 width 2:3, `pair` 1/2 width 16:9; stack single-column below 720px keeping each ratio.
- Images: 960 / 1600 / 2400px wide, JPEG quality 82, `<base>-<width>.jpg`, never upscaled; first hero `fetchpriority="high"`, everything else `loading="lazy"`; explicit `width`/`height`.
- Video: `youtube-nocookie.com` iframe created only on click; YouTube never loads on the homepage.
- Contact form: `action="https://formspree.io/f/mvgyazvd"`, `method="POST"`, fields `email` and `message`; button text `send`.
- Support URLs that must keep their content: `/integenius/`, `/integenius/privacy/`, `/integenius/contact/`, `/privacy/integenius/`, `/kitchensynk/`, `/kitchensynk/privacy/`, `/kitchensynk/contact/`, `/solitairezero/`, `/solitairezero/privacy/`, `/solitairezero/contact/`, plus `/cardinal/`. `sandbox/api/*.json` and `CNAME` stay published. Privacy policy text is not edited.
- Copy is placeholder; Ryan writes it. Do not polish copy. No em-dashes in any copy you write.
- Placeholder pieces carry `published: false` and keep images in `assets/drafts/`; nothing from them reaches the production build.
- Downloads (the Jost font files) need Ryan's OK first: name the file, source and size when asking.

## Review Focus

1. **Phone width.** At 375px the tracked name, nav and credit lines must not cause horizontal scrolling. Owned by Task 5 (homepage), Task 3 (support pages) and Task 4 (piece pages): browser check `document.scrollingElement.scrollWidth <= innerWidth`.
2. **No JavaScript.** With JS off, every reel item shows, nav links still navigate, the compare wipe shows both halves at 50%, shoot images are plain links to the full image, and the video hero is a link to the YouTube watch page. Each owning task's check asserts the no-JS markup.
3. **Deep links and odd hashes.** Loading `/#gaming` applies the filter on load; `/#contact` and unknown hashes filter nothing; clicking the active filter clears it. Task 5.
4. **Missing image data.** A piece that names an image `scripts/images.sh` never produced must fail the build check, not ship a broken image. Task 1's link check covers `src` and `srcset`; Task 2 makes the include emit a path that 404s when data is missing.
5. **Lightbox and wipe by keyboard.** Arrow keys move the wipe when it has focus; the lightbox opens on Enter, arrows move, Esc closes and returns focus to the image that opened it; a one-image shoot doesn't break on arrows. Tasks 6 and 7.

---

## File Structure

```
Gemfile, Gemfile.lock                 github-pages pin (Task 1)
_config.yml                           collections, excludes (Tasks 1, 9)
_config.dev.yml                       preview overrides: publishes assets/drafts (Task 1)
_data/apps.yml                        support-page app names and which pages exist (Task 3)
_data/images/<slug>.yml               written by scripts/images.sh (Task 2)
_layouts/base.html                    <head>, fonts, CSS, top bar slot, footer (Task 3)
_layouts/support.html                 app support pages (Task 3)
_layouts/home.html                    reel homepage (Task 5)
_layouts/piece.html                   shared piece frame; branches on kind (Tasks 4, 6, 7)
_includes/img.html                    responsive <img> from image data (Task 2)
_includes/topbar.html                 cinematography / gaming / linkedin / contact (Task 4)
_includes/hero.html                   image hero or video facade (Tasks 4, 8)
_includes/figure.html, compare.html   article includes (Task 6)
_includes/shoot-grid.html             shoot grid + lightbox dialog (Task 7)
_includes/opening-head.html           inline session check for the opening (Task 5)
_includes/privacy-integenius.html     shared Integenius policy body (Task 3)
_pieces/draft-*.md                    placeholder pieces (Tasks 4, 6, 7, 8)
assets/css/site.css                   all styles (Tasks 3 to 8)
assets/fonts/jost-300.woff2, jost-400.woff2, OFL.txt   (Task 3)
assets/js/filter.js, wipe.js, lightbox.js, video.js     (Tasks 5 to 8)
assets/drafts/<slug>/                 placeholder images (Task 2 output)
scripts/build.sh                      both builds + checks (Task 1)
scripts/check_site.py                 the test suite over _site/ (Task 1, grows each task)
scripts/images.sh, scripts/flatten.swift   (Task 2)
docs/adding-a-piece.md                Ryan's how-to (Task 9)
```

---

### Task 1: Local Jekyll build and the site check

**Files:**
- Create: `Gemfile`, `_config.dev.yml`, `scripts/build.sh`, `scripts/check_site.py`
- Modify: `_config.yml`, `.gitignore`
- Delete: `scripts/check_support.py` (ported into `check_site.py`)

**Interfaces:**
- Produces: `scripts/build.sh` (exit 0 only when both builds are warning-free and both checks pass). `python3 scripts/check_site.py <site_dir> [--preview]` prints `FAIL <reason>` lines then `PASS|FAIL <n> problems`, exit 0/1. Module-level `SUPPORT_PAGES: dict[str, list[str]]` (URL → required substrings), `ALLOWED: list[str]` (published-path allowlist; entries ending `/` are prefixes, others exact), and one `check_*(site: Path, preview: bool) -> list[str]` function per concern, all called from `main()`. Later tasks add `check_*` functions and entries.

- [ ] **Step 1: Install Ruby and the bundle**

```bash
brew install ruby
export PATH="/opt/homebrew/opt/ruby/bin:$PATH"
```
`Gemfile`: `source "https://rubygems.org"`, `gem "github-pages", group: :jekyll_plugins`, `gem "webrick"`, plus `csv`, `base64`, `bigdecimal`, `logger` (Ruby 3.4+ no longer bundles them). Run `bundle config set --local path vendor/bundle && bundle install`. Expected: `Bundle complete!`.

- [ ] **Step 2: Rewrite `_config.yml`, add `_config.dev.yml`, ignore build output**

`_config.yml`: `title: Ryan Saunders`, `url: https://ryansaunders.ca`, `repository: systemsevenfive/ryansaunders`, `collections: { pieces: { output: true, permalink: /:name/ } }`, and a block-style `exclude:` list: RYAN-25's entries (`index.html`, `about`, `cardinal`, `edassists`, `lcars`, `neon-arcade`, `nexus`, `shoproute`, `sonny`, `docs`, `scripts`, `images/nexus`, `images/sonny`) plus `Gemfile`, `Gemfile.lock`, `vendor`, `assets/drafts`. `_config.dev.yml`: the same `exclude:` list minus `assets/drafts`. `.gitignore` adds `_site/`, `_site_preview/`, `.jekyll-cache/`, `vendor/`, `.bundle/`, `build*.log`.

- [ ] **Step 3: Write `scripts/check_site.py`, ported from `check_support.py`**

Over the built directory instead of the repo: `SUPPORT_PAGES` maps each support URL (Global Constraints list, minus `/cardinal/` until Task 3) to `["<App name>"]`, plus `"privacy"` on privacy URLs and `"formspree.io/f/"` on contact URLs. `ALLOWED` = `CNAME`, `styles.css`, `integenius/`, `kitchensynk/`, `solitairezero/`, `privacy/`, `sandbox/`, `images/icons/`, `images/integenius/`, `images/kitchensynk/`, `images/solitairezero/`. Functions:
- `check_support`: each URL resolves to a file in the site (a dir → its `index.html`; slashless → dir) containing every required substring.
- `check_allowlist`: every file under `site` matches `ALLOWED`.
- `check_must_publish`: `CNAME`, `sandbox/api/genres.json`, `sandbox/api/movie-library.json` exist.
- `check_links`: every root-relative `href`, `src` and each `srcset` candidate on every `.html` file resolves to a file in `site` (ignore `#` fragments and query strings).
- `check_alt`: every `<img>` has a non-empty `alt`.
- `check_configs(repo)`: dev `exclude` equals prod `exclude` minus `assets/drafts`.

- [ ] **Step 4: Write `scripts/build.sh`**

`set -euo pipefail`; PATH as in Step 1; `bundle exec jekyll build -d _site 2>&1 | tee build.log`; `bundle exec jekyll build --unpublished --config _config.yml,_config.dev.yml -d _site_preview 2>&1 | tee build-preview.log`; fail if either log has a line matching `warn` (case-insensitive) other than jekyll-github-metadata's `No GitHub API authentication could be found`; then `python3 scripts/check_site.py _site` and `python3 scripts/check_site.py _site_preview --preview`.

- [ ] **Step 5: Run it**

Run: `bash scripts/build.sh`. Expected: both builds succeed; both checks print `PASS 0 problems`. If a check fails on unchanged content, the port is wrong: fix the check, not the pages.

- [ ] **Step 6: Prove the check bites**

Temporarily delete `privacy/integenius/index.html` and rerun: expect `FAIL` naming `/privacy/integenius/`. Restore with `git checkout -- privacy/integenius/index.html`.

- [ ] **Step 7: Commit**

```bash
git rm scripts/check_support.py
git add Gemfile Gemfile.lock _config.yml _config.dev.yml .gitignore scripts/build.sh scripts/check_site.py
git commit -m "chore(build): local Jekyll build and site check over _site [RYAN-26]"
```

---

### Task 2: Image pipeline

**Files:**
- Create: `scripts/images.sh`, `scripts/flatten.swift`, `scripts/test_images.sh`, `_includes/img.html`
- Create (generated): `assets/drafts/draft-bridge-kit/*`, `assets/drafts/draft-space-shorts/*`, `assets/drafts/draft-robot-video/*`, `_data/images/draft-*.yml`

**Interfaces:**
- Produces: `scripts/images.sh <source-dir> <slug> [--drafts]` → `assets/{pieces|drafts}/<slug>/<base>-<w>.jpg` for `w` in 960, 1600, 2400 where `w <= source width` (or the source width once, if under 960), and `_data/images/<slug>.yml`:
  ```yaml
  hero:
    widths: [960, 1600, 2400]
    width: 2400      # pixel size of the largest output
    height: 1004
  ```
  `swift scripts/flatten.swift <in.png> <out.png>` writes the image composited onto opaque black.
  `{% include img.html slug=… base=… alt=… sizes=… class=… priority=true dir=… %}` → one `<img>` with `src` = largest width, `srcset` from `widths`, `width`/`height` from the data, `loading="lazy"` unless `priority` (then `fetchpriority="high"`). `dir` is `drafts` when `page.assets == "drafts"`, else `pieces`. With no data for `base`, it still emits `src="/assets/<dir>/<slug>/<base>-missing.jpg"` so `check_links` fails.

- [ ] **Step 1: Write the failing test `scripts/test_images.sh`**

In a `mktemp -d`: make `wide.jpg` (3000px wide) and `small.jpg` (1200px) from `.superpowers/brainstorm/redesign-80s/img/bridge-traced.jpg` with `sips --resampleWidth`, copy `bridge-realtime.png` in; run `scripts/images.sh <tmp> test-fixture --drafts` with output redirected to the temp dir (`IMAGES_ROOT=<tmp>/out`). Assert: `wide-960.jpg wide-1600.jpg wide-2400.jpg small-960.jpg` exist, `small-1600.jpg` does not; the YAML has `small:` with `widths: [960]`; `sips -g hasAlpha` on `bridge-realtime-1600.jpg` reports `no`; the YAML `width`/`height` for `wide` equal `sips -g pixelWidth -g pixelHeight` of `wide-2400.jpg`.

- [ ] **Step 2: Run it to make sure it fails**

Run: `bash scripts/test_images.sh`. Expected: FAIL (`images.sh` missing).

- [ ] **Step 3: Implement `scripts/flatten.swift` and `scripts/images.sh`**

`flatten.swift`: CoreGraphics; draw the PNG into an opaque RGB context filled black, write PNG. `images.sh`: honour `IMAGES_ROOT` (default repo root); for `*.png` with `sips -g hasAlpha` = `yes`, flatten first; `sips -s format jpeg -s formatOptions 82 --resampleWidth <w>`; write the YAML last, one block per base name, sorted.

- [ ] **Step 4: Run the test to verify it passes**

Run: `bash scripts/test_images.sh`. Expected: `PASS`.

- [ ] **Step 5: Generate placeholder sets and write `_includes/img.html`**

```bash
bash scripts/images.sh .superpowers/brainstorm/redesign-80s/img draft-bridge-kit --drafts
bash scripts/images.sh .superpowers/brainstorm/redesign-80s/img draft-space-shorts --drafts
bash scripts/images.sh .superpowers/brainstorm/redesign-80s/img draft-robot-video --drafts
```
In `check_site.py`, add `assets/drafts/` to `ALLOWED` for `--preview` only (production keeps failing on it). Then `bash scripts/build.sh`. Expected: PASS (nothing uses the include yet; `assets/drafts` is absent from `_site`, present in `_site_preview`).

- [ ] **Step 6: Commit**

```bash
git add scripts/images.sh scripts/flatten.swift scripts/test_images.sh _includes/img.html assets/drafts _data/images
git commit -m "feat(images): responsive image sets, alpha flatten, size data [RYAN-26]"
```

---

### Task 3: Tokens, fonts, base and support layouts; support pages moved over

**Files:**
- Create: `_layouts/base.html`, `_layouts/support.html`, `_data/apps.yml`, `_includes/privacy-integenius.html`, `assets/css/site.css`, `assets/fonts/jost-300.woff2`, `assets/fonts/jost-400.woff2`, `assets/fonts/OFL.txt`
- Modify: the ten support pages and `cardinal/index.html` (front matter + `<main>` body only), `_config.yml` (drop `cardinal` from `exclude`, both configs), `scripts/check_site.py`

**Interfaces:**
- Produces: `base.html` reads `page.title`, `page.description`, `page.body_class`, and renders `{{ content }}` between an optional `topbar` include (when `layout.topbar`) and the footer (LinkedIn link `https://www.linkedin.com/in/systemseven/`). CSS custom properties from Global Constraints plus `--space-1..6` and `--track-name`, `--track-title`, `--track-credit`. `_data/apps.yml`: `<slug>: { name: "<App name>", pages: [index, privacy, contact] }` (Cardinal: `[index]`). `support.html` (layout `base`) front matter keys: `app` (slug). Its header: `Ryan Saunders` linking `/`, then links to each page in `apps[app].pages`.

- [ ] **Step 1: Write the failing checks**

In `check_site.py`: add `/cardinal/` → `["Cardinal"]` to `SUPPORT_PAGES` and `cardinal/` to `ALLOWED`, `assets/css/` and `assets/fonts/` to `ALLOWED`; new `check_support_style`: every support page links `/assets/css/site.css`, none links `/styles.css`, none requests `fonts.googleapis.com`. New `check_claims`: `/kitchensynk/` contains none of `Apple Intelligence`, `spring 2026`, `iPhone, iPad, and Mac`; `/cardinal/` contains neither `drop a pin` nor `searchable by location` (case-insensitive). New `check_integenius_copy`: the `<main>` text of `/privacy/integenius/` equals that of `/integenius/privacy/`.

- [ ] **Step 2: Run to verify failure**

Run: `bash scripts/build.sh`. Expected: FAIL on support style, claims, and Cardinal not published.

- [ ] **Step 3: Get the fonts**

Ask Ryan's OK to download Jost 300 and 400 (latin subset, woff2, ~20 KB each, from Google Fonts' `fonts.gstatic.com` via the `css2?family=Jost:wght@300;400` stylesheet) and `OFL.txt` from `github.com/indestructible-type/Jost`. Save to `assets/fonts/`. Each download goes in a new empty directory first, then moves into place.

- [ ] **Step 4: Build `site.css` tokens and `base.html`, `support.html`**

`@font-face` for both weights with `font-display: swap`. Support pages: list every class their `<main>` markup uses (`grep -oh 'class="[^"]*"' integenius/*/index.html …`) and style each in the new tokens; drop decorative ones (`pulse`, `jab`).

- [ ] **Step 5: Move the support pages onto the layout**

With a throwaway script (not committed): for each page, keep the `<main>` inner HTML verbatim, carry `<title>` and meta description into front matter (`layout: support`, `app`, `title`, `description`), drop the rest. `privacy/integenius/index.html` and `integenius/privacy/index.html` both become front matter + `{% include privacy-integenius.html %}`. Keep `privacy/integenius/`'s canonical link via a `canonical` front matter key that `base.html` renders.

- [ ] **Step 6: Remove RYAN-22's claims**

`kitchensynk/index.html`: delete the `Apple Intelligence` pill and list item, the `v2 · spring 2026` meta row and the V2 paragraph; set the platform line to what the Kitchen Synk Xcode project supports (read `TARGETED_DEVICE_FAMILY` and `SUPPORTED_PLATFORMS` in its `.xcodeproj`, found with `find ~/Dev -maxdepth 3 -name "*.xcodeproj" -ipath "*kitchen*"`; `1` = iPhone, `1,2` = iPhone and iPad). `cardinal/index.html`: delete the "drop a pin where you met" and "searchable by location" wording; keep the `Foundation Models` pill.

- [ ] **Step 7: Run checks**

Run: `bash scripts/build.sh`. Expected: PASS.

- [ ] **Step 8: Look at it**

Serve `_site` (`python3 -m http.server -d _site 4001`) and screenshot `/kitchensynk/`, `/kitchensynk/privacy/`, `/solitairezero/contact/` at 1440px and 375px. Expected: black page, Jost, no horizontal scroll, contact form usable.

- [ ] **Step 9: Commit**

```bash
git add -A _layouts _data/apps.yml _includes/privacy-integenius.html assets/css assets/fonts integenius kitchensynk solitairezero privacy cardinal _config.yml _config.dev.yml scripts/check_site.py
git commit -m "feat(support): title card styling for support pages, drop RYAN-22 claims [RYAN-26]"
```

---

### Task 4: Piece frame and image hero

**Files:**
- Create: `_layouts/piece.html`, `_includes/topbar.html`, `_includes/hero.html`, `_pieces/draft-bridge-kit.md`, `_pieces/draft-space-shorts.md`, `_pieces/draft-robot-video.md`
- Modify: `assets/css/site.css`, `scripts/check_site.py`

**Interfaces:**
- Consumes: `img.html` (Task 2), `base.html` (Task 3).
- Produces: piece front matter per spec (`title`, `kind`, `section`, `date`, `credit`, `hero`, `hero_alt`, `youtube`, `images`, plus `assets: drafts`, `published: false` on placeholders). `piece.html` renders, in order: topbar, `hero.html`, `<header class="title-block">` (`<h1>` title, `.credit`, `<time>` as `date: "%B %Y"`), `<div class="body body--{{ page.kind }}">{{ content }}</div>`, `<a href="/" class="back">back to the reel</a>`. `topbar.html` links: `/#cinematography`, `/#gaming`, LinkedIn, `/#contact`; each filter link has `data-filter="<section>"`.
- Placeholders: `draft-bridge-kit` (article, gaming, 2026-12-06, hero `bridge-traced`), `draft-space-shorts` (shoot, cinematography, 2026-12-07, hero `shorts-0036`), `draft-robot-video` (article, cinematography, 2026-12-08, hero `bridge-traced`, `youtube: PLACEHOLDER01`). Credit lines and alt text are placeholder but non-empty.

- [ ] **Step 1: Write the failing checks**

`check_pieces(site, preview)`: in production, none of `/draft-bridge-kit/`, `/draft-space-shorts/`, `/draft-robot-video/` exist and no file under `assets/drafts/` exists. In preview, each exists and has exactly one `<h1>` with its title, a `.credit`, a `<time>`, a hero `<img fetchpriority="high">` whose `srcset` lists `-960.jpg`, and a `back to the reel` link to `/`. Add the three slugs to `ALLOWED` for preview only.

- [ ] **Step 2: Run to verify failure**

Run: `bash scripts/build.sh`. Expected: FAIL on the preview piece checks.

- [ ] **Step 3: Implement the frame, topbar, image hero, placeholder files**

Topbar per mockup: fixed, centred, gradient to black at its bottom edge. Hero: 2.39:1 box, `object-fit: cover`, max 1600px.

- [ ] **Step 4: Run checks**

Run: `bash scripts/build.sh`. Expected: PASS.

- [ ] **Step 5: Look at it at 1440px and 375px**

Serve `_site_preview` on 4002; open `/draft-bridge-kit/`. Expected: hero fills width, title tracked and centred, no horizontal scroll at 375px (`document.scrollingElement.scrollWidth <= innerWidth` in the console).

- [ ] **Step 6: Commit**

```bash
git add _layouts/piece.html _includes/topbar.html _includes/hero.html _pieces assets/css/site.css scripts/check_site.py
git commit -m "feat(pieces): shared piece frame, image hero, placeholder pieces [RYAN-26]"
```

---

### Task 5: Homepage reel, opening, filter, contact

**Files:**
- Create: `_layouts/home.html`, `_includes/opening-head.html`, `assets/js/filter.js`
- Modify: `index.html` (replaced: front matter `layout: home`, no body), `_config.yml` + `_config.dev.yml` (drop `index.html` from `exclude`), `assets/css/site.css`, `scripts/check_site.py`

**Interfaces:**
- Consumes: `topbar.html` (`data-filter`), `img.html`, piece front matter.
- Produces: reel markup `<ol class="reel">` of `<li class="reel-item" data-section="<section>"><a href="<piece url>">…img…<h2>…</h2><p class="credit">…</p></a></li>`, sorted `site.pieces | sort: "date" | reverse`. Opening: `<header class="open">` with two `<p class="crawl">` placeholder lines and `<h1 class="name">Ryan Saunders</h1>` (uppercase via CSS). `opening-head.html` inline in `<head>`: if `sessionStorage.getItem("opened")` or reduced motion, add class `opened` to `<html>`; then set the key. Contact: `<section id="contact">` with the Global Constraints form.
- `filter.js`: on load and `hashchange`, if `location.hash` is `#cinematography` or `#gaming`, hide reel items whose `data-section` differs (`hidden` attribute), mark the matching topbar link `aria-current="true"`, and scroll the reel into view; any other hash shows all. Clicking the active filter link clears it with `history.replaceState(null, "", "/")` and shows all.

- [ ] **Step 1: Write the failing checks**

`check_home(site, preview)`: `/index.html` has `<h1` containing `Ryan Saunders`, two `class="crawl"` lines, `id="contact"`, the Formspree action, `name="email"`, `name="message"`, the LinkedIn link, `/assets/js/filter.js` with `defer`, and does not contain `youtube` (case-insensitive). `ALLOWED` gains `index.html` and `assets/js/`. Production: zero `reel-item`. Preview: three `reel-item`s in order `draft-robot-video`, `draft-space-shorts`, `draft-bridge-kit`, each with `data-section` matching its piece and an `<a>` to its URL.

- [ ] **Step 2: Run to verify failure**

Run: `bash scripts/build.sh`. Expected: FAIL in `check_home`.

- [ ] **Step 3: Implement layout, opening, reel, contact, `filter.js`**

Opening CSS: lines and name start `opacity: 0` and fade (1.6s, second line 1.4s delay, name 2.2s at 2.8s delay, as the mockup); `.opened` and `prefers-reduced-motion` set them visible with no animation.

- [ ] **Step 4: Run checks**

Run: `bash scripts/build.sh`. Expected: PASS.

- [ ] **Step 5: Browser checks (preview build on 4002)**

- Load `/`: the opening plays. Reload: it is already settled.
- Load `/#gaming` in a fresh tab: only `draft-bridge-kit` shows and `gaming` is red. Click `gaming`: all three show and the URL is `/`.
- Load `/#contact`: all three show.
- JS disabled (DevTools): all three show, nav links still go to `/#…`.
- At 375px: no horizontal scroll; name fits.
- Reduced motion emulated: no fade.

- [ ] **Step 6: Commit**

```bash
git add index.html _layouts/home.html _includes/opening-head.html assets/js/filter.js assets/css/site.css _config.yml _config.dev.yml scripts/check_site.py
git commit -m "feat(home): title card reel with opening, filter and contact [RYAN-26]"
```

---

### Task 6: Article includes and compare wipe

**Files:**
- Create: `_includes/figure.html`, `_includes/compare.html`, `assets/js/wipe.js`
- Modify: `_pieces/draft-bridge-kit.md` (body with one `width="column"` figure, one `width="full"` figure, one compare `before="bridge-traced.jpg" after="bridge-realtime.png"`), `_layouts/piece.html` (load `wipe.js` when the page has a compare), `assets/css/site.css`, `scripts/check_site.py`

**Interfaces:**
- Consumes: `img.html`. Include params as the spec: `figure.html src alt width caption`, `compare.html before after alt`. `src`/`before`/`after` accept a filename; the include strips the extension to get the image-data key.
- Produces: `<figure class="fig fig--column|fig--full">` with optional `<figcaption>`. Compare: `<div class="wipe" tabindex="0" role="slider" aria-label="<alt>" aria-valuemin="0" aria-valuemax="100" aria-valuenow="50" style="--wipe:50%">` holding the before image and `<div class="wipe-after">` (black background, `clip-path: inset(0 0 0 var(--wipe))`) with the after image, plus `<span class="wipe-seam">`. `wipe.js`: pointer drag sets `--wipe` and `aria-valuenow`; on focus, Left/Right move 5%, Home/End go to 0/100.

- [ ] **Step 1: Write the failing checks**

`check_article(site, preview)` (preview only): `/draft-bridge-kit/` has one `fig--column`, one `fig--full`, one `figcaption`, one `class="wipe"` with `role="slider"`, `aria-valuenow="50"`, two images inside it, and loads `/assets/js/wipe.js`; `/draft-space-shorts/` does not load `wipe.js`.

- [ ] **Step 2: Run to verify failure**

Run: `bash scripts/build.sh`. Expected: FAIL in `check_article`.

- [ ] **Step 3: Implement includes, CSS, `wipe.js`**

Column figures at the ~60ch text width; full figures break out to max 1600px.

- [ ] **Step 4: Run checks**

Run: `bash scripts/build.sh`. Expected: PASS.

- [ ] **Step 5: Browser checks**

On `/draft-bridge-kit/`: drag moves the seam; Tab to the wipe, Right arrow ×2 sets `aria-valuenow` to 60; the realtime half shows black, not the traced image, where its PNG was transparent; JS off shows a 50/50 split.

- [ ] **Step 6: Commit**

```bash
git add _includes/figure.html _includes/compare.html assets/js/wipe.js _pieces/draft-bridge-kit.md _layouts/piece.html assets/css/site.css scripts/check_site.py
git commit -m "feat(article): figures and keyboard compare wipe [RYAN-26]"
```

---

### Task 7: Photo shoot grid and lightbox

**Files:**
- Create: `_includes/shoot-grid.html`, `assets/js/lightbox.js`
- Modify: `_pieces/draft-space-shorts.md` (`images:` in order: `spread` bridge-traced, `wide` shorts-0036, `tall` shorts-noir, `pair` bridge-realtime, `pair` shorts-0036; one caption), `_layouts/piece.html` (shoot branch renders the grid after `content`), `assets/css/site.css`, `scripts/check_site.py`

**Interfaces:**
- Consumes: `img.html`, `page.images`.
- Produces: `<ul class="shoot">` of `<li class="shot shot--<shape>"><a href="<largest jpg>" data-lightbox>…img…</a><p class="cap">…</p></li>`; one `<dialog class="lightbox">` per page. Grid: 6 columns; `spread` spans 6, `wide` 4, `tall` 2, `pair` 3; aspect ratios per Global Constraints with `object-fit: cover`; one column below 720px. `lightbox.js`: click or Enter on a `[data-lightbox]` link opens the dialog with that image at native ratio (`object-fit: contain`); Left/Right and horizontal swipe (>40px) move with wraparound; Esc, a click, or the close button closes and returns focus to the opening link.

- [ ] **Step 1: Write the failing checks**

`check_shoot(site, preview)` (preview only): `/draft-space-shorts/` has `shot--spread` ×1, `shot--wide` ×1, `shot--tall` ×1, `shot--pair` ×2, five `data-lightbox` links each to an existing `-*.jpg`, one `<dialog class="lightbox"`, one `class="cap"`, and loads `/assets/js/lightbox.js`.

- [ ] **Step 2: Run to verify failure**

Run: `bash scripts/build.sh`. Expected: FAIL in `check_shoot`.

- [ ] **Step 3: Implement grid, CSS, `lightbox.js`**

- [ ] **Step 4: Run checks**

Run: `bash scripts/build.sh`. Expected: PASS.

- [ ] **Step 5: Browser checks**

At 1440px the `wide` and `tall` bottoms line up and pairs sit two-up; at 375px all stack. Tab to the second image, Enter opens it; Right moves to the third; Esc closes and focus is back on the second link. Temporarily cut `images:` to one entry: arrows do nothing, no console error; restore.

- [ ] **Step 6: Commit**

```bash
git add _includes/shoot-grid.html assets/js/lightbox.js _pieces/draft-space-shorts.md _layouts/piece.html assets/css/site.css scripts/check_site.py
git commit -m "feat(shoot): magazine grid and keyboard lightbox [RYAN-26]"
```

---

### Task 8: Video facade

**Files:**
- Create: `assets/js/video.js`
- Modify: `_includes/hero.html` (video branch when `page.youtube`), `_layouts/piece.html` (load `video.js` when `page.youtube`), `_pieces/draft-robot-video.md` (credit `music: <track> by <artist>, licensed through Lickd`), `assets/css/site.css`, `scripts/check_site.py`

**Interfaces:**
- Produces: `<a class="facade" href="https://www.youtube.com/watch?v=<id>" data-youtube="<id>">` wrapping the poster `img.html` (priority) and a play glyph. `video.js`: on click, `preventDefault`, replace the link with `<iframe src="https://www.youtube-nocookie.com/embed/<id>?autoplay=1" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen title="<page title>">` in the same 2.39:1 box.

- [ ] **Step 1: Write the failing checks**

`check_video(site, preview)` (preview only): `/draft-robot-video/` has one `class="facade"` with `data-youtube="PLACEHOLDER01"`, no `<iframe`, no `youtube-nocookie.com` anywhere in the HTML, loads `/assets/js/video.js`, and its `.credit` contains `Lickd`. `/` (both builds) still contains no `youtube`.

- [ ] **Step 2: Run to verify failure**

Run: `bash scripts/build.sh`. Expected: FAIL in `check_video`.

- [ ] **Step 3: Implement facade and `video.js`**

- [ ] **Step 4: Run checks**

Run: `bash scripts/build.sh`. Expected: PASS.

- [ ] **Step 5: Browser checks**

Network panel on `/draft-robot-video/`: no request to any YouTube host before clicking. Click: an iframe with `youtube-nocookie.com/embed/PLACEHOLDER01?autoplay=1` replaces the poster. JS off: the poster links to the watch page.

- [ ] **Step 6: Commit**

```bash
git add assets/js/video.js _includes/hero.html _layouts/piece.html _pieces/draft-robot-video.md assets/css/site.css scripts/check_site.py
git commit -m "feat(video): click-to-load YouTube facade [RYAN-26]"
```

---

### Task 9: Remove the old site, final pass, authoring notes

**Files:**
- Delete: `about/`, `edassists/`, `lcars/`, `neon-arcade/`, `nexus/`, `shoproute/`, `sonny/`, `styles.css`, `images/nexus/`, `images/sonny/`
- Create: `docs/adding-a-piece.md`
- Modify: `_config.yml`, `_config.dev.yml` (exclude only `docs`, `scripts`, `Gemfile`, `Gemfile.lock`, `vendor`, and `assets/drafts` in prod), `scripts/check_site.py` (`ALLOWED` loses `styles.css`)

- [ ] **Step 1: Write the failing checks**

`check_removed(site, preview)`: none of `about/`, `edassists/`, `lcars/`, `neon-arcade/`, `nexus/`, `shoproute/`, `sonny/`, `styles.css`, `images/nexus/`, `images/sonny/` exist in the build; and `check_configs` now asserts the final exclude lists above. Before deleting, grep the remaining pages for links into the doomed paths: `grep -rn 'href="/\(about\|nexus\|lcars\|edassists\|sonny\|shoproute\|neon-arcade\)' --include=*.html .`. Expected: none outside the doomed folders.

- [ ] **Step 2: Run to verify failure**

Run: `bash scripts/build.sh`. Expected: FAIL in `check_configs` (old excludes still listed).

- [ ] **Step 3: Delete, update configs and allowlist**

- [ ] **Step 4: Run checks**

Run: `bash scripts/build.sh`. Expected: PASS for both builds.

- [ ] **Step 5: Write `docs/adding-a-piece.md`**

Ryan's steps: run `scripts/images.sh <renders-folder> <slug>`, copy a placeholder piece to `_pieces/<slug>.md`, set the front matter (list every key and its allowed values), drop `assets: drafts` and `published: false`, run `bash scripts/build.sh`, preview with `bundle exec jekyll serve --unpublished --config _config.yml,_config.dev.yml`.

- [ ] **Step 6: Full manual pass**

On the preview build at 375, 820 and 1440px: opening (and reduced motion), filter and hash links, the article with the wipe, the shoot with the lightbox, the video facade, `/kitchensynk/` and `/integenius/contact/`. Save before/after screenshots of `/` and `/kitchensynk/` (`before` from the live site, `after` from the preview) for the PR.

- [ ] **Step 7: Commit**

```bash
git add -A
git commit -m "chore(site): remove old portfolio pages and add authoring notes [RYAN-26]"
```

Then stop: report to Ryan, and push and open the PR only with his OK. The PR merges after Ryan adds a real piece and the copy (spec, Launch content).
