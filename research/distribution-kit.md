# Distribution kit: Post #1

For: `2026-12-gemini-4-carbon-vs-claude-fable-5-gpt-6-astra`
Live URL: https://soliarkim-afk.github.io/posts/2026-12-gemini-4-carbon-vs-claude-fable-5-gpt-6-astra.html
Last updated: 2026-12-13

The point of this file is to get the first 300 real readers without waiting for Google. A new
GitHub Pages site sits in a sandbox for weeks; a post that reaches the front page of Hacker
News or r/LocalLLaMA gets indexed and linked within a day. Use the drafts as written, then
answer comments with numbers instead of opinions.

Rules that apply to every channel below:

- One submission per community. Do not post the same link to five subreddits within an hour;
  that pattern gets accounts banned and links auto-removed.
- Never ask for upvotes, in public or in DMs. It is the fastest way to get a domain blacklisted
  on Hacker News.
- Reply to criticism with the source or the arithmetic. If someone finds a real error, fix the
  post, bump the Last verified date and say so in the thread. That single behaviour does more
  for credibility than any launch tactic.
- The link is the last thing you add, after the numbers. Communities reward the data, not the URL.

---

## 0. Pre-flight (10 minutes, do this before submitting anywhere)

- [ ] Post loads on a phone, the calculator moves when you drag a slider, and the tables scroll
      sideways instead of breaking the layout.
- [ ] The OG image renders when the URL is pasted into X or Slack. If not, the card is cached:
      re-scrape with the X Card Validator or wait for the cache to expire.
- [ ] `https://soliarkim-afk.github.io/sitemap.xml` returns 200 and lists the post.
- [ ] Every source link in the article opens. A dead source in a benchmark post is the first
      thing a hostile reader clicks.
- [ ] Add UTM tags per channel so you can tell later which one worked (see section 6).

---

## 1. Hacker News

**Submit as a normal link post** (not "Show HN"; Show HN is for things people can try, and a
benchmark write-up gets flagged as off-topic in that format).

Title options, in order of preference (keep under 80 characters, no clickbait, no "you won't
believe"):

1. `The top 7 coding models are 28 Elo apart and 57x apart in price`
2. `A $1,284 API bill, 7 coding models, and the router that cut it to $121`
3. `Coding model rankings are a coin flip; the prices are not`

URL:

```
https://soliarkim-afk.github.io/posts/2026-12-gemini-4-carbon-vs-claude-fable-5-gpt-6-astra.html
```

Best time: Tuesday to Thursday, 07:00 to 09:00 US Eastern (21:00 to 23:00 KST). Avoid Friday
afternoon and weekends, when the front page turns over slowly and a good post dies at #40.

First comment, posted by the author immediately after submitting. This is the comment that
decides whether the thread turns into a discussion or a pile-on:

> Author here. Two things I expect people to push back on, and what I have to say about them.
>
> 1. "Elo confidence intervals always overlap, that proves nothing." Correct, and it is the
>    point. Carbon's 1,567 comes from 1,059 votes (roughly 1,548 to 1,586); Fable 5's 1,551
>    comes from 11,602 votes (1,545 to 1,558). If the intervals overlap that completely, the
>    board cannot rank them, and a purchase decision that turns on rank is turning on noise.
>    What it can rank is price, and that spread is 57x.
>
> 2. "You did not measure quality." True. I measured cost per request on my own traffic
>    (3,000 req/month, 18K input, 2.4K output, 8% retry) and routed by task type. The quality
>    claim is deliberately narrow: above a floor I can test, the extra spend bought nothing I
>    could measure. If your workload has a hard failure mode that the cheap tier cannot clear,
>    the calculator lets you put your own numbers in and the answer changes.
>
> The arithmetic is in the post and the price table is a CSV in /data/. If a price is wrong,
> tell me which page you read it from and I will fix it today.

Keep this comment free of links to other posts on your site. HN tolerates one self-link in a
submission; two looks like a content farm.

What not to say: "I built a blog about AI benchmarks", "check out my new site", "would love
feedback on the design". Nobody on HN cares, and it changes the thread from the argument to
the author.

---

## 2. r/LocalLLaMA

Community of people running models themselves, so lead with the cost model, not the leaderboard.
Self-promotion rules are enforced: post the body text here, put the link at the end, and answer
every top comment.

**Title:** `LMArena's top 7 coding models sit within 28 Elo, but output prices span 57x. I ran the per-request math`

**Body:**

> I got a $1,284 API bill in November and could not explain it until I noticed Gemini 4 Carbon
> had gone from its promotional $2/$10 to list $4/$20 on December 1, with no email and no
> console banner.
>
> That sent me down a hole. Snapshot of the LMArena coding board (Nov 22, ~1.99M votes):
>
> | # | Model | Elo | Output $/1M |
> |---|---|---|---|
> | 1 | Gemini 4 Carbon High | 1,567 | $20 |
> | 2 | Gemini 4 Neon High | 1,558 | $15 |
> | 4 | Claude Fable 5 High | 1,551 | $50 |
> | 5 | Claude Opus 4.7 High | 1,551 | $25 |
> | 7 | GPT-6 Astra Max | 1,548 | $50 |
> | 13 | Muse Spark 1.2 | 1,541 | $4.25 |
> | 15 | MiMo-V2.6-Pro | 1,539 | $0.87 |
>
> 28 Elo across seven models is roughly a 54% head-to-head win rate. The price spread is 57x.
>
> I modelled my actual traffic (3,000 requests/month, 18K in, 2.4K out, thinking tokens billed
> as output) and routed 70% to MiMo, 25% to Neon, 5% to Carbon, with an 8% retry allowance for
> failed cheap-tier work. Result: $121/month against $360 for Carbon-only and $900 for the $50
> tier. Two weeks in, the failures are mostly about ambiguous specs rather than coding ability,
> and the fix is to escalate underspecified work, not to buy a better model.
>
> Full teardown with the calculator, two diagrams and a CSV of the prices:
> [link at the end]
>
> Happy to argue about the routing policy. The part I am least sure of is the retry rate.

Flair: `Discussion` (or the closest cost/benchmark flair the subreddit currently offers).

---

## 3. r/MachineLearning

Stricter than r/LocalLLaMA and allergic to blog spam. Post only if the numbers are the point.
Use the `[D]` discussion tag, state the method in the body, and do not include the link in the
title.

**Title:** `[D] Preference Elo ranks coding models inside their confidence intervals; per-request cost does not`

**Body:**

> A note on how I read the Arena coding board, because the ranking is used far more confidently
> than the statistics support.
>
> - Carbon 1,567 from 1,059 votes, interval roughly 1,548 to 1,586.
> - Fable 5 1,551 from 11,602 votes, interval roughly 1,545 to 1,558.
> - The intervals overlap almost entirely, so "#1 beats #4" is not a claim the board supports.
> - Execution benchmarks (SWE-bench Verified) do separate the top models, but the scale is
>   compressed: 86.6% to 95% covers the whole field, and the publisher stopped running it on new
>   models in September 2026 because it saturated.
>
> The practical consequence for anyone choosing a model: if rank is noise and execution
> benchmarks are saturated, the decision moves to cost, latency, context limits and task fit,
> all of which you can measure on your own workload. I built a cost model around that
> (request-level, tokenizer-normalised, retry-aware) and it changes the answer by 60-70%
> versus list-price comparison.
>
> Write-up and calculator: [link at the end]. I am more interested in counterexamples than
> agreement: which workloads genuinely need the expensive tier, and how would you show it?

Do not post this one on the same day as the r/LocalLLaMA post. Two days apart is fine.

---

## 4. r/SaaS

Audience cares about the bill, not the benchmark. Rewrite the hook around spend.

**Title:** `Our AI feature cost $900/month on a flagship model and $121 on a routed stack. Here is the math`

**Body:**

> Short version: we were paying list price on a top-ranked model for work that a cheaper tier
> could do, and the ranking that justified the spend turned out to be inside its own error bars.
>
> What we changed:
>
> 1. Classified requests into three tiers by what a test can verify (extraction/edits, standard
>    code, money-and-schema work).
> 2. Routed 70/25/5 across MiMo-V2.6-Pro, Gemini 4 Neon and Gemini 4 Carbon.
> 3. Added an 8% retry allowance for escalations instead of pretending routing is free.
> 4. Put the calculator on the page so the finance conversation stops being about vibes.
>
> The monthly number went from $900 to $121 at 108K tokens per request. Two caveats I would
> underline: this only works if you can test the cheap tier's output, and latency gets worse
> on the cheap tier for interactive work.
>
> Full cost model and CSV: [link at the end]. Not selling anything; the calculator runs in your
> browser and the data is downloadable.

---

## 5. X thread

Post as a thread of 7, image attached to tweet 1 (the OG image), link only in the last tweet.
Best time: 09:00 to 11:00 KST on a weekday, or 22:00 to 00:00 KST to catch US morning.

1. My November API bill was $1,284.41. Nothing in my code changed. One line on a pricing page
   did: Gemini 4 Carbon went from $2/$10 to $4/$20 per million tokens on December 1. No email,
   no banner. Just a bigger number.
2. So I pulled the LMArena coding board next to my invoice. The top 7 coding models sit inside
   28 Elo points. That is a ~54% head-to-head win rate. A coin flip with a nicer font.
3. Their output prices: $20, $15, $50, $25, $50, $4.25, $0.87 per million tokens. The #1 model
   charges one-fifth of what #4 and #5 charge, for a difference the board cannot resolve.
4. On my actual traffic (3,000 requests, 18K in, 2.4K out), Carbon-only is $360/month. Fable 5
   or Astra is $900. MiMo-V2.6-Pro is $29.75.
5. I routed: 70% MiMo for work a test can grade, 25% Neon, 5% Carbon for schema and money.
   With an 8% retry allowance: $121/month. 66% below the #1 model.
6. The catch is not the model. It is the tests. Routing without a way to check the output is
   just buying lottery tickets with extra steps.
7. Full teardown, two diagrams, a calculator that runs your numbers, and the price CSV:
   https://soliarkim-afk.github.io/posts/2026-12-gemini-4-carbon-vs-claude-fable-5-gpt-6-astra.html

No hashtags beyond one at most. No "🧵". No "Let that sink in." If a reply disagrees, answer
with the number, not the vibe.

---

## 6. Tracking what worked

Add UTM parameters to the link per channel (swap the base URL once a custom domain exists):

| Channel | Link suffix |
|---|---|
| Hacker News | `?utm_source=hn&utm_medium=social&utm_campaign=post1` |
| r/LocalLLaMA | `?utm_source=reddit&utm_medium=social&utm_campaign=post1_llama` |
| r/MachineLearning | `?utm_source=reddit&utm_medium=social&utm_campaign=post1_ml` |
| r/SaaS | `?utm_source=reddit&utm_medium=social&utm_campaign=post1_saas` |
| X | `?utm_source=x&utm_medium=social&utm_campaign=post1` |

UTM tags do nothing until an analytics tool reads them. Until one is installed, use the referrer
line in GitHub's traffic graph for the repository (Insights, Traffic) as a rough proxy, and note
that GitHub Pages does not give per-post numbers.

Recommended order of operations for the first month:

1. Day 1: Hacker News submission in the morning, then sit in the thread for four hours.
2. Day 2: r/LocalLLaMA, using the version that leads with cost.
3. Day 4: X thread.
4. Day 7: r/SaaS and r/MachineLearning, after the article has had any corrections applied.
5. Week 2: submit the sitemap in Google Search Console and Bing Webmaster Tools, then leave the
   site alone for a week. Indexing follows links, not repeat pings.

## 7. Answers to objections you will get

Prepare these before the thread starts, not during it.

- **"Elo intervals always overlap; this is not news."** Agreed, and the post says so in the
  section about error bars. The news is the price spread sitting on top of a ranking that
  cannot resolve itself.
- **"LMArena is style-controlled preference, not coding ability."** Also agreed, which is why
  the post puts SWE-bench next to it and notes the 86.6-95% compression and the saturation.
- **"Your sample is one workload."** Yes. The calculator exists so the reader replaces it with
  theirs; the CSV has every price used.
- **"Routing adds latency and operational risk."** The post lists that as cost #3 and says
  interactive work should not be downgraded. Fair criticism, already in the text.
- **"Are you affiliated with MiMo or Google?"** No. The affiliate policy is published on the
  About page and the registry is a JSON file in the repo; today no affiliate link is active.
- **"This reads like AI wrote it."** Possible answer: the log excerpts, the retry rate and the
  two weeks of failed escalation are mine; if a sentence reads like a model wrote it, point at
  it and it gets rewritten. Then actually rewrite it.

## 8. Custom domain, before you spend on ads

A `*.github.io` URL is a shared subdomain: it inherits whatever reputation GitHub Pages has
with a reviewer, cannot be verified as a single property in some ad and analytics tools, and
looks provisional to a B2B reader. A $10-12 `.com` fixes all three and takes about 20 minutes
to set up on GitHub Pages. The exact steps, DNS records and the one-line build change are in
`research/MONETIZATION-ROADMAP.md`, Phase 1. No part of this kit depends on the domain, so
launch now and migrate later if you prefer.
