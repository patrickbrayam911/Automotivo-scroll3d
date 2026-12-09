#!/usr/bin/env python3
"""Still helpers for the Go Imports scroll-world build.

  stills.py webp     <src.png> <dst.webp>             # site poster, max 1800 wide
  stills.py canvas   <src.png> <dst.png>              # 1080x1920 portrait start canvas (pipeline 6b)
  stills.py frame2webp <src.png> <dst.webp>           # mobile poster from a portrait frame
  stills.py placeholder <idx> <label> <dst.png> [w h] # flat placeholder scene
"""
import sys
from PIL import Image, ImageDraw, ImageFont

BG = (0xF3, 0xED, 0xE4)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
COLORS = [(0xD9, 0x48, 0x3B), (0x7F, 0xA7, 0xC9), (0x3B, 0x3F, 0x46),
          (0xE2, 0xC9, 0xA0), (0xD9, 0x48, 0x3B), (0x1F, 0x2A, 0x44)]


def webp(src, dst, maxw=1800):
    im = Image.open(src).convert("RGB")
    if im.width > maxw:
        im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    im.save(dst, "WEBP", quality=84, method=6)


def edge_color(im):
    """Median colour of the image border = the generated background's real colour."""
    import statistics as st
    im = im.convert("RGB")
    w, h = im.size
    px = [im.getpixel((x, y)) for x in range(0, w, 8) for y in (2, h - 3)]
    px += [im.getpixel((x, y)) for y in range(0, h, 8) for x in (2, w - 3)]
    return tuple(int(st.median(c[k] for c in px)) for k in range(3))


def canvas(src, dst, W=1080, H=1920, feather=70):
    im = Image.open(src).convert("RGB")
    bg = edge_color(im)
    w = round(W * 0.94)
    h = round(im.height * w / im.width)
    im = im.resize((w, h), Image.LANCZOS)
    # feathered mask so the still's own background melts into the fill colour
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    for k in range(feather):
        v = round(255 * (k + 1) / feather)
        md.rectangle([k, k, w - 1 - k, h - 1 - k], outline=v)
    md.rectangle([feather, feather, w - 1 - feather, h - 1 - feather], fill=255)
    out = Image.new("RGB", (W, H), bg)
    out.paste(im, ((W - w) // 2, round(H * 0.45 - h / 2)), mask)
    out.save(dst)


def placeholder(idx, label, dst, W=1800, H=1200):
    idx = int(idx)
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    u = min(W, H * 1.5) / 1800  # scale unit so portrait canvases look similar
    cx, cy = W / 2, H * 0.47
    # island: shadow, sand slab, coloured block
    d.ellipse([cx - 560 * u, cy + 170 * u, cx + 560 * u, cy + 290 * u], fill=(0xE3, 0xDB, 0xCF))
    d.rounded_rectangle([cx - 520 * u, cy - 40 * u, cx + 520 * u, cy + 230 * u], 90 * u, fill=(0xE2, 0xC9, 0xA0))
    d.rounded_rectangle([cx - 520 * u, cy - 80 * u, cx + 520 * u, cy + 160 * u], 90 * u, fill=(0xEC, 0xD9, 0xB8))
    c = COLORS[(idx - 1) % len(COLORS)]
    d.rounded_rectangle([cx - 230 * u, cy - 330 * u, cx + 230 * u, cy + 60 * u], 40 * u, fill=c)
    d.rounded_rectangle([cx - 150 * u, cy - 250 * u, cx + 150 * u, cy - 60 * u], 24 * u, fill=(0xF3, 0xED, 0xE4))
    big = ImageFont.truetype(FONT, round(92 * u))
    small = ImageFont.truetype(FONT, round(34 * u))
    t = f"{idx} · {label}"
    d.text((cx, cy + 380 * u), t, font=big, fill=(0x1F, 0x2A, 0x44), anchor="mm")
    d.text((cx, cy + 470 * u), "PLACEHOLDER — substituir pela geração do Higgsfield",
           font=small, fill=(0x6B, 0x6F, 0x78), anchor="mm")
    im.save(dst)


if __name__ == "__main__":
    cmd, a = sys.argv[1], sys.argv[2:]
    if cmd == "webp":
        webp(*a)
    elif cmd == "frame2webp":
        webp(a[0], a[1], maxw=1080)
    elif cmd == "canvas":
        canvas(*a)
    elif cmd == "placeholder":
        if len(a) == 5:
            placeholder(a[0], a[1], a[2], int(a[3]), int(a[4]))
        else:
            placeholder(*a)
    else:
        sys.exit(__doc__)
