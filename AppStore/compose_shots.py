#!/usr/bin/python3
"""Lay the raw Stache panels (AppStore/raw/) on 2880x1800 backgrounds with a
caption, for the Mac App Store - v1.0.0

    ./venv/bin/python AppStore/make_shots.py
    /usr/bin/python3 AppStore/compose_shots.py     writes AppStore/screenshots/stache-N.png
"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
OUT = os.path.join(HERE, "screenshots")
os.makedirs(OUT, exist_ok=True)
W, H = 2880, 1800
FONT = "/System/Library/Fonts/HelveticaNeue.ttc"


def font(size, bold=False):
    return ImageFont.truetype(FONT, size, index=1 if bold else 0)


def background(top, bottom):
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        t = y / (H - 1)
        row = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        for x in range(W):
            px[x, y] = row
    return img


def rounded(img, radius):
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0) + img.size, radius, fill=255)
    out = img.convert("RGBA")
    out.putalpha(mask)
    return out


def place(canvas, panel, box_w, box_h, cx, top):
    """Scale the panel to fit box_w x box_h, centre it on cx, with a shadow."""
    scale = min(box_w / panel.width, box_h / panel.height)
    size = (int(panel.width * scale), int(panel.height * scale))
    panel = rounded(panel.resize(size, Image.LANCZOS), 28)
    x, y = int(cx - size[0] / 2), int(top + (box_h - size[1]) / 2)
    shadow = Image.new("RGBA", (size[0] + 240, size[1] + 240), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        (120, 150, 120 + size[0], 150 + size[1]), 28, fill=(0, 0, 0, 150))
    shadow = shadow.filter(ImageFilter.GaussianBlur(40))
    canvas.paste(shadow, (x - 120, y - 120), shadow)
    canvas.paste(panel, (x, y), panel)
    return size


def caption(canvas, title, sub):
    d = ImageDraw.Draw(canvas)
    f1, f2 = font(112, True), font(52)
    d.text((W / 2, 150), title, font=f1, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 250), sub, font=f2, fill=(222, 228, 245), anchor="mm")


SHOTS = [
    ("picker-grid.png", "Everything you copy, one hotkey away",
     "Text and images, with the time and the app they came from.",
     ((36, 44, 92), (104, 70, 140)), 2480, 1280),
    ("picker-search.png", "Find it fast",
     "Search by text, app or date. Try \u201cyesterday\u201d, \u201cterminal\u201d or \u201caugust\u201d.",
     ((22, 66, 98), (52, 118, 142)), 2480, 1280),
    ("picker-strip.png", "Or keep a strip above the Dock",
     "Choose strip, column or grid in Preferences.",
     ((70, 40, 96), (156, 82, 104)), 2640, 700),
    ("prefs.png", "Make it yours",
     "Layout, card size, hotkey, history limits and background color.",
     ((26, 70, 86), (70, 120, 110)), 1300, 1280),
]

for n, (name, title, sub, (top, bottom), bw, bh) in enumerate(SHOTS, 1):
    canvas = background(top, bottom).convert("RGBA")
    panel = Image.open(os.path.join(RAW, name)).convert("RGBA")
    flat = Image.new("RGBA", panel.size, (255, 255, 255, 255))   # windows are opaque
    panel = Image.alpha_composite(flat, panel).convert("RGB")
    caption(canvas, title, sub)
    place(canvas, panel, bw, 1380, W / 2, 330)
    path = os.path.join(OUT, "stache-%d.png" % n)
    canvas.convert("RGB").save(path)
    print("wrote", path, canvas.size)
