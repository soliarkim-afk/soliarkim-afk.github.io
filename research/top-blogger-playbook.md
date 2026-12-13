# The Top-Blogger Playbook for StackSignal

**What this is.** A working study of the English tech/AI/SaaS/finance publications that own the traffic StackSignal wants, measured on **13 December 2026**, plus the rules we should copy, adapt, or refuse. Every structural claim below is either (a) a measurement from the pages themselves — the raw numbers are in `blog-metrics.csv` — or (b) labelled as inference. Where a claim is about Google Discover or AdSense behaviour that no public page exposes, it is labelled **inference** and should be re-tested against our own Search Console after 8 weeks of publishing.

**Why it is measured rather than remembered.** Blog advice ages badly. Post lengths, paywalls and ad density all moved in 2026 as AI-generated content flooded search. So instead of describing these sites from memory, I fetched 25 pages, parsed them, and counted: words, headings, tables, inline SVG, code blocks, internal and external links, "Updated" labels, ad markers, paywall vocabulary and JSON-LD types. The CSV is the evidence; this document is the interpretation.

**Scope.** Twelve publications, three groups:

| Group | Publications | Why they are in the study |
| --- | --- | --- |
| Tech / AI / engineering | Simon Willison, The Pragmatic Engineer, Latent Space, ByteByteGo, SemiAnalysis, Lilian Weng, Chip Huyen | The reading list of the exact audience StackSignal wants: senior engineers, AI builders, infra people |
| SaaS / business | Stratechery, Patrick McKenzie (kalzumeus.com / Bits about Money) | Business-model writing that sustains paid subscriptions at $15–$50/month |
| Money / high-CPC search | Doctor of Credit, Bankrate (NerdWallet-class money pages) | The commercial keyword categories that pay AdSense bills, and the freshness machines that keep them ranking |

---

## 0. The 11 rules, up front

If the rest of this document is lost, these are the rules that matter. Each one is expanded, with evidence, in the sections that follow.

1. **Lead with a number that cost someone money, and a date.** StackSignal's best-performing structure is an invoice, a bill, a price change or a benchmark delta, inside the first two sentences. (§2)
2. **Take a position in the first 150 words and defend it with arithmetic, not adjectives.** "The ranking is not the value" beats "models are getting more competitive." (§2)
3. **One argument, one picture.** Figure 1 must make the thesis visible without reading the body (usually a scatter with a Pareto frontier). Figure 2 must make the decision executable (usually a flowchart). Two bespoke SVGs, minimum, hand-built. (§3.3)
4. **Numbers in tables, tables with snapshot dates, and a downloadable CSV.** A table without a check date is a liability; a CSV turns a claim into an auditable artifact. (§3.2, §3.5)
5. **Every article gets one interactive calculator that reruns the article's own arithmetic in the browser.** No network calls. Sliders, live outputs, and a "routed / single-vendor" strategy switch. (§3.4)
6. **Write 3,500–5,000 readable words, but make the article skimmable in 40 seconds** via a numeric summary block and a table of contents. Lilian Weng's 5,304-word agent post states "31 min read" and gives readers a TOC — density is a feature when it is navigable. (§3.1)
7. **Internal links are the product.** The Pragmatic Engineer's 2,080-word post carries **45** internal links; Doctor of Credit's reference page carries **126**. StackSignal should ship each post with 8–15 in-body links inside its cluster, plus 6 hub pages. (§4)
8. **Freshness is a scheduled job, not a virtue.** Money pages show "Updated October 30, 2026"; Doctor of Credit reposts its spreadsheet page with "Reposting … as the spreadsheet is now completely up to date." We need a price-change calendar and a quarterly refresh pass. (§5)
9. **High CPC is a topic-selection filter, not a writing style.** The paying categories are fintech/payments, cloud/GPU, enterprise SaaS, security/compliance. Write the same honest benchmark post, aimed at those keywords. (§6)
10. **Refuse the slop.** No listicles without data, no "in today's fast-paced world", no invented benchmarks, no AI-written filler paragraphs. The build already enforces English-only; the editor must enforce numbers-with-sources and the voice audit. (§7, §8)
11. **Big names open the door; balance sheets keep it open.** Every leader/strategy teardown starts with the person and the move, then lands on capex, commitments, unit economics or supply chain within 200 words. No personality piece without a P&L. (§4.3)

---

## 1. What each publication is actually good at

Measured anatomy, 13 Dec 2026. "Words" is the readable body text of the sampled page; `svg` counts inline SVG elements (icons included, so treat as a floor for diagram count); `int/ext` are link counts on that page.

| Publication | Sampled page | Words | h2 | h3 | Tables | SVG | Code | Int | Ext | Updated label | Monetization |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| Simon Willison | link post (11 Dec 2026) | 599 | 1 | 1 | 0 | 5 | 1 | 2 | 10 | Posted timestamp | Sponsor slot + $10/mo newsletter |
| Simon Willison | essay (19 Aug 2026) | 820 | 2 | 1 | 0 | 5 | 0 | 3 | 7 | Posted timestamp | same |
| Pragmatic Engineer | free bonus issue | 2,080 | 2 | 1 | 0 | 0 | 0 | 45 | 12 | "Last updated" | Paid newsletter, free issues as acquisition |
| Latent Space | podcast post | 1,718* | 10 | 25 | 0 | 37 | 0 | 36 | 18 | — | Substack, sponsors, transcripts |
| ByteByteGo | weekly issues | ~1,500–2,500 | 6–9 | — | 0 | — | 0 | — | — | — | Paid Substack tier ("Paid" tag) |
| SemiAnalysis | AI Cloud TCO model | 2,301 | 12 | 11 | 0 | 48 | 0 | 49 | 8 | "Updated" | Enterprise data product ("Talk to sales") |
| Lilian Weng | LLM agent post | 5,304 | 7 | 0 | 0 | 7 | 6 | 19 | 40 | "Reading time 31 min" | None (personal brand) |
| Chip Huyen | agents post | 8,385 | 6 | 11 | 0 | 8 | 4 | 38 | 33 | — | Book funnel |
| Stratechery | "Agents Over Bubbles" | 4,664 | 13 | 6 | 0 | 2 | 0 | 51 | 10 | — | $15/mo membership, audio edition |
| Patrick McKenzie | "Multiagent coding…" | 4,091 | 7 | 5 | 0 | 0 | 0 | 0 | 36 | Date in title area | Bits about Money memberships |
| Doctor of Credit | bank-bonus reference table | 1,110 | 10 | 1 | 4 | 0 | 0 | 126 | 6 | "Reposting … up to date" | Affiliate + AdSense |
| Bankrate | best credit cards money page | 15,378 | 28 | 17 | 1 | 469 | 0 | 108 | 35 | "Updated October 30, 2026" | Lead-gen/affiliate, heavy compliance |

\* Latent Space's word count is the episode page's excerpt plus metadata; the transcript itself is much longer and is the actual product.

### 1.1 Simon Willison — link-blog speed, primary sources, zero padding

- **Cadence:** multiple posts a day, mixed formats — link posts (599 words), essays (820), tool releases, "sighting" notes. The homepage already carries 4,549 words and 322 internal links, i.e. the archive is the navigation.
- **Structure of a link post:** `[Link Blog]` label → the vendor's claim quoted precisely → his own qualification → "Posted 11th December 2026 at 10:30 pm" → "Recent articles" → tag counts (`ai 2,357 posts`, `openai 488`).
- **What to copy:** the timestamped, honest, first-person note; the "here is the number, here is the caveat" rhythm; the tag archive as a link cluster; the sponsor slot at the very top that never interrupts the body.
- **What not to copy:** the length. 599 words works because 20 years of trust and 2,357 AI posts do the work. StackSignal has neither yet, so our floor is 3,500 words of *new* arithmetic.

### 1.2 The Pragmatic Engineer — the newsletter flywheel

- The sampled free issue opens with a live event CTA, then a one-paragraph "here is who I am and what this issue covers", then a **table of contents**. 45 internal links in 2,080 words — roughly one every 46 words — is the highest internal-link density of any tech post sampled.
- Paywall mechanics: free "bonus" issues are the top of the funnel; the paid issues are longer. "Last updated" is displayed as a first-class field.
- JSON-LD: `Article`, `Person`, `Organization`, `ImageObject`. Author entity is explicit.
- **What to copy:** issue framing ("here is what this covers"), the TOC, the "Last updated" field, author/person schema, and the discipline of linking every concept to prior coverage.

### 1.3 Latent Space — transcripts as structured data

- 10 h2 + 25 h3, timestamps, "Read transcript / Captions (VTT) / Full Video", speaker links, and a references block. Schema: `PodcastEpisode`, `AudioObject`.
- **What to copy:** the "On this page" anchor list and the idea that a long artifact can be navigated by chapter. For StackSignal, our equivalents are "Price sheet", "Per-request math", "Calculator", "Verdicts".

### 1.4 ByteByteGo — the "here's what we'll cover" contract

- Every issue opens with a 6–9 bullet "Here's what we'll cover" list, then delivers each bullet in order, then a references list and a disclaimer ("based on publicly shared details … References at the end").
- Some issues are tagged **Paid**; the weekly "EP" refresher repackages five diagrams into one issue — a content-recycling machine.
- **What to copy:** the coverage contract at the top (readers can decide in 10 seconds), the explicit references/disclaimer block, and the idea of a recurring "refresher" format that recycles our own diagrams.

### 1.5 SemiAnalysis — productized research

- The TCO model page is not an article; it is a sales page for a model: 12 h2, 48 SVG, `Dataset` schema, "Talk to sales", "$/GPU-hr", "3-statement financial model".
- **What to copy:** the ambition to turn a calculator into an asset. StackSignal's calculator + CSV can become "the StackSignal inference cost model, v2026-12", versioned and cited. That is how a blog becomes a reference.

### 1.6 Lilian Weng and Chip Huyen — density that still ranks

- 5,304 words, 31-minute estimated reading time, TOC, 6 code blocks, 40 external references, `BlogPosting` + `BreadcrumbList` schema. Chip Huyen: 8,385 words, 11 h3, 4 code blocks, 33 external refs.
- Neither has ads. Both rank because they are the canonical citation for a technical concept.
- **What to copy:** reference-grade completeness — every term defined once, every claim cited, a references section that is actually used. **What to avoid:** their indifference to commercial intent. We keep the rigor but pick topics where a buyer is searching.

### 1.7 Stratechery and Patrick McKenzie — argument and voice

- Stratechery: 4,664 words, 13 h2, 51 internal links, member paywall, "Listen to this post". The structure is thesis → framework → evidence → implications.
- McKenzie: 4,091 words of first-person narrative with 36 external links and zero internal links; the opening is a personal admission ("It's been a while…"), not a number.
- **What to copy:** one named framework per article (StackSignal: "cost per resolved task", "the routing table", "the surcharge stack"). A named model is what people cite and link to.
- **What not to copy:** McKenzie's zero internal links and Stratechery's paywall. We need crawlable, linkable, free pages.

### 1.8 Doctor of Credit and Bankrate — the high-CPC machines

- Doctor of Credit's reference page: only 1,110 words, but **4 tables, 126 internal links, a Google Spreadsheet**, and a visible maintenance note: "Originally posted on June 27th, 2017. Reposting on November 17th, 2017 as the spreadsheet is now completely up to date." 92 comments. It ranks because it is a *tool*, not an essay.
- Bankrate's money page: **15,378 words**, 28 h2, 17 h3, FAQ schema with 4 questions, `ItemList`, `Article`, author + credentials + editor, "Updated October 30, 2026". The word count exists to cover every long-tail question in one URL.
- **What to copy:** the reference-table format with a maintenance note; the FAQ block with schema; the visible "updated" date; author credentials; the willingness to make one page the definitive answer for a category.
- **What not to copy:** 15k-word SEO padding and undisclosed commercial ranking. StackSignal's credibility is the opposite: show the math and the conflicts.

---

## 2. The opening 150 words: how to hook HN and Discover

### 2.1 What the data says about HN

I collected every story on Hacker News's front page for 1–11 December 2026 (**330 stories**, in `hn-frontpage-dec2026.csv`; 12–13 Dec returned HTTP 503 and are missing). Findings:

| Measure | All 330 | Top 50 |
| --- | ---: | ---: |
| Median points | 367 | 1,032 |
| Title contains a digit | 32% | 26% |
| Title contains a colon | 19% | 12% |
| Title contains "vs" | <1% | 0% |
| Title is a question | 6% | 14% |
| Average title length | 50 chars | 46 chars |

Topic medians (stories matching a keyword, median points):

| Theme | Stories | Median points |
| --- | ---: | ---: |
| Cloud (AWS/Azure/GCP/Cloudflare/Vercel) | 5 | **930** |
| Open weights / open-source models | 9 | **605** |
| Pricing / cost / "$" | 16 | **513** |
| Security / crypto / breach | 29 | **480** |
| Agents | 6 | 301 |
| Benchmarks / evals | 2 | 289 |

The stories above 800 points were overwhelmingly **primary sources**: `nsa.gov`, `aboutamazon.com`, `blog.cloudflare.com`, `openai.com`, `sebastianraschka.com`, `words.filippo.io`, `lists.zx2c4.com`, `dwarkesh.com`, plus five Ask/Tell HN threads. Aggregators and hot takes rarely crossed 800; they clustered at 200–700.

**Reading (inference):** HN rewards (1) a primary document, (2) a claim stated flatly, (3) a number that changes a decision, and (4) a title short enough to scan in one beat. It punishes "Top 10" framing, "vs" framing, and throat-clearing.

### 2.2 What the data says about top-blog openings

Measured first sentences:

- **Simon (link post):** "Presumably OpenAI's last flagship model of 2026? It looks like it's a really good one." — a question, then a verdict, then numbers within 40 words.
- **Simon (essay):** "Last week I recorded an episode … on the subject of 'How AI is changing software development'. We had a really great conversation." — a concrete recent event, no thesis yet, thesis arrives by word 80.
- **Pragmatic Engineer:** "Before we start: I'm hosting … 👋 Hi, this is Gergely with a bonus, free issue … In this article, we cover one out of four topics…" — orientation before content.
- **Lilian Weng:** "Building agents with LLM as its core controller is a cool concept. Several proof-of-concept demos … serve as inspiring examples. The potentiality of this direction is enormous, but…" — definition, then the turn ("but").
- **McKenzie:** "It's been a while. Like many people with engineering degrees, I didn't make it to thirty as an engineer." — voice first, argument later.
- **Bankrate:** "Written by Ana Staples … Credentials … 11 Years of editorial experience" — trust first, because the reader is about to spend money.

**Conclusion:** there is no single winning opening. There are three archetypes, and they map to the reader's intent:

| Archetype | Used by | Best for | Template |
| --- | --- | --- | --- |
| **The bill / the incident** | StackSignal's existing post, GCP-bill story, McKenzie | Readers deciding what to buy | Date + amount + "nothing changed except the price" + the rude question |
| **The primary-source verdict** | Simon, Stratechery | Readers deciding what to believe | "X shipped Y today. The claim is Z. Here is the number that decides whether it matters." |
| **The reference** | Lilian, Huyen, DoC | Readers deciding how to build | Definition → why it is hard → the map of the space → "here is the data" |

### 2.3 The StackSignal opening formula (150 words, tested structure)

Our existing post is the model. It opens with `On December 2 my API invoice landed at $1,284.41` — a date, an amount, and a personal stake — then names the cause in the same paragraph (`Gemini 4 Carbon had been billed at a promotional $2 in / $10 out … On December 1 it moved to list price: $4 / $20`), then states the rude question, then delivers the thesis with three numbers (`28 Elo points`, `~54% head-to-head`, `57x price`).

Write every lead in five moves, ~150 words:

1. **A dated, concrete cost or event.** ("On 12 January 2027 every Gemini 4 cache write starts costing 1.25x.")
2. **The thing that did *not* change.** ("The workload does not change. The cache behaviour does.")
3. **The naive assumption.** ("The obvious reading is that caching just got 25% worse.")
4. **The measurement that overturns it.** ("At a 70% hit rate the bill still falls, because the read discount is 95%.")
5. **The promise of the article, in numbers.** ("Below: the break-even table, two figures, and a calculator that takes your hit rate.")

**Rules:**

- No sentence in the first 150 words without a number, a date, a name, or a verb of consequence.
- Never start with "In today's…", "As AI continues to…", "In this article, we will explore…".
- State the conclusion before the caveats; caveats go in a labelled callout by paragraph 4.
- If the article's thesis cannot be expressed as a number, it is not a StackSignal article yet.

### 2.4 Titles

HN data says short and declarative. Google Discover (inference, to be validated) rewards specificity + curiosity + a large image, and dislikes clickbait that the page does not pay off. A title that satisfies both:

> **Gemini 4's cache write goes to 1.25x in January. Here's the hit rate where it still saves you money.**

Patterns that work for us:

- `{Model/Vendor} {price change} on {date}. The break-even is {number}.`
- `{X} vs {Y}: {metric} says {surprise}, {price} says {other surprise}` — use "vs" in the *title tag* for search intent even though HN dislikes it.
- `We ran {N} {thing} for {period}. {Counter-intuitive number}.`
- `{Policy/regulation} starts {date}. Here is the cost per {unit}.`

Length: 55–70 characters for the H1 card, ≤60 for the `<title>`, with the primary keyword in the first 40.

---

## 3. Anatomy that holds a reader for 4–7 minutes

### 3.1 The StackSignal spine

Our existing post (640 lines of HTML, ~4,300 readable words, 2 figures, 1 calculator, 1 CSV) is the template. Formalised:

| # | Block | Length | Job | Evidence it works |
| --- | --- | --- | --- | --- |
| 1 | Lead (5 moves) | 150 w | Hook + thesis | §2 |
| 2 | Summary box ("what matters") | 5 bullets, ≤120 w | Skim layer; the thing that gets quoted | Pragmatic/ByteByteGo open with the contract |
| 3 | Leaderboard / current state table | 240 w + 1 table | Establishes the shared facts | Bankrate's comparison tables; our LMArena table |
| 4 | The real price sheet | 200 w + 1 table | The primary data | Every vendor page is the source |
| 5 | Hidden multipliers (3 items) | 350 w | The insight nobody else has | Our tokenizer/272K/promo-expiry trio |
| 6 | **Figure 1** — the argument | 1 SVG + 120 w caption | Makes the thesis visual | Lilian/Stratechery figures |
| 7 | Cost model (the formula, then the table) | 400 w + code + table | Reproducibility | Our `per_request = …` block |
| 8 | **Figure 2** — the decision | 1 SVG + 80 w | Executable policy | SemiAnalysis decision diagrams |
| 9 | Policy / implementation | 300 w + ≤40-line code | "What do I do Monday" | Our router.py |
| 10 | **Calculator** | interactive | Personalisation; the reason to bookmark | Our calculator |
| 11 | Verdict grid (3 reader profiles) | 3 cards | Answers "what about *me*" | Our solo/team/pipeline cards |
| 12 | "What would change my mind" | 250 w, 3 bullets | Intellectual honesty; earns trust | Rare in competitors — our edge |
| 13 | Sources, dates, CSV | 10–14 links | Auditability; E-E-A-T | Simon's primary-source habit |
| 14 | CTA grid + correction invitation | 6 links | Internal cluster + trust | Pragmatic/DoC |

Word budget: **3,500–4,500 words** plus tables. Below 3,000 we do not have enough arithmetic to be the reference; above 5,500 we are padding.

### 3.2 Tables

Rules that separate a StackSignal table from an SEO table:

1. **Caption carries the snapshot date and the source.** `<caption>API list prices · USD per 1M tokens · checked 2026-12-13</caption>`.
2. **Right-align every numeric column** (`class="num"`), and never mix units in one column.
3. **Show a delta column.** `Δ vs #1` is more informative than the raw value, because it is the decision variable.
4. **Highlight at most 3 rows** (`row-hi`) and say why in the caption.
5. **Say what you left out and why**, in prose under the table: "Two neighbours are missing on purpose…". This is the single strongest credibility move in our existing post.
6. **Cap at 7–9 rows.** If more, split into "the seven that matter" + CSV for the rest.
7. **Never paste a vendor table unedited.** Recompute at least one column (per-request, per-task, per-month).

### 3.3 The two-SVG doctrine

Measured top blogs use inline SVG for diagrams (Stratechery 2, Latent 37, SemiAnalysis 48 elements) because it themes with CSS and stays crisp. Our format:

- **Figure 1 = the argument.** Almost always a scatter/bar with a marked frontier or band: "what you pay vs what you get". 800×420 viewBox. Include a `<title>`, a `<desc>` that states the finding in one sentence, and a caption beginning "**How to read it:**".
- **Figure 2 = the decision.** A flowchart or stacked-bar of the policy: "which tier gets which request", "which surcharge applies". 800×510 viewBox. End with a dashed "guard rails" box — the operational rules.
- **Style contract:** use `var(--accent)`, `var(--green)`, `var(--violet)`, `var(--surface)`, `var(--border-strong)`, `var(--text-2/3)`, `var(--font-mono)` so both themes work; no external images; no chart library; coordinates computed in Python and pasted, so the numbers are auditable.
- **Never** ship a figure that repeats a table. A figure earns its space only if it shows a *relationship* (slope, crossing point, frontier, gap).

### 3.4 The calculator

Measured: none of the twelve flagship posts has an in-article calculator; Bankrate has interactive widgets but as lead-gen. This is StackSignal's clearest differentiator and it should be in **every** post.

Contract:

- Runs entirely client-side; the page says "Runs in your browser. Nothing is sent anywhere."
- 3–5 sliders with `<output>` values, sensible ranges, and steps that produce round numbers (requests 200–20,000 step 100; tokens 1k–200k step 1k).
- One radio group of strategies (routed vs single-vendor) so the reader can see the decision, not just the arithmetic.
- Results in `$X/mo`, `$Y/request`, and one comparison line ("65% below the #1 model").
- The calculator's arithmetic must be the *same* arithmetic as the article's worked example — and the worked example must be printed in a `<pre><code>` block so it can be checked.
- A "watch this number" field: a date-dependent input (price change date) so the tool stays honest after the next price change.

### 3.5 CSV and reproducible data

- Publish the price snapshot as `data/pricing-YYYY-MM.csv`, linked from the article, with columns: `model,vendor,input_per_mtok,output_per_mtok,cached_input,batch_output,context,max_output,checked_date,source_url`.
- Version by month, never overwrite. A CSV is the difference between "a blog said $20" and "a dataset says $20 on 2026-12-13".
- Where we compute rather than quote, say so: "computed from the published prices above", "estimated", "judgment from two weeks of logs".

### 3.6 Skimmability devices

- TOC (Pragmatic, Latent, Lilian all have one; it also generates jump links that show in search results).
- Bold the load-bearing number in each paragraph — one per paragraph, not three.
- Callouts: `callout--tip` (a better way), `callout--warn` (a trap), unlabelled (a caveat). Maximum 4 per article.
- `<pre><code>` for every formula and every policy snippet; ≤40 lines; runnable.

---

## 4. Internal linking: pillar + spoke, measured

### 4.1 What the leaders do

| Site | Internal links on sampled page | Mechanism |
| --- | ---: | --- |
| Doctor of Credit | 126 | A reference page linking every bank, every bonus, every guide |
| Bankrate | 108 | Money page linking every card review and every adjacent category |
| Stratechery | 51 | "Concepts / Companies / Topics" entities, linked inline |
| Pragmatic Engineer | 45 | Every mention of a prior article is a link |
| Latent Space | 36 | Episode ↔ guest ↔ paper ↔ prior episode |
| Simon Willison | 322 (home) | Tags with counts; every post links 2–3 prior posts |

The common structure is **entity hubs, not category pages**: a page per model, per vendor, per regulation, per benchmark. Those pages are what accumulate links and rank for long-tail terms.

### 4.2 The StackSignal cluster design

Seven pillar pages and one series hub (evergreen, 4,000+ words, updated quarterly) and 6–10 spokes each:

1. **`/pillars/llm-api-pricing/`** — "The LLM API price index": every model, every tier, CSV, calculator, monthly changelog. Spokes: cost-per-task, caching math, long-context surcharges, tokenizer inflation, batch discounts, promo-expiry watch.
2. **`/pillars/inference-cost/`** — "What a token costs to serve": silicon $/M tokens, KV cache, SSD offload, data-center TCO. Spokes: TPU vs GB300, MFlashKV, GPU lease-vs-buy, power per MW.
3. **`/pillars/agent-stack/`** — "The production agent stack": identity, memory, tool trust, evals, durable execution, human handoff. Spokes: MCP poisoning, misbinding, MIOU, lethal trifecta, agent memory, AB 1609.
4. **`/pillars/automation-economics/`** — "What automation actually costs": metering units, seat vs usage, workflow platforms, human-in-the-loop cost. Spokes: n8n vs Zapier, durable execution, support-agent economics.
5. **`/pillars/cloud-spend-control/`** — "Cloud and AI spend guardrails": budget alerts vs spend caps, runaway agents, per-engineer AI spend, compliance surcharges. Spokes: GCP $76K, AI coding spend, regional/FedRAMP premiums.
6. **`/pillars/devsec-supply-chain/`** — "Shipping safely in the agent era": post-quantum, npm supply chain, MCP server trust, provenance limits. Spokes: PQC migration cost, npm 5,400 packages, tool poisoning.
7. **`/pillars/big-tech-teardowns/`** — "The balance sheet behind the announcement": Nvidia, SpaceX-xAI, Meta, Samsung, AWS, OpenAI. Each teardown links to the pricing and supply-chain pillars it depends on, so the series feeds the evergreen pages rather than competing with them.
8. **`/pillars/payments-and-treasury/`** — "What money costs to move and to hold": merchant of record, card acquiring, treasury yields, agentic payment rails. Spokes: MoR fees, Stripe vs Adyen, idle-cash yield, Stripe Vault/ACP.

Linking rules:

- **Every spoke links up to its pillar in the first screen and down to 2–3 sibling spokes in the body** — not in a footer "related posts" blob.
- **Anchor text is the entity name**, not "click here": "Gemini 4 cache writes", "Stripe Vault for agents".
- **8–15 in-body internal links per 4,000 words**, plus 3–6 in the CTA grid.
- **Pillar pages get a `Dataset` or `ItemList` schema** and a visible "last updated" line; spokes get `Article` + `BreadcrumbList` + `FAQPage` when they genuinely answer questions.
- **No orphan posts.** If a new post does not fit a pillar, either it is a new pillar or it should not be published.

### 4.3 The Big Tech teardown format (Stratechery × SemiAnalysis)

The highest-traffic posts in the sample are not tool reviews; they are **one leader, one move, one number, one consequence**. Stratechery's 4,664-word "Agents Over Bubbles" and SemiAnalysis's TCO pages both work this way: a named thesis, a diagram of the mechanism, and a number that embarrasses the consensus.

**The five-beat structure (2,500–3,500 words):**

1. **The hook (120 words).** A dated quote or move. "'A cloud provider cannot resell systems it does not own.' — Jensen Huang, prepared remarks, 10 December 2026." Then the move in one sentence and the number it puts at stake.
2. **The number that matters (300 words + table).** The commitment, the capex, the ASP, the burn — with the source and the date. Show the arithmetic (e.g. $51.3B of GPUs leased at 8.28% for five years ≈ $12.5B of rent in year one against a $7.5B quarterly segment).
3. **The mechanism (1 SVG).** How money, chips or risk actually flow: a flow map, not an org chart. Name the loop if there is one (vendor financing, landlord-and-tenant, capacity sold forward).
4. **The second-order effect (600 words + 1 SVG).** What it does to prices, competitors, or the reader's bill. This is where the article earns its CPC: the reader is an engineer or operator who will pay the invoice.
5. **What to watch (3 bullets, dated).** The next disclosure date (Q4 call, January budget, contract renewal), the metric that would falsify the thesis, and the cheap way for the reader to hedge.

**Rules for this series:**

- **Person in the headline, P&L in the subhead.** "Musk's $51B lease" not "SpaceX's financing strategy".
- **Never trade on the person without a number.** Enthusiasm and dislike are not analysis; commitments, capex, ASPs and burn are.
- **Label reported vs disclosed.** "Reuters reported", "the company's 10-Q lists", "JPMorgan estimates" — three different epistemic statuses, three different verbs.
- **One contrarian chart.** The teardown should contain at least one chart that makes the consensus look lazy (capex vs free cash flow, backlog vs revenue, ASP vs contract price).
- **No investment advice.** State it once, in the footer, and keep the analysis about cost, supply and strategy.
- **Cross-link to the practical pillar.** Every teardown ends with "what this means for your bill" and links to the pricing pillar, the calculator, or the CSV. That is what converts a viral read into a returning reader.

### 4.4 The freshness loop that pays

Measured patterns:

- Bankrate: a visible "Updated October 30, 2026" next to the byline of a 15k-word page.
- Doctor of Credit: "Originally posted on June 27th, 2017. Reposting on November 17th, 2017 as the spreadsheet is now completely up to date." — a *reason* for the repost, not just a date.
- SemiAnalysis: "Updated Nov 28, 2026" on a model page.
- Pragmatic Engineer: "Last updated" as a metadata field.

StackSignal implementation:

1. `data/posts.json` already carries `date`, `updated`, `verified`. Render all three: "Published 2026-12-13 · Prices verified 2026-12-13 · Updated 2026-12-13".
2. **A price-change calendar** in the repo (`research/price-change-calendar.md` suggested) with the dates we *know*: 2026-12-15 Gemini 4 Argon deprecated (routes to Carbon); 2027-01-01 Gemini 3.8 Flash doubles to $1.50/$7.50; 2027-01-12 Gemini 4 cache writes 1.25x; 2027-02-28 OpenAI Ultrafast promo ends, 6x from 2027-03-01; 2027-01-01 California AB 1609 in force. Every article whose thesis depends on one of these gets a scheduled review on that date.
3. **A visible changelog** at the bottom of refreshed posts: "2027-01-12: cache write price updated; break-even moved from 3.2 to 4.1 reuses." Corrections go through GitHub issues and are noted, never silently edited (already in the README).
4. **Quarterly refresh pass** per pillar: re-check every price, every benchmark snapshot, and the CSV; update `verified`; add one new section if the market moved.

---

## 5. Monetization and ad layout
### 5.1 What the money actually is

High-CPC categories, measured keyword data (US, Google Ads via DataForSEO, 17 Nov 2026, as published by The Niche Guru):

| Keyword | US searches/mo | CPC |
| --- | ---: | ---: |
| car insurance quotes | 823,000 | $193.80 |
| payroll software | 27,100 | $146.25 |
| personal injury attorney | 90,500 | $132.39 |
| business internet | 12,100 | $104.35 |
| small business insurance | 22,200 | $99.11 |
| business bank account | 22,200 | $94.62 |
| email marketing services | 9,900 | $89.32 |
| cyber insurance | 2,900 | $52.14 |
| web hosting | 165,000 | $28.99 |
| antivirus software | 246,000 | $22.30 |
| cloud storage | 550,000 | $13.94 |

Niche-level ranges from publisher benchmarks: Software/SaaS RPM $30–65 (avg CPC ~$3.80); Cloud computing & hosting CPC $8–25, RPM $18–32; B2B enterprise SaaS & cloud CPC $10–40, RPM $45–110; Finance RPM $30–60; Technology RPM $25–45.

Publisher share: AdSense pays ~80% of revenue after the ad platform's fee, ~68% when the ad was bought through Google Ads; ads on blogs pay less than ads on search results. Read every CPC as "how hard advertisers fight for the topic", not as our payout.

**Two speed/price regimes.** Enterprise keywords (cloud, security, fintech, B2B SaaS) pay $10-40 CPC at low volume and are our RPM engine. Consumer-assistant and creative-tool keywords (AI video, personal agents) pay $2-8 CPC at very high volume and are our traffic engine. A healthy month has one of each: the consumer piece feeds the audience, the enterprise piece pays for it.

### 5.2 The StackSignal monetization stance

- **Do not chase insurance/legal.** Those CPCs are real but the content is a different business (quote funnels, compliance), and a technical audience will not convert.
- **Do chase the enterprise-tech adjacency:** cloud/GPU pricing, API/platform pricing, developer infrastructure, security/compliance, payments/fintech APIs, B2B SaaS comparisons. These are $10–40 CPC categories with an audience that *is* the buyer.
- **Ads:** the existing site has none. Doctor of Credit shows `adsbygoogle` twice per page; the tech blogs in the sample show none and monetize via subscriptions/sponsors. Our plan: one leaderboard above the fold on listing pages, one in-article unit after §5 (never between the lead and the first table), one bottom unit. Never inside the calculator or the figure. Target: ads must not push LCP or CLS.
- **Better than ads at this traffic level:** a sponsor slot like Simon's ("Newsletter sponsored by…"), an affiliate line for cloud credits/trial links inside the CTA grid, and a paid "StackSignal model" (CSV + calculator + quarterly update) later. At 20k sessions/month, one $1,500 sponsor beats display.
- **Disclosure:** every affiliate or sponsor relationship is stated in the article, above the CTA grid. This is both policy and differentiation.

### 5.3 Ad placement against our spine

| Position | Unit | Rule |
| --- | --- | --- |
| After §5 "hidden multipliers" | in-article | First natural break; reader is invested, not yet at the calculator |
| After §11 verdict grid | bottom | Before sources; never above them |
| Listing page | one leaderboard | Below the featured post, above the grid |
| Calculator / figures / tables | none | Never interrupt a tool |

---

## 6. What we refuse to copy

| Practice | Who does it | Why we refuse |
| --- | --- | --- |
| 15,000-word keyword padding | Bankrate | Dilutes the argument; we cover long-tail with spokes, not one bloated URL |
| Paid ranking without disclosure | Money sites generally | Kills the only asset we have (trust) |
| Paywalling the core data | Stratechery, SemiAnalysis | Our data must be linkable and citable; sell the model, not the page |
| "Top 10 tools" listicles with no measurement | Content farms | Zero defensibility, zero citations |
| AI-generated filler paragraphs | Most 2026 blogs | Readers and Google both detect it; every paragraph must carry a fact |
| Chart libraries and screenshots of charts | Many | SVG themes, scales, is accessible and is auditable |
| "Updated" dates without a change | SEO habit | We show *what* changed, in a changelog |
| Benchmark mixing (preference vs execution) | Many AI blogs | Already a rule in our README; keep it |

---

## 7. Editorial standards (the part that keeps us citable)

1. **Numbers have provenance.** Either "computed from the table above", "published by X on date Y", or "judgment from N weeks of logs". No fourth category.
2. **Snapshots are dated.** Every benchmark table names the publisher and the snapshot date; every price table names the check date and links the vendor page.
3. **Preference ≠ execution.** Never compare an arena Elo to a pass rate without saying so.
4. **Admit the weakness of the data.** The 8.3x cost-per-resolved-task claim rests on harnesses that differ; say it.
5. **One framework per article, named.** "Cost per resolved task", "the 70/25/5 routing table", "the surcharge stack". Named frameworks get cited.
6. **Corrections are public.** GitHub issue → fix → changelog line. Never silent.
7. **English only.** Already enforced by `build.py` (it refuses non-Latin characters).
8. **No unsourced superlatives.** "Fastest", "cheapest", "best" require a measurement and a date.

---

## 8. Voice: sentence craft, pacing, and the anti-slop audit

The structural rules above make an article useful. Voice is what makes it read as a person who was there. This section is built from measured samples of six writers — Simon Willison, Dan Luu, Patrick McKenzie (patio11), Paul Graham, Ben Thompson and Gergely Orosz — plus a runnable audit (`research/slop-audit.py`) that scores a draft against the same measurements.

### 8.1 What the first three sentences do

Measured openings, 13 December 2026:

| Writer | First three sentences | Move |
| --- | --- | --- |
| Simon Willison | “Last week I recorded an episode of the Talking Postgres podcast with Claire Giordano… We had a really great conversation. Here are a couple of my highlights from a lightly edited transcript…” | Dated event → human reaction → artifact |
| patio11 | “It's been a while. Like many people with engineering degrees, I didn't make it to thirty as an engineer. Doctors who manage doctors are doctors; lawyers who manage lawyers are lawyers…” | Admission → self-deprecation → observation that becomes the thesis |
| Paul Graham | “What should one do? That may seem a strange question, but it's not meaningless or unanswerable. It's the sort of question kids ask before they learn not to ask big questions.” | Question → objection → image |
| Dan Luu | “A question I get asked with some frequency is: why bother measuring X, why not build something instead? More bluntly, in a recent conversation with a newsletter author…” | Reader's question → blunter restatement → real conversation |
| Ben Thompson | “There is a weird paradox in terms of AI prognostications…” | Named paradox, no warm-up |
| Gergely Orosz | “Before we start: I'm hosting the first-ever The Pragmatic Summit…” then “Hi, this is Gergely with a bonus, free issue…” | Orientation before content, because the newsletter is the product |

Four things are true of every one of them:

1. **Sentence one contains a concrete noun and something happening.** A podcast, a date, a question someone asked, a paradox. Not a definition of the topic.
2. **There is tension by sentence two.** A self-deprecating admission, an objection, a blunter restatement, a paradox. The reader has something to resolve.
3. **No sentence could open a different article.** “In today's rapidly evolving AI landscape” could open ten thousand posts; “It's been a while” could open only this one.
4. **The throat-clearing test passes.** Delete the first paragraph and the article gets worse, not better. If deleting it improves the piece, it was throat-clearing.

**StackSignal rule:** the first sentence is a dated fact about money, time or a failure; the second is the naive reading of it; the third is the number that breaks the naive reading. Three sentences, no definitions, no “in this article”.

### 8.2 Sentence rhythm, measured

Style metrics from the sampled bodies (code blocks excluded; “hedges” counts LLM-favourite vocabulary such as *crucial*, *landscape*, *leverage*, not epistemic hedging):

| Writer | Words | Mean sentence | SD | CV (SD/mean) | Em dashes /1k | First person /1k | Hedges /1k | “not X but Y” /1k |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Paul Graham (2023) | 11,947 | 16.1 | 8.3 | 0.52 | 1.9 | 3.6 | 0.1 | 0.7 |
| Paul Graham (2025) | 1,603 | 18.2 | 10.8 | 0.59 | 0.6 | 11.2 | 0.0 | 1.2 |
| Patrick McKenzie | 4,091 | 17.6 | 10.2 | 0.58 | 0.0 | 20.5 | 0.0 | 0.7 |
| Simon Willison | 820 | 22.7 | 16.5 | 0.73 | 12.2 | 19.5 | 0.0 | 0.0 |
| Gergely Orosz | 2,080 | 21.6 | 19.6 | 0.91 | 0.5 | 16.8 | 0.0 | 0.0 |
| Ben Thompson | 4,664 | 35.1 | 35.1 | 1.00 | 5.4 | 5.8 | 1.9 | 1.3 |
| Dan Luu | 6,156 | 48.4 | 60.7 | 1.25 | 0.2 | 27.1 | 0.2 | 0.3 |
| **StackSignal (existing post)** | 3,628 | 19.5 | 15.3 | 0.78 | 11.0 | 9.9 | 0.0 | 0.3 |

The signal is not any single number; it is the **coefficient of variation**. Every human sample sits between 0.52 and 1.25. Uniform, competent, machine-shaped prose clusters around 0.2-0.4: every sentence 18-24 words, every paragraph three sentences. The fix is not “write shorter sentences”; it is **mix them deliberately**.

What that looks like in practice:

- After a 40-word sentence of evidence, write a four-word verdict. “That is the tell.” “It does not.” “Nobody buys tokens.”
- A one-sentence paragraph is a legitimate instrument. Use one or two per section, never five.
- Do not start three consecutive sentences with the same subject (“The model… The model… The model…”).
- Prefer verbs that move: *costs, charges, collapses, holds, falls, doubles, eats*. “Is” is a placeholder.
- Numerals beat adjectives. “A 57x spread” is a fact; “a massive difference” is a mood.
- Let one sentence be ugly and precise rather than balanced and vague. Dan Luu's 48-word average is not elegance; it is a man fitting a denominator into a sentence.

**Our own post is close to the line:** 11 em dashes per 1,000 words, just under Simon's 12.2, and one repeated opener (“that is” ×4). The dashes are not the crime; the habit is. Cut the house rate to ≤8 and keep the ones that carry a real aside.

### 8.3 The zoom: from a messy detail to industry math

The signature move of every writer here is a **zoom**: a small, specific, slightly embarrassing artifact opens the piece, and the article widens into a mechanism that applies to strangers.

| Writer | The artifact | The widening |
| --- | --- | --- |
| Simon | A podcast recording and a lightly edited transcript | An argument about conceptual integrity in software |
| patio11 | “It's been a while” and a career observation | Why multi-agent coding changes the economics of engineering management |
| Dan Luu | A conversation with a newsletter author who questioned measurement | Why benchmarking is underrated, with denominators |
| Ben Thompson | A “weird paradox” in AI predictions | A framework for agents versus bubbles |
| StackSignal | A $1,284.41 invoice that doubled with no code change | Cost per resolved task, and a routing policy |

Rules for the zoom:

1. **The artifact must be yours and dated.** An invoice, a bill, a log line, a failing test, a support ticket, a commit. Not “a company I spoke to”.
2. **One number from the artifact becomes the article's unit.** $1,284.41 becomes $0.12 per request becomes $121 a month.
3. **The hinge sentence names the generalisation.** “Nobody buys a million tokens. You buy requests.” One sentence, then the mechanism.
4. **The boundary condition comes before the recommendation.** Say where the arithmetic stops applying (testable vs untestable tasks; debit-heavy vs premium-card mix; always-on vs bursty database).
5. **Return to the artifact at the end.** The invoice, the dashboard, the robot on the line. Closure is a number, not a summary.

**Pacing:** every 800-1,000 words, introduce a number that complicates the thesis (a hidden multiplier, a counter-benchmark, a price change). End each section on a consequence (“That is the number I was actually paying for”), never on a recap (“In summary, costs matter”).

### 8.4 Word choice and tone

Conversational authority is not slang; it is **specificity plus a stated position**. The writers above sound like experts because they name the thing, give the number, and say what they think.

| Corporate / LLM | Top-blogger voice |
| --- | --- |
| “It is crucial to consider total cost of ownership.” | “The seat is $40. The overage is $0.25 per million tokens. At 40 million tokens a month the seat is the cheap part.” |
| “This may potentially impact pricing.” | “It raises the bill 25% on 12 January.” |
| “While the figure is impressive, it is important to note…” | “The 150% is not a contract price. It is a blended-ASP forecast.” |
| “Organizations should leverage robust solutions.” | “Buy the $19 seat and cap the overage at $200.” |
| “In today's fast-paced landscape…” | (delete the sentence; start with the date) |
| “Moreover, Furthermore, Additionally…” | “The same week…”, “One more number…”, “And then the bill arrived.” |
| “We are excited to share…” | “I got this wrong the first time. Here is the corrected number.” |

**Expressing skepticism naturally.** Not “I am skeptical of this claim”, but the specific doubt plus the evidence that produced it: “The 176x figure is a per-gigabyte price ratio, not a system saving. HBM still holds the weights, the index and the hot blocks.”

**Expressing surprise naturally.** Understatement, not exclamation: “That is a 57x spread for a coin flip with better typography.” “The cheap model was not cheaper once a failure cost a retry.”

**Admitting uncertainty.** One sentence, specific: “I could not confirm the US international-card surcharge at source, so it is not in the maths.” This is the single most human move available, and the one AI drafts almost never make.

**Banned lexicon** (the audit flags these): delve, crucial, pivotal, landscape, testament, moreover, furthermore, in today's, seamless, robust, leverage, unlock, harness, underscore, tapestry, realm, game-changer, nestled, vibrant, ever-evolving, “it is worth noting”, “plays a key role”.

### 8.5 The anti-slop audit: the tells that get you caught on HN

HN and Reddit do not run an AI detector; readers pattern-match. The tells, in the order they get a post mocked:

1. **Symmetrical “not X, but Y” constructions** in every section. Measured humans: 0-1.3 per 1,000 words. AI drafts: often 3-6. One is rhetoric; five is a template.
2. **Uniform sentence and paragraph length.** CV below 0.45, paragraphs all 3 sentences, sections all the same length.
3. **The triad habit**: “fast, reliable, and secure”; “cost, latency, and quality”. Measured humans 0-1 per 1,000 words.
4. **No artifact.** No bill, no log, no screenshot, no code, no commit hash, no ticket number. Everything is described at a distance.
5. **No failures and no costs.** AI drafts describe benefits; humans describe what broke and what it cost.
6. **Over-signposting**: “First… Second… Finally…”, “Let's dive in”, “The bottom line?”, “Here's the thing”, “In this article, we'll explore”.
7. **Generic examples**: Acme Corp, John Doe, “a leading e-commerce company”. Replace with a named vendor, a dated price, a real model.
8. **Balanced both-sidesism** with no position. Humans take a side and name the condition that would change it.
9. **Em-dash rhythm**: a dash in every paragraph, always before the reveal. Simon's 12 per 1,000 works because his sentences vary wildly; a uniform draft with 12 dashes reads generated.
10. **Perfectly parallel list items**, each 8-12 words, each starting with a verb. Real notes are lumpy.

**The audit tool.** `python3 research/slop-audit.py content/posts/<slug>.html` prints the measured metrics and PASS/WARN/FAIL per check. On the existing StackSignal post it returns 0 hard failures and one warn (repeated opener: “that is” ×4), with 11 em dashes per 1,000 words — under Simon's 12.2, but worth trimming toward 8. Run it before every publish; treat WARN as an edit, FAIL as a block.

### 8.6 Before/after: AI-sounding vs top-blogger voice

**Opening — Gemini's January price change**

> AI: “In today's rapidly evolving AI landscape, pricing changes are becoming increasingly important for businesses to understand. Let's dive into the key changes coming in January 2027.”

> Voice: “On 12 January, every Gemini 4 cache write starts costing 1.25x the input rate. The model does not change. The workload does not change. The bill does.”

**Cost paragraph — Astra vs Fable 5.2**

> AI: “When comparing models, it is crucial to look beyond the headline price and consider the total cost of ownership, which can be significantly higher due to various factors.”

> Voice: “Fable 5.2 charges $49.98 to finish a Terminal-Bench task that Astra finishes for $4.40. That is 11.4x for 1.5 points of accuracy, and the task is the unit you actually buy.”

**Skepticism — Samsung's HBM number**

> AI: “While the 150% figure is impressive, it is important to note that it may not tell the whole story.”

> Voice: “The 150% is not a contract price. It is KB Securities' forecast for Samsung's blended HBM ASP, and the word blended is doing most of the work: moving the mix to HBM4 lifts the average without any single chip costing 150% more.”

**Transition — agent memory cost**

> AI: “Having explored the benefits of agent memory, let us now turn our attention to the cost implications.”

> Voice: “That result costs $4.73 a run. The framework it beat costs $96.21. At 10,000 runs a month the choice stops being philosophical.”

**Closing — what would change my mind**

> AI: “In conclusion, the future of AI pricing will depend on a variety of factors, and organizations should stay informed.”

> Voice: “What would change my mind: a model that resolves 99% of real issues while the field stays at 90%. Then the premium is rational and I would pay it without blinking. Another leaderboard launch would not.”

### 8.7 Pre-publish voice checklist

- [ ] Read the first three sentences aloud. Is there a concrete noun and tension by sentence two?
- [ ] Delete the first paragraph. Did the article improve? If yes, leave it deleted.
- [ ] Find the longest sentence. Keep it only if it carries a denominator.
- [ ] Find the shortest sentence. Make sure it lands on a consequence.
- [ ] Check one personal artifact exists (bill, log, screenshot, commit, ticket).
- [ ] State one thing you do not know, in one sentence.
- [ ] Name the position, and the condition that would change it.
- [ ] Search the banned lexicon. Replace or delete.
- [ ] Count “not X, but Y”. More than three in 3,000 words is a template.
- [ ] Cut em dashes to ≤8 per 1,000 words.
- [ ] Run `python3 research/slop-audit.py content/posts/<slug>.html`; no FAIL, and every WARN either fixed or deliberately accepted in the changelog.

---

## 9. Cadence and production

| Publication | Cadence (observed) | Output shape |
| --- | --- | --- |
| Simon Willison | multiple/day | 200–900 w notes + occasional essays |
| Stratechery | daily (weekdays) | 3,000–5,000 w |
| ByteByteGo | 2–3/week | 1,500–2,500 w + diagrams |
| Pragmatic Engineer | 1–2/week | 2,000–6,000 w, partly paywalled |
| Doctor of Credit | many/day | 100–800 w deal posts + evergreen tables |
| Bankrate | continuous updates | 10k+ w money pages |

**StackSignal target (realistic for one careful writer + AI assistance):**

- **1 deep article per week** (3,500–4,500 w, 2 SVG, 1 calculator, 1 CSV row set, 10+ internal links).
- **1 "price watch" note per week** (600–900 w): a price change, a benchmark snapshot, a new model — the Simon format, used to keep the freshness loop turning and to feed internal links.
- **1 teardown per month** from the Big Tech series (2,500–3,500 w, 2 SVG, one balance-sheet chart), timed to an earnings call or a filing.
- **1 pillar refresh per month** (rotate the eight pillars): re-verify prices, update CSV, add a section, move `updated`.
- **Never publish a post without:** a number in the lead, 2 figures, a calculator, a dated table, 8 internal links, 10 sources.

Production checklist (per article):

- [ ] Topic chosen from `topic-backlog.json` with priority ≥ 70, or a dated news peg
- [ ] Primary sources fetched and quoted; every price checked on the vendor page *today*
- [ ] Arithmetic written out in a `pre` block and verified in Python
- [ ] CSV rows added/updated in `data/pricing-YYYY-MM.csv`
- [ ] Figure 1 (argument) and Figure 2 (decision) built, with `<title>`, `<desc>`, "How to read it" caption
- [ ] Calculator: sliders, outputs, strategy switch, no network, matches the worked example
- [ ] 3 reader-profile verdicts with dollar figures
- [ ] "What would change my mind" (3 scenarios)
- [ ] Sources list: 10–14, each with a check date
- [ ] 8–15 in-body internal links + 3–6 CTA links, all to real pages
- [ ] `data/posts.json` entry: `date`, `updated`, `verified`, `category`, `tags`, `cover`, `og`
- [ ] `python3 build.py --check` passes; then `python3 build.py`
- [ ] Changelog line if this is a refresh

---

## 10. SEO / Discover mechanics

- **Schema:** `Article` (or `BlogPosting`) + `BreadcrumbList` + `Person` (author) on every post; `FAQPage` only when there are real Q&As; `Dataset` on pillar/CSV pages; `ItemList` on listing pages. (Measured: Bankrate carries FAQPage with 4 questions; SemiAnalysis carries Dataset.)
- **Meta description:** 150–160 chars, contains the primary keyword and one number. The existing posts.json descriptions do this well.
- **Images:** 1600×900 covers, 1200×630 OG, `max-image-preview:large` (needed for Discover), descriptive `alt`.
- **Canonical + feed + sitemap:** already generated by `build.py`; keep `lastmod` honest.
- **Internal anchor text:** entity names, not "read more".
- **Freshness signals:** visible `updated`, changelog, CSV version, `dateModified` in schema.
- **Discover (inference):** large image, specific title, a number in the first 100 characters, and a page that clearly delivers the promised data. Re-check in Search Console after 8 weeks; if Discover impressions stay flat, test 3 titles with more curiosity gap and measure CTR.

---

## 11. Scorecard for a new article (ship / fix / kill)

| Criterion | Weight | 0 | 1 | 2 |
| --- | ---: | --- | --- | --- |
| Lead: dated number + stake | 20 | generic | has a number | number + cost + date |
| Original arithmetic | 20 | none | recomputed one column | new model + calculator |
| Figures | 15 | none | 1 | 2 bespoke, argument + decision |
| Data artifact | 15 | none | table | table + CSV |
| Internal cluster fit | 10 | orphan | 1 link | pillar + 3 siblings |
| Freshness plan | 10 | none | updated field | changelog + calendar date |
| CPC/intent fit | 10 | hobby topic | mid CPC | $10+ CPC category |

Ship at ≥80/100. 60–79: fix before publishing. <60: kill or move to notes.

---

## 12. Evidence files

- `blog-metrics.csv` — 25 measured pages: words, h2/h3, tables, SVG, images, code blocks, internal/external links, updated label, ad markers, paywall terms, JSON-LD types.
- `hn-frontpage-dec2026.csv` — 330 HN front-page stories, 1–11 Dec 2026, with points, comments, title, URL.
- `topic-backlog.json` — 30 topics (10 AI Models, 7 Automation, 13 SaaS & Tools). Sixteen sit in the expanded verticals — 4 fintech/payments, 4 security/compliance, 4 hosting & database TCO (counting local-vs-cloud execution), 4 AI hardware/robotics — alongside 7 Big Tech leader teardowns and the requested personal-agent, MCP, AI-video and local-vs-cloud specials.
- `slop-audit.py` — voice audit for a post fragment: sentence-length CV, data density, first-person rate, banned lexicon, “not X but Y” density, triads, em dashes, paragraph asymmetry, code/links, repeated openers. Run before every publish (section 8.5).

*Measurements taken 13 December 2026. Vendor prices and benchmark snapshots in this document are dated; re-check before quoting them in a new article.*
