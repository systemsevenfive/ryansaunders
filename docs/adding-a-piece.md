# Adding a piece

Each piece is one Markdown file in `_pieces/` plus a folder of resized images. The reel, the filters and the piece page build themselves.

## 1. Make the images

Put the renders for the piece in a folder (anywhere; originals don't go in the repo), then:

```bash
bash scripts/images.sh ~/path/to/renders loxodrome-first-light
```

- The second argument is the slug. It becomes the URL: `/loxodrome-first-light/`. It can't be `integenius`, `kitchensynk`, `solitairezero`, `privacy`, `cardinal`, `assets`, `images` or `sandbox` (the build check refuses them).
- Each `.jpg`, `.jpeg` or `.png` becomes 960, 1600 and 2400px JPEGs in `assets/pieces/<slug>/` (never upscaled). Transparent PNGs are flattened onto black.
- It also writes `_data/images/<slug>.yml`, which the pages read for sizes. Re-run it whenever the renders change.
- Image file names may only use letters, digits, `-` and `_` (Blender's `0001.png` is fine; `shot 1.png` is not).
- Refer to images by their original file name (`hero.png`); the extension is ignored.

## 2. Write the page

Copy a draft from `_pieces/` to `_pieces/<slug>.md` and edit the front matter. Delete `published: false` and `assets: drafts`.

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

Shoot shapes: `spread` is full width at 2.39:1; `wide` (4:3, two thirds) sits beside a `tall` (2:3, one third); `pair` is 16:9, two to a row. Frame renders for those ratios.

In an article body, Markdown plus:

```liquid
{% include figure.html src="close-01.png" alt="…" width="column" caption="…" %}
{% include figure.html src="wide-01.png" alt="…" width="full" %}
{% include compare.html before="traced.png" after="realtime.png" alt="…" %}
```

## 3. Check and preview

```bash
bash scripts/build.sh
bundle exec jekyll serve --unpublished --config _config.yml,_config.dev.yml
```

`build.sh` builds the live site and the preview, then fails on any warning, broken link, missing alt text, or anything published that shouldn't be. The serve command shows drafts at http://127.0.0.1:4000/.

Both need Homebrew Ruby on the path: `export PATH="/opt/homebrew/opt/ruby/bin:$PATH"`. The serve command also needs `RUBYOPT="-r$PWD/scripts/ruby4_shim.rb"` (build.sh sets it for you).
