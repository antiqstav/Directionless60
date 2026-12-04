"""
Renders what the assembled keyboard looks like, straight from the KLE layout:
  docs/keyboard_top.png    top-down view
  docs/keyboard_angle.png  angled "desk" view

  "<KiCad>/bin/python.exe" render_keyboard.py
"""
import json
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
KLE = os.path.join(HERE, "..", "layout", "directionless60-kle.json")
FONTS = "C:/Windows/Fonts"

S = 12                       # px per mm
U = 19.05
CAP = 18.1                   # keycap footprint (mm)
BOARD_W, BOARD_H = 15 * U, 97.5
RIM = 10.0                   # case wall around the plate (mm)


# "coffee & tiramisu" colourway
CASE = (236, 222, 199)        # mascarpone cream
CASE_EDGE = (196, 170, 138)   # ladyfinger
COCOA = (92, 58, 38)          # cocoa dusting (deck lettering)
PLATE = (38, 28, 22)
ALPHA = (222, 196, 160)       # latte
MOD = (82, 54, 38)            # espresso
ACCENT = (166, 108, 64)       # caramel macchiato
LEGEND_DARK = (70, 44, 30)
LEGEND_LIGHT = (240, 226, 204)
NAME = "Directionless60"
MODS = {"tab", "caps lock", "shift", "control", "option", "command", "|\n\\"}
ACCENTS = {"delete", "enter"}


def font(name, mm):
    return ImageFont.truetype(os.path.join(FONTS, name), int(mm * S))


F_MAIN, F_SUB, F_WORD = font("segoeuisl.ttf", 4.6), font("segoeuisl.ttf", 3.4), font("segoeui.ttf", 2.7)


def parse_kle(path):
    keys, y = [], 0.0
    for row in json.load(open(path)):
        x, w = 0.0, 1.0
        for item in row:
            if isinstance(item, dict):
                w = item.get("w", w)
                continue
            keys.append((x, y, w, item))
            x += w
            w = 1.0
        y += 1
    return keys


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


def rrect(d, box, r, fill):
    d.rounded_rectangle([round(v) for v in box], radius=round(r), fill=fill)


def draw_key(img, d, x0, y0, w, label):
    """x0, y0: top-left of the key unit in px"""
    low = label.lower()
    base = ACCENT if low in ACCENTS else MOD if low in MODS else ALPHA
    gap = (U - CAP) / 2 * S
    bx0, by0, bx1, by1 = x0 + gap, y0 + gap, x0 + w * U * S - gap, y0 + U * S - gap
    # soft contact shadow on the plate
    rrect(d, (bx0 + 0.3 * S, by0 + 0.9 * S, bx1 + 0.3 * S, by1 + 0.9 * S), 1.4 * S, (12, 12, 14))
    rrect(d, (bx0, by0, bx1, by1), 1.4 * S, shade(base, 0.78))                 # skirt
    tx0, ty0, tx1, ty1 = bx0 + 2.3 * S, by0 + 1.2 * S, bx1 - 2.3 * S, by1 - 3.1 * S
    rrect(d, (tx0 - 0.5 * S, ty0 - 0.3 * S, tx1 + 0.5 * S, ty1 + 1.2 * S), 1.6 * S, shade(base, 0.9))
    rrect(d, (tx0, ty0, tx1, ty1), 1.4 * S, base)                              # top surface
    rrect(d, (tx0 + 0.4 * S, ty0 + 0.3 * S, tx1 - 0.4 * S, ty0 + 1.6 * S), 1.0 * S, shade(base, 1.04))
    ink = LEGEND_LIGHT if base != ALPHA else LEGEND_DARK
    pad = 1.4 * S
    if not label:
        return
    parts = label.split("\n")
    if len(parts) == 2:
        d.text((tx0 + pad, ty0 + 0.7 * S), parts[0], font=F_SUB, fill=ink)
        d.text((tx0 + pad, ty0 + 5.6 * S), parts[1], font=F_SUB, fill=ink)
    elif len(label) == 1:
        d.text((tx0 + pad, ty0 + 0.6 * S), label, font=F_MAIN, fill=ink)
    else:
        d.text((tx0 + pad, ty1 - 4.6 * S), label, font=F_WORD, fill=ink)


def render_top():
    W = int((BOARD_W + 2 * RIM) * S)
    H = int((BOARD_H + 2 * RIM) * S)
    img = Image.new("RGB", (W, H), CASE)
    d = ImageDraw.Draw(img)
    # case top with a subtle bevel, then the well the plate sits in
    rrect(d, (0, 0, W - 1, H - 1), 6 * S, CASE)
    rrect(d, (0.6 * S, 0.6 * S, W - 0.6 * S, H - 0.6 * S), 5.5 * S, shade(CASE, 1.03))
    ox, oy = RIM * S, RIM * S
    rrect(d, (ox - 1.2 * S, oy - 1.2 * S, ox + (BOARD_W + 1.2) * S, oy + (BOARD_H + 1.2) * S), 1.6 * S, CASE_EDGE)
    rrect(d, (ox - 0.4 * S, oy - 0.4 * S, ox + (BOARD_W + 0.4) * S, oy + (BOARD_H + 0.4) * S), 1.0 * S, shade(PLATE, 0.7))
    rrect(d, (ox, oy, ox + BOARD_W * S, oy + BOARD_H * S), 0.8 * S, PLATE)
    # the empty corner right of the space bar is covered by the case deck, with the name on it
    dx0, dy0 = ox + (10 * U + 0.3) * S, oy + (4 * U + 0.3) * S
    dx1, dy1 = ox + (BOARD_W + 1.2) * S, oy + (BOARD_H + 1.2) * S
    d.rectangle([dx0 - 0.5 * S, dy0 - 0.5 * S, dx1, dy1], fill=CASE_EDGE)      # step shadow (left + top edge)
    d.rectangle([dx0, dy0, dx1, dy1], fill=shade(CASE, 1.03))
    f_name = font("BOD_R.TTF", 9.0)          # Bodoni MT Regular, like the original artwork
    tw = d.textlength(NAME, font=f_name)
    asc, desc = f_name.getmetrics()
    cx, cy = (dx0 + dx1) / 2, (dy0 + dy1) / 2
    d.text((cx - tw / 2, cy - (asc + desc) / 2 - 0.4 * S), NAME, font=f_name, fill=COCOA)
    for x, y, w, label in parse_kle(KLE):
        draw_key(img, d, ox + x * U * S, oy + y * U * S, w, label)
    # round the outer corners onto a transparent background
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, W - 1, H - 1], radius=6 * S, fill=255)
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out


def perspective_coeffs(dst, src):
    """coefficients for Image.transform(PERSPECTIVE) mapping output quad dst -> input quad src"""
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        b += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(b, float)).tolist()


def on_backdrop(top, W, H, place, shadow_box):
    bg = Image.new("RGB", (W, H), (236, 236, 239))
    g = np.linspace(0, 1, H)[:, None, None]
    bg = Image.fromarray((np.array(bg, float) * (1.0 - 0.10 * g)).astype(np.uint8))
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).rounded_rectangle(shadow_box, radius=80, fill=120)
    sh = sh.filter(ImageFilter.GaussianBlur(45))
    bg.paste((60, 60, 70), (0, 0), sh)
    bg.paste(top, place, top)
    return bg


def main():
    top = render_top()
    w, h = top.size

    # top view on a soft backdrop
    M = 220
    img = on_backdrop(top, w + 2 * M, h + 2 * M, (M, M), (M + 20, M + 60, M + w - 20, M + h + 70))
    img.save(os.path.join(HERE, "keyboard_top.png"), optimize=True)

    # angled view: add the front wall of the case, then tilt away from the viewer
    wall = int(11 * S)
    body = Image.new("RGBA", (w, h + wall), (0, 0, 0, 0))
    front = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(front).rounded_rectangle([0, 0, w - 1, h - 1], radius=6 * S, fill=shade(CASE, 0.72) + (255,))
    body.paste(front, (0, wall), front)
    body.paste(top, (0, 0), top)
    inset, squash = 0.085 * w, 0.62
    out_w, out_h = w, int((h + wall) * squash)
    dst = [(inset, 0), (out_w - inset, 0), (out_w, out_h), (0, out_h)]
    src = [(0, 0), (w, 0), (w, h + wall), (0, h + wall)]
    tilted = body.transform((out_w, out_h), Image.PERSPECTIVE, perspective_coeffs(dst, src), Image.BICUBIC)
    M = 200
    W, H = out_w + 2 * M, out_h + 2 * M
    img = on_backdrop(tilted, W, H, (M, M), (M + 40, M + out_h - 120, M + out_w - 40, M + out_h + 50))
    img.save(os.path.join(HERE, "keyboard_angle.png"), optimize=True)
    print("wrote keyboard_top.png", (w + 440, h + 440), "and keyboard_angle.png", (W, H))


if __name__ == "__main__":
    main()
