#!/usr/bin/env python3
"""StackSignal — static blog build script (standard library only).

Usage
-----
    python3 build.py            # writes index.html, posts/*.html, sitemap.xml, feed.xml
    python3 build.py --check    # validate metadata and content only; writes nothing

Adding a post
-------------
1. Write the body fragment to content/posts/<slug>.html
   - Give every <h2>/<h3> an id: they become the table of contents.
   - Optional ad markers: <!--AD:MID--> and <!--AD:BOTTOM-->.
2. Register the post in data/posts.json
   slug, title, description, summary[], date, category, tags[], cover, og, fragment
3. Run `python3 build.py`, then commit and push.

Layout
------
templates/index.html   listing page
templates/post.html    article page
templates/page.html    fixed page (about, privacy)
content/posts/*.html   article bodies, injected into the template
content/pages/*.html   fixed page bodies
data/posts.json        the single source of truth for the post list
assets/                css, js, images
"""

from __future__ import annotations

import html
import json
import os
import re
import sys
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
DEFAULT_BASE_URL = "https://soliarkim-afk.github.io"


def detect_base_url() -> str:
    """Where the site is published.

    Order: STACKSIGNAL_BASE_URL env var, then a CNAME file at the repo root (the
    file GitHub Pages uses for a custom domain), then the GitHub Pages default.
    Dropping a CNAME file with the bare domain is therefore all it takes to move
    canonicals, OG tags, sitemap, RSS, robots.txt and the 404 page to a new host.
    """
    env = os.environ.get("STACKSIGNAL_BASE_URL", "").strip()
    cname = ROOT / "CNAME"
    host = env
    if not host and cname.exists():
        lines = [ln.strip() for ln in cname.read_text(encoding="utf-8").splitlines() if ln.strip()]
        host = lines[0] if lines else ""
    if not host:
        return DEFAULT_BASE_URL
    if "://" not in host:
        host = "https://" + host
    return host.rstrip("/")


# ---------------------------------------------------------------- site config
SITE = {
    "name": "StackSignal",
    "tagline": "Independent AI, SaaS & Automation Benchmarks",
    "description": (
        "Hands-on benchmarks of AI models, SaaS stacks and automation workflows, "
        "with transparent cost math, reproducible setups and zero fluff."
    ),
    "base_url": detect_base_url(),
    "repo": "https://github.com/soliarkim-afk/soliarkim-afk.github.io",
    "author": "StackSignal Research",
    "lang": "en",
    "locale": "en_US",
    # Contact address printed on the contact page and in the footer. Leave empty
    # to publish only the GitHub issue route; set it once a dedicated address
    # exists (not a personal mailbox) and every page picks it up.
    "contact_email": "",
    # Fill these in after AdSense approval. While adsense_client is empty no ad
    # markup and no ad script is emitted at all, so reviewers never see an empty
    # "Advertisement" box.
    "adsense_client": "",
    "adsense_slots": {},
    "ga_id": "",          # e.g. "G-XXXXXXXXXX"; empty disables the GA snippet
    "founded": "2026",
    "asset_version": "20261214c",
}


def site_url(path: str = "/") -> str:
    return SITE["base_url"] + (path if path.startswith("/") else "/" + path)


CONTACT_EMAIL = SITE["contact_email"].strip()

CATEGORY_SLUGS = {
    "AI Models": "ai-models",
    "Automation": "automation",
    "SaaS & Tools": "saas-tools",
}

POSTS_JSON = ROOT / "data" / "posts.json"
INDEX_TEMPLATE = ROOT / "templates" / "index.html"
POST_TEMPLATE = ROOT / "templates" / "post.html"
PAGE_TEMPLATE = ROOT / "templates" / "page.html"
POSTS_DIR = ROOT / "posts"
AFFILIATES_JSON = ROOT / "data" / "affiliates.json"
NOT_FOUND_TEMPLATE = ROOT / "templates" / "404.html"
TOOL_TEMPLATE = ROOT / "templates" / "tool.html"

PAGES = [
    {
        "slug": "about",
        "title": "About StackSignal",
        "description": "Who writes StackSignal, how we test AI models and SaaS tools, and how we keep the numbers honest.",
        "fragment": "content/pages/about.html",
        "date": "2026-12-13",
        "schema": "AboutPage",
    },
    {
        "slug": "contact",
        "title": "Contact StackSignal",
        "description": "How to reach StackSignal for corrections, data requests, privacy questions and test requests, and what happens after you write.",
        "fragment": "content/pages/contact.html",
        "date": "2026-12-13",
        "schema": "ContactPage",
    },
    {
        "slug": "privacy",
        "title": "Privacy Policy",
        "description": "What StackSignal collects, how cookies and advertising work on this site, and how to send a privacy request.",
        "fragment": "content/pages/privacy.html",
        "date": "2026-12-13",
        "schema": "WebPage",
    },
]

TOOLS = [
    {
        "file": "tools/index.html",
        "url": "/tools/",
        "title": "Free Tools: AI, Agent and GPU Cost Calculators",
        "description": (
            "Four client-side calculators built from provider list prices: what an AI request "
            "really costs with caching, what an automation stack costs against the work it "
            "replaces, what a coding-agent pull request costs per plan, and when owning a GPU "
            "beats renting one."
        ),
        "fragment": "content/tools/index.html",
        "date": "2026-12-14",
        "schema": "CollectionPage",
        "byline_note": "Four calculators, all in your browser",
        "priority": "0.8",
    },
    {
        "file": "tools/llm-cost-calculator.html",
        "url": "/tools/llm-cost-calculator.html",
        "title": "LLM API Cost Calculator with Context Caching",
        "description": (
            "Price one AI request across seven 2026 models: input and output tokens, cache hit "
            "rate, batch tier, monthly volume, and a comparison table you can export as CSV."
        ),
        "fragment": "content/tools/llm-cost-calculator.html",
        "date": "2026-12-14",
        "schema": "WebApplication",
        "byline_note": "Runs in your browser, no data sent",
        "priority": "0.7",
    },
    {
        "file": "tools/automation-roi-calculator.html",
        "url": "/tools/automation-roi-calculator.html",
        "title": "Automation Stack Cost and Breakeven Calculator",
        "description": (
            "Price Zapier, n8n, Make, Temporal and Cloud Run at your run volume, add the model "
            "call, and see monthly cost, savings and the month the build pays for itself."
        ),
        "fragment": "content/tools/automation-roi-calculator.html",
        "date": "2026-12-14",
        "schema": "WebApplication",
        "byline_note": "Ladders from the December 14 teardown",
        "priority": "0.7",
    },
    {
        "file": "tools/coding-agent-pr-cost.html",
        "url": "/tools/coding-agent-pr-cost.html",
        "title": "Coding Agent Cost per Pull Request Calculator",
        "description": (
            "Price an agentic pull request three ways: a Claude Code or Copilot seat, a metered "
            "E2B or Actions sandbox, or the API called directly, with tokens, retries and cache "
            "hits at your PR volume."
        ),
        "fragment": "content/tools/coding-agent-pr-cost.html",
        "date": "2026-12-14",
        "schema": "WebApplication",
        "byline_note": "Plans and rates checked 2026-12-14",
        "priority": "0.7",
    },
    {
        "file": "tools/gpu-breakeven-calculator.html",
        "url": "/tools/gpu-breakeven-calculator.html",
        "title": "GPU Rental vs Owned Hardware Breakeven Calculator",
        "description": (
            "Compare RunPod and Lambda H100 or RTX hours against the build cost, power, rack "
            "and engineering hours of owning the card, and see the breakeven utilization."
        ),
        "fragment": "content/tools/gpu-breakeven-calculator.html",
        "date": "2026-12-14",
        "schema": "WebApplication",
        "byline_note": "Rental rates checked 2026-12-14",
        "priority": "0.7",
    },
]

MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]

# Hangul, Hangul Jamo and CJK punctuation are rejected by the build so that no
# Korean text can slip back into an English-language site.
KOREAN_RE = re.compile(r"[\u1100-\u11ff\u3130-\u318f\uac00-\ud7a3\u3000-\u303f\uff00-\uffef]")


# ---------------------------------------------------------------- helpers
def strip_tags(text: str) -> str:
    text = re.sub(r"<script[\s\S]*?</script>", " ", text)
    text = re.sub(r"<style[\s\S]*?</style>", " ", text)
    text = re.sub(r"<svg[\s\S]*?</svg>", " ", text)
    text = re.sub(r"<[^>]+>", " ", text)
    return html.unescape(re.sub(r"\s+", " ", text)).strip()


def word_count(text: str) -> int:
    return len([w for w in re.split(r"\s+", strip_tags(text)) if w])


def human_date(iso: str) -> str:
    d = datetime.strptime(iso, "%Y-%m-%d").date()
    return f"{MONTHS[d.month - 1]} {d.day}, {d.year}"


def iso_dt(iso: str, hour: int = 9) -> str:
    d = datetime.strptime(iso, "%Y-%m-%d")
    return d.replace(hour=hour, minute=0).strftime("%Y-%m-%dT%H:%M:%SZ")


def cat_slug(category: str) -> str:
    return CATEGORY_SLUGS.get(
        category, re.sub(r"[^a-z0-9]+", "-", category.lower()).strip("-") or "etc"
    )


def reading_minutes(text: str) -> int:
    return max(1, round(word_count(text) / 235))


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def fill(template: str, mapping: dict[str, str]) -> str:
    out = template
    for key, value in mapping.items():
        out = out.replace("{{" + key + "}}", value)
    leftover = re.findall(r"\{\{[A-Z0-9_]+\}\}", out)
    if leftover:
        raise SystemExit(f"Unresolved template variables: {sorted(set(leftover))}")
    return out


def money(value: float) -> str:
    """Human-friendly dollar amount: $1,204 · $12.40 · $0.87."""
    if value >= 1000:
        return f"${value:,.0f}"
    if value >= 100:
        return f"${value:,.1f}"
    if value >= 1:
        return f"${value:,.2f}"
    return f"${value:,.3f}"


# ---------------------------------------------------------------- ads
def ads_enabled() -> bool:
    """True only when a publisher id is configured in build.py."""
    return bool(SITE["adsense_client"].strip())


def head_scripts() -> str:
    """AdSense loader and analytics, emitted only when configured.

    With no publisher id the head gets one HTML comment instead of a script tag,
    and ad_slot() renders nothing, so readers and an AdSense reviewer never see
    an empty "Advertisement" frame.
    """
    parts: list[str] = []
    client = SITE["adsense_client"].strip()
    ga = SITE["ga_id"].strip()
    if ga:
        parts.append(
            f'<script async src="https://www.googletagmanager.com/gtag/js?id={ga}"></script>\n'
            "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}"
            f"gtag('js',new Date());gtag('config','{ga}');</script>"
        )
    if client:
        parts.append('<link rel="preconnect" href="https://pagead2.googlesyndication.com" crossorigin>')
        parts.append(
            f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={client}"'
            ' crossorigin="anonymous"></script>'
        )
    if not parts:
        return "<!-- No ad or analytics scripts load here: SITE['adsense_client'] and SITE['ga_id'] are empty. -->"
    return "\n".join(parts)


def ad_slot(position: str, extra_class: str = "", height: str = "banner") -> str:
    """Ad container. Emits nothing until a client id and that slot id exist."""
    client = SITE["adsense_client"].strip()
    slot_id = str(SITE["adsense_slots"].get(position, "")).strip()
    if not client or not slot_id:
        return ""
    classes = f"ad-slot ad-slot--{height} ad-slot--label {extra_class}".strip()
    return (
        f'<div class="{classes}" data-ad-pos="{position}">\n'
        '  <ins class="adsbygoogle" style="display:block"\n'
        f'       data-ad-client="{client}" data-ad-slot="{slot_id}"\n'
        '       data-ad-format="auto" data-full-width-responsive="true"></ins>\n'
        "  <script>(adsbygoogle=window.adsbygoogle||[]).push({});</script>\n"
        "</div>"
    )


# ---------------------------------------------------------------- affiliates
_AFFILIATE_CACHE: list[dict] | None = None


def load_affiliates() -> list[dict]:
    """The vendor registry in data/affiliates.json (empty when absent)."""
    global _AFFILIATE_CACHE
    if _AFFILIATE_CACHE is not None:
        return _AFFILIATE_CACHE
    if not AFFILIATES_JSON.exists():
        _AFFILIATE_CACHE = []
        return _AFFILIATE_CACHE
    data = json.loads(AFFILIATES_JSON.read_text(encoding="utf-8"))
    vendors = data.get("vendors", []) if isinstance(data, dict) else data
    _AFFILIATE_CACHE = [v for v in vendors if isinstance(v, dict) and v.get("name")]
    return _AFFILIATE_CACHE


def affiliate_by_domain() -> dict[str, dict]:
    """domain -> vendor, for every vendor that has an active affiliate_url."""
    out: dict[str, dict] = {}
    for vendor in load_affiliates():
        if not str(vendor.get("affiliate_url") or "").strip():
            continue
        for domain in vendor.get("domains", []):
            out[domain.lower().lstrip(".").removeprefix("www.")] = vendor
    return out


def affiliate_status_html() -> str:
    """Disclosure sentence that matches the registry, so it cannot go stale."""
    active = [v for v in load_affiliates() if str(v.get("affiliate_url") or "").strip()]
    if not active:
        return (
            "No affiliate or referral links are active on this page. Every provider link "
            "goes to that provider's own pricing, documentation or signup page, and "
            "StackSignal earns nothing from it."
        )
    names = [v["name"] for v in sorted(active, key=lambda v: v["name"].lower())]
    if len(names) == 1:
        joined = names[0]
    elif len(names) == 2:
        joined = f"{names[0]} and {names[1]}"
    else:
        joined = ", ".join(names[:-1]) + ", and " + names[-1]
    return (
        f"Affiliate disclosure: links to {joined} are affiliate links. If you open one and "
        "sign up for a paid plan, StackSignal may earn a commission at no extra cost to you. "
        "Commission never buys a placement, a score or a conclusion, and no vendor sees an "
        "article before it is published."
    )


def apply_affiliate_links(doc: str) -> str:
    """Rewrite live vendor links to their affiliate URL and label them sponsored.

    Runs over finished HTML, so activating a program is a one-line edit in
    data/affiliates.json and the next build updates every page that links there.
    """
    active = affiliate_by_domain()
    if not active:
        return doc

    def rewrite(match: re.Match) -> str:
        tag = match.group(0)
        href_m = re.search(r'href="([^"]+)"', tag)
        if not href_m:
            return tag
        href = href_m.group(1)
        if href.startswith(("mailto:", "#", "/")):
            return tag
        host = urlsplit(href).netloc.lower().removeprefix("www.")
        vendor = active.get(host)
        if not vendor:
            return tag
        tag = tag.replace(f'href="{href}"', f'href="{vendor["affiliate_url"]}"', 1)
        rel = re.search(r'rel="([^"]*)"', tag)
        tokens = rel.group(1).split() if rel else []
        for token in ("sponsored", "noopener"):
            if token not in tokens:
                tokens.append(token)
        if rel:
            tag = tag.replace(rel.group(0), f'rel="{" ".join(tokens)}"', 1)
        else:
            tag = tag[:-1].rstrip() + f' rel="{" ".join(tokens)}">'
        if "target=" not in tag:
            tag = tag[:-1].rstrip() + ' target="_blank">'
        return tag

    return re.sub(r"<a\b[^>]*>", rewrite, doc, flags=re.I)


def apply_external_rel(doc: str) -> str:
    """Give every off-site link rel="noopener noreferrer" (sponsored rel is kept)."""
    base_host = urlsplit(SITE["base_url"]).netloc.lower()

    def rewrite(match: re.Match) -> str:
        tag = match.group(0)
        href_m = re.search(r'href="([^"]+)"', tag)
        if not href_m:
            return tag
        href = href_m.group(1)
        if not href.startswith(("http://", "https://")):
            return tag
        host = urlsplit(href).netloc.lower()
        if host == base_host:
            return tag
        rel = re.search(r'rel="([^"]*)"', tag)
        tokens = rel.group(1).split() if rel else []
        for token in ("noopener", "noreferrer"):
            if token not in tokens:
                tokens.append(token)
        if rel:
            tag = tag.replace(rel.group(0), f'rel="{" ".join(tokens)}"', 1)
        else:
            tag = tag[:-1].rstrip() + f' rel="{" ".join(tokens)}">'
        return tag

    return re.sub(r"<a\b[^>]*>", rewrite, doc, flags=re.I)


# ---------------------------------------------------------------- table of contents
def extract_toc(fragment: str) -> tuple[list[tuple[int, str, str]], str]:
    """Return (level, id, label) rows and the fragment with ids guaranteed."""
    toc: list[tuple[int, str, str]] = []

    def repl(match: re.Match) -> str:
        level = int(match.group(1))
        attrs = match.group(2)
        inner = match.group(3)
        id_match = re.search(r'id="([^"]+)"', attrs)
        text = strip_tags(inner)
        if id_match:
            hid = id_match.group(1)
        else:
            hid = f"section-{len(toc) + 1}"
            attrs = f' id="{hid}"' + attrs
        toc.append((level, hid, text))
        return f"<h{level}{attrs}>{inner}</h{level}>"

    fragment = re.sub(r"<h([23])\b([^>]*)>(.*?)</h\1>", repl, fragment, flags=re.S)
    return toc, fragment


def toc_list_html(toc: list[tuple[int, str, str]]) -> str:
    return "\n".join(
        f'<li class="lvl-{level}"><a href="#{esc(hid)}">{esc(text)}</a></li>'
        for level, hid, text in toc
    )


# ---------------------------------------------------------------- cards
def card_html(post: dict, *, heading: str = "h3", css: str = "", index: int = 0) -> str:
    url = f"{SITE['base_url']}/posts/{post['slug']}.html"
    cover = post.get("cover") or "cover-default.jpg"
    tags = " ".join(post.get("tags", []))
    excerpt = post.get("excerpt") or post["description"]
    eager = 'loading="eager" fetchpriority="high"' if index == 0 else 'loading="lazy"'
    return f"""<li class="card {css}" data-card data-cat="{esc(post['category'])}"
    data-title="{esc(post['title'])}" data-tags="{esc(tags)}" data-excerpt="{esc(excerpt)}">
  <a class="card__media" href="{url}" tabindex="-1" aria-hidden="true">
    <img src="{SITE['base_url']}/assets/img/{esc(cover)}" alt="" width="1600" height="900" {eager} decoding="async">
  </a>
  <div class="card__body">
    <div class="card__meta">
      <span class="badge badge--{cat_slug(post['category'])}">{esc(post['category'])}</span>
      <time datetime="{post['date']}">{human_date(post['date'])}</time>
    </div>
    <{heading} class="card__title"><a href="{url}">{esc(post['title'])}</a></{heading}>
    <p class="card__excerpt">{esc(excerpt)}</p>
    <div class="card__foot">
      <span>{post['reading']} min read</span>
      <span class="card__more" aria-hidden="true">Read&nbsp;→</span>
    </div>
  </div>
</li>"""


def featured_html(post: dict | None) -> str:
    if not post:
        return ""
    url = f"{SITE['base_url']}/posts/{post['slug']}.html"
    cover = post.get("cover") or "cover-default.jpg"
    return f"""<a class="featured" id="featured" href="{url}"
   data-cat="{esc(post['category'])}" data-title="{esc(post['title'])}">
  <div class="featured__media">
    <img src="{SITE['base_url']}/assets/img/{esc(cover)}" alt="" width="1600" height="900"
         fetchpriority="high" decoding="async">
    <span class="featured__flag">Featured</span>
  </div>
  <div class="featured__body">
    <div class="card__meta">
      <span class="badge badge--{cat_slug(post['category'])}">{esc(post['category'])}</span>
      <time datetime="{post['date']}">{human_date(post['date'])}</time>
    </div>
    <h2>{esc(post['title'])}</h2>
    <p class="card__excerpt">{esc(post.get('excerpt') or post['description'])}</p>
    <div class="featured__foot">
      <span>{post['reading']} min read</span>
      <span class="btn btn--sm">Read the breakdown</span>
    </div>
  </div>
</a>"""


def related_cards(post: dict, others: list[dict], limit: int = 2) -> str:
    if not others:
        return ""
    cards = "\n".join(card_html(p, heading="h3") for p in others[:limit])
    return f"""<section class="related" aria-labelledby="related-title">
  <div class="section-head"><h2 id="related-title">Keep reading</h2>
  <a href="{SITE['base_url']}/">All posts →</a></div>
  <ul class="related__grid">{cards}</ul>
</section>"""


def aside_related(post: dict, others: list[dict]) -> str:
    if not others:
        return ""
    items = "\n".join(
        f'<li><a href="{SITE["base_url"]}/posts/{p["slug"]}.html">{esc(p["title"])}'
        f'<span class="meta">{esc(p["category"])} · {human_date(p["date"])}</span></a></li>'
        for p in others[:3]
    )
    return f'<nav class="aside-card" aria-label="Related posts"><h2>Related</h2><ul>{items}</ul></nav>'


def pager_html(prev_post: dict | None, next_post: dict | None) -> str:
    parts = []
    if prev_post:
        parts.append(
            f'<a class="pager__link" href="{SITE["base_url"]}/posts/{prev_post["slug"]}.html">'
            f'<span>← Previous</span><strong>{esc(prev_post["title"])}</strong></a>'
        )
    if next_post:
        parts.append(
            f'<a class="pager__link pager__link--next" href="{SITE["base_url"]}/posts/{next_post["slug"]}.html">'
            f'<span>Next →</span><strong>{esc(next_post["title"])}</strong></a>'
        )
    return f'<nav class="pager" aria-label="Previous and next posts">{"".join(parts)}</nav>' if parts else ""


def subscribe_block() -> str:
    return f"""<section class="subscribe" aria-labelledby="subscribe-title">
  <div class="subscribe__inner">
    <div>
      <p class="eyebrow">New benchmarks, no filler</p>
      <h2 id="subscribe-title">Follow the feed, not another inbox</h2>
      <p>Model launches, price changes and the workflows that actually pay for themselves. No daily digest, no affiliate padding, and no address to hand over. The RSS feed and the repository are the whole subscription, and both work today.</p>
    </div>
    <div class="subscribe__actions">
      <a class="btn btn--primary" href="{SITE['base_url']}/feed.xml">Subscribe via RSS</a>
      <a class="btn" href="{SITE['repo']}/subscription">Watch releases on GitHub</a>
    </div>
  </div>
</section>"""


# ---------------------------------------------------------------- header / footer
def header_html() -> str:
    return f"""<header class="site-header" id="site-header">
  <div class="wrap site-header__inner">
    <a class="brand" href="{SITE['base_url']}/" aria-label="{SITE['name']} home">
      <span class="brand__mark" aria-hidden="true">S</span>
      <span class="brand__text">
        <span class="brand__name">{SITE['name']}</span>
        <span class="brand__tag">AI · SaaS · Automation benchmarks</span>
      </span>
    </a>
    <nav class="nav" aria-label="Primary">
      <a href="{SITE['base_url']}/">Home</a>
      <a href="{SITE['base_url']}/#ai-models">AI Models</a>
      <a href="{SITE['base_url']}/#automation">Automation</a>
      <a href="{SITE['base_url']}/#saas-tools">SaaS &amp; Tools</a>
      <a href="{SITE['base_url']}/tools/">Tools</a>
      <a href="{SITE['base_url']}/about.html">About</a>
      <a href="{SITE['base_url']}/contact.html">Contact</a>
    </nav>
    <div class="header-tools">
      <button type="button" class="icon-btn" data-search-jump="{SITE['base_url']}/#search" aria-label="Search posts">
        <svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"></circle><path d="m20 20-3.5-3.5"></path></svg>
      </button>
      <button class="icon-btn theme-toggle" type="button" data-theme-toggle aria-label="Switch to dark mode" aria-pressed="false">
        <svg class="icon-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8Z"></path></svg>
        <svg class="icon-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true" style="display:none"><circle cx="12" cy="12" r="4.2"></circle><path d="M12 2v2.4M12 19.6V22M2 12h2.4M19.6 12H22M4.9 4.9l1.7 1.7M17.4 17.4l1.7 1.7M19.1 4.9l-1.7 1.7M6.6 17.4l-1.7 1.7"></path></svg>
      </button>
    </div>
  </div>
</header>"""


def footer_html() -> str:
    return f"""<footer class="site-footer">
  <div class="wrap site-footer__grid">
    <div class="site-footer__about">
      <a class="brand brand--footer" href="{SITE['base_url']}/">
        <span class="brand__mark" aria-hidden="true">S</span>
        <span class="brand__name">{SITE['name']}</span>
      </a>
      <p>{SITE['tagline']}. Every number is re-checked against the provider's own price page, and every test setup is documented so you can rerun it.</p>
      <p class="muted">Written and maintained by {SITE['author']}.</p>
    </div>
    <div>
      <h2>Topics</h2>
      <ul>
        <li><a href="{SITE['base_url']}/#ai-models">AI Models</a></li>
        <li><a href="{SITE['base_url']}/#automation">Automation</a></li>
        <li><a href="{SITE['base_url']}/#saas-tools">SaaS &amp; Tools</a></li>
        <li><a href="{SITE['base_url']}/sitemap.xml">Sitemap</a></li>
      </ul>
    </div>
    <div>
      <h2>Site</h2>
      <ul>
        <li><a href="{SITE['base_url']}/tools/">Free calculators</a></li>
        <li><a href="{SITE['base_url']}/feed.xml">RSS feed</a></li>
        <li><a href="{SITE['base_url']}/about.html">About &amp; editorial policy</a></li>
        <li><a href="{SITE['base_url']}/contact.html">Contact</a></li>
        <li><a href="{SITE['base_url']}/privacy.html">Privacy Policy</a></li>
        <li><a href="{SITE['repo']}/issues">Corrections</a></li>
      </ul>
    </div>
  </div>
  <div class="wrap site-footer__legal">
    <p>© <span data-year>2026</span> {SITE['name']}. Independent testing. Prices and benchmark scores change, so always confirm on the provider's page before you commit budget.</p>
    <p>Advertising and affiliate links are disclosed wherever they appear, and neither can buy a placement or a ranking. Read the <a href="{SITE['base_url']}/about.html#independence">editorial policy</a>.</p>
  </div>
</footer>"""


# ---------------------------------------------------------------- post page
def build_post(post: dict, all_posts: list[dict], template: str) -> str:
    fragment_path = ROOT / post["fragment"]
    fragment = fragment_path.read_text(encoding="utf-8")
    toc, fragment = extract_toc(fragment)
    url = f"{SITE['base_url']}/posts/{post['slug']}.html"

    has_mid_marker = "<!--AD:MID-->" in fragment
    has_bottom_marker = "<!--AD:BOTTOM-->" in fragment

    mid_ad = ad_slot("mid", "ad-slot--inline", "banner")
    bottom_ad = ad_slot("bottom", "ad-slot--inline", "banner")
    content = fragment.replace("<!--AD:MID-->", mid_ad)
    content = content.replace("<!--AD:BOTTOM-->", bottom_ad)

    # Only auto-place a mid-article unit when ads are actually configured; an
    # unreviewed site should read as an article, not as a page with holes in it.
    if mid_ad and not has_mid_marker:
        h2_positions = [m.start() for m in re.finditer(r"<h2\b", content)]
        if len(h2_positions) >= 2:
            pos = h2_positions[1]
            content = content[:pos] + mid_ad + "\n\n" + content[pos:]

    cover = ""
    if post.get("cover"):
        caption = post.get("cover_caption")
        cover = (
            '<figure class="article__cover">'
            f'<img src="{SITE["base_url"]}/assets/img/{esc(post["cover"])}" '
            f'alt="{esc(post.get("cover_alt", ""))}" width="1600" height="900" '
            'fetchpriority="high" decoding="async">'
            + (f"<figcaption>{esc(caption)}</figcaption>" if caption else "")
            + "</figure>"
        )

    summary = ""
    if post.get("summary"):
        items = "".join(f"<li>{html.unescape(s)}</li>" for s in post["summary"])
        summary = (
            '<div class="summary">'
            '<p class="summary__label">TL;DR</p>'
            f'<ul class="summary__list">{items}</ul></div>'
        )

    tags = "".join(
        f'<a class="tag" href="{SITE["base_url"]}/#search">{esc(t)}</a>' for t in post.get("tags", [])
    )

    def score(other: dict) -> tuple[int, int, str]:
        overlap = len(set(post.get("tags", [])) & set(other.get("tags", [])))
        same_cat = 1 if other["category"] == post["category"] else 0
        return (overlap, same_cat, other["date"])

    candidates = sorted(
        [p for p in all_posts if p["slug"] != post["slug"]], key=score, reverse=True
    )
    candidates = [p for p in candidates if score(p)[0] or score(p)[1]][:3]
    if not candidates:
        candidates = [
            p for p in sorted(all_posts, key=lambda p: p["date"], reverse=True)
            if p["slug"] != post["slug"]
        ][:3]

    ordered = sorted(all_posts, key=lambda p: p["date"])
    idx = next(i for i, p in enumerate(ordered) if p["slug"] == post["slug"])
    prev_post = ordered[idx - 1] if idx > 0 else None
    next_post = ordered[idx + 1] if idx + 1 < len(ordered) else None

    updated_note = ""
    if post.get("updated") and post["updated"] != post["date"]:
        updated_note = f'<span>·</span><span>Updated {human_date(post["updated"])}</span>'

    jsonld = json.dumps(
        {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "TechArticle",
                    "headline": post["title"],
                    "description": post["description"],
                    "datePublished": iso_dt(post["date"]),
                    "dateModified": iso_dt(post.get("updated", post["date"])),
                    "inLanguage": "en",
                    "proficiencyLevel": "Expert",
                    "dependencies": "An API key for at least one model provider; Python 3.11+ for the cost model",
                    "articleSection": post["category"],
                    "keywords": ", ".join(post.get("tags", [])),
                    "wordCount": post.get("words", 0),
                    "author": {
                        "@type": "Organization",
                        "name": SITE["author"],
                        "url": f"{SITE['base_url']}/about.html",
                    },
                    "publisher": {
                        "@type": "Organization",
                        "name": SITE["name"],
                        "url": f"{SITE['base_url']}/",
                    },
                    "mainEntityOfPage": {"@type": "WebPage", "@id": url},
                    "image": f"{SITE['base_url']}/assets/img/{post.get('og', 'og-default.png')}",
                },
                {
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE['base_url']}/"},
                        {
                            "@type": "ListItem",
                            "position": 2,
                            "name": post["category"],
                            "item": f"{SITE['base_url']}/#{cat_slug(post['category'])}",
                        },
                        {"@type": "ListItem", "position": 3, "name": post["title"], "item": url},
                    ],
                },
            ],
        },
        ensure_ascii=False,
    )

    mapping = {
        "SITE_NAME": SITE["name"],
        "TAGLINE": SITE["tagline"],
        "BASE_URL": SITE["base_url"],
        "REPO": SITE["repo"],
        "AUTHOR": SITE["author"],
        "LOCALE": SITE["locale"],
        "PAGE_TITLE": f"{post['title']} | {SITE['name']}",
        "ASSET_VER": SITE["asset_version"],
        "TITLE": esc(post["title"]),
        "SHORT_TITLE": esc(post["card_title"] if post.get("card_title") else post["title"]),
        "DESCRIPTION": esc(post["description"]),
        "KEYWORDS": esc(", ".join(post.get("tags", []))),
        "CANONICAL": url,
        "OG_IMAGE": post.get("og", "og-default.png"),
        "OG_IMAGE_ALT": esc(post.get("og_alt") or post.get("cover_alt") or f"{post['title']} — StackSignal"),
        "DATE_ISO": post["date"],
        "DATE_ISO_DT": iso_dt(post["date"]),
        "DATE_HUMAN": human_date(post["date"]),
        "UPDATED_ISO": post.get("updated", post["date"]),
        "UPDATED_ISO_DT": iso_dt(post.get("updated", post["date"])),
        "UPDATED_NOTE": updated_note,
        "CATEGORY": esc(post["category"]),
        "CATEGORY_SLUG": cat_slug(post["category"]),
        "READING_TIME": str(post["reading"]),
        "WORDS": f"{post.get('words', 0):,}",
        "VERIFIED_DATE": human_date(post.get("verified", post["date"])),
        "COVER": cover,
        "SUMMARY": summary,
        "CONTENT": content,
        "TAGS": tags,
        "TOC_ASIDE": toc_list_html(toc),
        "TOC_MOBILE": toc_list_html(toc),
        "AD_TOP": ad_slot("top", "ad-slot--top", "banner"),
        "AD_BOTTOM": "" if has_bottom_marker else bottom_ad,
        "AD_ASIDE": ad_slot("aside", "aside-ad", "rect"),
        "ASIDE_RELATED": aside_related(post, candidates),
        "RELATED": related_cards(post, candidates),
        "PAGER": pager_html(prev_post, next_post),
        "HEADER": header_html(),
        "FOOTER": footer_html(),
        "SUBSCRIBE": subscribe_block(),
        "HEAD_SCRIPTS": head_scripts(),
        "AFFILIATE_NOTE": affiliate_status_html(),
        "JSONLD": jsonld,
    }
    return fill(template, mapping)


# ---------------------------------------------------------------- listing page
def build_index(posts: list[dict], template: str) -> str:
    featured_post = next((p for p in posts if p.get("featured")), posts[0] if posts else None)

    cards = "\n".join(
        card_html(p, heading="h2", index=i)
        for i, p in enumerate(posts)
        if not featured_post or p["slug"] != featured_post["slug"]
    )

    counts: dict[str, int] = {cat: 0 for cat in CATEGORY_SLUGS}
    for p in posts:
        counts[p["category"]] = counts.get(p["category"], 0) + 1
    chips = [
        f'<button class="chip" id="all" type="button" data-cat="All" aria-pressed="true">All <span>{len(posts)}</span></button>'
    ]
    for cat, n in sorted(counts.items(), key=lambda kv: (-kv[1], list(CATEGORY_SLUGS).index(kv[0]))):
        chips.append(
            f'<button class="chip" id="{cat_slug(cat)}" type="button" data-cat="{esc(cat)}" aria-pressed="false">'
            f'{esc(cat)} <span>{n}</span></button>'
        )

    jsonld = json.dumps(
        {
            "@context": "https://schema.org",
            "@graph": [
                organization_node(),
                {
                    "@type": "WebSite",
                    "name": SITE["name"],
                    "url": f"{SITE['base_url']}/",
                    "description": SITE["description"],
                    "inLanguage": "en",
                    "publisher": {"@type": "Organization", "name": SITE["name"], "url": f"{SITE['base_url']}/"},
                },
                {
                    "@type": "Blog",
                    "name": SITE["name"],
                    "url": f"{SITE['base_url']}/",
                    "inLanguage": "en",
                    "publisher": {"@type": "Organization", "name": SITE["name"]},
                    "blogPost": [
                        {
                            "@type": "BlogPosting",
                            "headline": p["title"],
                            "description": p["description"],
                            "datePublished": iso_dt(p["date"]),
                            "dateModified": iso_dt(p.get("updated", p["date"])),
                            "url": f"{SITE['base_url']}/posts/{p['slug']}.html",
                            "author": {"@type": "Organization", "name": SITE["author"], "url": f"{SITE['base_url']}/about.html"},
                        }
                        for p in posts[:10]
                    ],
                },
            ],
        },
        ensure_ascii=False,
    )

    mapping = {
        "SITE_NAME": SITE["name"],
        "TAGLINE": SITE["tagline"],
        "BASE_URL": SITE["base_url"],
        "REPO": SITE["repo"],
        "LOCALE": SITE["locale"],
        "AUTHOR": SITE["author"],
        "PAGE_TITLE": f"{SITE['name']} — {SITE['tagline']}",
        "DESCRIPTION": esc(SITE["description"]),
        "ASSET_VER": SITE["asset_version"],
        "POST_COUNT": str(len(posts)),
        "POST_COUNT_LABEL": f"{len(posts)} post" + ("" if len(posts) == 1 else "s"),
        "GRID_HIDDEN": "hidden" if not cards else "",
        "UPDATED_HUMAN": human_date(posts[0]["date"] if posts else meta_updated()),
        "EMPTY_TEXT": (
            "The first benchmark is being written. Check back shortly."
            if not posts
            else "No posts match that search yet. Try a broader term."
        ),
        "EMPTY_HIDDEN": "hidden" if posts else "",
        "CATEGORIES": "\n        ".join(chips),
        "FEATURED": featured_html(featured_post),
        "CARDS": cards,
        "AD_INDEX": ad_slot("index", "ad-slot--inline", "banner"),
        "HEADER": header_html(),
        "FOOTER": footer_html(),
        "SUBSCRIBE": subscribe_block(),
        "HEAD_SCRIPTS": head_scripts(),
        "JSONLD": jsonld,
    }
    return fill(template, mapping)


# ---------------------------------------------------------------- fixed pages
def build_page(page: dict, template: str) -> str:
    fragment = (ROOT / page["fragment"]).read_text(encoding="utf-8")
    fragment = fragment.replace("<!--AFFILIATE-DISCLOSURE-->", affiliate_status_html())
    fragment = fragment.replace("<!--CONTACT-EMAIL-->", contact_email_html())
    url = f"{SITE['base_url']}/{page['slug']}.html"
    jsonld = json.dumps(
        {
            "@context": "https://schema.org",
            "@type": page.get("schema", "WebPage"),
            "@id": url,
            "name": page["title"],
            "description": page["description"],
            "url": url,
            "inLanguage": "en",
            "dateModified": page["date"],
            "isPartOf": {"@type": "WebSite", "name": SITE["name"], "url": f"{SITE['base_url']}/"},
            "publisher": organization_node(),
        },
        ensure_ascii=False,
    )
    mapping = {
        "SITE_NAME": SITE["name"],
        "TAGLINE": SITE["tagline"],
        "BASE_URL": SITE["base_url"],
        "REPO": SITE["repo"],
        "AUTHOR": SITE["author"],
        "LOCALE": SITE["locale"],
        "PAGE_TITLE": f"{page['title']} | {SITE['name']}",
        "ASSET_VER": SITE["asset_version"],
        "TITLE": page["title"],
        "DESCRIPTION": esc(page["description"]),
        "CANONICAL": url,
        "DATE_ISO": page["date"],
        "DATE_HUMAN": human_date(page["date"]),
        "UPDATED_HUMAN": human_date(page["date"]),
        "CONTENT": fragment,
        "HEADER": header_html(),
        "FOOTER": footer_html(),
        "HEAD_SCRIPTS": head_scripts(),
        "JSONLD": jsonld,
    }
    return fill(template, mapping)


def build_tool(tool: dict, template: str) -> str:
    """A standalone tool page: same chrome as the site, own schema, no article metadata."""
    fragment = (ROOT / tool["fragment"]).read_text(encoding="utf-8")
    url = site_url(tool["url"])
    site_node = {"@type": "WebSite", "name": SITE["name"], "url": f"{SITE['base_url']}/"}
    if tool["schema"] == "WebApplication":
        node = {
            "@type": "WebApplication",
            "@id": url,
            "name": tool["title"],
            "description": tool["description"],
            "url": url,
            "applicationCategory": "BusinessApplication",
            "operatingSystem": "Any browser",
            "browserRequirements": "Requires JavaScript; no account and no server call",
            "isAccessibleForFree": True,
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
            "inLanguage": "en",
            "dateModified": tool["date"],
            "isPartOf": site_node,
            "publisher": organization_node(),
        }
    else:
        node = {
            "@type": "CollectionPage",
            "@id": url,
            "name": tool["title"],
            "description": tool["description"],
            "url": url,
            "inLanguage": "en",
            "dateModified": tool["date"],
            "isPartOf": site_node,
            "publisher": organization_node(),
            "hasPart": [
                {"@type": "WebApplication", "name": t["title"], "url": site_url(t["url"])}
                for t in TOOLS if t["schema"] == "WebApplication"
            ],
        }
    jsonld = json.dumps({"@context": "https://schema.org", "@graph": [node]}, ensure_ascii=False)
    mapping = {
        "SITE_NAME": SITE["name"],
        "TAGLINE": SITE["tagline"],
        "BASE_URL": SITE["base_url"],
        "REPO": SITE["repo"],
        "AUTHOR": SITE["author"],
        "LOCALE": SITE["locale"],
        "PAGE_TITLE": f"{tool['title']} | {SITE['name']}",
        "ASSET_VER": SITE["asset_version"],
        "TITLE": esc(tool["title"]),
        "DESCRIPTION": esc(tool["description"]),
        "CANONICAL": url,
        "DATE_ISO": tool["date"],
        "DATE_HUMAN": human_date(tool["date"]),
        "BYLINE_NOTE": esc(tool["byline_note"]),
        "CONTENT": fragment,
        "HEADER": header_html(),
        "FOOTER": footer_html(),
        "HEAD_SCRIPTS": head_scripts(),
        "JSONLD": jsonld,
    }
    return fill(template, mapping)


def contact_email_html() -> str:
    """Email block for the contact page.

    With no address configured the section still says something true and useful
    instead of leaving an empty "Email" heading on the page a reviewer sees.
    """
    if not CONTACT_EMAIL:
        return (
            "<p>No public email address is published on this site yet. If you need a private "
            "channel, open an issue that says so and contains no personal details; a private "
            "thread is opened from there, usually the same day.</p>"
        )
    return (
        f'<p><strong>Email:</strong> <a href="mailto:{esc(CONTACT_EMAIL)}">{esc(CONTACT_EMAIL)}</a>. '
        "Use it for privacy requests, data corrections and anything that should not sit in a public "
        "issue. It reaches the same person who answers the issue tracker.</p>"
    )


def organization_node() -> dict:
    """Organization schema shared by the listing and fixed pages (E-E-A-T)."""
    node = {
        "@type": "Organization",
        "name": SITE["name"],
        "url": f"{SITE['base_url']}/",
        "logo": f"{SITE['base_url']}/assets/img/og-default.png",
        "description": SITE["description"],
        "foundingDate": SITE["founded"],
        "sameAs": [SITE["repo"]],
        "contactPoint": {
            "@type": "ContactPoint",
            "contactType": "editorial",
            "url": f"{SITE['base_url']}/contact.html",
            "availableLanguage": ["English"],
        },
    }
    if CONTACT_EMAIL:
        node["email"] = CONTACT_EMAIL
    return node


# ---------------------------------------------------------------- sitemap / feed
def build_sitemap(posts: list[dict]) -> str:
    urls = [
        f"""  <url>
    <loc>{SITE['base_url']}/</loc>
    <lastmod>{posts[0].get('updated', posts[0]['date']) if posts else meta_updated()}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>1.0</priority>
  </url>"""
    ]
    for p in posts:
        urls.append(
            f"""  <url>
    <loc>{SITE['base_url']}/posts/{p['slug']}.html</loc>
    <lastmod>{p.get('updated', p['date'])}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.9</priority>
  </url>"""
        )
    for page in PAGES:
        urls.append(
            f"""  <url>
    <loc>{SITE['base_url']}/{page['slug']}.html</loc>
    <lastmod>{page['date']}</lastmod>
    <changefreq>yearly</changefreq>
    <priority>0.3</priority>
  </url>"""
        )
    for tool in TOOLS:
        urls.append(
            f"""  <url>
    <loc>{site_url(tool['url'])}</loc>
    <lastmod>{tool['date']}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>{tool['priority']}</priority>
  </url>"""
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )


def build_feed(posts: list[dict]) -> str:
    def item(p: dict) -> str:
        return f"""  <item>
    <title>{esc(p['title'])}</title>
    <link>{SITE['base_url']}/posts/{p['slug']}.html</link>
    <guid isPermaLink="true">{SITE['base_url']}/posts/{p['slug']}.html</guid>
    <pubDate>{datetime.strptime(p['date'], '%Y-%m-%d').strftime('%a, %d %b %Y')} 09:00:00 +0000</pubDate>
    <category>{esc(p['category'])}</category>
    <author>noreply@soliarkim-afk.github.io ({esc(SITE['author'])})</author>
    <description>{esc(p['description'])}</description>
    <content:encoded><![CDATA[<p>{esc(p['description'])}</p>]]></content:encoded>
  </item>"""

    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" '
        'xmlns:content="http://purl.org/rss/1.0/modules/content/">\n'
        "<channel>\n"
        f"  <title>{esc(SITE['name'])} — {esc(SITE['tagline'])}</title>\n"
        f"  <link>{SITE['base_url']}/</link>\n"
        f"  <description>{esc(SITE['description'])}</description>\n"
        "  <language>en-us</language>\n"
        f"  <copyright>© {datetime.now().year} {esc(SITE['name'])}</copyright>\n"
        f"  <lastBuildDate>{datetime.now().astimezone().strftime('%a, %d %b %Y %H:%M:%S %z')}</lastBuildDate>\n"
        f'  <atom:link href="{SITE["base_url"]}/feed.xml" rel="self" type="application/rss+xml"/>\n'
        + "\n".join(item(p) for p in posts)
        + "\n</channel>\n</rss>\n"
    )


def build_robots() -> str:
    return (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /drafts/\n"
        "Disallow: /research/\n"
        "\n"
        f"Sitemap: {SITE['base_url']}/sitemap.xml\n"
    )


def build_404(template: str) -> str:
    return fill(
        template,
        {
            "SITE_NAME": SITE["name"],
            "TAGLINE": SITE["tagline"],
            "BASE_URL": SITE["base_url"],
            "REPO": SITE["repo"],
            "AUTHOR": SITE["author"],
            "ASSET_VER": SITE["asset_version"],
            "YEAR": SITE["founded"],
            "HEADER": header_html(),
            "FOOTER": footer_html(),
            "HEAD_SCRIPTS": head_scripts(),
        },
    )


# ---------------------------------------------------------------- validation
def load_posts() -> list[dict]:
    data = json.loads(POSTS_JSON.read_text(encoding="utf-8"))
    posts = data["posts"] if isinstance(data, dict) else data
    posts.sort(key=lambda p: p["date"], reverse=True)
    for p in posts:
        raw = (ROOT / p["fragment"]).read_text(encoding="utf-8")
        p["reading"] = reading_minutes(raw)
        p["words"] = word_count(raw)
        p.setdefault("og", "og-default.png")
        p.setdefault("cover", "cover-default.jpg")
    return posts


def meta_updated() -> str:
    data = json.loads(POSTS_JSON.read_text(encoding="utf-8"))
    if isinstance(data, dict) and data.get("updated"):
        return data["updated"]
    return date.today().isoformat()


def check(posts: list[dict]) -> list[str]:
    problems: list[str] = []
    slugs = set()
    for p in posts:
        for key in ["slug", "title", "description", "date", "category", "fragment"]:
            if not p.get(key):
                problems.append(f"{p.get('slug', '?')}: missing '{key}'")
        if p["slug"] in slugs:
            problems.append(f"duplicate slug: {p['slug']}")
        slugs.add(p["slug"])
        if not re.fullmatch(r"[a-z0-9-]+", p["slug"]):
            problems.append(f"{p['slug']}: slug must be lowercase letters, digits and hyphens")
        frag = ROOT / p["fragment"]
        if not frag.exists():
            problems.append(f"{p['slug']}: body file missing ({p['fragment']})")
            continue
        text = frag.read_text(encoding="utf-8")
        toc, _ = extract_toc(text)
        if not toc:
            problems.append(f"{p['slug']}: no <h2> headings")
        if word_count(text) < 600:
            problems.append(f"{p['slug']}: body under 600 words ({word_count(text)})")
        for img in re.findall(r'src="([^"]+)"', text):
            if img.startswith("http") or img.startswith("data:"):
                continue
            if not (ROOT / img.lstrip("/")).exists():
                problems.append(f"{p['slug']}: missing image ({img})")
        if "{{" in text:
            problems.append(f"{p['slug']}: unresolved template variable in body")
        if not p.get("tags"):
            problems.append(f"{p['slug']}: no tags")
        if p["category"] not in CATEGORY_SLUGS:
            problems.append(f"{p['slug']}: category '{p['category']}' not in CATEGORY_SLUGS")
        for f in (p.get("cover"), p.get("og")):
            if f and not (ROOT / "assets" / "img" / f).exists():
                problems.append(f"{p['slug']}: image file missing (assets/img/{f})")
        if KOREAN_RE.search(text):
            line = next(
                i for i, ln in enumerate(text.splitlines(), 1) if KOREAN_RE.search(ln)
            )
            problems.append(f"{p['slug']}: non-English characters in body (line {line})")
    for page in PAGES:
        frag = ROOT / page["fragment"]
        if not frag.exists():
            problems.append(f"{page['slug']}: page body missing")
        elif KOREAN_RE.search(frag.read_text(encoding="utf-8")):
            problems.append(f"{page['slug']}: non-English characters in page body")
    for tool in TOOLS:
        frag = ROOT / tool["fragment"]
        if not frag.exists():
            problems.append(f"{tool['file']}: tool body missing ({tool['fragment']})")
            continue
        text = frag.read_text(encoding="utf-8")
        if KOREAN_RE.search(text):
            problems.append(f"{tool['file']}: non-English characters in tool body")
        if "{{" in text:
            problems.append(f"{tool['file']}: unresolved template variable in tool body")
        if not tool["url"].startswith("/tools/"):
            problems.append(f"{tool['file']}: tool url must live under /tools/")
    # Affiliate registry: valid JSON, https URLs, and domains for every vendor.
    try:
        vendors = load_affiliates()
    except (json.JSONDecodeError, OSError) as exc:
        problems.append(f"data/affiliates.json does not parse: {exc}")
        vendors = []
    for vendor in vendors:
        name = vendor.get("name", "?")
        official = str(vendor.get("official_url") or "")
        affiliate = vendor.get("affiliate_url")
        if not official.startswith("https://"):
            problems.append(f"affiliate {name}: official_url must be https")
        if affiliate is not None and affiliate != "" and not str(affiliate).startswith("https://"):
            problems.append(f"affiliate {name}: affiliate_url must be https or null")
        if not vendor.get("domains"):
            problems.append(f"affiliate {name}: no domains listed for link matching")
    return problems


# ---------------------------------------------------------------- main
def main() -> None:
    posts = load_posts()
    problems = check(posts)
    if problems:
        print("Validation failed:")
        for p in problems:
            print("  -", p)
        raise SystemExit(1)
    if "--check" in sys.argv:
        print(f"OK: {len(posts)} post(s)")
        return

    index_tpl = INDEX_TEMPLATE.read_text(encoding="utf-8")
    post_tpl = POST_TEMPLATE.read_text(encoding="utf-8")
    page_tpl = PAGE_TEMPLATE.read_text(encoding="utf-8")
    tool_tpl = TOOL_TEMPLATE.read_text(encoding="utf-8")
    notfound_tpl = NOT_FOUND_TEMPLATE.read_text(encoding="utf-8")
    POSTS_DIR.mkdir(exist_ok=True)
    (ROOT / "tools").mkdir(exist_ok=True)

    outputs: dict[Path, str] = {}
    outputs[ROOT / "index.html"] = build_index(posts, index_tpl)
    for p in posts:
        outputs[POSTS_DIR / f"{p['slug']}.html"] = build_post(p, posts, post_tpl)
    for page in PAGES:
        outputs[ROOT / f"{page['slug']}.html"] = build_page(page, page_tpl)
    for tool in TOOLS:
        outputs[ROOT / tool["file"]] = build_tool(tool, tool_tpl)
    outputs[ROOT / "404.html"] = build_404(notfound_tpl)
    outputs[ROOT / "sitemap.xml"] = build_sitemap(posts)
    outputs[ROOT / "feed.xml"] = build_feed(posts)
    outputs[ROOT / "robots.txt"] = build_robots()

    for path, text in outputs.items():
        if path.suffix == ".html":
            # Link policy: live vendor links become affiliate links (sponsored),
            # and every off-site link gets noopener + noreferrer.
            text = apply_affiliate_links(text)
            text = apply_external_rel(text)
        if KOREAN_RE.search(text):
            raise SystemExit(f"Refusing to write {path.name}: non-English characters found")
        path.write_text(text, encoding="utf-8")

    print(f"Built {len(posts)} post(s) and {len(PAGES)} page(s)")
    for p in posts:
        print(f"  - posts/{p['slug']}.html ({human_date(p['date'])}, {p['reading']} min, {p['words']} words)")
    for page in PAGES:
        print(f"  - {page['slug']}.html")
    for tool in TOOLS:
        print(f"  - {tool['file']}")


if __name__ == "__main__":
    main()
