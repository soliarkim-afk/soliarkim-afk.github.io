#!/usr/bin/env python3
"""Generate StackSignal cover art and social images with Pillow.

Usage
-----
    python3 scripts/make-covers.py

Requires the Inter and JetBrains Mono variable fonts in work/fonts/
(downloaded from the Google Fonts repository). Output goes to assets/img/.
No text is baked into an AI-generated image: the artwork is drawn here so
the typography stays crisp and the numbers stay correct.
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = next(
    (p for p in (ROOT / "work" / "fonts", ROOT.parents[1] / "work" / "fonts") if p.exists()),
    ROOT / "work" / "fonts",
)
OUT = ROOT / "assets" / "img"

BG_TOP = (5, 6, 10)
BG_BOTTOM = (13, 16, 24)
INK = (240, 242, 247)
INK_DIM = (176, 183, 195)
INK_MUTE = (132, 140, 154)
ACCENT = (129, 140, 248)
GRID = (255, 255, 255)

BARS = [
    ("MiMo", "$0.87", 0.87, (52, 211, 153)),
    ("Neon", "$15", 15.0, (96, 165, 250)),
    ("Carbon", "$20", 20.0, (129, 140, 248)),
    ("Fable 5", "$50", 50.0, (244, 114, 182)),
]

# Caption above the bar chart. Override from another script when the bars
# measure something other than output price per million tokens.
BAR_CAPTION = "OUTPUT PRICE · USD / 1M TOKENS"


def font(size: int, weight: int = 400, mono: bool = False, opsz: int = 32) -> ImageFont.FreeTypeFont:
    path = FONT_DIR / ("JetBrainsMono.ttf" if mono else "Inter.ttf")
    f = ImageFont.truetype(str(path), size)
    try:
        f.set_variation_by_axes([weight] if mono else [opsz, weight])
    except Exception:
        pass
    return f


def tracked(draw: ImageDraw.ImageDraw, xy, text: str, f: ImageFont.FreeTypeFont, fill, tracking: float = 0) -> None:
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=f, fill=fill)
        x += f.getlength(ch) + tracking


def background(w: int, h: int) -> Image.Image:
    base = Image.new("RGB", (1, h))
    px = base.load()
    for y in range(h):
        t = y / max(1, h - 1)
        px[0, y] = tuple(round(BG_TOP[i] + (BG_BOTTOM[i] - BG_TOP[i]) * t) for i in range(3))
    img = base.resize((w, h), Image.BILINEAR).convert("RGBA")

    # soft accent glows
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([w * 0.58, -h * 0.35, w * 1.18, h * 0.75], fill=(79, 70, 229, 90))
    gd.ellipse([w * 0.72, h * 0.28, w * 1.25, h * 1.15], fill=(14, 116, 144, 55))
    gd.ellipse([-w * 0.15, h * 0.55, w * 0.45, h * 1.25], fill=(105, 65, 198, 45))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=max(40, w // 12)))

    # grid
    grid = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gdr = ImageDraw.Draw(grid)
    step = max(28, round(w / 26))
    for x in range(0, w, step):
        gdr.line([(x, 0), (x, h)], fill=(255, 255, 255, 7), width=1)
    for y in range(0, h, step):
        gdr.line([(0, y), (w, y)], fill=(255, 255, 255, 7), width=1)

    img = Image.alpha_composite(img, glow)
    img = Image.alpha_composite(img, grid)

    # vignette
    vig = Image.new("L", (w, h), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-w * 0.25, -h * 0.4, w * 0.95, h * 1.15], fill=90)
    vig = vig.filter(ImageFilter.GaussianBlur(radius=max(60, w // 8)))
    shade = Image.new("RGBA", (w, h), (0, 0, 0, 110))
    img = Image.composite(img, Image.alpha_composite(img, shade), vig)
    return img


def draw_mark(draw: ImageDraw.ImageDraw, x: float, y: float, size: float, mono_font: ImageFont.FreeTypeFont) -> None:
    draw.rounded_rectangle([x, y, x + size, y + size], radius=size * 0.28,
                           fill=(19, 22, 31, 255), outline=(70, 78, 96, 255), width=max(1, round(size / 20)))
    draw.text((x + size / 2, y + size / 2 + size * 0.02), "S", font=mono_font,
              fill=(255, 255, 255, 255), anchor="mm")


def draw_bars(img: Image.Image, w: int, h: int) -> None:
    # chart frame
    frame = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(frame)
    left, right = w * 0.615, w * 0.945
    base_y = h * 0.80
    top_y = h * 0.20
    d.line([(left, base_y), (right, base_y)], fill=(255, 255, 255, 55), width=max(1, round(h / 600)))
    for i in range(1, 4):
        y = base_y - (base_y - top_y) * i / 4
        d.line([(left, y), (right, y)], fill=(255, 255, 255, 12), width=1)
    img.alpha_composite(frame)

    n = len(BARS)
    span = right - left
    bar_w = span / (n * 1.85)
    gap = (span - bar_w * n) / (n - 1)
    max_h = base_y - top_y

    # soft glow layer beneath the bars
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for i, (_, _, value, color) in enumerate(BARS):
        x0 = left + i * (bar_w + gap)
        bh = max_h * (math.sqrt(value) / math.sqrt(50)) * 0.94
        gd.rounded_rectangle([x0 - bar_w * 0.22, base_y - bh - h * 0.01, x0 + bar_w * 1.22, base_y],
                             radius=bar_w * 0.5, fill=color + (110,))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=max(12, round(h / 22))))
    img.alpha_composite(glow)

    bars = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(bars)
    label_f = font(max(11, round(h / 62)), 500, mono=True)
    name_f = font(max(11, round(h / 64)), 500, mono=True)

    for i, (name, price, value, color) in enumerate(BARS):
        x0 = left + i * (bar_w + gap)
        x1 = x0 + bar_w
        bh = max_h * (math.sqrt(value) / math.sqrt(50)) * 0.94
        top = base_y - bh
        radius = bar_w * 0.16

        # body with a vertical shade, drawn as a masked gradient
        body = Image.new("RGBA", (max(2, round(bar_w)), max(2, round(bh))), color + (0,))
        bd = ImageDraw.Draw(body)
        bw_, bh_ = body.size
        for yy in range(bh_):
            t = yy / max(1, bh_ - 1)
            alpha = round(235 - 55 * t)
            bd.line([(0, yy), (bw_, yy)], fill=color + (alpha,))
        mask = Image.new("L", body.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, body.size[0] - 1, body.size[1] - 1],
                                               radius=radius, fill=255)
        body.putalpha(Image.composite(body.getchannel("A"), Image.new("L", body.size, 0), mask))
        bars.alpha_composite(body, (round(x0), round(top)))

        # top edge highlight
        d.line([(x0 + radius, top + 1.5), (x1 - radius, top + 1.5)],
               fill=(255, 255, 255, 120), width=max(1, round(h / 450)))

        # labels
        d.text(((x0 + x1) / 2, top - h * 0.035), price, font=label_f,
               fill=(226, 231, 240, 255), anchor="mb")
        d.text(((x0 + x1) / 2, base_y + h * 0.032), name, font=name_f,
               fill=INK_MUTE + (255,), anchor="mt")

    img.alpha_composite(bars)

    frame_f = font(max(10, round(h / 78)), 500, mono=True)
    tracked(ImageDraw.Draw(img), (left, top_y - h * 0.055),
            BAR_CAPTION, frame_f, INK_MUTE + (255,), max(1, h / 900))


def draw_signal(img: Image.Image, w: int, h: int) -> None:
    """Faint equaliser motif for covers without a data chart."""
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    left, right = w * 0.56, w * 0.95
    base_y = h * 0.62
    n = 15
    step = (right - left) / n
    bar_w = step * 0.46
    palette = [(129, 140, 248), (52, 211, 153), (96, 165, 250), (244, 114, 182)]
    for i in range(n):
        t = i / (n - 1)
        height = h * (0.10 + 0.20 * abs(math.sin(t * math.pi * 1.6)) + 0.05 * (1 - t))
        x0 = left + i * step
        color = palette[i % len(palette)]
        alpha = 60 + round(50 * (1 - t))
        d.rounded_rectangle([x0, base_y - height, x0 + bar_w, base_y], radius=bar_w / 2,
                            fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(radius=max(1.5, h / 300)))
    img.alpha_composite(layer)


def compose(w: int, h: int, headline: list[str], kicker: str, sub: str, meta: str,
            bars: bool = True, mark: bool = True, brand: str = "STACKSIGNAL",
            brand_sub: str = "INDEPENDENT AI · SAAS · AUTOMATION BENCHMARKS") -> Image.Image:
    img = background(w, h)
    d = ImageDraw.Draw(img)

    pad = w * 0.058
    unit_h = h / 900

    if mark:
        size = 34 * unit_h * 1.6
        draw_mark(d, pad, pad, size, font(max(12, round(size * 0.55)), 600, mono=True))
        tracked(d, (pad + size + 14 * unit_h, pad + size * 0.18), brand,
                font(max(11, round(19 * unit_h)), 600, mono=True), INK + (255,), 2.4 * unit_h)
        tracked(d, (pad + size + 14 * unit_h, pad + size * 0.62), brand_sub,
                font(max(8, round(9.5 * unit_h)), 500, mono=True), INK_MUTE + (255,), 1.1 * unit_h)

    y = h * 0.235
    tracked(d, (pad, y), kicker.upper(),
            font(max(10, round(13 * unit_h)), 500, mono=True), ACCENT + (255,), 2.2 * unit_h)

    y += h * 0.055
    head_font = font(max(24, round(h * 0.082)), 700, opsz=28)
    line_h = head_font.size * 1.06
    for line in headline:
        d.text((pad, y), line, font=head_font, fill=INK + (255,))
        y += line_h

    y += h * 0.035
    sub_font = font(max(12, round(h * 0.028)), 400, opsz=28)
    d.text((pad, y), sub, font=sub_font, fill=INK_DIM + (255,))

    y += h * 0.055
    tracked(d, (pad, y), meta.upper(),
            font(max(9, round(11.5 * unit_h)), 500, mono=True), INK_MUTE + (255,), 1.6 * unit_h)

    # footer rule and site address
    rule_y = h * 0.885
    d.line([(pad, rule_y), (w * 0.55, rule_y)], fill=(255, 255, 255, 26), width=1)
    tracked(d, (pad, rule_y + h * 0.022), "SOLIARKIM-AFK.GITHUB.IO",
            font(max(8, round(10.5 * unit_h)), 500, mono=True), INK_MUTE + (255,), 1.4 * unit_h)

    if bars:
        draw_bars(img, w, h)
    else:
        draw_signal(img, w, h)

    return img


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    cover = compose(
        1600, 900,
        headline=["Gemini 4 Carbon", "vs. Claude Fable 5", "vs. GPT-6 Astra"],
        kicker="Coding benchmark · December 2026",
        sub="Seven models inside 28 Elo points. Prices that span 57x.",
        meta="7 models · 5 price pages · 1 interactive calculator",
    )
    cover.convert("RGB").save(OUT / "cover-carbon-fable5-astra.png", optimize=True)

    og = compose(
        1200, 630,
        headline=["Gemini 4 Carbon", "vs. Claude Fable 5", "vs. GPT-6 Astra"],
        kicker="Coding benchmark · December 2026",
        sub="Seven models inside 28 Elo points. Prices that span 57x.",
        meta="7 models · 5 price pages · 1 calculator",
    )
    og.convert("RGB").save(OUT / "og-carbon-fable5-astra.png", optimize=True)

    default = compose(
        1600, 900,
        headline=["Benchmarks you", "can rerun."],
        kicker="StackSignal · independent testing",
        sub="Cost math you can check, from provider price pages.",
        meta="AI models · automation · saas & tools",
        bars=False,
    )
    default.convert("RGB").save(OUT / "cover-default.jpg", quality=88, optimize=True)

    og_default = compose(
        1200, 630,
        headline=["Benchmarks you", "can rerun."],
        kicker="StackSignal · independent testing",
        sub="Cost math you can check, from provider price pages.",
        meta="AI models · automation · saas & tools",
        bars=False,
    )
    og_default.convert("RGB").save(OUT / "og-default.png", optimize=True)

    print("wrote cover-carbon-fable5-astra.png, og-carbon-fable5-astra.png, cover-default.jpg, og-default.png")


if __name__ == "__main__":
    main()
