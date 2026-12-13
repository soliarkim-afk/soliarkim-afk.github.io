#!/usr/bin/env python3
"""생성한 원본 이미지를 블로그용 규격으로 변환한다.

- assets/img/*.png (세로 원본)  ->  16:9 (1200x630) og 이미지 + 800x450 카드 썸네일
- 배경은 원본을 흐리게 채우고, 전경은 원본 전체를 높이에 맞춰 중앙 배치한다.

사용: python3 scripts/make-images.py
"""
from pathlib import Path

from PIL import Image, ImageFilter, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "assets" / "img"

SPECS = {
    # 원본 파일명(확장자 제외): (og 출력명, 카드 출력명)
    "og-default": ("og-default.jpg", "thumb-default.jpg"),
    "cover-events": ("og-events.jpg", "thumb-events.jpg"),
    "cover-contest": ("og-contest.jpg", "thumb-contest.jpg"),
    "cover-review": ("og-review.jpg", "thumb-review.jpg"),
}


def compose(src: Image.Image, size: tuple[int, int], *, fit: str = "pad") -> Image.Image:
    """fit="pad": 원본 전체를 중앙에 두고 배경을 흐리게 채운다(OG용).
    fit="crop": 16:9로 가운데를 잘라 채운다(카드 썸네일용)."""
    tw, th = size
    src = src.convert("RGB")

    if fit == "crop":
        scale = max(tw / src.width, th / src.height)
        resized = src.resize((max(tw, int(src.width * scale)), max(th, int(src.height * scale))), Image.LANCZOS)
        left = (resized.width - tw) // 2
        top = (resized.height - th) // 2
        return resized.crop((left, top, left + tw, top + th))

    bg = src.copy()
    scale = max(tw / bg.width, th / bg.height)
    bg = bg.resize((max(tw, int(bg.width * scale)), max(th, int(bg.height * scale))), Image.LANCZOS)
    left = (bg.width - tw) // 2
    top = (bg.height - th) // 2
    bg = bg.crop((left, top, left + tw, top + th))
    bg = bg.filter(ImageFilter.GaussianBlur(34))
    bg = ImageEnhance.Brightness(bg).enhance(0.82)

    fg_scale = th / src.height
    fg = src.resize((max(1, int(src.width * fg_scale)), th), Image.LANCZOS)
    if fg.width > tw:
        fg = fg.crop(((fg.width - tw) // 2, 0, (fg.width - tw) // 2 + tw, th))

    canvas = bg.copy()
    canvas.paste(fg, ((tw - fg.width) // 2, 0))
    return canvas


def main() -> None:
    for stem, (og_name, thumb_name) in SPECS.items():
        src_path = IMG / f"{stem}.png"
        if not src_path.exists():
            print(f"skip (없음): {src_path.name}")
            continue
        with Image.open(src_path) as raw:
            og = compose(raw, (1200, 630))
            og.save(IMG / og_name, "JPEG", quality=86, optimize=True, progressive=True)
            thumb = compose(raw, (800, 450), fit="crop")
            thumb.save(IMG / thumb_name, "JPEG", quality=80, optimize=True, progressive=True)
        print(f"ok: {og_name}, {thumb_name}")


if __name__ == "__main__":
    main()
