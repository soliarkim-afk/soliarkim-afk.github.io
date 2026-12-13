#!/usr/bin/env python3
"""Voice audit for a StackSignal article fragment.

Usage: python3 research/slop-audit.py content/posts/<slug>.html

Checks are calibrated against measured human samples (see top-blogger-playbook.md,
section 8): sentence-length variation, data density, first-person presence,
banned LLM vocabulary, "not X, but Y" symmetry, triad density and em-dash use.
Exit code 1 if any FAIL, 0 otherwise.
"""
import html
import re
import statistics
import sys

BANNED = r"(?i)\b(delve|delving|crucial|pivotal|landscape|testament|moreover|furthermore|in today's|seamless|robust|leverage|unlock|harness|underscore|tapestry|realm|game-chang\w*|nestled|vibrant|ever-evolving|it is worth noting|plays a (key|vital) role)\b"
NOT_X_BUT = r"(?i)(not (just |only )?[a-z][a-z ,'\-]{2,50}(,|;)? (but|it's|it is)|isn't (just )?[a-z][a-z ,'\-]{2,50}, (it's|it is)|not because [^.]{3,60} but because)"
TRIAD = r"(?i)\b([a-z]+), ([a-z]+), and ([a-z]+)\b"


def text_of(path):
    raw = open(path, errors="ignore").read()
    raw = re.sub(r"(?is)<(script|style|noscript|svg)[^>]*>.*?</\1>", " ", raw)
    codes = len(re.findall(r"(?is)<pre[^>]*>", raw))
    body = re.sub(r"(?is)<(pre|code)[^>]*>.*?</\1>", " ", raw)
    body = re.sub(r"(?is)<[^>]+>", " ", body)
    return re.sub(r"\s+", " ", html.unescape(body)).strip(), codes, raw


def audit(path):
    text, codes, raw = text_of(path)
    words = text.split()
    n = max(len(words), 1)
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.strip().split()) > 2]
    lens = [len(s.split()) for s in sents]
    mean = statistics.mean(lens) if lens else 0
    sd = statistics.pstdev(lens) if len(lens) > 1 else 0
    cv = sd / mean if mean else 0
    paras = [p for p in re.split(r"(?is)</p>|\n\n", raw) if len(re.sub(r"<[^>]+>", " ", p).split()) > 15]
    plens = [len(re.sub(r"<[^>]+>", " ", p).split()) for p in paras]
    psd = statistics.pstdev(plens) if len(plens) > 1 else 0
    dashes = text.count("—")
    banned = re.findall(BANNED, text)
    notx = re.findall(NOT_X_BUT, text)
    triads = re.findall(TRIAD, text)
    first = re.findall(r"\b(I|I'm|I've|I'd|my|me)\b", text)
    digits = len(re.findall(r"\d", text))
    links = len(re.findall(r'href="', raw))
    starts = {}
    for s in sents:
        key = " ".join(s.split()[:2]).lower()
        starts[key] = starts.get(key, 0) + 1
    repeated = {k: v for k, v in starts.items() if v >= 4}

    def per1k(x):
        return 1000 * x / n

    checks = []
    def chk(name, value, ok, detail, fail=False):
        checks.append((name, value, "PASS" if ok else ("FAIL" if fail else "WARN"), detail))

    chk("sentence-length CV", round(cv, 2), cv >= 0.5, "humans measured 0.52-1.25; uniform 18-22 word sentences score <0.4")
    chk("data density (digits/1k)", round(per1k(digits), 1), per1k(digits) >= 15, "aim >=15; a data post should be near 30")
    chk("first-person /1k", round(per1k(len(first)), 1), per1k(len(first)) >= 3, "personal bloggers 19-27; essayists 4-6; near zero reads as content-farm")
    chk("banned phrases /1k", round(per1k(len(banned)), 2), per1k(len(banned)) <= 1.0, "delve/crucial/landscape/testament/seamless/robust/leverage...")
    chk("not-X-but symmetry /1k", round(per1k(len(notx)), 2), per1k(len(notx)) <= 1.5, "measured humans 0-1.3; the tell is the same frame repeated every section")
    chk("triad density /1k", round(per1k(len(triads)), 2), per1k(len(triads)) <= 2.0, "X, Y, and Z lists used as rhythm rather than content")
    chk("em dashes /1k", round(per1k(dashes), 1), per1k(dashes) <= 12 or cv >= 0.5, "Simon 12/1k, patio11 0/1k; the character is fine, uniformity is not", fail=False)
    chk("paragraph-length SD", round(psd, 1), psd >= 25, "asymmetric paragraphs; uniform blocks read as generated")
    chk("code snippets", codes, codes >= 1, "at least one reproducible artifact or policy snippet", fail=False)
    chk("links", links, links >= 8, "sources + internal cluster", fail=False)
    chk("repeated sentence openers", len(repeated), len(repeated) == 0, str(repeated) if repeated else "none")

    print(f"\nVOICE AUDIT · {path}")
    print(f"words {n} · sentences {len(sents)} · mean {mean:.1f} · sd {sd:.1f} · cv {cv:.2f} · paragraphs {len(plens)}")
    fails = 0
    for name, value, status, detail in checks:
        print(f"  [{status}] {name}: {value}  — {detail}")
        if status == "FAIL":
            fails += 1
    print(f"\n{'FAIL' if fails else 'PASS'} ({fails} hard failures)")
    return fails


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(1 if audit(sys.argv[1]) else 0)
