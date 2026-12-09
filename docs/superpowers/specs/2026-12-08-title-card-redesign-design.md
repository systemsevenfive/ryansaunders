# Title Card Redesign: Design Spec

**Date:** 2026-12-08
**Status:** Approved by Ryan in chat, 2026-12-08 (RYAN-26)
**Supersedes:** 2026-07-05 Plaintext redesign (whole site: purpose, structure, visual layer)
**Reference mockup:** `.superpowers/brainstorm/redesign-80s/c-title-card.html` (gitignored, local only). Its palette, type, and opening sequence are normative. Its copy and numbers are placeholders.

## Intent

ryansaunders.ca stops being a light portfolio of shipped apps and becomes the home for Ryan's after-hours work:

- **Virtual cinematography:** studies and experiments in Lucid Studio (Ryan's own renderer), path-traced vs realtime comparisons, lens and lighting work, rendered films such as a dancing-robot piece set to Lickd-licensed music.
- **Mac/iOS gaming:** studies and experiments from games in progress (e.g. Loxodrome).

LinkedIn and the resume cover job hunting. This site is for showing the work itself. Visitors are few and arrive by direct link; there are almost no inbound links to the current site.

The look is Blade Runner's opening title sequence: pure black, red opening text, widely tracked credit typography, letterboxed widescreen frames. The renders carry all the colour; the page stays almost monochrome.

## Goals

- A homepage "reel" of widescreen hero frames, newest first, each opening a page for that piece.
- Two page templates, **article** and **photo shoot**, that make a new piece quick to publish.
- Adding a piece = one folder with one Markdown file and its images. The reel, filters, and pages build themselves.
- Fast and light: static, no framework, tiny JS, properly sized images. The site is partly a graphics-performance showcase and should not be slow.
- Responsive down to phone width, keyboard accessible, reduced motion respected.

## Non-goals

- No blog cadence, tags, RSS, comments, analytics, or search.
- No light mode. The cinema is dark.
- No self-hosted video. Video is YouTube only.
- No CMS or admin UI.

## Anti-goals (failure even if it works)

- Looks like a generated page: rounded card grids, gradient washes, tracked-caps eyebrow labels above every heading, middle-dot meta strings, mono data labels, `→` on links. Credit-style tracked caps are used only for piece titles and the name.
- Synthwave clichés: neon grids, sunset gradients, chrome text, glow effects.
- Copy that pitches or claims expertise. Voice is dry and specific (see the site-direction memory). **Ryan writes all final copy.** The builder uses placeholder copy and does not polish it.
- Anything that breaks the app support URLs (below).

## Constraints

- **Hosting:** GitHub Pages from `main`, custom domain via `CNAME` (keep the file).
- **App support URLs must resolve.** App Store listings link to these and App Review checks the privacy URL. RYAN-25 (merged 2026-12-08, `4176e7f`) brought them back live: the site serves only these pages, via `_config.yml` excludes, and `scripts/check_support.py` guards them. All of these paths must keep returning their current content through and after the redesign:
  - `/integenius/`, `/integenius/privacy/`, `/integenius/contact/`
  - `/privacy/integenius/` (the path Integenius's listing actually uses; a copy of `/integenius/privacy/`, added by RYAN-25)
  - `/kitchensynk/`, `/kitchensynk/privacy/`, `/kitchensynk/contact/`
  - `/solitairezero/`, `/solitairezero/privacy/`, `/solitairezero/contact/`
- **Cardinal** will ship eventually, so `/cardinal/` stays as an unlinked support folder, restyled like the others. Today it has only `index.html`; its privacy and contact pages are RYAN-21, built after this redesign in the support style. Ed Assists won't ship, so `/edassists/` is deleted.
- The redesign ships as one PR; `main` is untouched until merge.
- `sandbox/api/*.json` stays exactly where it is (unknown external consumer). Not linked.
- **Existing Jekyll config:** GitHub Pages runs Jekyll 3.x over the repo (no `.nojekyll`). RYAN-25's `_config.yml` excludes everything but the support pages. The redesign rewrites it: keep excluding `docs/`, `scripts/`, `Gemfile*`, and any image source folders (dotfiles like `.superpowers/` are skipped by Jekyll already), and drop the exclusions for the homepage and `cardinal/` once those are rebuilt. Jekyll 3.x matches excludes as a raw string prefix, so an entry like `about` also hides `about-anything`.
- Lickd licences are per platform. Licensed music plays only via YouTube embeds, never re-hosted.

## Approaches considered

### Visual direction

Three Blade Runner-derived directions were mocked up with Ryan's real renders:

| | Direction | Trade-off |
|---|---|---|
| A | **Esper**: blue-grey CRT grid, amber crosshairs, live coordinate readout | Most technical; the chrome competes with the renders |
| B | **Blinds**: warm umber, venetian-blind light, wide display + serif | Most atmospheric; editorial feel, warmer than the work |
| **C** | **Title card**: pure black, red opening lines, centred credit-style reel | Quietest chrome, most cinematic; renders carry everything |

**Picked: C** (Ryan). One piece carried over from A: the drag-to-compare wipe, restyled (below).

### Build

| | Approach | Trade-off |
|---|---|---|
| A | Hand-written HTML per page (today's method) | No tooling; reel, nav, footer maintained by hand and drift |
| **B** | **Jekyll** (GitHub Pages native) + small `sips` image script | Markdown authoring, reel builds itself; needs Homebrew Ruby for local preview; GitHub's builder can't resize images, hence the script |
| C | Custom Python generator, output committed | One command, no Ruby; Ryan owns a generator |

**Picked: B** (Ryan).

## Design

### Tokens

| Token | Value | Use |
|---|---|---|
| `--black` | `#000` | Page background. True black, not tinted. |
| `--screen` | `#0f0f10` | Empty or loading frame fill |
| `--silver` | `#d8d4cc` | Body text, titles |
| `--ash` | `#8a857d` | Credit lines, nav, captions, footer |
| `--crawl` | `#d23a2a` | Opening lines, active nav filter, link hover. Nowhere else. |

Spacing and type sizes are expressed as CSS custom properties too (no magic numbers scattered through the stylesheet). Exact scale is the builder's call, starting from the mockup's values.

### Type

- One family: **Jost**, self-hosted woff2 (SIL OFL), weights 300 and 400 (plus 500 if needed). No Google Fonts requests.
- Name and piece titles: uppercase, tracked (mockup: name `0.42em`, titles `0.32em`), with matching `padding-left` so tracked text centres optically.
- Credit lines: sentence case, `0.12em` tracking, `--ash`.
- Body: sentence case, 18px / 1.65, max ~60ch in articles.

### Motion

- **The opening sequence is the only automatic animation.** The two red lines fade in, then the name. It plays once per browser session (`sessionStorage`). Later visits in the session, and `prefers-reduced-motion`, show it settled.
- No scroll-triggered reveals, no hover transitions beyond colour.

### Site structure

```
/                      reel (homepage)
/<slug>/               one page per piece (article or shoot)
/integenius/…          unchanged URLs, restyled (see App support pages)
/kitchensynk/…
/solitairezero/…
/cardinal/             unchanged URL, restyled; privacy/contact come with RYAN-21
/sandbox/api/*.json    untouched
```

**Deleted:** `about/`, `edassists/`, `lcars/`, `neon-arcade/`, `nexus/`, `sonny/`, `shoproute/`, root `styles.css`, and any `images/*` not used by the app pages. No redirects (almost no inbound links).

### Homepage (reel)

```
            cinematography   gaming   linkedin   contact
  ─────────────────────────────────────────────────────
              (black)   red opening line one
                        red opening line two
               R Y A N   S A U N D E R S
  ─────────────────────────────────────────────────────
  ████████████████ 2.39:1 hero frame █████████████████
                   P I E C E   T I T L E
              credit line (tools, ms, licence)
  ─────────────────────────────────────────────────────
  ████████████████ next piece ███████████████████████
                         ...
  ─────────────────────────────────────────────────────
                        contact
        [your email] [message] [send]   (Formspree)
                        linkedin
```

- **Top bar:** fixed, centred, fades to black at the bottom edge (as in the mockup). Items: `cinematography`, `gaming`, `linkedin` (external), `contact` (anchor).
- **Opening:** full viewport height, centred. Two red lines plus the name as `h1`. Placeholder copy; Ryan writes it.
- **Reel items:** newest first by `date`. Each is a full-width 2.39:1 frame (max 1600px wide, centred) with the title and credit line centred below. The whole item links to the piece page. No per-item section label, no date.
- **Filter:** `cinematography` and `gaming` filter the reel in place. The active filter turns `--crawl` red; clicking it again clears the filter. State lives in the URL hash (`/#gaming`) so it can be linked. Without JS, all items show and the links fall back to anchors. Small vanilla JS.
- **Contact:** at the bottom of the homepage, `id="contact"`. Keep the existing Formspree endpoint (`https://formspree.io/f/mvgyazvd`) and fields (email, message), restyled. Inputs: `--screen` fill, 1px `--ash` bottom border only, no radius. Button: text `send`, tracked caps.
- **Footer:** the LinkedIn link only. No app links.

### Piece page: shared frame

Every piece page opens the same way:

1. The top bar (same as the homepage, with `cinematography` and `gaming` linking to `/#cinematography` and `/#gaming`).
2. **Hero:** full-width 2.39:1. Either an image, or the video facade (below).
3. **Title block:** centred title (tracked caps), credit line, date in `--ash` (e.g. `December 2026`).
4. The body (depends on `kind`).
5. A quiet "back to the reel" link and the footer.

No opening sequence on piece pages.

### Template: article

Used for game write-ups (Loxodrome), video pieces (the dancing robot), and most things.

- Centred text column, max ~60ch.
- Inline images via an include. Each image chooses `width: column` (column width) or `width: full` (breaks out to max 1600px), with an optional caption in `--ash` below.
- Optional **compare wipe** include for before/after pairs (e.g. path traced vs realtime): two stacked images, the second clipped at a draggable position. 1px `--silver` seam, no handles or readouts. Pointer drag and keyboard (left/right arrows on the focused frame) both move it. The `after` layer has a black background so transparent PNGs don't show the layer beneath.
- For video pieces the Lickd music credit goes in the credit line (e.g. `music: <track> by <artist>, licensed through Lickd`).

### Template: photo shoot

Used for Lucid asset shoots: mostly images, a short intro paragraph at most.

- A magazine grid driven by front matter. Each image declares a `shape`:
  - `spread`: full width, 2.39:1
  - `wide`: two-thirds width, 4:3, paired with a `tall` beside it
  - `tall`: one-third width, 2:3
  - (Builder-check call: `wide` is 4:3, not 16:9, so the pair's heights match exactly: 2/3 × 3/4 = 1/3 × 3/2. These are the ratios Ryan frames shoot images for.)
  - `pair`: half width, 16:9, two in a row
- On mobile (<720px) everything stacks single-column, keeping each shape's aspect ratio.
- Optional one-line caption per image, only when it says something (lens, light setup).
- **Lightbox:** clicking any image opens it full-screen on black in a `<dialog>`. Left/right arrows and swipe move between images; Esc or click closes. Images are shown at native aspect ratio (no crop) in the lightbox.

### Video facade

- The hero shows a local still (the `poster` image) with a minimal play glyph.
- On click, it is replaced by a `youtube-nocookie.com` iframe with autoplay. Nothing loads from YouTube before the click.
- The same poster is used for the reel frame, so YouTube never loads on the homepage.

### App support pages

- Same ten URLs plus `/cardinal/`, same content except the false claims RYAN-22 lists, which are removed (RYAN-22 is absorbed here):
  - `kitchensynk/index.html`: the Mac platform claim (`Universal app: iPhone, iPad, and Mac` and the platform icons), the `Apple Intelligence` pill and list item, and the `v2 · spring 2026` line and V2 paragraph. Platforms are stated as the Kitchen Synk Xcode project supports them.
  - `cardinal/index.html`: "drop a pin where you met… searchable by location" (Cardinal has no coordinate field). Its `Foundation Models` pill stays; RYAN-21 confirms Cardinal uses them.
  - Privacy policy text is legal copy and is not edited here.
- Restyled with a minimal `support` layout using the new tokens and Jost. No top-bar filters, just the name linking home.
- The Formspree forms on `*/contact/` pages keep their current endpoints and fields.
- Not linked from anywhere on the new site.

## Content model (Jekyll)

- Collection `pieces`, `output: true`, permalink `/:name/`. Each piece is one Markdown file plus an image folder (planning correction: Jekyll 3.x gives a collection's `folder/index.md` the URL `/folder/index/` and scatters a collection's static files, so the images live outside the collection):

```
_pieces/loxodrome-first-light.md          → /loxodrome-first-light/
assets/pieces/loxodrome-first-light/      hero-960.jpg, hero-1600.jpg, hero-2400.jpg, …
_data/images/loxodrome-first-light.yml    widths and pixel size per image, written by scripts/images.sh
```

- Placeholder pieces keep their images in `assets/drafts/<slug>/` (front matter `assets: drafts`), which the production build excludes. A dev config (`_config.dev.yml`) publishes them for local preview.

- Front matter:

```yaml
title: Loxodrome, first light       # required
kind: article                        # article | shoot
section: gaming                      # cinematography | gaming
date: 2026-12-08                     # sort key, shown on the piece page
credit: Metal, 4.2 ms a frame        # one line under the title
hero: hero.jpg                       # base name; sizes resolved by convention
hero_alt: Ship cresting a dune at dusk   # required
youtube: VIDEO_ID                    # optional; makes the hero a video facade, hero becomes the poster
images:                              # shoot only, in display order
  - src: close-01.jpg
    alt: …
    shape: spread
    caption: 85mm anamorphic, one practical light
```

- Article bodies are Markdown with includes: `{% include figure.html src="x.jpg" alt="…" width="full" caption="…" %}` and `{% include compare.html before="a.jpg" after="b.png" alt="…" %}`.
- A piece with no `hero_alt` (or shoot image with no `alt`) should be caught by the build check (see Verification).

## Images

- `scripts/images.sh <source-dir> <slug> [--drafts]` uses macOS `sips` to write each source image at 960, 1600, and 2400px wide, JPEG quality 82, named `<base>-<width>.jpg`, into `assets/pieces/<slug>/` (or `assets/drafts/<slug>/`). Smaller sources aren't upscaled. It also writes `_data/images/<slug>.yml` with each image's available widths and full pixel size, which the templates use for `srcset`, `width` and `height`.
- PNGs with transparency are first flattened onto black by a small Swift script (`scripts/flatten.swift`, CoreGraphics), since `sips` turns alpha white.
- Templates emit `srcset`/`sizes` from that convention. The first hero gets `fetchpriority="high"`; everything else is `loading="lazy"` with explicit `width`/`height` to prevent layout shift.
- Full-resolution originals do not go in the repo.

## Tooling

- `Gemfile` pinned to the `github-pages` gem so local builds match GitHub's.
- Local preview: Homebrew Ruby (the system Ruby 2.6 is too old), then `bundle exec jekyll serve`.
- No Node, no GitHub Actions; GitHub Pages builds Jekyll natively on push.

## Launch content

- The first goal is the structure. Real pieces come from Ryan shortly after.
- Build and test against **placeholder pieces** made from renders already on disk. The placeholders carry `published: false`, so they never go live. Local preview shows them with `bundle exec jekyll serve --unpublished`.
  - **Article (with compare wipe):** bridge kit, path traced (`.superpowers/brainstorm/redesign-80s/img/bridge-traced.jpg`) vs RealityKit realtime (`bridge-realtime.png`, which has transparency). Section: gaming.
  - **Shoot:** Space Shorts stills (`shorts-0036.jpg`, `shorts-noir.jpg`) plus the two bridge-kit frames, enough to exercise every `shape`. Section: cinematography.
  - **Video article:** a placeholder YouTube ID and the bridge-kit still as the poster, to exercise the facade. Section: cinematography.
- **Empty reel:** with no published pieces, the homepage shows the opening, contact, and footer, and nothing breaks.
- **Merge gate (revised by Ryan, 2026-12-08):** the structure ships before any real piece, with the placeholder opening lines and an empty reel. Ryan writes the copy and adds pieces himself afterwards, following `docs/editing-the-site.md`.

## Verification

- `bundle exec jekyll build` completes with no warnings.
- Extend RYAN-25's `scripts/check_support.py` (or replace it with a check over the built `_site/`, now that a local Jekyll build exists) so it asserts:
  - all ten app support URLs and `/cardinal/` are published and contain their key text (the app name, and "privacy" / the Formspree action on the relevant pages)
  - `sandbox/api/*.json` and `CNAME` are still published
  - nothing outside an explicit allowlist is published (no `docs/`, `scripts/`, deleted pages, or unpublished placeholder pieces)
  - no internal link on any published page is broken
  - every `<img>` has a non-empty `alt`
- Manual pass in the browser at ~375px, ~820px, and ~1440px: opening sequence (and reduced motion), reel filter and hash links, an article with a compare wipe, a shoot with the lightbox, the video facade, and one support page.

## Left to the builder

- Exact type scale and spacing values (start from the mockup).
- The include and layout file structure.
- Filter and lightbox implementation details, within "small vanilla JS, works without JS where noted".
- Exact grid CSS for the shoot shapes.
