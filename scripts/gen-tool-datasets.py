#!/usr/bin/env python3
"""Generate the two December 2026 tool datasets and print the worked numbers."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

# ---------------------------------------------------------------- PR page
MODELS = {
    "Claude Sonnet 5.5": (2.00, 10.00, 0.10, 1.25),
    "Claude Opus 5.5": (4.00, 20.00, 0.20, 1.25),
    "Gemini 4 Carbon": (4.00, 20.00, 0.20, 1.25),
    "GPT-6 Astra": (10.00, 50.00, 1.00, 1.00),
}
PRS, SEATS, TIN, TOUT, HIT, RETRY, MINS = 120, 3, 900_000, 45_000, 0.60, 0.35, 18


def per_pr(model, tin=TIN, tout=TOUT, hit=HIT, retry=RETRY):
    pin, pout, pcache, wmult = MODELS[model]
    return (tin * hit * pcache + tin * (1 - hit) * pin * wmult + tout * pout) / 1e6 * (1 + retry * 0.6)


plans = [
    ("Claude Code Pro", "seat", 20, 0, "", "https://claude.com/pricing", "1x usage window, no overage"),
    ("Claude Code Max", "seat", 100, 0, "", "https://claude.com/pricing", "5x Pro usage, no overage"),
    ("Claude Code Ultra", "seat", 200, 0, "", "https://claude.com/pricing", "10x weekly, no 5-hour limit"),
    ("GitHub Copilot Pro", "seat", 10, 15, "", "https://github.com/features/copilot/plans", "15 credits a seat"),
    ("GitHub Copilot Pro+", "seat", 39, 70, "", "https://github.com/features/copilot/plans", "70 credits a seat"),
    ("GitHub Copilot Max", "seat", 100, 200, "", "https://github.com/features/copilot/plans", "200 credits a seat"),
    ("E2B 2 vCPU / 2 GiB", "sandbox", "", "", 0.1332, "https://e2b.dev/pricing", "per second"),
    ("E2B 4 vCPU / 4 GiB", "sandbox", "", "", 0.2664, "https://e2b.dev/pricing", "per second"),
    ("GitHub Actions Linux 2-core", "sandbox", "", "", 0.36, "https://docs.github.com/en/billing/reference/actions-runner-pricing", "per minute, rounded up"),
    ("GitHub Actions Linux 4-core", "sandbox", "", "", 0.72, "https://docs.github.com/en/billing/reference/actions-runner-pricing", "per minute, rounded up"),
    ("GitHub Actions Linux 8-core", "sandbox", "", "", 1.32, "https://docs.github.com/en/billing/reference/actions-runner-pricing", "per minute, rounded up"),
]

lines = [
    "# StackSignal - coding agent plans and sandbox rates, checked 2026-12-14",
    "# Seat prices are USD per seat per month. Credits are USD of metered model spend included per seat.",
    "# Sandbox rates are USD per hour of a running sandbox.",
    "plan,kind,usd_per_month_per_seat,credits_usd_per_seat,usd_per_hour,source,note",
]
for name, kind, seat, credits, hourly, source, note in plans:
    lines.append(f"{name},{kind},{seat},{credits},{hourly},{source},{note}")

lines += [
    "",
    "# Worked example: 120 PRs, 3 seats, 900,000 input and 45,000 output tokens per PR,",
    "# 60% cache hits, 35% of PRs retried at 60% of the tokens, 18 sandbox minutes per PR.",
    "model,usd_per_pr,usd_per_month_tokens,input_tokens,output_tokens,cache_hit_pct,retry_pct",
]
for name in MODELS:
    p = per_pr(name)
    lines.append(f"{name},{p:.4f},{p * PRS:.2f},{TIN},{TOUT},60,35")
(DATA / "coding-agent-pr-costs-2026-12.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")

print("PR worked numbers")
for name in MODELS:
    p = per_pr(name)
    print(f"  {name:20s} {p:7.4f}/PR  {p * PRS:8.2f}/mo")
tok = per_pr("Claude Sonnet 5.5") * PRS
for name, seat, credits in [("Claude Pro", 20, 0), ("Claude Max", 100, 0), ("Claude Ultra", 200, 0),
                            ("Copilot Pro+", 39, 70), ("Copilot Max", 100, 200)]:
    total = seat * SEATS + max(0, tok - credits * SEATS)
    print(f"  {name:14s} total {total:7.2f}  per PR {total / PRS:6.3f}  ratio {tok / (seat * SEATS):5.2f}")
    if seat:
        print(f"      crossover PRs {total / per_pr('Claude Sonnet 5.5'):7.1f}")
print(f"  sandbox E2B {PRS * MINS / 60 * 0.1332:.2f}  Actions {PRS * MINS / 60 * 0.72:.2f}")
for hit in (0.10, 0.90):
    print(f"  hit {hit:.0%} -> {per_pr('Claude Sonnet 5.5', hit=hit) * PRS:.2f}/mo")
print(f"  600 PRs metered {per_pr('Claude Sonnet 5.5') * 600:.2f}")

# ---------------------------------------------------------------- GPU page
BUILDS = {
    "H100 SXM 80GB": dict(capex=32000, kw=1.0, rack=150,
                          offers=[("RunPod H100 SXM", 4.39), ("Lambda H100 SXM", 4.69), ("RunPod H100 cluster", 5.27)]),
    "H100 PCIe 80GB": dict(capex=24000, kw=0.8, rack=150,
                           offers=[("RunPod H100 PCIe", 2.89), ("Lambda H100 PCIe", 3.79)]),
    "RTX 5090 32GB": dict(capex=8500, kw=0.75, rack=40,
                          offers=[("RunPod RTX 5090", 1.39), ("RunPod 5090 serverless", 1.89)]),
}
MONTHS, ELEC, OPSH, RATE = 36, 0.12, 8, 75


def own(build, hours, opsh=OPSH):
    b = BUILDS[build]
    fixed = b["capex"] / MONTHS + b["rack"] + opsh * RATE
    var = b["kw"] * ELEC
    return fixed, var, fixed + hours * var


print("\nGPU numbers")
gpu_lines = [
    "# StackSignal - rented versus owned GPU, checked 2026-12-14",
    "# Owned rows use one GPU, 36-month depreciation, engineering at 75 USD/hour unless the note says otherwise.",
    "gpu_class,option,usd_per_gpu_hour,month_400h_usd,month_730h_usd,breakeven_hours_vs_owned,source,note",
]
for build in BUILDS:
    fixed, var, m400 = own(build, 400)
    _, _, m730 = own(build, 730)
    gpu_lines.append(
        f"{build},own,{m400 / 400:.4f},{m400:.2f},{m730:.2f},0,,capex {BUILDS[build]['capex']} over {MONTHS} months + rack {BUILDS[build]['rack']} + {OPSH}h engineering"
    )
    print(f"  {build}: fixed {fixed:.2f}, var/hr {var:.2f}, 400h {m400:.2f}, 730h {m730:.2f}")
    for name, rate in BUILDS[build]["offers"]:
        be = fixed / (rate - var)
        print(f"    {name:24s} {rate:5.2f}/h  400h {400 * rate:8.2f}  730h {730 * rate:8.2f}  breakeven {be:6.1f} h ({be / 744:.0%})")
        gpu_lines.append(
            f"{build},{name},{rate:.2f},{400 * rate:.2f},{730 * rate:.2f},{be:.0f},,rented per GPU-hour"
        )

flat_fixed, flat_var, _ = own("H100 SXM 80GB", 0)
gpu_lines.append("H100 SXM 80GB,OverGPU H100 SXM flat month,3.00,2190.00,2190.00,"
                 f"{flat_fixed / (3.00 - flat_var):.0f},https://overgpu.com/gpus/nvidia-h100,2190 USD a month flat any usage")
f0, v, _ = own("RTX 5090 32GB", 0, opsh=0)
print(f"  RTX 5090 with zero engineering: fixed {f0:.2f}, breakeven {f0 / (1.39 - v):.1f} h")
print(f"  600h H100 SXM owned {own('H100 SXM 80GB', 600)[2]:.2f} rented {600 * 4.39:.2f} payback {32000 / (600 * 4.39 - own('H100 SXM 80GB', 600)[2]):.1f} mo")
print(f"  120h owned {own('H100 SXM 80GB', 120)[2]:.2f} rented {120 * 4.39:.2f}")
print(f"  OverGPU at 400h {2190 / 400:.2f}/h")

(DATA / "gpu-vs-owned-2026-12.csv").write_text("\n".join(gpu_lines) + "\n", encoding="utf-8")
print("\nwrote", DATA / "coding-agent-pr-costs-2026-12.csv")
print("wrote", DATA / "gpu-vs-owned-2026-12.csv")
