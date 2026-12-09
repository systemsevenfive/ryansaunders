#!/usr/bin/env python3
import argparse
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

SUPPORT_PAGES = {
    "/integenius/": ["Integenius"],
    "/integenius/privacy/": ["Integenius", "privacy"],
    "/integenius/contact/": ["Integenius", "formspree.io/f/"],
    "/privacy/integenius/": ["Integenius", "privacy"],
    "/kitchensynk/": ["Kitchen Synk"],
    "/kitchensynk/privacy/": ["Kitchen Synk", "privacy"],
    "/kitchensynk/contact/": ["Kitchen Synk", "formspree.io/f/"],
    "/solitairezero/": ["Solitaire Zero"],
    "/solitairezero/privacy/": ["Solitaire Zero", "privacy"],
    "/solitairezero/contact/": ["Solitaire Zero", "formspree.io/f/"],
    "/cardinal/": ["Cardinal"],
}

ALLOWED = [
    "CNAME",
    "index.html",
    "assets/js/",
    "integenius/",
    "kitchensynk/",
    "solitairezero/",
    "privacy/",
    "cardinal/",
    "sandbox/",
    "assets/css/",
    "assets/fonts/",
    "images/icons/",
    "images/integenius/",
    "images/kitchensynk/",
    "images/solitairezero/",
]
RESERVED_SLUGS = {"integenius", "kitchensynk", "solitairezero", "privacy", "cardinal", "assets", "images", "sandbox", "index"}
KINDS = {"article", "shoot"}
SECTIONS = {"cinematography", "gaming"}
SHAPES = {"spread", "wide", "tall", "pair"}
REQUIRED_KEYS = ["title", "kind", "section", "date", "hero", "hero_alt"]


def load_pieces():
    pieces = []
    for path in sorted((REPO / "_pieces").glob("*.md")):
        m = re.match(r"---\n(.*?)\n---", path.read_text(), re.S)
        block = m.group(1) if m else ""
        fm = {}
        for line in block.splitlines():
            kv = re.match(r"^([A-Za-z_]+):\s*(.*)$", line)
            if kv:
                fm[kv.group(1)] = kv.group(2).strip().strip("\"'")
        shapes = re.findall(r"^\s+shape:\s*(\S+)", block, re.M)
        pieces.append({"slug": path.stem, "fm": fm, "shapes": shapes, "dir": fm.get("assets") or "pieces"})
    return pieces


def included(pieces, preview):
    return [p for p in pieces if preview or p["fm"].get("published") != "false"]

MUST_PUBLISH = ["CNAME", "sandbox/api/genres.json", "sandbox/api/movie-library.json",
                "assets/fonts/jost-latin.woff2", "assets/fonts/OFL.txt"]


def resolve(site, url):
    path = url.split("#")[0].split("?")[0].lstrip("/")
    target = site / path
    if path == "" or target.is_dir():
        target = target / "index.html"
    return target


def html_files(site):
    return sorted(site.rglob("*.html"))


def read(site, url):
    target = resolve(site, url)
    return target.read_text(errors="replace") if target.is_file() else None


def allowed(rel, entries):
    return any(rel.startswith(e) if e.endswith("/") else rel == e for e in entries)


def check_support(site, preview):
    failures = []
    for url, needles in SUPPORT_PAGES.items():
        text = read(site, url)
        if text is None:
            failures.append(f"not published: {url}")
            continue
        for needle in needles:
            if needle.lower() not in text.lower():
                failures.append(f"{url} lacks {needle!r}")
    return failures


def check_allowlist(site, preview):
    pieces = load_pieces()
    entries = list(ALLOWED)
    for piece in included(pieces, preview):
        entries += [f"{piece['slug']}/", f"assets/{piece['dir']}/{piece['slug']}/"]
    hidden = {f"assets/pieces/{p['slug']}/": p["slug"] for p in pieces if p not in included(pieces, preview)}
    failures = []
    for f in sorted(site.rglob("*")):
        rel = f.relative_to(site).as_posix()
        if not f.is_file() or allowed(rel, entries):
            continue
        slug = next((s for prefix, s in hidden.items() if rel.startswith(prefix)), None)
        if slug:
            failures.append(f"/{rel}: {slug} is unpublished but its images would go live; "
                            f"use scripts/images.sh <renders> {slug} --drafts and set assets: drafts")
        else:
            failures.append(f"should stay down: /{rel}")
    return failures


def check_must_publish(site, preview):
    return [f"not published: /{rel}" for rel in MUST_PUBLISH if not (site / rel).is_file()]


def refs(text):
    out = re.findall(r'(?:href|src)="(/[^"]*)"', text)
    for srcset in re.findall(r'srcset="([^"]*)"', text):
        out += [c.strip().split(" ")[0] for c in srcset.split(",") if c.strip().startswith("/")]
    return out


def check_links(site, preview):
    failures = []
    for page in html_files(site):
        for ref in refs(page.read_text(errors="replace")):
            if ref.startswith("//"):
                continue
            if not resolve(site, ref).is_file():
                failures.append(f"broken link on /{page.relative_to(site).as_posix()}: {ref}")
    return failures


SUPPORT_DIRS = ("integenius/", "kitchensynk/", "solitairezero/", "privacy/", "cardinal/")


def check_alt(site, preview):
    failures = []
    for page in html_files(site):
        rel = page.relative_to(site).as_posix()
        # Support pages keep their legacy markup, where alt="" marks decorative layers.
        may_be_empty = rel.startswith(SUPPORT_DIRS)
        for tag in re.findall(r"<img\b[^>]*>", page.read_text(errors="replace")):
            m = re.search(r'\balt="([^"]*)"', tag)
            if not m or (not m.group(1).strip() and not may_be_empty):
                failures.append(f"img without alt on /{rel}: {tag[:80]}")
    return failures


def config_excludes(path):
    items, inside = [], False
    for line in path.read_text().splitlines():
        if re.match(r"^exclude:\s*$", line):
            inside = True
            continue
        if inside:
            m = re.match(r"^\s+-\s+(.+?)\s*$", line)
            if m:
                items.append(m.group(1))
            elif line.strip() and not line.startswith(" "):
                inside = False
    return items


DEV_EXCLUDES = ["docs", "scripts", "Gemfile", "Gemfile.lock", "vendor", "README.md", "CLAUDE.md",
                "_site", "_site_preview", "_site_serve", ".build"]
REMOVED = ["about", "edassists", "lcars", "neon-arcade", "nexus", "shoproute", "sonny", "styles.css", "images/nexus", "images/sonny"]


def check_configs(site, preview):
    failures = []
    if config_excludes(REPO / "_config.yml") != DEV_EXCLUDES + ["assets/drafts"]:
        failures.append(f"_config.yml exclude must be {DEV_EXCLUDES + ['assets/drafts']}")
    if config_excludes(REPO / "_config.dev.yml") != DEV_EXCLUDES:
        failures.append(f"_config.dev.yml exclude must be {DEV_EXCLUDES}")
    return failures


def check_removed(site, preview):
    return [f"old page still in the repo: {rel}" for rel in REMOVED if (REPO / rel).exists()]


def main_text(text):
    m = re.search(r"<main\b[^>]*>(.*?)</main>", text, re.S)
    body = m.group(1) if m else ""
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body)).strip()


def check_support_style(site, preview):
    failures = []
    for url in SUPPORT_PAGES:
        text = read(site, url)
        if text is None:
            continue
        if "/assets/css/site.css" not in text:
            failures.append(f"{url} does not use /assets/css/site.css")
        if "/styles.css" in text:
            failures.append(f"{url} still links /styles.css")
        if "fonts.googleapis.com" in text:
            failures.append(f"{url} requests Google Fonts")
    return failures


CLAIMS = {
    "/kitchensynk/": ["Apple Intelligence", "spring 2026", "iPhone, iPad, and Mac"],
    "/cardinal/": ["drop a pin", "searchable by location"],
}


def check_claims(site, preview):
    failures = []
    for url, phrases in CLAIMS.items():
        text = read(site, url) or ""
        for phrase in phrases:
            if phrase.lower() in text.lower():
                failures.append(f"{url} still claims {phrase!r}")
    return failures


def check_integenius_copy(site, preview):
    a, b = read(site, "/privacy/integenius/"), read(site, "/integenius/privacy/")
    if a is None or b is None or main_text(a) != main_text(b) or not main_text(a):
        return ["/privacy/integenius/ and /integenius/privacy/ policy text differ"]
    return []


def check_front_matter(site, preview):
    failures = []
    for piece in load_pieces():
        slug, fm = piece["slug"], piece["fm"]
        if slug in RESERVED_SLUGS:
            failures.append(f"_pieces/{slug}.md: slug {slug!r} would overwrite a reserved path")
        for key in REQUIRED_KEYS:
            if not fm.get(key):
                failures.append(f"_pieces/{slug}.md: missing {key}")
        if fm.get("kind") and fm["kind"] not in KINDS:
            failures.append(f"_pieces/{slug}.md: kind must be one of {sorted(KINDS)}")
        if fm.get("section") and fm["section"] not in SECTIONS:
            failures.append(f"_pieces/{slug}.md: section must be one of {sorted(SECTIONS)}")
        for shape in piece["shapes"]:
            if shape not in SHAPES:
                failures.append(f"_pieces/{slug}.md: shape {shape!r} must be one of {sorted(SHAPES)}")
        if fm.get("kind") == "shoot" and not piece["shapes"]:
            failures.append(f"_pieces/{slug}.md: a shoot needs images")
    return failures


def check_pieces(site, preview):
    failures = []
    if not preview and (site / "assets" / "drafts").exists():
        failures.append("assets/drafts published in production")
    pieces = load_pieces()
    shown = {p["slug"] for p in included(pieces, preview)}
    for piece in pieces:
        url, fm = f"/{piece['slug']}/", piece["fm"]
        text = read(site, url)
        if piece["slug"] not in shown:
            if text is not None:
                failures.append(f"unpublished piece is live: {url}")
            continue
        if text is None:
            failures.append(f"piece missing: {url}")
            continue
        if "<html" not in text:
            failures.append(f"{url} rendered without a layout")
        h1 = re.findall(r"<h1\b[^>]*>(.*?)</h1>", text, re.S)
        if len(h1) != 1 or fm.get("title", "") not in h1[0]:
            failures.append(f"{url} needs exactly one <h1> with its title")
        if fm.get("credit") and 'class="credit"' not in text:
            failures.append(f"{url} has no credit line")
        if "<time" not in text:
            failures.append(f"{url} has no <time>")
        hero = re.search(r'<img\b[^>]*fetchpriority="high"[^>]*>', text)
        if not hero or "srcset=" not in hero.group(0):
            failures.append(f"{url} has no priority hero with a srcset")
        if not re.search(r'<a href="/"[^>]*>back to the reel</a>', text):
            failures.append(f"{url} has no back to the reel link")
    return failures


HOME_NEEDS = {
    "h1 with the name": r"<h1\b[^>]*>\s*Ryan Saunders\s*</h1>",
    "contact section": r'id="contact"',
    "Formspree form": r'<form\b[^>]*action="https://formspree.io/f/mvgyazvd"[^>]*method="POST"',
    "email field": r'name="email"',
    "message field": r'name="message"',
    "LinkedIn link": r'href="https://www.linkedin.com/in/systemseven/"',
    "deferred filter.js": r'<script\b[^>]*src="/assets/js/filter.js"[^>]*\bdefer',
}


def check_home(site, preview):
    text = read(site, "/")
    if text is None:
        return ["homepage missing"]
    failures = [f"homepage lacks {name}" for name, pattern in HOME_NEEDS.items() if not re.search(pattern, text)]
    if len(re.findall(r'class="crawl"', text)) != 2:
        failures.append("homepage needs two crawl lines")
    if "youtube" in text.lower():
        failures.append("homepage mentions youtube")
    items = re.findall(r'<li class="reel-item" data-section="([^"]+)">\s*<a href="([^"]+)"', text)
    pieces = {f"/{p['slug']}/": p["fm"] for p in included(load_pieces(), preview)}
    if sorted(url for _, url in items) != sorted(pieces):
        failures.append(f"reel shows {[u for _, u in items]}, expected {sorted(pieces)}")
    dates = [pieces.get(url, {}).get("date", "") for _, url in items]
    if dates != sorted(dates, reverse=True):
        failures.append(f"reel is not newest first: {dates}")
    for section, url in items:
        if url in pieces and section != pieces[url].get("section"):
            failures.append(f"reel item {url} has data-section {section!r}")
    return failures


def script_loaded(text, name):
    return re.search(rf'<script\b[^>]*src="/assets/js/{name}"[^>]*\bdefer', text) is not None


def check_article(site, preview):
    if not preview:
        return []
    failures = []
    text = read(site, "/draft-bridge-kit/") or ""
    for cls, n in (("fig fig--column", 1), ("fig fig--full", 1)):
        if text.count(f'class="{cls}"') != n:
            failures.append(f"/draft-bridge-kit/ needs {n} {cls}")
    if text.count("<figcaption") != 1:
        failures.append("/draft-bridge-kit/ needs one figcaption")
    wipe = re.search(r'(<div class="wipe"[^>]*>)(.*?)<span class="wipe-seam"', text, re.S)
    if not wipe:
        failures.append("/draft-bridge-kit/ has no wipe")
    else:
        tag, inner = wipe.groups()
        if 'role="slider"' not in tag or 'aria-valuenow="50"' not in tag or 'tabindex="0"' not in tag:
            failures.append("wipe needs role=slider, tabindex=0, aria-valuenow=50")
        if len(re.findall(r"<img\b", inner)) != 2:
            failures.append("wipe needs two images")
    if not script_loaded(text, "wipe.js"):
        failures.append("/draft-bridge-kit/ does not load wipe.js")
    if script_loaded(read(site, "/draft-space-shorts/") or "", "wipe.js"):
        failures.append("/draft-space-shorts/ loads wipe.js without a wipe")
    return failures


def check_shoot(site, preview):
    if not preview:
        return []
    failures = []
    text = read(site, "/draft-space-shorts/") or ""
    for shape, n in (("spread", 1), ("wide", 1), ("tall", 1), ("pair", 2)):
        if text.count(f'class="shot shot--{shape}"') != n:
            failures.append(f"/draft-space-shorts/ needs {n} shot--{shape}")
    links = re.findall(r'<a href="([^"]+)" data-lightbox>', text)
    if len(links) != 5 or not all(re.search(r"-\d+\.jpg$", h) for h in links):
        failures.append(f"/draft-space-shorts/ needs 5 lightbox links to sized JPEGs, has {links}")
    if text.count('<dialog class="lightbox"') != 1:
        failures.append("/draft-space-shorts/ needs one lightbox dialog")
    if text.count('class="cap"') != 1:
        failures.append("/draft-space-shorts/ needs one caption")
    if not script_loaded(text, "lightbox.js"):
        failures.append("/draft-space-shorts/ does not load lightbox.js")
    return failures


def check_video(site, preview):
    if not preview:
        return []
    failures = []
    text = read(site, "/draft-robot-video/") or ""
    if len(re.findall(r'<a class="facade"[^>]*data-youtube="PLACEHOLDER01"', text)) != 1:
        failures.append("/draft-robot-video/ needs one facade for PLACEHOLDER01")
    if "<iframe" in text or "youtube-nocookie.com" in text:
        failures.append("/draft-robot-video/ loads YouTube before a click")
    if not script_loaded(text, "video.js"):
        failures.append("/draft-robot-video/ does not load video.js")
    credit = re.search(r'<p class="credit">(.*?)</p>', text, re.S)
    if not credit or "Lickd" not in credit.group(1):
        failures.append("/draft-robot-video/ credit line lacks the Lickd licence")
    if script_loaded(read(site, "/draft-bridge-kit/") or "", "video.js"):
        failures.append("/draft-bridge-kit/ loads video.js without a video")
    return failures


CHECKS = [check_support, check_allowlist, check_must_publish, check_links, check_alt, check_configs,
          check_support_style, check_claims, check_integenius_copy,
          check_front_matter, check_pieces, check_home, check_article, check_shoot, check_video, check_removed]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("site")
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    site = Path(args.site).resolve()
    if not site.is_dir():
        sys.exit(f"FAIL no site at {site}")
    failures = []
    for check in CHECKS:
        failures += check(site, args.preview)
    for f in failures:
        print(f"FAIL {f}")
    label = "preview" if args.preview else "production"
    print(f"{'FAIL' if failures else 'PASS'} {len(failures)} problems ({label})")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
