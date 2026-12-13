#!/usr/bin/env python3
"""Link and metadata check for the built StackSignal site.

Usage
-----
    python3 research/link-check.py            # check every built page
    python3 research/link-check.py --internal # skip network requests

Internal links must resolve to a file in the repository (or to an id on the
target page). External links are requested once each; 2xx and 3xx pass, 403/405/
429 are reported as WARN because those are bot walls rather than dead pages, and
anything else is a FAIL that should be fixed before publishing.

Exit code 1 if any FAIL, 0 otherwise.
"""

from __future__ import annotations

import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://soliarkim-afk.github.io"
UA = "Mozilla/5.0 (compatible; StackSignalLinkCheck/1.0; +https://soliarkim-afk.github.io/)"
BOT_WALL = {401, 403, 405, 429, 503}
TIMEOUT = 20

ANCHOR = re.compile(r'<a\b[^>]*href="([^"]+)"', re.I)
CANONICAL = re.compile(r'<link rel="canonical" href="([^"]+)"', re.I)
TITLE = re.compile(r"<title>(.*?)</title>", re.I | re.S)
DESC = re.compile(r'<meta name="description" content="([^"]*)"', re.I)
OG_IMAGE = re.compile(r'<meta property="og:image" content="([^"]+)"', re.I)
REQUIRED_META = (CANONICAL, TITLE, DESC, OG_IMAGE)


def pages() -> list[Path]:
    return [ROOT / "index.html", ROOT / "about.html", ROOT / "contact.html",
            ROOT / "privacy.html", ROOT / "404.html"] + sorted((ROOT / "posts").glob("*.html")) \
        + sorted((ROOT / "tools").glob("*.html"))


def local_target(url: str, from_page: Path) -> tuple[Path | None, str]:
    """Map a site URL to a local file plus fragment."""
    parts = urlsplit(url)
    path = parts.path or "/"
    if path == "/":
        return ROOT / "index.html", parts.fragment
    if path.startswith(BASE.split("//", 1)[1]):
        path = path[len(BASE.split("//", 1)[1]):]
    if path.startswith("/"):
        return ROOT / path.lstrip("/"), parts.fragment
    return (from_page.parent / path), parts.fragment


def check_external(url: str, cache: dict[str, tuple[int, str]]) -> tuple[int, str]:
    if url in cache:
        return cache[url]
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            result = (resp.status, resp.geturl())
    except urllib.error.HTTPError as exc:
        result = (exc.code, url)
    except Exception as exc:  # DNS, TLS, timeout
        result = (0, str(exc))
    cache[url] = result
    time.sleep(0.2)
    return result


def main() -> int:
    do_external = "--internal" not in sys.argv
    failures: list[str] = []
    warnings: list[str] = []
    external: dict[str, tuple[int, str]] = {}
    internal_checked: set[tuple[str, str]] = set()
    fragments: dict[Path, str] = {}

    for page in pages():
        if not page.exists():
            failures.append(f"{page.name}: page missing from the build")
            continue
        html_text = page.read_text(encoding="utf-8")
        if page.name != "404.html":  # a noindex error page needs no canonical or social card
            for pattern in REQUIRED_META:
                if not pattern.search(html_text):
                    failures.append(f"{page.name}: missing <{pattern.pattern[:40]}...>")
        for href in ANCHOR.findall(html_text):
            href = href.replace("&amp;", "&")
            if href.startswith(("mailto:", "tel:", "javascript:", "data:")):
                continue
            if href.startswith(("http://", "https://")):
                host = urlsplit(href).netloc.lower()
                same_site = host in ("soliarkim-afk.github.io", "www.soliarkim-afk.github.io")
                if not same_site:
                    if not do_external:
                        continue
                    status, detail = check_external(href, external)
                    if status == 0 or (status >= 400 and status not in BOT_WALL):
                        failures.append(f"{page.relative_to(ROOT)}: dead external link {status} {href} ({detail})")
                    elif status in BOT_WALL:
                        warning = f"{page.name}: bot wall {status} on {href}"
                        if warning not in warnings:
                            warnings.append(warning)
                    continue
                target, frag = local_target(href, page)
            elif href.startswith("#"):
                target, frag = page, href[1:]
            else:
                target, frag = local_target(href, page)

            key = (str(target), frag)
            if key in internal_checked:
                continue
            internal_checked.add(key)
            if target is None or not target.exists():
                failures.append(f"{page.name}: missing internal target {href}")
                continue
            if frag:
                if target not in fragments:
                    fragments[target] = target.read_text(encoding="utf-8")
                if f'id="{frag}"' not in fragments[target] and f"name=\"{frag}\"" not in fragments[target]:
                    failures.append(f"{page.name}: anchor #{frag} not found in {target.name}")

    print(f"Checked {len(pages())} pages, {len(internal_checked)} internal targets"
          f"{f', {len(external)} external URLs' if do_external else ''}.")
    for warning in warnings:
        print("  WARN ", warning)
    for failure in failures:
        print("  FAIL ", failure)
    if failures:
        print(f"\n{len(failures)} failure(s). Fix before publishing.")
        return 1
    print("OK: no dead links, metadata complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
