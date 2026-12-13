#!/usr/bin/env python3
"""줍줍레터 — 정적 블로그 빌드 스크립트 (외부 라이브러리 없음)

사용법
------
    python3 build.py            # index.html · posts/*.html · sitemap.xml · feed.xml 생성
    python3 build.py --check    # 메타데이터·본문 검증만 하고 파일은 쓰지 않음

새 글 추가 절차 (매일 10:30 스케줄 작업이 그대로 따르면 되는 순서)
------------------------------------------------------------------
1. content/posts/<slug>.html 에 본문 조각을 쓴다.
   - <h2 id="...">, <h3 id="..."> 처럼 id를 반드시 붙인다 (목차 자동 생성용)
   - 광고 위치를 잡고 싶으면 <!--AD:MID--> 같은 마커를 넣는다 (선택)
2. data/posts.json 에 그 글의 메타데이터를 추가한다.
   - slug, title, description, summary[], date, category, tags[], cover, og, fragment
3. python3 build.py 로 빌드한 뒤 커밋·푸시한다.

파일 구조
---------
templates/index.html   목록 페이지 템플릿
templates/post.html    글 페이지 템플릿
content/posts/*.html   글 본문 조각 (템플릿에 삽입됨)
data/posts.json        글 메타데이터 (이 파일이 유일한 목록 원본)
assets/                css · js · 이미지
"""

from __future__ import annotations

import html
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# ---------------------------------------------------------------- 사이트 설정
SITE = {
    "name": "줍줍레터",
    "tagline": "생활 혜택·공모전·쇼핑 정보를 매일 아침 정리합니다",
    "description": (
        "공공기관 무료 이벤트, 마감 임박 공모전, 쇼핑 리뷰 노하우를 "
        "공식 공고를 확인해 정리하는 정보 블로그입니다."
    ),
    "base_url": "https://soliarkim-afk.github.io",
    "repo": "https://github.com/soliarkim-afk/soliarkim-afk.github.io",
    "author": "줍줍레터 편집부",
    "lang": "ko",
    # 애드센스 승인 후 아래 두 값을 채우면 자리 표시가 실제 광고 유닛으로 바뀐다.
    # 예: "ca-pub-1234567890123456" / {"top": "1111111111", "mid": "2222222222",
    #     "bottom": "3333333333", "aside": "4444444444"}
    "adsense_client": "",
    "adsense_slots": {},
    "ga_id": "",  # 예: "G-XXXXXXXXXX" (비워 두면 GA 스크립트를 넣지 않는다)
}

CATEGORY_SLUGS = {
    "혜택·이벤트": "benefits",
    "공모전": "contests",
    "쇼핑": "shopping",
    "생활정보": "life",
    "금융": "finance",
    "여행": "travel",
}

POSTS_JSON = ROOT / "data" / "posts.json"
INDEX_TEMPLATE = ROOT / "templates" / "index.html"
POST_TEMPLATE = ROOT / "templates" / "post.html"
PAGE_TEMPLATE = ROOT / "templates" / "page.html"
POSTS_DIR = ROOT / "posts"

# 고정 페이지(소개·개인정보 처리방침). 본문은 content/pages/ 아래에 있다.
PAGES = [
    {
        "slug": "about",
        "title": "블로그 소개",
        "description": "줍줍레터가 무엇을 다루고, 어떤 기준으로 글을 쓰는지 소개합니다.",
        "fragment": "content/pages/about.html",
        "date": "2026-12-13",
    },
    {
        "slug": "privacy",
        "title": "개인정보 처리방침",
        "description": "줍줍레터의 쿠키·광고·접속 기록 처리 방침을 안내합니다.",
        "fragment": "content/pages/privacy.html",
        "date": "2026-12-13",
    },
]

WEEKDAYS = ["월", "화", "수", "목", "금", "토", "일"]


# ---------------------------------------------------------------- 유틸
def strip_tags(text: str) -> str:
    text = re.sub(r"<script[\s\S]*?</script>", " ", text)
    text = re.sub(r"<style[\s\S]*?</style>", " ", text)
    text = re.sub(r"<[^>]+>", " ", text)
    return html.unescape(re.sub(r"\s+", " ", text)).strip()


def human_date(iso: str) -> str:
    d = datetime.strptime(iso, "%Y-%m-%d").date()
    return f"{d.year}년 {d.month}월 {d.day}일 ({WEEKDAYS[d.weekday()]})"


def iso_dt(iso: str, hour: int = 9) -> str:
    d = datetime.strptime(iso, "%Y-%m-%d")
    return d.replace(hour=hour, minute=30).strftime("%Y-%m-%dT%H:%M:%S+09:00")


def cat_slug(category: str) -> str:
    return CATEGORY_SLUGS.get(category, re.sub(r"[^a-z0-9]+", "-", category.lower()).strip("-") or "etc")


def reading_minutes(text: str) -> int:
    chars = len(re.sub(r"\s", "", strip_tags(text)))
    return max(1, round(chars / 480))


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def fill(template: str, mapping: dict[str, str]) -> str:
    out = template
    for key, value in mapping.items():
        out = out.replace("{{" + key + "}}", value)
    leftover = re.findall(r"\{\{[A-Z0-9_]+\}\}", out)
    if leftover:
        raise SystemExit(f"치환되지 않은 템플릿 변수: {sorted(set(leftover))}")
    return out


# ---------------------------------------------------------------- 광고
def adsense_head() -> str:
    client = SITE["adsense_client"].strip()
    if not client:
        return (
            "<!-- Google AdSense: 승인 후 build.py 의 SITE['adsense_client'] 값만 채우면\n"
            "     이 주석이 로더 스크립트로 바뀝니다.\n"
            f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={client}"\n'
            '        crossorigin="anonymous"></script> -->'
        )
    script = (
        f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={client}"'
        ' crossorigin="anonymous"></script>'
    )
    if SITE["ga_id"]:
        script += (
            f'\n<script async src="https://www.googletagmanager.com/gtag/js?id={SITE["ga_id"]}"></script>\n'
            f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}"
            f"gtag('js',new Date());gtag('config','{SITE['ga_id']}');</script>"
        )
    return script


def ad_slot(position: str, extra_class: str = "", height: str = "banner") -> str:
    """광고 자리. client/slot 값이 없으면 점선 자리 표시만 남긴다."""
    client = SITE["adsense_client"].strip()
    slot_id = str(SITE["adsense_slots"].get(position, "")).strip()
    classes = f"ad-slot ad-slot--{height} ad-slot--label {extra_class}".strip()
    if not client or not slot_id:
        return (
            f'<div class="{classes}" data-ad-pos="{position}" aria-hidden="true">'
            f"advertisement</div>"
        )
    return (
        f'<div class="{classes}" data-ad-pos="{position}">\n'
        '  <ins class="adsbygoogle" style="display:block"\n'
        f'       data-ad-client="{client}" data-ad-slot="{slot_id}"\n'
        '       data-ad-format="auto" data-full-width-responsive="true"></ins>\n'
        "  <script>(adsbygoogle=window.adsbygoogle||[]).push({});</script>\n"
        "</div>"
    )


# ---------------------------------------------------------------- 목차
def extract_toc(fragment: str) -> list[tuple[int, str, str]]:
    """(레벨, id, 텍스트) 목록. id가 없으면 부여하고 fragment를 고쳐 쓴다."""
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


# ---------------------------------------------------------------- 카드
def card_html(post: dict, *, heading: str = "h3", css: str = "", index: int = 0) -> str:
    url = f"{SITE['base_url']}/posts/{post['slug']}.html"
    cover = post.get("cover") or "thumb-default.jpg"
    tags = " ".join(post.get("tags", []))
    excerpt = post.get("excerpt") or post["description"]
    eager = 'loading="eager" fetchpriority="high"' if index == 0 else 'loading="lazy"'
    return f"""<li class="card {css}" data-card data-cat="{esc(post['category'])}"
    data-title="{esc(post['title'])}" data-tags="{esc(tags)}" data-excerpt="{esc(excerpt)}">
  <div class="card__media">
    <img src="{SITE['base_url']}/assets/img/{esc(cover)}" alt="" width="800" height="450" {eager} decoding="async">
  </div>
  <div class="card__body">
    <span class="card__cat">{esc(post['category'])}</span>
    <{heading} class="card__title"><a href="{url}">{esc(post['title'])}</a></{heading}>
    <p class="card__excerpt">{esc(excerpt)}</p>
    <div class="card__foot">
      <time datetime="{post['date']}">{human_date(post['date'])}</time>
      <span class="sep">·</span><span>{post['reading']}분</span>
    </div>
  </div>
</li>"""


def featured_html(post: dict) -> str:
    if not post:
        return ""
    url = f"{SITE['base_url']}/posts/{post['slug']}.html"
    cover = post.get("cover") or "thumb-default.jpg"
    return f"""<a class="featured" id="featured" href="{url}"
   data-cat="{esc(post['category'])}" data-title="{esc(post['title'])}">
  <div class="featured__media">
    <img src="{SITE['base_url']}/assets/img/{esc(cover)}" alt="" width="800" height="450"
         fetchpriority="high" decoding="async">
  </div>
  <div class="featured__body">
    <span class="card__cat">대표 글 · {esc(post['category'])}</span>
    <h2>{esc(post['title'])}</h2>
    <p class="card__excerpt">{esc(post.get('excerpt') or post['description'])}</p>
    <div class="card__foot">
      <time datetime="{post['date']}">{human_date(post['date'])}</time>
      <span class="sep">·</span><span>읽는 데 약 {post['reading']}분</span>
    </div>
  </div>
</a>"""


def related_cards(post: dict, others: list[dict], limit: int = 2) -> str:
    if not others:
        return ""
    cards = "\n".join(card_html(p, heading="h3") for p in others[:limit])
    return f"""<section class="related" aria-labelledby="related-title">
  <div class="section-head"><h2 id="related-title">함께 읽으면 좋은 글</h2>
  <a href="{SITE['base_url']}/">전체 글 보기 →</a></div>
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
    return f'<nav class="aside-card" aria-label="관련 글"><h2>관련 글</h2><ul>{items}</ul></nav>'


def pager_html(post: dict, prev_post: dict | None, next_post: dict | None) -> str:
    parts = []
    if prev_post:
        parts.append(
            f'<a href="{SITE["base_url"]}/posts/{prev_post["slug"]}.html">'
            f'<span>← 이전 글</span><strong>{esc(prev_post["title"])}</strong></a>'
        )
    if next_post:
        parts.append(
            f'<a href="{SITE["base_url"]}/posts/{next_post["slug"]}.html">'
            f'<span>다음 글 →</span><strong>{esc(next_post["title"])}</strong></a>'
        )
    return f'<nav class="pager" aria-label="이전·다음 글">{"".join(parts)}</nav>' if parts else ""


def subscribe_block() -> str:
    return f"""<section class="subscribe">
  <h2>새 글이 올라오면 가장 먼저 받아보세요</h2>
  <p>매일 오전 10시 30분, 마감이 남은 혜택과 공모전만 골라 정리합니다. RSS 리더에 주소를 넣으면 알림을 받을 수 있습니다.</p>
  <div class="subscribe__actions">
    <a class="btn btn--primary" href="{SITE['base_url']}/feed.xml">RSS로 구독하기</a>
    <a class="btn" href="{SITE['repo']}">저장소 보기</a>
  </div>
</section>"""


# ---------------------------------------------------------------- 헤더·푸터
def header_html() -> str:
    return f"""<header class="site-header">
  <div class="wrap site-header__inner">
    <a class="brand" href="{SITE['base_url']}/"><span class="brand__mark" aria-hidden="true">줍</span>{SITE['name']}<span class="brand__tag">생활 혜택 큐레이션</span></a>
    <nav class="nav" aria-label="주요 메뉴">
      <a href="{SITE['base_url']}/">홈</a>
      <a href="{SITE['base_url']}/#benefits"><span class="nav__label">혜택</span><span aria-hidden="true">🎁</span></a>
      <a href="{SITE['base_url']}/#contests"><span class="nav__label">공모전</span><span aria-hidden="true">🏆</span></a>
      <a href="{SITE['base_url']}/#shopping"><span class="nav__label">쇼핑</span><span aria-hidden="true">🛍️</span></a>
      <button type="button" data-search-jump="{SITE['base_url']}/#search" aria-label="글 검색">
        <svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"></circle><path d="m20 20-3.5-3.5"></path></svg>
      </button>
      <button class="icon-btn theme-toggle" type="button" data-theme-toggle aria-label="다크 모드로 보기" aria-pressed="false">
        <svg class="icon-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8Z"></path></svg>
        <svg class="icon-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true" style="display:none"><circle cx="12" cy="12" r="4.2"></circle><path d="M12 2v2.4M12 19.6V22M2 12h2.4M19.6 12H22M4.9 4.9l1.7 1.7M17.4 17.4l1.7 1.7M19.1 4.9l-1.7 1.7M6.6 17.4l-1.7 1.7"></path></svg>
      </button>
    </nav>
  </div>
</header>"""


def footer_html() -> str:
    return f"""<footer class="site-footer">
  <div class="wrap site-footer__grid">
    <div>
      <a class="site-footer__brand" href="{SITE['base_url']}/"><span class="brand__mark" aria-hidden="true">줍</span>{SITE['name']}</a>
      <p>{SITE['tagline']}. 공공기관 공고와 주최 측 공지, 공식 안내문을 확인해 정리하고, 확인한 날짜를 글마다 밝힙니다.</p>
      <p>운영: {SITE['author']}</p>
    </div>
    <div>
      <h2>카테고리</h2>
      <ul>
        <li><a href="{SITE['base_url']}/#benefits">혜택·이벤트</a></li>
        <li><a href="{SITE['base_url']}/#contests">공모전</a></li>
        <li><a href="{SITE['base_url']}/#shopping">쇼핑</a></li>
        <li><a href="{SITE['base_url']}/sitemap.xml">사이트맵</a></li>
      </ul>
    </div>
    <div>
      <h2>구독과 문의</h2>
      <ul>
        <li><a href="{SITE['base_url']}/feed.xml">RSS 피드</a></li>
        <li><a href="{SITE['base_url']}/about.html">블로그 소개</a></li>
        <li><a href="{SITE['base_url']}/privacy.html">개인정보 처리방침</a></li>
        <li><a href="{SITE['repo']}/issues">정보 정정 요청</a></li>
      </ul>
    </div>
  </div>
  <div class="wrap site-footer__legal">
    <p>© <span data-year>2026</span> {SITE['name']}. 이 블로그의 글은 정보 제공 목적이며, 게재된 행사·공모전·상품 정보는 주최 측 사정으로 변경될 수 있습니다.</p>
    <p>일부 글에는 제휴 링크나 광고가 포함될 수 있으며, 그 경우 본문에 별도로 표시합니다.</p>
  </div>
</footer>"""


# ---------------------------------------------------------------- 글 페이지
def build_post(post: dict, all_posts: list[dict], template: str) -> str:
    fragment_path = ROOT / post["fragment"]
    fragment = fragment_path.read_text(encoding="utf-8")
    toc, fragment = extract_toc(fragment)
    url = f"{SITE['base_url']}/posts/{post['slug']}.html"

    # 광고: 조각에 마커가 있으면 그 위치에, 없으면 기본 위치(중간=두 번째 h2 앞,
    # 하단=본문 끝)에 넣는다. 글마다 광고가 두 번 들어가는 일을 막는다.
    has_mid_marker = "<!--AD:MID-->" in fragment
    has_bottom_marker = "<!--AD:BOTTOM-->" in fragment

    content = fragment.replace("<!--AD:MID-->", ad_slot("mid", "ad-slot--inline", "banner"))
    content = content.replace("<!--AD:BOTTOM-->", ad_slot("bottom", "ad-slot--inline", "banner"))

    if not has_mid_marker:
        h2_positions = [m.start() for m in re.finditer(r"<h2\b", content)]
        if len(h2_positions) >= 2:
            pos = h2_positions[1]
            content = content[:pos] + ad_slot("mid", "ad-slot--inline", "banner") + "\n\n" + content[pos:]

    cover = ""
    if post.get("cover"):
        cover = (
            f'<figure class="article__cover">'
            f'<img src="{SITE["base_url"]}/assets/img/{esc(post["cover"])}" alt="{esc(post.get("cover_alt", ""))}" '
            f'width="800" height="450" fetchpriority="high" decoding="async">'
            f'{f"<figcaption>{esc(post['cover_caption'])}</figcaption>" if post.get("cover_caption") else ""}'
            f"</figure>"
        )

    summary = ""
    if post.get("summary"):
        items = "".join(f"<li>{html.unescape(s)}</li>" for s in post["summary"])
        summary = f'<div class="summary"><h2>한눈에 보기</h2><ul>{items}</ul></div>'

    tags = "".join(
        f'<a class="tag" href="{SITE["base_url"]}/#search">{esc(t)}</a>' for t in post.get("tags", [])
    )

    # 관련 글: 태그 겹침 → 같은 카테고리 → 최신순
    def score(other: dict) -> tuple[int, int, str]:
        overlap = len(set(post.get("tags", [])) & set(other.get("tags", [])))
        same_cat = 1 if other["category"] == post["category"] else 0
        return (overlap, same_cat, other["date"])

    candidates = sorted(
        [p for p in all_posts if p["slug"] != post["slug"]],
        key=score,
        reverse=True,
    )
    candidates = [p for p in candidates if score(p)[0] or score(p)[1]][:3]
    if not candidates:
        candidates = [p for p in sorted(all_posts, key=lambda p: p["date"], reverse=True) if p["slug"] != post["slug"]][:3]

    ordered = sorted(all_posts, key=lambda p: p["date"])
    idx = next(i for i, p in enumerate(ordered) if p["slug"] == post["slug"])
    prev_post = ordered[idx - 1] if idx > 0 else None
    next_post = ordered[idx + 1] if idx + 1 < len(ordered) else None

    updated_note = ""
    if post.get("updated") and post["updated"] != post["date"]:
        updated_note = f'<span>·</span><span>{human_date(post["updated"])} 업데이트</span>'

    jsonld = json.dumps(
        {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "Article",
                    "headline": post["title"],
                    "description": post["description"],
                    "datePublished": iso_dt(post["date"]),
                    "dateModified": iso_dt(post.get("updated", post["date"])),
                    "inLanguage": "ko",
                    "articleSection": post["category"],
                    "keywords": ", ".join(post.get("tags", [])),
                    "author": {"@type": "Organization", "name": SITE["author"]},
                    "publisher": {"@type": "Organization", "name": SITE["name"]},
                    "mainEntityOfPage": {"@type": "WebPage", "@id": url},
                    "image": f"{SITE['base_url']}/assets/img/{post.get('og', 'og-default.jpg')}",
                },
                {
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "홈", "item": f"{SITE['base_url']}/"},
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
        indent=None,
    )

    mapping = {
        "SITE_NAME": SITE["name"],
        "BASE_URL": SITE["base_url"],
        "REPO": SITE["repo"],
        "AUTHOR": SITE["author"],
        "PAGE_TITLE": f"{post['title']} | {SITE['name']}",
        "TITLE": esc(post["title"]),
        "SHORT_TITLE": esc(post["card_title"] if post.get("card_title") else post["title"]),
        "DESCRIPTION": esc(post["description"]),
        "KEYWORDS": esc(", ".join(post.get("tags", []))),
        "CANONICAL": url,
        "OG_IMAGE": post.get("og", "og-default.jpg"),
        "DATE_ISO": post["date"],
        "DATE_HUMAN": human_date(post["date"]),
        "UPDATED_ISO": post.get("updated", post["date"]),
        "UPDATED_NOTE": updated_note,
        "CATEGORY": esc(post["category"]),
        "CATEGORY_SLUG": cat_slug(post["category"]),
        "READING_TIME": str(post["reading"]),
        "VERIFIED_DATE": human_date(post.get("verified", post["date"])),
        "COVER": cover,
        "SUMMARY": summary,
        "CONTENT": content,
        "TAGS": tags,
        "AD_TOP": ad_slot("top", "ad-slot--top", "banner"),
        # 본문에 하단 마커가 이미 있으면 템플릿 쪽 하단 광고는 비운다(중복 방지)
        "AD_BOTTOM": "" if has_bottom_marker else ad_slot("bottom", "ad-slot--inline", "banner"),
        "AD_ASIDE": ad_slot("aside", "aside-ad", "rect"),
        "ASIDE_RELATED": aside_related(post, candidates),
        "RELATED": related_cards(post, candidates),
        "PAGER": pager_html(post, prev_post, next_post),
        "HEADER": header_html(),
        "FOOTER": footer_html(),
        "SUBSCRIBE": subscribe_block(),
        "ADSENSE_HEAD": adsense_head(),
        "JSONLD": jsonld,
    }
    return fill(template, mapping)


# ---------------------------------------------------------------- 목록 페이지
def build_index(posts: list[dict], template: str) -> str:
    featured_post = next((p for p in posts if p.get("featured")), posts[0] if posts else None)

    cards = "\n".join(
        card_html(p, heading="h2", index=i)
        for i, p in enumerate(posts)
        if not featured_post or p["slug"] != featured_post["slug"]
    )

    counts: dict[str, int] = {}
    for p in posts:
        counts[p["category"]] = counts.get(p["category"], 0) + 1
    chips = ['<button class="chip" type="button" data-cat="전체" aria-pressed="true">전체 '
             f"{len(posts)}</button>"]
    for cat, n in sorted(counts.items(), key=lambda kv: -kv[1]):
        chips.append(
            f'<button class="chip" type="button" data-cat="{esc(cat)}" aria-pressed="false">'
            f"{esc(cat)} {n}</button>"
        )

    jsonld = json.dumps(
        {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "WebSite",
                    "name": SITE["name"],
                    "url": f"{SITE['base_url']}/",
                    "description": SITE["description"],
                    "inLanguage": "ko",
                    "publisher": {"@type": "Organization", "name": SITE["name"]},
                },
                {
                    "@type": "Blog",
                    "name": SITE["name"],
                    "url": f"{SITE['base_url']}/",
                    "blogPost": [
                        {
                            "@type": "BlogPosting",
                            "headline": p["title"],
                            "datePublished": p["date"],
                            "url": f"{SITE['base_url']}/posts/{p['slug']}.html",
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
        "BASE_URL": SITE["base_url"],
        "REPO": SITE["repo"],
        "PAGE_TITLE": f"{SITE['name']} — {SITE['tagline']}",
        "DESCRIPTION": esc(SITE["description"]),
        "POST_COUNT": str(len(posts)),
        "UPDATED_HUMAN": human_date(posts[0]["date"] if posts else meta_updated()),
        "EMPTY_TEXT": (
            "아직 발행된 글이 없습니다. 곧 새 글을 올립니다."
            if not posts
            else "조건에 맞는 글이 없습니다. 다른 키워드로 찾아보세요."
        ),
        "EMPTY_HIDDEN": "hidden" if posts else "",
        "CATEGORIES": "\n        ".join(chips),
        "FEATURED": featured_html(featured_post),
        "CARDS": cards,
        "AD_INDEX": ad_slot("index", "ad-slot--inline", "banner"),
        "HEADER": header_html(),
        "FOOTER": footer_html(),
        "SUBSCRIBE": subscribe_block(),
        "ADSENSE_HEAD": adsense_head(),
        "JSONLD": jsonld,
    }
    return fill(template, mapping)


# ---------------------------------------------------------------- 고정 페이지
def build_page(page: dict, template: str) -> str:
    fragment = (ROOT / page["fragment"]).read_text(encoding="utf-8")
    url = f"{SITE['base_url']}/{page['slug']}.html"
    jsonld = json.dumps(
        {
            "@context": "https://schema.org",
            "@type": "WebPage",
            "name": page["title"],
            "description": page["description"],
            "url": url,
            "inLanguage": "ko",
            "isPartOf": {"@type": "WebSite", "name": SITE["name"], "url": f"{SITE['base_url']}/"},
        },
        ensure_ascii=False,
    )
    mapping = {
        "SITE_NAME": SITE["name"],
        "BASE_URL": SITE["base_url"],
        "REPO": SITE["repo"],
        "AUTHOR": SITE["author"],
        "PAGE_TITLE": f"{page['title']} | {SITE['name']}",
        "TITLE": page["title"],
        "DESCRIPTION": esc(page["description"]),
        "CANONICAL": url,
        "DATE_ISO": page["date"],
        "DATE_HUMAN": human_date(page["date"]),
        "CONTENT": fragment,
        "HEADER": header_html(),
        "FOOTER": footer_html(),
        "ADSENSE_HEAD": adsense_head(),
        "JSONLD": jsonld,
    }
    return fill(template, mapping)


# ---------------------------------------------------------------- 사이트맵·피드
def build_sitemap(posts: list[dict]) -> str:
    urls = [
        f"""  <url>
    <loc>{SITE['base_url']}/</loc>
    <lastmod>{posts[0]['updated'] if posts else meta_updated()}</lastmod>
    <changefreq>daily</changefreq>
    <priority>1.0</priority>
  </url>"""
    ]
    for p in posts:
        urls.append(
            f"""  <url>
    <loc>{SITE['base_url']}/posts/{p['slug']}.html</loc>
    <lastmod>{p.get('updated', p['date'])}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.8</priority>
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
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )


def build_feed(posts: list[dict]) -> str:
    def item(p: dict) -> str:
        frag = strip_tags((ROOT / p["fragment"]).read_text(encoding="utf-8"))
        desc = frag[:300].strip() + ("…" if len(frag) > 300 else "")
        return f"""  <item>
    <title>{esc(p['title'])}</title>
    <link>{SITE['base_url']}/posts/{p['slug']}.html</link>
    <guid isPermaLink="true">{SITE['base_url']}/posts/{p['slug']}.html</guid>
    <pubDate>{datetime.strptime(p['date'], '%Y-%m-%d').strftime('%a, %d %b %Y')} 09:30:00 +0900</pubDate>
    <category>{esc(p['category'])}</category>
    <description>{esc(p['description'])}</description>
    <content:encoded><![CDATA[<p>{esc(desc)}</p>]]></content:encoded>
  </item>"""

    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" '
        'xmlns:content="http://purl.org/rss/1.0/modules/content/">\n'
        "<channel>\n"
        f"  <title>{esc(SITE['name'])}</title>\n"
        f"  <link>{SITE['base_url']}/</link>\n"
        f"  <description>{esc(SITE['description'])}</description>\n"
        "  <language>ko</language>\n"
        f"  <lastBuildDate>{datetime.now().astimezone().strftime('%a, %d %b %Y %H:%M:%S %z')}</lastBuildDate>\n"
        f'  <atom:link href="{SITE["base_url"]}/feed.xml" rel="self" type="application/rss+xml"/>\n'
        + "\n".join(item(p) for p in posts)
        + "\n</channel>\n</rss>\n"
    )


def build_robots() -> str:
    return (
        "User-agent: *\n"
        "Allow: /\n"
        "\n"
        f"Sitemap: {SITE['base_url']}/sitemap.xml\n"
    )


# ---------------------------------------------------------------- 검증
def load_posts() -> list[dict]:
    data = json.loads(POSTS_JSON.read_text(encoding="utf-8"))
    posts = data["posts"] if isinstance(data, dict) else data
    posts.sort(key=lambda p: p["date"], reverse=True)
    for p in posts:
        p["reading"] = reading_minutes((ROOT / p["fragment"]).read_text(encoding="utf-8"))
        p.setdefault("og", "og-default.jpg")
        p.setdefault("cover", "thumb-default.jpg")
    return posts


def meta_updated() -> str:
    """글이 없을 때 목록·사이트맵에 쓸 최근 수정일(posts.json의 updated)."""
    data = json.loads(POSTS_JSON.read_text(encoding="utf-8"))
    if isinstance(data, dict) and data.get("updated"):
        return data["updated"]
    return date.today().isoformat()


def check(posts: list[dict]) -> list[str]:
    problems: list[str] = []
    slugs = set()
    for p in posts:
        required = ["slug", "title", "description", "date", "category", "fragment"]
        for key in required:
            if not p.get(key):
                problems.append(f"{p.get('slug', '?')}: '{key}' 값이 없습니다")
        if p["slug"] in slugs:
            problems.append(f"슬러그 중복: {p['slug']}")
        slugs.add(p["slug"])
        if not re.fullmatch(r"[a-z0-9-]+", p["slug"]):
            problems.append(f"{p['slug']}: 슬러그는 소문자·숫자·하이픈만 씁니다")
        frag = ROOT / p["fragment"]
        if not frag.exists():
            problems.append(f"{p['slug']}: 본문 파일이 없습니다 ({p['fragment']})")
            continue
        text = frag.read_text(encoding="utf-8")
        toc, _ = extract_toc(text)
        if not toc:
            problems.append(f"{p['slug']}: <h2>가 하나도 없습니다 (목차·구조 문제)")
        if len(strip_tags(text)) < 1500:
            problems.append(f"{p['slug']}: 본문이 1,500자 미만입니다 ({len(strip_tags(text))}자)")
        if not re.search(r"<h2[^>]*>", text):
            problems.append(f"{p['slug']}: h2 없음")
        for img in re.findall(r'src="([^"]+)"', text):
            if img.startswith("http"):
                continue
            target = (ROOT / img.lstrip("/")) if not img.startswith("/") else (ROOT / img.lstrip("/"))
            if not target.exists():
                problems.append(f"{p['slug']}: 이미지 없음 ({img})")
        if "{{" in text:
            problems.append(f"{p['slug']}: 본문에 남은 템플릿 변수")
        if not p.get("tags"):
            problems.append(f"{p['slug']}: 태그가 없습니다")
        if p["category"] not in CATEGORY_SLUGS:
            problems.append(f"{p['slug']}: 카테고리 '{p['category']}'가 CATEGORY_SLUGS에 없습니다")
        for f in (p.get("cover"), p.get("og")):
            if f and not (ROOT / "assets" / "img" / f).exists():
                problems.append(f"{p['slug']}: 이미지 파일 없음 (assets/img/{f})")
    return problems


# ---------------------------------------------------------------- main
def main() -> None:
    posts = load_posts()
    problems = check(posts)
    if problems:
        print("검증 실패:")
        for p in problems:
            print("  -", p)
        raise SystemExit(1)
    if "--check" in sys.argv:
        print(f"검증 통과: 글 {len(posts)}편")
        return

    index_tpl = INDEX_TEMPLATE.read_text(encoding="utf-8")
    post_tpl = POST_TEMPLATE.read_text(encoding="utf-8")
    page_tpl = PAGE_TEMPLATE.read_text(encoding="utf-8")
    POSTS_DIR.mkdir(exist_ok=True)

    (ROOT / "index.html").write_text(build_index(posts, index_tpl), encoding="utf-8")
    for p in posts:
        (POSTS_DIR / f"{p['slug']}.html").write_text(build_post(p, posts, post_tpl), encoding="utf-8")
    for page in PAGES:
        (ROOT / f"{page['slug']}.html").write_text(build_page(page, page_tpl), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(build_sitemap(posts), encoding="utf-8")
    (ROOT / "feed.xml").write_text(build_feed(posts), encoding="utf-8")
    (ROOT / "robots.txt").write_text(build_robots(), encoding="utf-8")

    print(f"빌드 완료: 글 {len(posts)}편, 페이지 {len(PAGES)}개")
    for p in posts:
        print(f"  - posts/{p['slug']}.html ({human_date(p['date'])}, {p['reading']}분)")
    for page in PAGES:
        print(f"  - {page['slug']}.html")


if __name__ == "__main__":
    main()
