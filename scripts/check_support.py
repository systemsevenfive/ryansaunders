#!/usr/bin/env python3
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

LISTED = [
    "/privacy/integenius/index.html",
    "/kitchensynk/privacy/index.html",
    "/kitchensynk",
    "/solitairezero/privacy/index.html",
    "/solitairezero",
]
SUPPORT = LISTED + [
    "/integenius/",
    "/integenius/privacy/",
    "/integenius/contact/",
    "/kitchensynk/contact/",
    "/solitairezero/contact/",
]
ALLOWED = [
    "CNAME",
    "styles.css",
    "integenius/",
    "kitchensynk/",
    "solitairezero/",
    "privacy/",
    "sandbox/",
    "images/icons/",
    "images/integenius/",
    "images/kitchensynk/",
    "images/solitairezero/",
]
MUST_PUBLISH = ["CNAME", "sandbox/api/genres.json", "sandbox/api/movie-library.json"]


def excludes():
    cfg = ROOT / "_config.yml"
    if not cfg.exists():
        return []
    text = cfg.read_text()
    if re.search(r"^(include|exclude):\s*\[", text, re.M) or re.search(r"^include:", text, re.M):
        sys.exit("FAIL _config.yml uses include or an inline exclude list; extend this parser first")
    items, inside = [], False
    for line in text.splitlines():
        if re.match(r"^exclude:\s*$", line):
            inside = True
            continue
        if inside:
            m = re.match(r"^\s+-\s+(.+?)\s*$", line)
            if m:
                items.append(m.group(1).strip("\"'").rstrip("/"))
            elif line.strip() and not line.startswith(" "):
                inside = False
    return items


EXCLUDES = excludes()


def source_for(url):
    path = url.split("#")[0].split("?")[0].lstrip("/")
    target = ROOT / path
    if target.is_dir() or path == "":
        target = target / "index.html"
    return target


def published(url):
    target = source_for(url)
    if not target.is_file():
        return False
    return rel_published(target.relative_to(ROOT).as_posix())


def rel_published(rel):
    if any(p.startswith(("_", ".")) for p in rel.split("/")):
        return False
    # Jekyll 3.x matches excludes as a raw string prefix of the path.
    return not any(rel.startswith(e) for e in EXCLUDES)


def tracked_files():
    out = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"], capture_output=True, text=True, check=True).stdout
    return [f for f in out.split("\0") if f]


def main():
    failures = []
    for url in SUPPORT:
        if not published(url):
            failures.append(f"not published: {url}")
    for rel in tracked_files():
        if rel_published(rel) and not any(rel.startswith(a) if a.endswith("/") else rel == a for a in ALLOWED):
            failures.append(f"should stay down: /{rel}")
    for rel in MUST_PUBLISH:
        if not (ROOT / rel).is_file() or not rel_published(rel):
            failures.append(f"not published: /{rel}")
    for url in SUPPORT:
        page = source_for(url)
        if not page.is_file():
            continue
        for ref in re.findall(r'(?:href|src)="(/[^"]*)"', page.read_text()):
            if not published(ref):
                failures.append(f"broken link on {url}: {ref}")
    for f in sorted(set(failures)):
        print(f"FAIL {f}")
    print(f"{'FAIL' if failures else 'PASS'} {len(set(failures))} problems, {len(SUPPORT)} support URLs checked")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
