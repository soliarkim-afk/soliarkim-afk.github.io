# StackSignal monetization roadmap

Last updated: 2026-12-13
Owner: the operator of `soliarkim-afk.github.io` (@soliarkim-afk)

Order matters here. Each phase is cheap and reversible, and each one raises the ceiling for the
next. Nothing in Phase 0 costs money.

---

## Phase 0: Foundation (done, 2026-12-13)

| Item | State |
|---|---|
| Ad markup hidden until AdSense approval | Done. `ad_slot()` emits nothing while `SITE["adsense_client"]` is empty, so no empty "Advertisement" frame exists on the live site. |
| Editorial policy, methodology, corrections policy | Done on `/about.html`. |
| FTC affiliate and advertising disclosure | Done on `/about.html#affiliate-disclosure`, `/privacy.html#affiliates`, and in every article footer. The article text is generated from `data/affiliates.json`. |
| Contact route for reviewers and readers | Done. `/contact.html` lists every route with a response time; linked from the header, footer and both legal pages. |
| Affiliate registry | Done. `data/affiliates.json`; set one `affiliate_url` and the next build rewrites every link to that vendor sitewide with `rel="sponsored noopener"` and a new tab. |
| SEO metadata | Canonicals, OG/Twitter cards with image alt, Organization and ContactPoint schema, sitemap including every fixed page, robots with drafts and research excluded. |
| Custom domain readiness | `build.py` reads `CNAME` (or `STACKSIGNAL_BASE_URL`) and rewrites canonicals, OG, sitemap, RSS, robots and the 404 page in one build. |

What is still missing before an AdSense application can be taken seriously: **content volume**.
One 3,700-word post is a sample, not a publication. The target is 12-20 substantial posts across
the three categories, published on a steady cadence, before applying.

---

## Phase 1: The $10 domain (do this before spending anything else)

### Why it pays for itself

1. **AdSense review.** Google evaluates the site, not the subdomain, but a `*.github.io` address
   reads as a template or a student project to a human reviewer, and the same domain hosts
   thousands of unrelated sites. A branded `.com` removes that doubt for the price of a coffee.
2. **A property you control.** A domain-level Search Console property (DNS-verified) shows every
   subdomain and protocol variant in one place. A `github.io` URL can only be verified as a URL
   prefix, and you do not own the root.
3. **Email that is not your personal address.** Cloudflare Email Routing gives you
   `contact@yourdomain.com` that forwards to your existing inbox, free. Publishing that address
   instead of a personal Gmail keeps your real mailbox out of scrapers and looks like a business.
4. **Links keep their value.** Every HN/Reddit/X mention of a `github.io` URL is a link you
   cannot take with you. Get the domain before the launch, not after.
5. **Migration is trivial here.** GitHub Pages redirects the old `*.github.io` URLs to the custom
   domain automatically, and this repo's build already handles the canonical switch.

### Cost

| Item | Cost | Notes |
|---|---|---|
| `.com` registration | $10-13 / year | Cloudflare Registrar sells at wholesale cost with no first-year discount trap; Namecheap and Porkbun are similar. Renewal is the number that matters, not the promo price. |
| DNS | $0 | Cloudflare free plan. |
| Email alias `contact@domain` | $0 | Cloudflare Email Routing, forwards to Gmail. |
| Hosting | $0 | GitHub Pages, unchanged. |
| TLS | $0 | GitHub provisions the certificate once DNS is right. |

Total: about $11 a year. Skip the $200 "premium" domains and the `get`/`try` prefixes; a two-word
name that reads like a publication beats a clever one.

### Setup, in order

1. Buy the domain. Use the registrar's own DNS or point the nameservers at Cloudflare (free).
2. In the repository root, create a file named `CNAME` containing only the bare domain, for
   example `stacksignal.com`, with no protocol and no trailing slash. Commit it.
3. In GitHub: Settings, Pages, Custom domain, enter the same domain, save. Wait for the DNS check.
4. DNS records at the apex (GitHub's published addresses):

   ```
   A     185.199.108.153
   A     185.199.109.153
   A     185.199.110.153
   A     185.199.111.153
   AAAA  2606:50c0:8000::153
   AAAA  2606:50c0:8001::153
   AAAA  2606:50c0:8002::153
   AAAA  2606:50c0:8003::153
   CNAME www -> soliarkim-afk.github.io
   ```

5. Tick **Enforce HTTPS** once the certificate is issued (usually minutes, sometimes an hour).
6. Run `python3 build.py` and commit. Nothing else to edit: the CNAME file is read at build time,
   so canonicals, OG tags, sitemap, feed, robots and the 404 page all move to the new domain.
7. Verify: `curl -I https://yourdomain.com/` returns 200, and the source shows the new canonical.
   `https://soliarkim-afk.github.io/` should redirect to the domain.
8. Add `contact@yourdomain.com` in Cloudflare Email Routing, then set `SITE["contact_email"]` in
   `build.py` and rebuild. The contact page, footer and Organization schema pick it up.

### Search Console (same hour, free)

1. Add a **Domain** property (not URL prefix) and verify with the DNS TXT record; it covers
   `www`, `http`, `https` and any future subdomain in one place.
2. Submit `https://yourdomain.com/sitemap.xml`.
3. Use URL Inspection on the first post and request indexing once. Do not request it daily; it
   does not speed up a sandbox.
4. Add the site to Bing Webmaster Tools as well. It imports from Search Console in two clicks, and
   Bing's index feeds DuckDuckGo and some AI answer engines.

### What to expect

A brand-new domain ranks slowly: expect 2-3 months before long-tail queries collect impressions
and 4-6 months before anything competitive. The `github.io` URL already has a little age, which
is one argument for migrating sooner rather than later: the domain keeps the accumulated signals
through the 301 redirect.

---

## Phase 2: AdSense (after 12-20 posts, not before)

### Gates to clear first

- [ ] 12-20 posts, each 1,500+ words, each with a primary-source price or measurement.
- [ ] At least 4 posts per category so the archive does not look like one topic with padding.
- [ ] `/about.html`, `/contact.html`, `/privacy.html` live and linked in the footer (done).
- [ ] No placeholder ad boxes, no "under construction" pages (done).
- [ ] Custom domain live, HTTPS enforced.
- [ ] Navigation works on a phone; no dead internal links (`python3 research/link-check.py`).

### Application

1. Apply at google.com/adsense with the domain, not the github.io URL, at the domain-level address
   (`contact@yourdomain.com` works; a Gmail address is accepted but a domain address looks better).
2. Expect 2-4 weeks for review. A rejection is usually about content volume, thin pages, or
   missing policy pages, not about traffic.
3. On approval, Google gives a publisher id (`ca-pub-...`) and ad unit ids. Put them in `build.py`:

   ```python
   "adsense_client": "ca-pub-XXXXXXXXXXXXXXXX",
   "adsense_slots": {"top": "1234567890", "mid": "1234567891", "bottom": "1234567892",
                     "aside": "1234567893", "index": "1234567894"},
   ```

4. Rebuild and push. The loader, the `ads.txt` line and every ad slot appear at once, and the
   first units are labelled and placed outside the article's result tables.
5. Create `ads.txt` in the repo root with exactly:
   `google.com, pub-XXXXXXXXXXXXXXXX, DIRECT, f08c47fec0942fa0`

### Revenue expectations, so nobody is disappointed

Tech/B2B content in the US/UK runs roughly $5-25 RPM depending on advertiser demand and season.
At 10,000 pageviews a month that is $50-250, not a salary. Ad revenue is the floor under the
site; affiliate and sponsorship are where the money actually is in this niche. Which is why the
affiliate registry exists.

---

## Phase 3: Affiliates (start the day the domain is live)

The registry in `data/affiliates.json` already lists 28 vendors with official URLs and program
status. The three that matter first, because the site's content already fits them:

| Vendor | Program | Why first |
|---|---|---|
| n8n | 30% of Cloud revenue, 12 months | Self-hosted automation is the audience; comparison posts convert. |
| Make | 35% of subscription, 12 months | Same audience, different tool; natural A/B post. |
| Zapier | $100 per new paid customer via PartnerStack | Highest brand demand of the three. |
| RunPod | 3-5% referral credits, then 10-12% cash | The GPU TCO post is the highest-CPC topic in the backlog. |
| Mercury | $250 per qualifying business referral | Fintech comparisons sit next to the SaaS cost posts. |

Steps:

1. Apply to n8n, Make and Zapier first (one PartnerStack publisher account covers Zapier, n8n and
   RunPod).
2. Paste each tracking URL into `affiliate_url` in `data/affiliates.json`, run `python3 build.py`,
   commit. Every existing and future link to that domain becomes sponsored, labelled and
   disclosed, with no per-post editing.
3. Keep to the placement rule in the registry's `policy` block: comparison tables, setup sections
   and a "what I run" block. Never in a verdict, a score or the methodology.
4. US platforms will ask for a W-8BEN (non-US person). Affiliate income is taxable in Korea; keep
   a simple ledger of payouts per platform per month.

Realistic expectation: affiliate revenue follows the traffic curve by about three months, and
converts at 0.5-2% of readers on tool-comparison pages.

---

## Phase 4: Measurement (when there is traffic to measure)

Pick one, not three:

- **Cloudflare Web Analytics** or **GA4** (both free) if the domain is on Cloudflare. GA4 needs a
  privacy policy update, a cookie notice in the EEA, and is what affiliate networks expect to see.
- **Plausible** or **Fathom** ($9-14/month) if you want no cookie banner and a cleaner privacy
  story. This fits the current privacy policy almost unchanged.

Whichever you choose: update `/privacy.html` in the same commit, name the product and the opt-out.
Then add UTMs from `research/distribution-kit.md` so channel results are attributable.

---

## Phase 5: Email list (only after 6+ posts)

A list is worth building when there is a reason to write: price-change alerts are the obvious one
for this niche ("Gemini cut its price, here is the new routing"). Use a provider with a real
unsubscribe (Buttondown, Kit, MailerLite), add a double opt-in, and rewrite the privacy policy's
newsletter section before the first form goes live. The current subscribe block deliberately says
"the feed is the subscription" until this exists.

---

## Phase 6: Sponsorship (when traffic justifies a rate card)

At 30,000+ pageviews a month, a labelled sponsored slot or a "tool of the month" block can
outsell AdSense by an order of magnitude. It also collides with the current independence policy,
which says no paid placement. The honest version is a separately labelled sponsored section that
is excluded from rankings, with the policy updated to say exactly that. Do not blur the line in
the meantime: the entire value of a benchmark site is that the ranking is not for sale.

---

## Decision gates, in one table

| Gate | When | Decision |
|---|---|---|
| Buy domain | Now | $11/year, before the first launch push |
| Start posting cadence | Now | 3-4 posts/week is the plan already registered |
| Apply to AdSense | At 12-20 posts + domain live | Apply, expect one rejection round |
| Activate affiliates | Domain live, 3 programs approved | Edit JSON, rebuild, done |
| Add analytics | Before the first paid push | GA4 or Plausible, privacy page updated |
| Email list | At 6+ posts | Only with a price-alert promise |
| Sponsorship | 30k pageviews/month | Only with a labelled, rank-free format |
