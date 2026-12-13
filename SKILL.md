---
name: stacksignal-editorial
description: >-
  Editorial, voice, anti-AI-slop, visual, and technical QA standard for writing
  and publishing English articles on StackSignal (soliarkim-afk.github.io).
  Read before drafting or publishing any post.
---

# StackSignal Editorial Skill

Derived from empirical measurement of 12 top English tech/finance publications (`research/top-blogger-playbook.md`, `research/blog-metrics.csv`) and calibrated with `research/slop-audit.py`.

## 1. Before Writing (Trend & Backlog Gate)
1. Check `blogs/curation-blog/drafts/drafts.json` for pre-written high-priority drafts. If present, re-verify prices/dates via `web_search` and update `Last Verified` before publishing.
2. Otherwise, pick the highest-priority unpublished topic from `research/topic-backlog.json` OR scout live Hacker News, X (`x-search`), Reddit, and official pricing/release notes for breaking high-CPC opportunities.
3. Verify **every** price, benchmark score, limit, and date on primary sources on the day of writing. Never invent measurements or extrapolate unverified claims.

## 2. Voice & Anti-AI-Slop Rules (Mandatory)
Real readers spot LLM output from **rhythm symmetry**, **contrast clichés**, and **bloodless prose**.

- **Opening Hook (First 150 words)**: Start with a concrete noun + specific event/invoice/anomaly. Create tension within 2 sentences. Must pass the "delete the first paragraph" test (if deleting it loses nothing, rewrite).
- **Sentence Length Variance (`CV >= 0.50`)**: Human writers mix 4-word blunt sentences (*"That broke immediately."*, *"Skip this tier."*) with 35-word technical explanations. Uniform 15–22 word sentences fail `slop-audit.py`.
- **Em-dashes (`—`)**: Keep well below `8 / 1,000 words` (target 2–4 total per article). Use periods, commas, colons, or parentheses.
- **Ban "Not X, but Y" Symmetry**: Target `0` (max `1 / 1,000 words`). Never write *"A 28-point gap is not a ranking, it is noise"* or *"It isn't X; it's Y."* State the claim directly.
- **Break 3-Part Symmetry**: Avoid neat triplets (*"three traps, three profiles, three rules"*). Real teardowns are asymmetric: 1 big failure, 4 weird edge cases, 2 rules of thumb.
- **Banned LLM Vocabulary**: Zero occurrences of `delve`, `crucial`, `pivotal`, `landscape`, `testament`, `moreover`, `furthermore`, `in today's`, `seamless`, `robust`, `leverage`, `unlock`, `harness`, `underscore`, `tapestry`, `realm`, `game-changer`, `ever-evolving`, `it is worth noting`, `plays a key role`.
- **Practitioner Artifacts**: Include real bash/curl/Python snippets, concrete invoice/log math, honest admissions of wasted time or misread fine print, and clear opinionated verdicts (*"Do not buy X unless..."*).

## 3. Required Article Components
Every published post must include:
1. **100% Pure English** (zero Korean/CJK characters; `build.py` enforces this).
2. **`Last Verified: YYYY-MM-DD` + Changelog box** (Doctor of Credit freshness model).
3. **2+ Hand-Crafted Inline SVG Figures** (`<figure class="fig">`) using CSS theme variables (`var(--...)`) so light & dark mode both render cleanly:
   - Figure 1: Argument / empirical scatter or frontier chart.
   - Figure 2: Decision tree / routing flowchart.
4. **1 Interactive JavaScript Widget** (cost calculator, breakeven slider, or TCO simulator) reproducing the article's exact math client-side.
5. **Accompanying CSV Dataset** in `data/` when pricing/benchmark tables are central.
6. **Verdict / Decision Framework** + **Primary Source Links (5+)** + **Internal Topic-Cluster Links (1+)** to related StackSignal posts.
7. **Custom Cover & OG Image + In-Article Images (`images` / Screenshots)**: Every post must include a custom Cover & OG PNG (`1600x900` & `1200x630`, generated via `scripts/make-covers.py` or `images`), **plus** at least 1 in-article editorial illustration (`images` CLI) or real browser screenshot/photo (`assets/img/`, explicit `width`/`height`, descriptive `alt`) so articles never feel like "SVG-only".

## 4. Pre-Publish QA Gate
Run these checks before committing and pushing:
```bash
cd /workspace/blogs/curation-blog
python3 research/slop-audit.py content/posts/<slug>.html
python3 build.py
python3 research/link-check.py
```
- `slop-audit.py` must pass with **0 FAILs** (and check any WARN).
- `build.py` must pass with **0 errors** and **0 Korean characters**.
- `link-check.py` must report **0 dead links**; 403/429 lines are bot walls, not dead pages, but read them.
- Commit, `git push origin main`, and verify HTTP 200 + live rendering.

## 5. Monetization plumbing (do not hand-edit ad or affiliate markup)
- **Ads**: leave `SITE["adsense_client"]` empty until AdSense approves the site. While it is empty,
  `ad_slot()` emits nothing, so no empty "Advertisement" box appears. After approval, set the client
  and slot ids in `build.py` once; every page then loads the unit and `ads.txt` line.
- **Affiliate links**: write the vendor's official URL in the article. If that vendor has an
  `affiliate_url` in `data/affiliates.json`, the build rewrites the link to the tracking URL and adds
  `rel="sponsored noopener"`. Never paste a raw affiliate URL into a fragment, and never put an
  affiliate link inside a verdict, a score or the methodology section. The disclosure sentence at
  the foot of each article is generated from that JSON, so it stays accurate on its own.
- **Contact and policy pages**: `/about.html`, `/contact.html` and `/privacy.html` must keep their
  current sections (method, independence, FTC disclosure, corrections, contact routes). They are
  what an AdSense reviewer reads first; edit the text, keep the anchors.
