# Price & rule change calendar

Every date on this list is a scheduled reason to re-verify an article. When a date passes, the owner of the affected pillar re-checks the number, updates `data/pricing-YYYY-MM.csv`, bumps `updated`/`verified` in `data/posts.json`, and adds a changelog line to the article. Verified against the vendor page on the date in the "checked" column.

| Date (2026–2027) | What changes | Affected pillar | Affected articles | Source (checked) |
| --- | --- | --- | --- | --- |
| 2026-12-15 | Gemini 4 Argon is deprecated; requests route to Gemini 4 Carbon at $4/$20 | AI Models | cost-per-task, price index | aistudio.google.com/docs/models/gemini-4-argon (2026-12-13) |
| 2027-01-01 | Gemini 3.8 Flash rises from $0.75/$3.75 to $1.50/$7.50; cache from $0.075 to $0.15 | AI Models | price index, caching | aistudio.google.com/docs/pricing (2026-12-13) |
| 2027-01-01 | California AB 1609 in force: chatbot disclosure, human-request feature, 15-minute handoff or appointment | Automation | AB 1609 support economics | leginfo.legislature.ca.gov AB 1609 (2026-09-29 chaptered) |
| 2027-01-02 | Cloudflare stops serving 1.1.1.1 to Belgian IPs after court order | SaaS & Tools | DNS/resilience notes | blog.cloudflare.com (2026-12) |
| 2027-01-12 | Gemini 4 cache writes cost 1.25x base input; 95% read discount with 5-minute default TTL | AI Models | caching economics, 2027 price changes | aistudio.google.com/docs/pricing (2026-12-13) |
| 2027-02-28 | OpenAI promotional Ultrafast pricing ends for GPT-6.2 Astra/Sol | AI Models | premium-tier comparisons | developers.openai.com/api/docs/pricing (2026-12-13) |
| 2027-03-01 | Ultrafast costs 6x Standard for GPT-6.2 Astra/Sol | AI Models | premium-tier comparisons | developers.openai.com/api/docs/pricing (2026-12-13) |
| 2027 (H1) | Cloudflare targets fully post-quantum infrastructure (moved up from 2029) | SaaS & Tools | PQC migration cost | blog.cloudflare.com/project-quantum-leap (2026-12-03) |

## Standing monthly checks

- Re-read every vendor pricing page cited in the current price index (`aistudio`, `platform.claude.com`, `developers.openai.com`, `aws.amazon.com/bedrock`, `hetzner.com`, `mimo.mi.com`, `dev.meta.ai`).
- Re-pull the benchmark snapshots used in published tables (LMArena, Artificial Analysis, SWE-bench/DeepSWE, InferenceX) and record the snapshot date.
- Sweep `research/topic-backlog.json` for topics whose `trend_signal` has aged out (a launch older than 90 days with no follow-up).
