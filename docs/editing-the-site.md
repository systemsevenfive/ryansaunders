# Editing ryansaunders.ca

Everything you write is a plain text file. Edit in VS Code, preview locally, check, then publish.

## The everyday loop

1. Open the repo folder (`~/Dev/Websites/ryansaunders`) in VS Code.
2. The preview starts by itself when you open the folder (the first time, VS Code asks whether to allow automatic tasks: choose Allow). If it isn't running, press Cmd-Shift-B. When the terminal shows `Server address: http://127.0.0.1:4000/`, Cmd-click that link; it opens inside VS Code beside your file. It reloads each time you save, and it shows drafts. VS Code's own Markdown preview (Cmd-Shift-V) only shows plain text, not the site.
3. Edit, save, look.
4. Before publishing, run the check: Cmd-Shift-P, **Tasks: Run Task**, **Check before publishing** (or `bash scripts/build.sh` in the terminal). Publish only when both lines say `PASS`.
5. Publish: commit, push, and merge to `main` (see the last section). GitHub rebuilds the live site within a minute or two.

## If you know plain HTML

The HTML you know is all still here; it's just split into reusable pieces that Jekyll stitches together into ordinary pages.

| Plain HTML habit | Here |
|---|---|
| `index.html` is the homepage | `index.html` only says `layout: home`. The homepage's actual HTML is `_layouts/home.html`. |
| Every page repeats `<head>`, nav and footer | Written once in `_layouts/base.html` and `_includes/topbar.html`; every page wraps itself in them. |
| Copy a page to make a new one | Write a short `.md` file; the `piece` layout (`_layouts/piece.html`) turns it into the full page. |
| `{{ ... }}` and `{% ... %}` | Template slots: "put the page title here", "repeat this for every piece". They become plain HTML when the site is built. |
| Open the file to see the page | The built pages are plain HTML in `_site_serve/` (preview) and `_site/` (live). Look, but don't edit there; they're regenerated. |

## Where things live

| To change | Edit |
|---|---|
| The two red opening lines | `_layouts/home.html`, the two `<p class="crawl">` lines |
| A piece | `_pieces/<slug>.md` |
| Nav, footer, LinkedIn link | `_includes/topbar.html`, `_layouts/base.html` |
| Colours, type, spacing | the variables at the top of `assets/css/site.css` |
| App support pages | `integenius/`, `kitchensynk/`, `solitairezero/`, `cardinal/` (edit the text under the `---` block; leave the URLs alone, the App Store links to them). Integenius's privacy text is in `_includes/privacy-integenius.html`, shared by two URLs. |

`docs/` (this file), `README.md`, `CLAUDE.md` and `scripts/` are never published.

## Adding a piece

Each piece is one Markdown file in `_pieces/` plus a folder of resized images. The reel, the filters and the piece page build themselves.

### 1. Make the images

Put the renders for the piece in a folder (anywhere; originals don't go in the repo), then:

```bash
bash scripts/images.sh ~/path/to/renders loxodrome-first-light
```

- The second argument is the slug. It becomes the URL: `/loxodrome-first-light/`. It can't be `integenius`, `kitchensynk`, `solitairezero`, `privacy`, `cardinal`, `assets`, `images` or `sandbox` (the build check refuses them).
- Each `.jpg`, `.jpeg` or `.png` becomes 960, 1600 and 2400px JPEGs in `assets/pieces/<slug>/` (never upscaled). Transparent PNGs are flattened onto black.
- It also writes `_data/images/<slug>.yml`, which the pages read for sizes. Re-run it whenever the renders change.
- Image file names may only use letters, digits, `-` and `_` (Blender's `0001.png` is fine; `shot 1.png` is not).
- Refer to images by their original file name (`hero.png`); the extension is ignored.

### 2. Write the page

Copy one of the `_pieces/draft-*.md` examples to `_pieces/<slug>.md` (the file name must match the slug, lowercase with dashes) and edit the block between the `---` lines. Delete `published: false` and `assets: drafts`. Leave the three `draft-*` files themselves alone: the build check uses them as examples.

To keep a piece private while you work on it, keep `published: false` and `assets: drafts`, and make its images with `bash scripts/images.sh <renders> <slug> --drafts`. Remove all three when it's ready, and re-run `images.sh` without `--drafts`.

| Key | Required | Values |
|---|---|---|
| `title` | yes | shown on the reel and the page |
| `kind` | yes | `article` or `shoot` |
| `section` | yes | `cinematography` or `gaming` (drives the filter) |
| `date` | yes | `YYYY-MM-DD`; the reel is newest first; a future date still publishes |
| `credit` | no | one line under the title: tools, ms a frame, or `music: <track> by <artist>, licensed through Lickd` |
| `hero` | yes | image file name; 2.39:1 crop on the reel and the page |
| `hero_alt` | yes | describes the hero image |
| `youtube` | no | a YouTube video ID; the hero becomes a play button that loads the video on click |
| `images` | shoots | list of `src`, `alt`, `shape` (`spread`, `wide`, `tall`, `pair`) and optional `caption` |
| `published` | no | `false` keeps a piece off the live site but visible in the preview |

Shoot shapes: `spread` is full width at 2.39:1; `wide` (4:3, two thirds) sits beside a `tall` (2:3, one third); `pair` is 16:9, two to a row. Frame renders for those ratios.

Below the `---` block, write Markdown. In an article you can also drop in:

```liquid
{% include figure.html src="close-01.png" alt="…" width="column" caption="…" %}
{% include figure.html src="wide-01.png" alt="…" width="full" %}
{% include compare.html before="traced.png" after="realtime.png" alt="…" %}
```

VS Code's own Markdown preview won't render these; use `scripts/serve.sh`.

## What `build.sh` checks

It builds the live site and the preview, then fails on: any build warning, a broken link or image, missing alt text, a missing or invalid front-matter key, a draft about to go public, a reserved slug, or anything that would change the App Store support pages' URLs.

## Publishing

The site deploys from `main`. Anything merged to `main` is live a minute or two later.

```bash
git switch main && git pull
git switch -c content/<what-you-changed>
git add -A
git commit -m "docs(content): <what you changed>"
git push -u origin HEAD
gh pr create --fill
```

Then merge the pull request on GitHub (or `gh pr merge --squash`).

## First-time setup on a new Mac

```bash
brew install ruby
export PATH="/opt/homebrew/opt/ruby/bin:$PATH"
bundle config set --local path vendor/bundle
bundle install
```
