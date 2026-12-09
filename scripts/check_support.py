#!/usr/bin/env python3
import re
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
DOWN = ["/", "/about/", "/nexus/", "/lcars/", "/docs/superpowers/specs/2026-07-05-plaintext-redesign-design.md"]


def excludes():
    cfg = ROOT / "_config.yml"
    if not cfg.exists():
        return []
    items, inside = [], False
    for line in cfg.read_text().splitlines():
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
    rel = target.relative_to(ROOT).as_posix()
    parts = rel.split("/")
    if any(p.startswith(("_", ".")) for p in parts):
        return False
    return not any(rel == e or rel.startswith(e + "/") for e in EXCLUDES)


def main():
    failures = []
    for url in SUPPORT:
        if not published(url):
            failures.append(f"not published: {url}")
    for url in DOWN:
        if published(url):
            failures.append(f"should stay down: {url}")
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
