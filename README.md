# StackSignal

Independent benchmarks for AI models, SaaS stacks and automation workflows — with transparent cost math, reproducible setups and no filler.

Live site: **https://soliarkim-afk.github.io/**

## What this repository is

A static site with no framework and no runtime dependencies. Python builds the HTML from templates and content fragments; a small amount of vanilla JavaScript handles search, the theme toggle and the in-article cost calculator.

```
build.py                 static site generator (standard library only)
templates/index.html     listing page
templates/post.html      article page
templates/page.html      fixed page (About, Privacy)
content/posts/*.html     article bodies
content/pages/*.html     About and Privacy bodies
data/posts.json          post metadata — the single source of truth for listings
data/pricing-*.csv       published price snapshots used by the articles
assets/style.css         design system (light + dark)
assets/app.js            search, TOC, theme, progress, share
assets/img/              covers, social cards, favicon
scripts/make-covers.py   regenerates cover art with Pillow
```

## Build

```bash
python3 build.py            # writes index.html, posts/*.html, about/privacy, sitemap, feed
python3 build.py --check    # validates metadata, headings, images and language; writes nothing
```

The build refuses to write a page that contains non-Latin characters, unresolved template variables or missing images, so the English-only rule is enforced rather than remembered.

## Add a post

1. Write the body to `content/posts/<slug>.html`. Every `<h2>`/`<h3>` needs an `id` — those become the table of contents. Optional ad markers: `<!--AD:MID-->`, `<!--AD:BOTTOM-->`.
2. Register it in `data/posts.json`: `slug`, `title`, `description`, `summary[]`, `date`, `category` (one of `AI Models`, `Automation`, `SaaS & Tools`), `tags[]`, `cover`, `og`, `fragment`.
3. Run `python3 build.py`, commit, push.

Pages publish from `main` via GitHub Pages. Covers are 1600×900 PNG and social cards 1200×630 PNG; regenerate them with `python3 scripts/make-covers.py` after downloading the two variable fonts it expects into `work/fonts/`.

## Editorial rules

- Prices come from the provider's own pricing page, with a check date in the article and a row in the CSV.
- Benchmark scores name the publisher and the snapshot date; preference and execution benchmarks are never mixed.
- Every cost claim is arithmetic that a reader can rerun, and in-article calculators run entirely in the browser.
- Corrections go through GitHub issues and are noted in the article rather than silently edited.

## Contact

Corrections, data requests and test proposals: [open an issue](https://github.com/soliarkim-afk/soliarkim-afk.github.io/issues).
