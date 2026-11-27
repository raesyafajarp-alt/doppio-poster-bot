#!/usr/bin/env python3
"""Render entry.png — the Doppio poster for the make.fun bounty.

Creative (decided in this session): a bold, clean 1200x675 poster.
Deep indigo-to-violet gradient, glowing sound-wave arcs, a white
note card in the middle, huge DOPPIO headline, the tagline, two pill
badges (60+ languages / No bot joins) and heydoppio.com at the bottom.
Everything is drawn with Pillow only, so the render is byte-for-byte
reproducible: run it twice, get the same PNG.

Usage: python3 render_poster.py   (writes entry.png next to this file)
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1200, 675

BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

TOP = (23, 16, 61)       # deep indigo
MID = (76, 29, 149)      # violet
BOT = (124, 58, 237)     # bright violet
CYAN = (34, 211, 238)
WHITE = (255, 255, 255)
SOFT = (226, 232, 240)


def font(path, size):
    return ImageFont.truetype(path, size)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vertical_gradient(size, stops):
    img = Image.new("RGB", size)
    px = img.load()
    n = size[1]
    for y in range(n):
        t = y / max(n - 1, 1)
        # walk the stops
        if t < 0.5:
            c = lerp(stops[0], stops[1], t / 0.5)
        else:
            c = lerp(stops[1], stops[2], (t - 0.5) / 0.5)
        for x in range(size[0]):
            px[x, y] = c
    return img


def centered(draw, cx, y, text, fnt, fill):
    box = draw.textbbox((0, 0), text, font=fnt)
    w = box[2] - box[0]
    draw.text((cx - w / 2 - box[0], y), text, font=fnt, fill=fill)
    return box[3] - box[1]


def tracked(draw, cx, y, text, fnt, fill, tracking=18):
    """Draw text with extra letter spacing, centered on cx."""
    widths = []
    total = 0
    for ch in text:
        box = draw.textbbox((0, 0), ch, font=fnt)
        w = box[2] - box[0]
        widths.append(w)
        total += w
    total += tracking * (len(text) - 1)
    x = cx - total / 2
    top = None
    for ch, w in zip(text, widths):
        box = draw.textbbox((0, 0), ch, font=fnt)
        draw.text((x - box[0], y), ch, font=fnt, fill=fill)
        if top is None:
            top = box[1]
        x += w + tracking
    box = draw.textbbox((0, 0), text, font=fnt)
    return box[3] - box[1]


def pill(draw, cx, y, text, fnt, fill, outline=None, text_fill=WHITE, pad_x=26, pad_y=12):
    box = draw.textbbox((0, 0), text, font=fnt)
    tw, th = box[2] - box[0], box[3] - box[1]
    w, h = tw + pad_x * 2, th + pad_y * 2
    x0, y0 = cx - w / 2, y
    if fill is not None:
        draw.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=h // 2, fill=fill)
    if outline is not None:
        draw.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=h // 2,
                               outline=outline, width=3)
    draw.text((cx - tw / 2 - box[0], y0 + pad_y), text, font=fnt, fill=text_fill)
    return w


def main():
    img = vertical_gradient((W, H), [TOP, MID, BOT])
    draw = ImageDraw.Draw(img, "RGBA")

    # Decorative sound-wave arcs, bottom-left and top-right, translucent.
    for cx, cy, base_r, alpha in [(1050, -60, 120, 46), (-80, 700, 140, 40)]:
        for i in range(4):
            r = base_r + i * 55
            draw.ellipse([cx - r, cy - r, cx + r, cy + r],
                         outline=(255, 255, 255, alpha), width=3)
    # Dotted sparkle field.
    for (x, y, r) in [(90, 120, 4), (150, 90, 3), (1080, 180, 4), (1120, 120, 3),
                      (60, 520, 3), (1140, 540, 4), (980, 90, 3), (220, 600, 3)]:
        draw.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 110))

    # Headline.
    tracked(draw, W // 2, 52, "DOPPIO", font(BOLD, 148), WHITE, tracking=26)
    # Accent rule under the headline.
    draw.rounded_rectangle([W // 2 - 130, 228, W // 2 + 130, 236],
                           radius=4, fill=CYAN)

    # Tagline.
    centered(draw, W // 2, 258, "Your AI note taker for meetings, classes & calls",
             font(BOLD, 40), WHITE)

    # White note card with sound bars.
    card = [W // 2 - 330, 330, W // 2 + 330, 478]
    draw.rounded_rectangle(card, radius=22, fill=WHITE)
    # Folded corner.
    draw.polygon([(card[2] - 52, card[1]), (card[2], card[1]),
                  (card[2], card[1] + 52)], fill=(203, 213, 225))
    # Ruled lines on the card.
    for i, y in enumerate([362, 392, 422]):
        ln = 330 if i < 2 else 210
        draw.rounded_rectangle([card[0] + 36, y, card[0] + 36 + ln, y + 10],
                               radius=5, fill=(148, 163, 184))
    # Sound bars on the card's right side.
    bars = [26, 48, 70, 52, 34, 58, 40]
    bx = card[2] - 190
    for i, bh in enumerate(bars):
        x0 = bx + i * 22
        draw.rounded_rectangle([x0, 448 - bh, x0 + 13, 448],
                               radius=6, fill=(124, 58, 237) if i % 2 else CYAN)

    # Pill badges.
    f_pill = font(BOLD, 34)
    w1 = pill(draw, W // 2 - 175, 512, "60+ languages", f_pill, fill=CYAN,
              text_fill=(23, 16, 61))
    pill(draw, W // 2 + 175, 512, "No bot joins", f_pill, fill=None,
         outline=WHITE, text_fill=WHITE)

    # URL at the bottom.
    centered(draw, W // 2, 592, "heydoppio.com", font(BOLD, 52), WHITE)

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
