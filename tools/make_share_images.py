#!/usr/bin/env python3
"""Make a share picture (1200x630) for every guide and main page.

Run after adding or retitling pages:  python3 tools/make_share_images.py
Needs Pillow (pip install pillow). Writes src/static/og/<page>.jpg, which
build.py then uses as that page's og:image. Existing pictures are redrawn
only when the page's heading has changed.
"""
import json
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
OUT = SRC / "static" / "og"
FONTS = Path(__file__).resolve().parent / "fonts"
W, H = 1200, 630
PAPER, SHEET, INK, SOFT, PEN, MARK = "#f5f6f9", "#ffffff", "#0f1b3d", "#4a5672", "#1b3fcc", "#ffe25a"


def font(weight, size):
    return ImageFont.truetype(str(FONTS / f"lexend-{weight}.ttf"), size)


def wrap(draw, text, fnt, width):
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if draw.textlength(trial, font=fnt) <= width:
            line = trial
        else:
            lines.append(line)
            line = word
    lines.append(line)
    return lines


def draw_card(heading, kicker, footer):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((48, 48, W - 48, H - 48), radius=18, fill=SHEET)
    d.rectangle((48, 48, 60, H - 48), fill=PEN)
    d.text((110, 96), "Tutor Lawrence", font=font(600, 34), fill=PEN)
    d.text((110, 144), kicker, font=font(400, 26), fill=SOFT)
    size = 64
    while True:
        fnt = font(600, size)
        lines = wrap(d, heading, fnt, W - 220)
        if len(lines) <= 4 or size <= 40:
            break
        size -= 4
    y = 220
    lh = int(size * 1.22)
    for i, line in enumerate(lines[:4]):
        if i == 0:
            w = d.textlength(line, font=fnt)
            d.rectangle((106, y + int(size * 0.62), 114 + w, y + int(size * 1.02)), fill=MARK)
        d.text((110, y), line, font=fnt, fill=INK)
        y += lh
    d.text((110, H - 118), footer, font=font(400, 26), fill=SOFT)
    return img


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    stamp_file = Path(__file__).resolve().parent / "share_image_headings.json"
    stamps = json.loads(stamp_file.read_text()) if stamp_file.exists() else {}
    made = 0
    for page in sorted((SRC / "pages").rglob("*.html")):
        raw = page.read_text(encoding="utf-8")
        m = re.match(r"\s*<!--\s*(\{.*?\})\s*-->", raw, re.S)
        meta = json.loads(m.group(1))
        if meta.get("draft") or meta.get("noindex"):
            continue
        rel = page.relative_to(SRC / "pages").with_suffix("").as_posix()
        slug = rel.replace("/", "--")
        heading = meta.get("heading") or re.sub(r"\s*[|·]\s*Tutor Lawrence$", "", re.sub(r"^Tutor Lawrence\s*[|·-]\s*", "", meta["title"]))
        if re.search(r"[^\u0000-\u024f\u2000-\u206f]", heading):
            continue  # the card font has no Chinese or Arabic letters; build.py uses the site's own picture
        is_guide = meta.get("type") in ("guide", "hub")
        kicker = meta.get("topic") or ("Free guide" if is_guide else "One-to-one English lessons online")
        footer = ("Free guide by a British English tutor  ·  tutorlawrence.com" if is_guide
                  else "British English tutor  ·  tutorlawrence.com")
        dest = OUT / f"{slug}.jpg"
        if dest.exists() and stamps.get(slug) == heading + footer:
            continue
        draw_card(heading, kicker, footer).save(dest, "JPEG", quality=84)
        stamps[slug] = heading + footer
        made += 1
    stamp_file.write_text(json.dumps(stamps, ensure_ascii=False, indent=1))
    print(f"Drew {made} share pictures in {OUT}")


if __name__ == "__main__":
    main()
