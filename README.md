# soliarkim-afk.github.io

**줍줍레터** — 생활 혜택·공모전·쇼핑 정보를 공식 공고 기준으로 정리하는 정적 블로그입니다.
순수 HTML/CSS/JS + Python 빌드 스크립트로만 동작하며, 외부 프레임워크나 데이터베이스가 없습니다.
GitHub Pages에 그대로 올라갑니다.

- 주소: https://soliarkim-afk.github.io/
- RSS: `/feed.xml` · 사이트맵: `/sitemap.xml`

## 폴더 구조

```
index.html                 목록 페이지 (build.py가 생성)
posts/<slug>.html          글 페이지 (build.py가 생성)
about.html, privacy.html   소개·개인정보 처리방침 (build.py가 생성)
content/posts/<slug>.html  글 본문 조각 (사람이 쓰는 파일)
content/pages/*.html       소개·방침 본문 조각
data/posts.json            글 메타데이터 목록 (이 파일이 유일한 목록 원본)
templates/index.html       목록 템플릿
templates/post.html        글 템플릿
templates/page.html        고정 페이지 템플릿
assets/style.css           디자인 (라이트·다크, 반응형)
assets/app.js              검색·필터·목차·진행바·테마 전환
assets/img/                커버·OG 이미지, 파비콘
scripts/make-images.py     원본 이미지 → 1200x630 OG / 800x450 썸네일 변환
build.py                   빌드·검증 스크립트
```

`index.html`, `posts/`, `sitemap.xml`, `feed.xml`, `robots.txt`는 **생성물**입니다.
직접 고치지 말고 `content/`, `data/`, `templates/`, `assets/`를 고친 뒤 다시 빌드하세요.

## 새 글 추가하기 (매일 오전 10시 30분 스케줄 작업 순서)

1. **본문 조각 작성** — `content/posts/<slug>.html`
   - `<p>`, `<h2 id="...">`, `<h3>`, `<table>` 등 일반 HTML 조각으로 씁니다.
   - `h2`에는 반드시 `id`를 붙입니다(목차 자동 생성). 예: `<h2 id="today">오늘 마감</h2>`
   - 자주 쓰는 블록: `.summary`(한눈에 보기), `.event`(혜택·공모전 카드),
     `.callout--warn / --note / --tip`(주의·참고·팁), `.table-scroll > table`(표)
   - 광고 위치를 직접 지정하려면 `<!--AD:MID-->`, `<!--AD:BOTTOM-->` 마커를 넣습니다.
     마커가 없으면 중간 광고는 두 번째 `h2` 앞, 하단 광고는 글 끝에 자동으로 들어갑니다.
     (글마다 광고가 두 번 들어가지 않도록 마커와 자동 삽입은 서로 배타적입니다.)
2. **메타데이터 추가** — `data/posts.json`의 `posts` 배열에 항목 추가
   ```json
   {
     "slug": "2026-12-15-example",
     "title": "글 제목 (검색 결과에 노출)",
     "card_title": "카드용 짧은 제목",
     "description": "메타 설명 120~155자",
     "excerpt": "목록 카드에 보이는 2~3줄 요약",
     "summary": ["한눈에 보기 1", "한눈에 보기 2"],
     "date": "2026-12-15",
     "updated": "2026-12-15",
     "verified": "2026-12-15",
     "category": "혜택·이벤트",
     "tags": ["네이버페이", "무료 경품"],
     "cover": "thumb-events.jpg",
     "cover_alt": "이미지 설명",
     "og": "og-events.jpg",
     "featured": false,
     "fragment": "content/posts/2026-12-15-example.html"
   }
   ```
   `category`는 `build.py`의 `CATEGORY_SLUGS`에 있는 값 중 하나를 씁니다
   (혜택·이벤트 / 공모전 / 쇼핑 / 생활정보 / 금융 / 여행).
3. **빌드·검증** — `python3 build.py`
   - 본문 1,500자 미만, `h2` 없음, 이미지 경로 오류, 슬러그 중복, 필수 값 누락을 잡아 줍니다.
   - 검증만 하려면 `python3 build.py --check`
4. **커밋·푸시** — `git add -A && git commit -m "post: <제목>" && git push`

## 광고(애드센스) 설정

`build.py`의 `SITE` 딕셔너리에서 두 값만 채우면 페이지의 점선 자리 표시가 실제 광고 유닛으로
바뀝니다. 자리표시자는 상단 / 본문 중간 / 하단 / 사이드바 네 곳입니다.

```python
"adsense_client": "ca-pub-0000000000000000",
"adsense_slots": {"top": "...", "mid": "...", "bottom": "...", "aside": "..."},
```

승인 전에는 `<head>`에 로더 스크립트가 주석으로만 들어갑니다.

## 이미지

- 커버·OG 이미지는 `assets/img/`에 두고 `data/posts.json`에서 파일명만 지정합니다.
- 새 원본(PNG)을 `assets/img/`에 넣었다면 `python3 scripts/make-images.py`로
  1200x630(OG)·800x450(썸네일) JPEG를 만듭니다. (Pillow 필요)

## 알아 둘 점

- 사이트 기준 주소는 `build.py`의 `SITE["base_url"]` 한 곳에서 관리합니다.
- 다크 모드는 `prefers-color-scheme`을 따르고, 방문자가 토글하면 `localStorage`에 저장됩니다.
- 추적 스크립트는 넣지 않았습니다. 필요하면 `SITE["ga_id"]`를 채우세요.
- 소개·개인정보 처리방침 페이지는 `build.py`의 `PAGES` 목록과 `content/pages/`로 관리합니다.
  애드센스는 소개·개인정보 처리방침·문의 경로가 있는 사이트를 심사에서 유리하게 봅니다.
