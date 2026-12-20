#!/usr/bin/env python3
"""
Dafter Quest: The Paperwork Pilot — procedural asset + audio generator.

Draws the complete offline asset pack (districts, interiors, characters,
bosses, props, UI, brand, documents, stamps, icons, quest cards) and
synthesizes all music / ambience / SFX, in a consistent semi-flat
isometric style using the design-plan palette. Light comes from the
upper-left; soft shadows fall to the lower-right.

Usage:  python3 tools/generate_assets.py [--no-audio]
Requires: Pillow, numpy. Uses ffmpeg (if present) to encode MP3 audio;
otherwise leaves .wav files.
"""
import math, os, random, subprocess, sys, wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
RNG = random.Random(20261220)

# ---------------------------------------------------------------- palette
def C(h):
    h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
CONCRETE, SANDSTONE, FGREEN, CREAM, INK = C("#bdb5a8"), C("#d8c3a0"), C("#7a9a82"), C("#efe6d2"), C("#1f3a5f")
STAMPRED, FOLDERY, TOKENOR, APPGREEN = C("#c1272d"), C("#f2b632"), C("#ee7b30"), C("#2e8b57")
SKY_TOP, SKY_BOT = C("#bcd8f2"), C("#f6e8c8")
PAPER, DARK = C("#fdfaf0"), C("#2b2b30")
SKINS = [C("#f2c79b"), C("#e0aa72"), C("#c98a54"), C("#a96f3e"), C("#8a5830")]
HAIRS = [C("#241a14"), C("#3a2a1c"), C("#5a4632"), C("#8a8a8a"), C("#d9d9d9")]

def shade(col, f):
    return tuple(max(0, min(255, int(v * f))) for v in col)
def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
def rgba(col, a=255):
    return col + (a,)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
def font(size, bold=False, serif=False, mono=False):
    name = ("DejaVuSerif-Bold.ttf" if bold else "DejaVuSerif.ttf") if serif else \
           ("DejaVuSansMono-Bold.ttf" if bold else "DejaVuSansMono.ttf") if mono else \
           ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
    try:
        return ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    except Exception:
        return ImageFont.load_default()

def new(w, h, col=None):
    return Image.new("RGBA", (w, h), rgba(col) if col else (0, 0, 0, 0))

def save(img, rel):
    p = ASSETS / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    img.save(p)
    return p

def vgrad(img, top, bot, y0=0, y1=None):
    y1 = img.height if y1 is None else y1
    d = ImageDraw.Draw(img)
    for y in range(y0, y1):
        d.line([(0, y), (img.width, y)], fill=rgba(mix(top, bot, (y - y0) / max(1, y1 - y0))))
    return img

def soft_shadow(img, box, alpha=90, blur=10):
    sh = new(img.width, img.height)
    ImageDraw.Draw(sh).ellipse(box, fill=(40, 35, 25, alpha))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))

def rrect(d, box, r, **kw):
    d.rounded_rectangle(box, radius=r, **kw)

def text_center(d, cx, cy, s, f, fill, **kw):
    d.text((cx, cy), s, font=f, fill=rgba(fill) if len(fill) == 3 else fill, anchor="mm", **kw)

def speckle(d, box, n, col, alpha=40, rmax=3):
    x0, y0, x1, y1 = box
    for _ in range(n):
        x, y, r = RNG.uniform(x0, x1), RNG.uniform(y0, y1), RNG.uniform(1, rmax)
        d.ellipse([x-r, y-r, x+r, y+r], fill=rgba(col, alpha))

# ------------------------------------------------------------- iso shapes
def iso_box(d, x, y, w, dep, h, wall, roof=None, outline=None):
    """Isometric box: front face (x..x+w, y-h..y), right side depth dep, roof on top.
    (x,y) is bottom-left of the front face. Depth goes up-right at 2:1."""
    roof = roof or shade(wall, 1.12)
    dx, dy = dep * 0.5, -dep * 0.25
    # right side (darker)
    d.polygon([(x+w, y), (x+w+dx, y+dy), (x+w+dx, y+dy-h), (x+w, y-h)], fill=rgba(shade(wall, 0.78)))
    # front (lit)
    d.rectangle([x, y-h, x+w, y], fill=rgba(wall))
    # roof
    d.polygon([(x, y-h), (x+dx, y-h+dy), (x+w+dx, y-h+dy), (x+w, y-h)], fill=rgba(roof))
    if outline:
        d.rectangle([x, y-h, x+w, y], outline=rgba(outline), width=2)
    return (x, y-h, x+w, y)

def windows(d, box, cols, rows, col=C("#9fc4d8"), lit=0.25, pad=14):
    x0, y0, x1, y1 = box
    if cols < 1 or rows < 1: return
    cw, ch = (x1-x0-pad*2)/cols, (y1-y0-pad*2)/rows
    for i in range(cols):
        for j in range(rows):
            wx, wy = x0+pad+i*cw+cw*0.18, y0+pad+j*ch+ch*0.15
            c = C("#ffe9a8") if RNG.random() < lit else shade(col, RNG.uniform(0.85, 1.1))
            d.rectangle([wx, wy, wx+cw*0.64, wy+ch*0.7], fill=rgba(c), outline=rgba(shade(c, 0.6)), width=2)
            d.line([(wx+cw*0.32, wy), (wx+cw*0.32, wy+ch*0.7)], fill=rgba(shade(c, 0.7)), width=2)

def tree(d, x, y, s=1.0, col=None):
    col = col or mix(FGREEN, C("#4a7a52"), RNG.random()*0.6)
    d.polygon([(x-5*s, y), (x+5*s, y), (x+3*s, y-46*s), (x-3*s, y-46*s)], fill=rgba(C("#6b4a2f")))
    for ox, oy, r in [(0,-78,42),(-30,-58,30),(30,-58,30),(0,-52,34),(-16,-88,26),(18,-90,24)]:
        d.ellipse([x+(ox-r)*s, y+(oy-r)*s, x+(ox+r)*s, y+(oy+r)*s], fill=rgba(shade(col, RNG.uniform(0.85, 1.15))))
    speckle(d, (x-55*s, y-125*s, x+55*s, y-30*s), 26, shade(col, 1.25), 70, 3*s)

def lamp(d, x, y, s=1.0):
    d.line([(x, y), (x, y-95*s)], fill=rgba(C("#3c4652")), width=max(2, int(5*s)))
    d.line([(x, y-95*s), (x+22*s, y-102*s)], fill=rgba(C("#3c4652")), width=max(2, int(4*s)))
    d.ellipse([x+14*s, y-108*s, x+32*s, y-94*s], fill=rgba(C("#ffe9a8")), outline=rgba(C("#3c4652")), width=2)

def signboard(d, x, y, w, h, col=INK, post=True):
    if post:
        d.line([(x+w*0.2, y+h), (x+w*0.2, y+h+34)], fill=rgba(C("#5a5148")), width=6)
        d.line([(x+w*0.8, y+h), (x+w*0.8, y+h+34)], fill=rgba(C("#5a5148")), width=6)
    rrect(d, [x, y, x+w, y+h], 8, fill=rgba(col), outline=rgba(shade(col, 0.6)), width=3)
    # blank board: faint ruled lines only, no text
    for i in range(2):
        ly = y + h*(0.38+0.3*i)
        d.line([(x+w*0.15, ly), (x+w*(0.85-0.2*i), ly)], fill=rgba(mix(col, PAPER, 0.55), 160), width=5)

def railing(d, x, y, w, rows=3, col=C("#8b939c")):
    for r in range(rows):
        ry = y + r*34
        d.line([(x, ry), (x+w, ry)], fill=rgba(col), width=5)
        d.line([(x, ry+16), (x+w, ry+16)], fill=rgba(shade(col, 0.85)), width=4)
        for px in range(int(x), int(x+w)+1, 56):
            d.line([(px, ry-4), (px, ry+20)], fill=rgba(shade(col, 0.8)), width=5)
        if r < rows-1:
            ex = x+w if r % 2 == 0 else x
            d.line([(ex, ry), (ex, ry+34)], fill=rgba(col), width=5)

def bench(d, x, y, w=110, col=C("#7a5a3a")):
    d.rectangle([x, y-16, x+w, y-8], fill=rgba(col))
    d.rectangle([x, y-44, x+w, y-36], fill=rgba(shade(col, 1.1)))
    for lx in (x+8, x+w-14):
        d.rectangle([lx, y-36, lx+6, y], fill=rgba(C("#3c4652")))

def rickshaw(d, x, y, s=1.0, body=TOKENOR):
    soft = [(x-58*s, y-6*s), (x+62*s, y-6*s)]
    d.ellipse([x-62*s, y-14*s, x+66*s, y+4*s], fill=(40, 35, 25, 70))
    rrect(d, [x-52*s, y-58*s, x+38*s, y-16*s], int(14*s), fill=rgba(body), outline=rgba(shade(body, 0.65)), width=3)
    d.pieslice([x-58*s, y-102*s, x+44*s, y-30*s], 180, 360, fill=rgba(C("#2e6b4f")), outline=rgba(C("#1e4a36")), width=3)
    d.rectangle([x+38*s, y-56*s, x+62*s, y-20*s], fill=rgba(shade(body, 0.9)), outline=rgba(shade(body, 0.65)), width=3)
    d.rectangle([x-44*s, y-52*s, x-6*s, y-26*s], fill=rgba(C("#cfe3ee")))
    for wx in (-34, 46):
        d.ellipse([x+(wx-15)*s, y-30*s, x+(wx+15)*s, y], fill=rgba(DARK))
        d.ellipse([x+(wx-6)*s, y-21*s, x+(wx+6)*s, y-9*s], fill=rgba(CONCRETE))
    d.ellipse([x+56*s, y-48*s, x+66*s, y-38*s], fill=rgba(C("#ffe9a8")))

def motorbike(d, x, y, s=1.0, col=STAMPRED):
    d.ellipse([x-52*s, y-10*s, x+56*s, y+3*s], fill=(40, 35, 25, 60))
    for wx in (-36, 38):
        d.ellipse([x+(wx-16)*s, y-32*s, x+(wx+16)*s, y], fill=None, outline=rgba(DARK), width=max(3, int(6*s)))
    d.line([(x-36*s, y-16*s), (x-6*s, y-40*s), (x+30*s, y-38*s), (x+38*s, y-16*s)], fill=rgba(col), width=max(3, int(7*s)))
    d.line([(x-26*s, y-46*s), (x+2*s, y-46*s)], fill=rgba(DARK), width=max(3, int(7*s)))
    d.line([(x+30*s, y-38*s), (x+42*s, y-58*s)], fill=rgba(C("#3c4652")), width=max(2, int(5*s)))
    d.ellipse([x+34*s, y-52*s, x+48*s, y-40*s], fill=rgba(C("#ffe9a8")))

def tiny_person(d, x, y, s=1.0, top=None, bottom=None, skin=None):
    top = top or RNG.choice([INK, STAMPRED, APPGREEN, TOKENOR, C("#7b6fa8"), C("#d8d3c3")])
    bottom = bottom or RNG.choice([C("#3a3f4a"), C("#6b5a44"), C("#2e4a3a")])
    skin = skin or RNG.choice(SKINS)
    d.ellipse([x-13*s, y-4*s, x+15*s, y+3*s], fill=(40, 35, 25, 70))
    d.line([(x-3*s, y-34*s), (x-6*s, y)], fill=rgba(bottom), width=max(2, int(8*s)))
    d.line([(x+4*s, y-34*s), (x+8*s, y)], fill=rgba(bottom), width=max(2, int(8*s)))
    rrect(d, [x-11*s, y-66*s, x+11*s, y-30*s], int(8*s), fill=rgba(top))
    d.line([(x-10*s, y-60*s), (x-17*s, y-36*s)], fill=rgba(top), width=max(2, int(7*s)))
    d.line([(x+10*s, y-60*s), (x+17*s, y-36*s)], fill=rgba(top), width=max(2, int(7*s)))
    d.ellipse([x-10*s, y-88*s, x+10*s, y-64*s], fill=rgba(skin))
    d.pieslice([x-10*s, y-90*s, x+10*s, y-68*s], 180, 360, fill=rgba(RNG.choice(HAIRS)))

def awning(d, x, y, w, col=FGREEN, dep=26):
    n = max(4, int(w // 34))
    for i in range(n):
        c = col if i % 2 == 0 else CREAM
        x0 = x + w*i/n
        d.polygon([(x0, y), (x0+w/n, y), (x0+w/n+dep*0.4, y+dep*0.55), (x0+dep*0.4, y+dep*0.55)], fill=rgba(c))
    d.line([(x, y), (x+w, y)], fill=rgba(shade(col, 0.7)), width=3)

def building(d, x, y, w, h, wall, roof=None, floors=2, cols=4, door=True, sign=None, dep=90):
    box = iso_box(d, x, y, w, dep, h, wall, roof)
    windows(d, (x+6, y-h+8, x+w-6, y-64), cols, floors)
    if door:
        dw = min(64, w*0.18)
        d.rectangle([x+w/2-dw/2, y-92, x+w/2+dw/2, y], fill=rgba(C("#4a3826")), outline=rgba(C("#33261a")), width=3)
        d.rectangle([x+w/2-dw/2+7, y-84, x+w/2+dw/2-7, y-40], fill=rgba(C("#9fc4d8")))
        d.rectangle([x+w/2-dw/2-14, y-8, x+w/2+dw/2+14, y], fill=rgba(shade(CONCRETE, 0.9)))
    if sign:
        signboard(d, x+w*0.14, y-h-46, w*0.72, 40, sign, post=False)
    speckle(d, (x, y-h, x+w, y), 40, shade(wall, 0.82), 36, 4)
    return box

def street(d, W, H, y0):
    d.rectangle([0, y0, W, H], fill=rgba(C("#6f6a63")))
    d.rectangle([0, y0, W, y0+16], fill=rgba(shade(CONCRETE, 0.92)))
    for x in range(30, W, 150):
        d.rectangle([x, y0+(H-y0)*0.55, x+74, y0+(H-y0)*0.55+10], fill=rgba(C("#f2e3ac"), 200))
    speckle(d, (0, y0, W, H), 160, C("#5b564f"), 60, 3)

# ---------------------------------------------------------------- districts
def district_scene(kind):
    W, H = 1600, 900
    img = vgrad(new(W, H), SKY_TOP, SKY_BOT, 0, 430)
    d = ImageDraw.Draw(img)
    # distant skyline + sun glow upper-left
    for i in range(14):
        bx, bw, bh = i*125 + RNG.randint(-20, 20), RNG.randint(70, 120), RNG.randint(70, 190)
        d.rectangle([bx, 430-bh, bx+bw, 430], fill=rgba(mix(CONCRETE, SKY_TOP, 0.45), 170))
    glow = new(W, H); ImageDraw.Draw(glow).ellipse([-260, -300, 420, 320], fill=(255, 244, 200, 120))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(70))); d = ImageDraw.Draw(img)
    # ground / courtyard
    d.rectangle([0, 420, W, H], fill=rgba(C("#cdbfa3")))
    d.polygon([(0, 560), (W, 500), (W, 760), (0, 820)], fill=rgba(C("#d8c9ab")))
    for i in range(9):  # paving lines
        d.line([(i*200-100, 820), (i*200+220, 505)], fill=rgba(C("#bfae8f"), 130), width=3)
    speckle(d, (0, 430, W, 760), 260, C("#b3a184"), 55, 3)
    street(d, W, H, 758)

    if kind == "id_center":
        building(d, 300, 560, 760, 300, mix(CREAM, FGREEN, 0.25), shade(FGREEN, 0.8), 2, 8, sign=FGREEN, dep=130)
        awning(d, 330, 468, 700, FGREEN, 40)
        railing(d, 380, 612, 560, 3)
        for i in range(7): tiny_person(d, 430+i*78, 640+ (i % 2)*36, 0.92)
        iso_box(d, 1180, 590, 150, 70, 120, SANDSTONE, STAMPRED); signboard(d, 1196, 452, 120, 34, STAMPRED, post=False)
        building(d, 90, 600, 210, 170, SANDSTONE, TOKENOR, 1, 3, sign=TOKENOR, dep=70)
        tree(d, 1420, 640, 1.25); tree(d, 180, 700, 0.95); bench(d, 1150, 700); lamp(d, 250, 720)
        rickshaw(d, 1240, 845, 1.05); motorbike(d, 420, 852, 0.95)
    elif kind == "passport_plaza":
        building(d, 380, 570, 720, 340, mix(CREAM, C("#9fc4d8"), 0.3), INK, 3, 9, sign=INK, dep=140)
        for i in range(6):  # glass entrance
            d.rectangle([600+i*58, 452, 646+i*58, 570], fill=rgba(C("#a8d2e6"), 215), outline=rgba(INK), width=3)
        # flag pole, generic fictional flag
        d.line([(250, 640), (250, 300)], fill=rgba(C("#8b939c")), width=7)
        d.polygon([(250, 302), (352, 322), (250, 352)], fill=rgba(APPGREEN))
        d.ellipse([278, 316, 304, 340], fill=rgba(PAPER))
        # metal detector gate
        for gx in (1120, 1206): d.rectangle([gx, 500, gx+16, 640], fill=rgba(C("#5a6672")))
        d.rectangle([1120, 486, 1222, 512], fill=rgba(C("#5a6672"))); d.ellipse([1160, 492, 1182, 508], fill=rgba(APPGREEN))
        tiny_person(d, 1170, 648, 1.0); tiny_person(d, 1030, 668, 0.95); tiny_person(d, 520, 664, 0.95)
        iso_box(d, 1280, 620, 190, 80, 130, CREAM, INK); signboard(d, 1300, 472, 150, 36, INK, post=False)
        for i, cx in enumerate((180, 330, 1350)):
            rrect(d, [cx, 792, cx+128, 838], 16, fill=rgba([INK, STAMPRED, CONCRETE][i]), outline=rgba(DARK), width=3)
            rrect(d, [cx+22, 762, cx+104, 800], 12, fill=rgba(C("#cfe3ee")), outline=rgba(DARK), width=3)
            for wx in (cx+26, cx+102): d.ellipse([wx-14, 824, wx+14, 852], fill=rgba(DARK))
        tree(d, 140, 660, 1.1); tree(d, 1470, 660, 1.1); lamp(d, 1330, 720)
    elif kind == "license_lane":
        building(d, 1080, 540, 380, 230, SANDSTONE, STAMPRED, 2, 5, sign=STAMPRED, dep=100)
        # testing track
        d.polygon([(90, 740), (980, 660), (1080, 760), (220, 850)], fill=rgba(C("#5f5a54")))
        d.polygon([(200, 728), (900, 664), (960, 742), (300, 812)], fill=None, outline=rgba(PAPER), width=6)
        for i in range(7):
            cx, cy = 300+i*105, 742-i*7
            d.polygon([(cx-17, cy), (cx+17, cy), (cx, cy-46)], fill=rgba(TOKENOR))
            d.rectangle([cx-11, cy-26, cx+11, cy-17], fill=rgba(PAPER))
        # test car
        rrect(d, [560, 690, 730, 742], 18, fill=rgba(APPGREEN), outline=rgba(DARK), width=3)
        rrect(d, [596, 652, 696, 700], 14, fill=rgba(C("#cfe3ee")), outline=rgba(DARK), width=3)
        for wx in (596, 696): d.ellipse([wx-20, 724, wx+20, 764], fill=rgba(DARK))
        signboard(d, 180, 470, 170, 110, APPGREEN)
        for i in range(3):  # road-sign shapes on board
            cx = 222+i*52
            d.ellipse([cx-20, 496, cx+20, 536], fill=rgba(PAPER), outline=rgba(STAMPRED), width=6)
        iso_box(d, 120, 610, 170, 70, 110, CREAM, TOKENOR); awning(d, 118, 512, 176, TOKENOR)
        tree(d, 1240, 660, 1.05); tree(d, 1520, 620, 1.2); bench(d, 1120, 650)
        tiny_person(d, 820, 700, 0.95); motorbike(d, 1330, 850, 1.0, INK)
    elif kind == "registry_row":
        for i, (bx, wall) in enumerate([(90, SANDSTONE), (560, mix(SANDSTONE, STAMPRED, 0.18)), (1030, mix(CREAM, SANDSTONE, 0.5))]):
            building(d, bx, 580, 420, 300-i*24, wall, shade(C("#8a5a3a"), 1.0), 2, 5, sign=[INK, STAMPRED, FGREEN][i], dep=95)
            for a in range(4):  # colonial arches / veranda
                ax = bx+38+a*98
                d.pieslice([ax, 452, ax+72, 532], 180, 360, fill=rgba(shade(wall, 0.8)), outline=rgba(shade(wall, 0.6)), width=3)
                d.rectangle([ax, 492, ax+72, 580], fill=rgba(shade(wall, 0.86)))
            awning(d, bx+16, 446, 388, [FGREEN, STAMPRED, INK][i], 24)
        for i in range(5): tiny_person(d, 300+i*230, 668+(i % 2)*30, 0.95)
        # stamp-paper vendors: little pavement desks with paper stacks
        for vx in (430, 900, 1370):
            d.rectangle([vx, 690, vx+96, 716], fill=rgba(C("#7a5a3a")))
            for s in range(3): d.rectangle([vx+8+s*28, 668, vx+32+s*28, 692], fill=rgba(PAPER), outline=rgba(CONCRETE), width=2)
        tree(d, 1520, 690, 1.0); rickshaw(d, 300, 850, 1.0, APPGREEN); lamp(d, 760, 730)
    elif kind == "tax_tower":
        building(d, 560, 590, 430, 520, mix(CREAM, C("#9fc4d8"), 0.35), INK, 6, 6, sign=INK, dep=150)
        building(d, 1080, 580, 330, 210, SANDSTONE, FGREEN, 2, 4, sign=FGREEN, dep=90)
        building(d, 180, 590, 300, 180, mix(CREAM, SANDSTONE, 0.4), TOKENOR, 2, 4, dep=80)
        # fountain
        d.ellipse([660, 640, 940, 716], fill=rgba(C("#9fd0e8")), outline=rgba(CONCRETE), width=10)
        d.ellipse([768, 618, 832, 664], fill=rgba(CONCRETE))
        for i in range(5):
            r = 34+i*22
            d.arc([800-r, 648-r*1.15, 800+r, 648+r*0.35], 180, 360, fill=rgba(C("#cfeaf8"), 190), width=4)
        for i in range(4): tiny_person(d, 300+i*260, 700, 0.92)
        bench(d, 1120, 680); bench(d, 240, 690); tree(d, 1420, 660, 1.15); tree(d, 130, 680, 1.0)
        rickshaw(d, 1180, 848, 1.0, INK)
    elif kind == "business_bazaar":
        shops = [(60, STAMPRED), (330, TOKENOR), (600, FGREEN), (870, INK), (1140, C("#7b6fa8"))]
        for bx, col in shops:
            building(d, bx, 580, 250, RNG.choice([240, 290, 330]), mix(CREAM, col, 0.16), shade(col, 0.85), 2, 3, sign=col, dep=70)
            awning(d, bx+8, 486, 234, col, 30)
            d.rectangle([bx+26, 500, bx+224, 580], fill=rgba(C("#a8d2e6"), 200), outline=rgba(shade(col, 0.7)), width=3)
        # hanging cables
        for i in range(4):
            d.arc([-100, 250+i*36, 1700, 520+i*36], 15, 165, fill=rgba(DARK, 170), width=3)
        for i in range(8): tiny_person(d, 170+i*175, 662+(i % 3)*26, 0.92)
        rickshaw(d, 420, 848, 1.05); rickshaw(d, 1120, 852, 0.95, APPGREEN); motorbike(d, 760, 850, 0.95, TOKENOR)
        tree(d, 1520, 670, 0.95)
    elif kind == "utility_hub":
        building(d, 300, 570, 760, 290, mix(CREAM, TOKENOR, 0.14), TOKENOR, 2, 8, sign=TOKENOR, dep=125)
        awning(d, 330, 478, 700, TOKENOR, 36)
        railing(d, 420, 620, 480, 2)
        for i in range(5): tiny_person(d, 470+i*95, 652, 0.92)
        building(d, 1160, 590, 300, 190, SANDSTONE, INK, 1, 4, sign=INK, dep=80)
        # meter yard + transformer + pylon
        for i in range(5):
            mx = 130+i*52
            d.rectangle([mx, 620, mx+38, 686], fill=rgba(C("#c9ced4")), outline=rgba(C("#5a6672")), width=3)
            d.ellipse([mx+9, 630, mx+29, 650], fill=rgba(PAPER), outline=rgba(DARK), width=2)
        iso_box(d, 1280, 730, 150, 70, 110, C("#7d8894"), C("#5a6672"))
        for i in range(4): d.line([(1300+i*30, 620), (1300+i*30, 700)], fill=rgba(C("#5a6672")), width=5)
        d.line([(1490, 720), (1540, 380)], fill=rgba(C("#5a6672")), width=7)
        d.line([(1590, 720), (1540, 380)], fill=rgba(C("#5a6672")), width=7)
        d.line([(1470, 430), (1610, 430)], fill=rgba(C("#5a6672")), width=6)
        tree(d, 180, 700, 0.9); lamp(d, 1080, 720); motorbike(d, 560, 850, 0.95, APPGREEN)
    else:  # city_hub
        building(d, 120, 560, 330, 250, mix(CREAM, FGREEN, 0.2), FGREEN, 2, 4, sign=FGREEN, dep=90)
        building(d, 1150, 560, 330, 250, mix(CREAM, INK, 0.15), INK, 2, 4, sign=INK, dep=90)
        # clock tower
        iso_box(d, 720, 600, 150, 90, 430, SANDSTONE, STAMPRED)
        d.polygon([(705, 172), (795, 92), (885, 172)], fill=rgba(STAMPRED))
        d.ellipse([748, 196, 842, 290], fill=rgba(PAPER), outline=rgba(INK), width=7)
        d.line([(795, 243), (795, 210)], fill=rgba(INK), width=7); d.line([(795, 243), (822, 254)], fill=rgba(INK), width=7)
        d.rectangle([762, 492, 828, 600], fill=rgba(C("#4a3826")))
        # fountain plaza
        d.ellipse([560, 636, 1040, 742], fill=rgba(C("#9fd0e8")), outline=rgba(CONCRETE), width=12)
        d.ellipse([758, 612, 842, 676], fill=rgba(CONCRETE))
        for i in range(6):
            r = 40+i*28
            d.arc([800-r, 652-r*1.15, 800+r, 652+r*0.35], 180, 360, fill=rgba(C("#cfeaf8"), 190), width=4)
        # signpost with blank arms
        d.line([(330, 730), (330, 540)], fill=rgba(C("#5a5148")), width=9)
        for i, (dy, sgn) in enumerate([(560, 1), (600, -1), (640, 1)]):
            d.polygon([(330, dy), (330+sgn*130, dy+8), (330+sgn*112, dy+26), (330, dy+30)], fill=rgba([TOKENOR, FGREEN, INK][i]))
        iso_box(d, 1180, 720, 180, 70, 115, CREAM, TOKENOR); awning(d, 1178, 622, 186, TOKENOR)  # chai stall
        for i in range(7): tiny_person(d, 240+i*185, 706+(i % 2)*28, 0.9)
        tree(d, 540, 680, 1.0); tree(d, 1080, 680, 1.0); bench(d, 430, 760); bench(d, 1020, 760)
        rickshaw(d, 820, 852, 1.0)
    # pigeons + wires for life
    for px, py in [(RNG.randint(150, 1450), RNG.randint(150, 300)) for _ in range(6)]:
        d.arc([px-16, py-8, px, py+8], 200, 340, fill=rgba(C("#5a6672")), width=3)
        d.arc([px, py-8, px+16, py+8], 200, 340, fill=rgba(C("#5a6672")), width=3)
    return img

DISTRICTS = ["id_center", "passport_plaza", "license_lane", "registry_row",
             "tax_tower", "business_bazaar", "utility_hub", "city_hub"]

def district_mask():
    W, H = 1600, 900
    img = new(W, H, (0, 0, 0)); d = ImageDraw.Draw(img)
    d.polygon([(0, 560), (W, 500), (W, 900), (0, 900)], fill=rgba((255, 255, 255)))
    d.rectangle([260, 250, 1180, 575], fill=rgba((0, 0, 0)))     # main buildings blocked
    d.rectangle([0, 758, W, 900], fill=rgba((255, 255, 255)))    # street walkable
    return img

# ---------------------------------------------------------------- interiors
def fan(d, x, y, s=1.0):
    d.line([(x, y-70*s), (x, y)], fill=rgba(C("#5a5148")), width=max(2, int(5*s)))
    for a in (0.2, 2.3, 4.4):
        ex, ey = x+math.cos(a)*78*s, y+math.sin(a)*20*s
        d.polygon([(x, y), (ex, ey-9*s), (ex+14*s, ey+4*s)], fill=rgba(C("#9aa4ae"), 215))
    d.ellipse([x-13*s, y-11*s, x+13*s, y+11*s], fill=rgba(C("#5a6672")))

def plastic_chair(d, x, y, s=1.0, col=TOKENOR):
    d.polygon([(x, y-52*s), (x+44*s, y-62*s), (x+48*s, y-22*s), (x+4*s, y-14*s)], fill=rgba(col))
    d.polygon([(x+2*s, y-14*s), (x+48*s, y-22*s), (x+42*s, y), (x+6*s, y)], fill=rgba(shade(col, 0.85)))
    for lx in (x+6*s, x+38*s): d.line([(lx, y-6*s), (lx-2*s, y+22*s)], fill=rgba(shade(col, 0.7)), width=max(2, int(5*s)))

def counter(d, x, y, w, col=SANDSTONE, glass=True):
    iso_box(d, x, y, w, 60, 86, col, shade(col, 1.1))
    if glass:
        d.rectangle([x+8, y-196, x+w-8, y-92], fill=rgba(C("#bfe0ee"), 120), outline=rgba(C("#7d8894")), width=4)
        d.rectangle([x+w*0.36, y-112, x+w*0.64, y-88], fill=rgba(C("#8a97a3")))  # paper slot
    d.rectangle([x+16, y-96, x+86, y-84], fill=rgba(PAPER), outline=rgba(CONCRETE), width=2)

def interior(kind):
    W, H = 1280, 720
    img = new(W, H); d = ImageDraw.Draw(img)
    vgrad(img, mix(CREAM, FGREEN, 0.12), CREAM, 0, 470); d = ImageDraw.Draw(img)
    d.polygon([(0, 470), (W, 420), (W, H), (0, H)], fill=rgba(C("#c9b89a")))
    for i in range(8):
        d.line([(i*190-80, H), (i*190+160, 438)], fill=rgba(C("#b3a184"), 140), width=3)
    # windows with light shafts, notice boards, tube lights
    for wx in (90, 1010):
        d.rectangle([wx, 90, wx+180, 300], fill=rgba(C("#cfe3ee")), outline=rgba(C("#7d8894")), width=6)
        d.line([(wx+90, 90), (wx+90, 300)], fill=rgba(C("#7d8894")), width=5)
        d.polygon([(wx+10, 300), (wx+170, 300), (wx+330, 640), (wx+120, 640)], fill=rgba(C("#fff3c4"), 46))
    for tx in (420, 700):
        d.rectangle([tx, 42, tx+190, 58], fill=rgba(PAPER), outline=rgba(CONCRETE), width=3)
        d.polygon([(tx, 58), (tx+190, 58), (tx+250, 300), (tx-60, 300)], fill=rgba(C("#fff8dc"), 34))
    signboard(d, 520, 110, 240, 90, INK, post=False)
    fan(d, 380, 130, 1.0); fan(d, 900, 120, 0.9)

    if kind in ("int_hall_a", "int_hall_b"):
        # display board
        rrect(d, [470, 218, 810, 300], 10, fill=rgba(DARK), outline=rgba(C("#5a6672")), width=5)
        text_center(d, 640, 259, "47", font(58, bold=True, mono=True), TOKENOR)
        n = 6 if kind == "int_hall_a" else 3
        for i in range(n):
            counter(d, 90+i*(1120//n), 500, 1120//n-26, SANDSTONE if i % 2 else mix(CREAM, FGREEN, 0.2))
        rows = 3 if kind == "int_hall_a" else 2
        for r in range(rows):
            for i in range(9):
                plastic_chair(d, 120+i*122+(r % 2)*36, 586+r*46, 0.92, [TOKENOR, FGREEN, INK, STAMPRED][(i+r) % 4])
        if kind == "int_hall_b":
            d.ellipse([600, 330, 680, 410], fill=rgba(PAPER), outline=rgba(INK), width=6)
            d.line([(640, 370), (640, 342)], fill=rgba(INK), width=5); d.line([(640, 370), (662, 380)], fill=rgba(INK), width=5)
        # token machine + water cooler
        iso_box(d, 1146, 560, 86, 44, 150, TOKENOR, INK)
        d.rectangle([1160, 438, 1218, 486], fill=rgba(DARK)); d.rectangle([1172, 500, 1206, 540], fill=rgba(PAPER))
        iso_box(d, 40, 570, 64, 36, 96, C("#dfe7ec"), C("#9fc4d8"))
        d.ellipse([48, 438, 96, 486], fill=rgba(C("#9fd0e8"), 200))
    elif kind == "int_counter_room":
        counter(d, 240, 560, 800, SANDSTONE)
        for i in range(4):  # file stacks
            for s in range(4-i):
                d.rectangle([300+i*150, 452-s*13, 392+i*150, 464-s*13], fill=rgba([FOLDERY, FGREEN, STAMPRED, INK][(i+s) % 4]), outline=rgba(DARK), width=1)
        d.rectangle([880, 380, 1010, 470], fill=rgba(DARK)); d.rectangle([892, 392, 998, 458], fill=rgba(C("#bfe0ee")))
        d.rectangle([560, 452, 640, 472], fill=rgba(STAMPRED))  # stamp pad
        plastic_chair(d, 560, 640, 1.15, INK); plastic_chair(d, 760, 650, 1.15, TOKENOR)
        signboard(d, 120, 330, 150, 110, FGREEN, post=False)
    elif kind == "int_photo_booth":
        d.rectangle([430, 120, 850, 560], fill=rgba(PAPER), outline=rgba(CONCRETE), width=6)  # white backdrop
        d.ellipse([596, 250, 684, 348], fill=rgba(SKINS[1])); d.pieslice([596, 244, 684, 330], 180, 360, fill=rgba(HAIRS[0]))
        rrect(d, [576, 348, 704, 500], 40, fill=rgba(INK))
        # tripod camera + ring light
        for lx in (250, 300, 350): d.line([(300, 430), (lx, 640)], fill=rgba(DARK), width=8)
        rrect(d, [252, 356, 348, 436], 12, fill=rgba(DARK)); d.ellipse([278, 378, 322, 422], fill=rgba(C("#5a7a9a")), outline=rgba(PAPER), width=4)
        d.ellipse([920, 300, 1060, 440], fill=None, outline=rgba(PAPER), width=20)
        d.line([(990, 440), (990, 640)], fill=rgba(DARK), width=8)
        plastic_chair(d, 600, 620, 1.1, STAMPRED)
    elif kind == "int_biometrics":
        iso_box(d, 300, 580, 680, 90, 100, mix(CREAM, INK, 0.12), shade(CONCRETE, 1.05))
        d.rectangle([760, 330, 950, 480], fill=rgba(DARK)); d.rectangle([776, 346, 934, 464], fill=rgba(C("#dff2e4")))
        for i in range(6):  # fingerprint ridges on screen
            d.arc([800+i*10, 366+i*8, 910-i*10, 452-i*6], 200, 520, fill=rgba(APPGREEN), width=4)
        rrect(d, [430, 452, 590, 512], 14, fill=rgba(C("#3c4652")))
        d.ellipse([468, 460, 552, 506], fill=rgba(C("#7fd4f2")))  # scanner glass
        d.rectangle([640, 420, 700, 452], fill=rgba(DARK)); d.ellipse([658, 428, 682, 448], fill=rgba(C("#5a7a9a")))
        plastic_chair(d, 470, 660, 1.15, FGREEN)
        signboard(d, 130, 330, 160, 110, APPGREEN, post=False)
    else:  # int_copy_shop
        for i, cx in enumerate((180, 560)):
            iso_box(d, cx, 570, 300, 90, 150, C("#dfe3e8"), C("#aeb8c2"))
            d.rectangle([cx+24, 438, cx+276, 486], fill=rgba(shade(C("#dfe3e8"), 0.88)), outline=rgba(C("#8a97a3")), width=3)
            d.rectangle([cx+24, 486, cx+276, 498], fill=rgba(C("#b8f2c8")))  # scan light bleed
            d.rectangle([cx+90, 540, cx+230, 600], fill=rgba(PAPER), outline=rgba(CONCRETE), width=2)
        for r in range(3):  # shelves of stationery
            d.rectangle([950, 250+r*96, 1210, 262+r*96], fill=rgba(C("#7a5a3a")))
            for i in range(6):
                d.rectangle([962+i*42, 206+r*96, 994+i*42, 250+r*96], fill=rgba([FOLDERY, STAMPRED, INK, FGREEN, TOKENOR, PAPER][(i+r) % 6]))
        plastic_chair(d, 980, 640, 1.1, TOKENOR)
        signboard(d, 90, 140, 200, 80, TOKENOR, post=False)
    speckle(d, (0, 0, W, H), 120, shade(CREAM, 0.85), 30, 3)
    return img

INTERIORS = ["int_hall_a", "int_hall_b", "int_counter_room", "int_photo_booth", "int_biometrics", "int_copy_shop"]

# ---------------------------------------------------------------- characters
def draw_person(img, cx, ground, h, skin, hair, top, bottom, *,
                phase=None, glasses=False, mustache=False, cap=None, scarf=None,
                headphones=False, folder=False, phone=False, stick=False,
                bag=False, thermos=False, beard=False, bun=False, dress=False,
                satchel=False, pen_ear=False, apron=False, sunglasses=False,
                lanyard=False, toddler=False, backpack=False, smile=1):
    """Cute semi-flat full-body character. phase 0..1 = walk cycle position."""
    d = ImageDraw.Draw(img)
    u = h / 100.0
    bob = -abs(math.sin(phase * math.tau)) * 2.2 * u if phase is not None else 0
    swing = math.sin(phase * math.tau) if phase is not None else 0
    hip_y, sh_y = ground - 46*u + bob, ground - 76*u + bob
    head_r, head_cy = 13.5*u, ground - 88*u + bob
    # contact shadow
    d.ellipse([cx-20*u, ground-3*u, cx+22*u, ground+3.5*u], fill=(40, 35, 25, 80))
    # legs
    for sgn in (-1, 1):
        fx = cx + sgn*7*u + (swing*11*u if sgn > 0 else -swing*11*u)
        fy = ground - (max(0, swing)*5*u if sgn > 0 else max(0, -swing)*5*u)
        kx, ky = (cx + sgn*6*u + fx)/2, (hip_y + fy)/2
        if dress:
            d.polygon([(cx-13*u, hip_y-4*u), (cx+13*u, hip_y-4*u), (cx+17*u, ground-14*u), (cx-17*u, ground-14*u)], fill=rgba(bottom))
        d.line([(cx+sgn*6*u, hip_y), (kx, ky), (fx, fy-3*u)], fill=rgba(bottom), width=max(3, int(9*u)))
        d.ellipse([fx-6*u, fy-4*u, fx+8*u, fy+1*u], fill=rgba(C("#4a3826")))  # shoe
    # torso
    rrect(d, [cx-15*u, sh_y, cx+15*u, hip_y+5*u], int(9*u), fill=rgba(top))
    d.polygon([(cx-15*u, sh_y+4*u), (cx-4*u, sh_y+4*u), (cx-6*u, hip_y+5*u), (cx-15*u, hip_y+5*u)], fill=rgba(shade(top, 1.1)))
    if apron:
        d.polygon([(cx-11*u, sh_y+8*u), (cx+11*u, sh_y+8*u), (cx+13*u, hip_y+6*u), (cx-13*u, hip_y+6*u)], fill=rgba(mix(PAPER, FOLDERY, 0.25)))
    if backpack:
        rrect(d, [cx+11*u, sh_y+2*u, cx+24*u, hip_y], int(6*u), fill=rgba(STAMPRED))
    if satchel:
        d.line([(cx-13*u, sh_y+4*u), (cx+16*u, hip_y-2*u)], fill=rgba(C("#6b4a2f")), width=max(2, int(4*u)))
        rrect(d, [cx+8*u, hip_y-8*u, cx+27*u, hip_y+9*u], int(4*u), fill=rgba(C("#8a6238")), outline=rgba(C("#6b4a2f")), width=2)
    if lanyard:
        d.line([(cx-6*u, sh_y+2*u), (cx, sh_y+18*u), (cx+6*u, sh_y+2*u)], fill=rgba(STAMPRED), width=max(2, int(3*u)))
        d.rectangle([cx-5*u, sh_y+18*u, cx+5*u, sh_y+27*u], fill=rgba(PAPER), outline=rgba(CONCRETE), width=1)
    # arms
    for sgn in (-1, 1):
        aswing = -swing*9*u if sgn > 0 else swing*9*u
        hx, hy = cx + sgn*21*u + aswing, hip_y - 4*u
        if phone and sgn > 0: hx, hy = cx + 13*u, sh_y + 16*u
        if folder and sgn > 0: hx, hy = cx + 18*u, hip_y - 10*u
        if stick and sgn > 0: hx, hy = cx + 22*u, hip_y - 6*u
        if toddler and sgn > 0: hx, hy = cx + 16*u, hip_y - 14*u
        ex, ey = cx + sgn*19*u + aswing*0.5, (sh_y+hy)/2 + 4*u
        d.line([(cx+sgn*13*u, sh_y+5*u), (ex, ey), (hx, hy)], fill=rgba(top), width=max(3, int(8.5*u)))
        d.ellipse([hx-4.5*u, hy-4.5*u, hx+4.5*u, hy+4.5*u], fill=rgba(skin))
    if folder:
        d.polygon([(cx+8*u, hip_y-26*u), (cx+34*u, hip_y-20*u), (cx+32*u, hip_y+6*u), (cx+6*u, hip_y)], fill=rgba(FOLDERY), outline=rgba(shade(FOLDERY, 0.7)), width=2)
        d.rectangle([cx+12*u, hip_y-22*u, cx+28*u, hip_y-14*u], fill=rgba(PAPER))
    if phone:
        rrect(d, [cx+8*u, sh_y+6*u, cx+19*u, sh_y+24*u], int(2*u), fill=rgba(DARK))
        d.rectangle([cx+10*u, sh_y+9*u, cx+17*u, sh_y+21*u], fill=rgba(C("#bfe0ee")))
    if stick:
        d.line([(cx+22*u, hip_y-8*u), (cx+27*u, ground)], fill=rgba(C("#6b4a2f")), width=max(2, int(4*u)))
    if bag:
        rrect(d, [cx-36*u, hip_y-16*u, cx-16*u, hip_y+8*u], int(4*u), fill=rgba(C("#5a4a6b")), outline=rgba(DARK), width=2)
        d.arc([cx-33*u, hip_y-28*u, cx-19*u, hip_y-8*u], 180, 360, fill=rgba(DARK), width=max(2, int(3*u)))
    if thermos:
        rrect(d, [cx-30*u, hip_y-20*u, cx-18*u, hip_y+4*u], int(4*u), fill=rgba(C("#9fc4d8")), outline=rgba(INK), width=2)
        d.rectangle([cx-29*u, hip_y-26*u, cx-19*u, hip_y-19*u], fill=rgba(STAMPRED))
    if toddler:
        tx, ty = cx+22*u, hip_y-26*u
        d.ellipse([tx-8*u, ty-16*u, tx+8*u, ty], fill=rgba(SKINS[0]))
        d.pieslice([tx-8*u, ty-18*u, tx+8*u, ty-4*u], 180, 360, fill=rgba(HAIRS[0]))
        rrect(d, [tx-9*u, ty, tx+9*u, ty+20*u], int(6*u), fill=rgba(TOKENOR))
    # head
    d.ellipse([cx-head_r, head_cy-head_r, cx+head_r, head_cy+head_r], fill=rgba(skin))
    d.ellipse([cx-head_r-3*u, head_cy-3*u, cx-head_r+3*u, head_cy+5*u], fill=rgba(skin))
    d.ellipse([cx+head_r-3*u, head_cy-3*u, cx+head_r+3*u, head_cy+5*u], fill=rgba(skin))
    if scarf:
        d.pieslice([cx-head_r-3*u, head_cy-head_r-4*u, cx+head_r+3*u, head_cy+head_r*0.9], 160, 380, fill=rgba(scarf))
        d.polygon([(cx+head_r-2*u, head_cy), (cx+head_r+9*u, head_cy+16*u), (cx+head_r-4*u, head_cy+26*u)], fill=rgba(shade(scarf, 0.88)))
        d.ellipse([cx-head_r*0.78, head_cy-head_r*0.72, cx+head_r*0.78, head_cy+head_r*0.95], fill=rgba(skin))
    elif bun:
        d.ellipse([cx-6*u, head_cy-head_r-9*u, cx+8*u, head_cy-head_r+5*u], fill=rgba(hair))
        d.pieslice([cx-head_r, head_cy-head_r-2*u, cx+head_r, head_cy+head_r*0.55], 180, 360, fill=rgba(hair))
    else:
        d.pieslice([cx-head_r, head_cy-head_r-2*u, cx+head_r, head_cy+head_r*0.6], 180, 360, fill=rgba(hair))
    if cap:
        d.pieslice([cx-head_r-1*u, head_cy-head_r-4*u, cx+head_r+1*u, head_cy+2*u], 180, 360, fill=rgba(cap))
        d.ellipse([cx+2*u, head_cy-6*u, cx+head_r+11*u, head_cy+1*u], fill=rgba(shade(cap, 0.85)))
    if pen_ear:
        d.line([(cx+head_r-1*u, head_cy-8*u), (cx+head_r+4*u, head_cy-20*u)], fill=rgba(INK), width=max(2, int(3.5*u)))
    # face
    ey = head_cy + 1*u
    if sunglasses:
        d.rectangle([cx-11*u, ey-4*u, cx-1*u, ey+4*u], fill=rgba(DARK)); d.rectangle([cx+1*u, ey-4*u, cx+11*u, ey+4*u], fill=rgba(DARK))
    else:
        for sgn in (-1, 1):
            d.ellipse([cx+sgn*6*u-2.2*u, ey-2.6*u, cx+sgn*6*u+2.2*u, ey+2.6*u], fill=rgba(DARK))
            d.ellipse([cx+sgn*6*u-0.8*u, ey-2*u, cx+sgn*6*u+0.8*u, ey-0.4*u], fill=rgba(PAPER))
    d.arc([cx-6*u, head_cy+3*u, cx+6*u, head_cy+11*u], 15, 165, fill=rgba(C("#8a4a3a")), width=max(2, int(2.4*u))) if smile > 0 else \
        d.line([(cx-5*u, head_cy+8*u), (cx+5*u, head_cy+8*u)], fill=rgba(C("#8a4a3a")), width=max(2, int(2.4*u)))
    for sgn in (-1, 1):
        d.ellipse([cx+sgn*10*u-3.4*u, head_cy+4*u, cx+sgn*10*u+3.4*u, head_cy+9*u], fill=rgba(C("#f2a18a"), 110))
    if mustache:
        d.pieslice([cx-8*u, head_cy+4*u, cx+8*u, head_cy+13*u], 0, 180, fill=rgba(hair))
    if beard:
        d.pieslice([cx-11*u, head_cy+2*u, cx+11*u, head_cy+17*u], 0, 180, fill=rgba(hair))
        d.arc([cx-5*u, head_cy+4*u, cx+5*u, head_cy+11*u], 15, 165, fill=rgba(C("#8a4a3a")), width=max(2, int(2.2*u)))
    if glasses:
        for sgn in (-1, 1):
            d.ellipse([cx+sgn*6.5*u-6*u, ey-6*u, cx+sgn*6.5*u+6*u, ey+6*u], outline=rgba(C("#8a6a2a")), width=max(2, int(2.2*u)))
        d.line([(cx-1*u, ey-2*u), (cx+1*u, ey-2*u)], fill=rgba(C("#8a6a2a")), width=2)
    if headphones:
        d.arc([cx-head_r-2*u, head_cy-head_r-3*u, cx+head_r+2*u, head_cy+head_r], 180, 360, fill=rgba(DARK), width=max(3, int(4*u)))
        for sgn in (-1, 1):
            rrect(d, [cx+sgn*head_r-4*u, head_cy-4*u, cx+sgn*head_r+4*u, head_cy+9*u], int(3*u), fill=rgba(STAMPRED))
    return img

CHARACTERS = {
    # id: (skin, hair, top, bottom, kwargs)
    "munshi":            (SKINS[1], HAIRS[4], C("#8a8f7a"), C("#6b5a44"), dict(glasses=True, satchel=True, pen_ear=True, mustache=True)),
    "clerk_patient":     (SKINS[1], HAIRS[0], mix(CREAM, FGREEN, 0.35), C("#4a6b52"), dict(glasses=True, lanyard=True, bun=True, dress=True)),
    "clerk_strict":      (SKINS[2], HAIRS[0], C("#d8d3c3"), C("#3a3f4a"), dict(mustache=True, lanyard=True, smile=0)),
    "clerk_chatty":      (SKINS[2], HAIRS[1], C("#7b6fa8"), C("#4a4238"), dict(lanyard=True)),
    "clerk_sleepy":      (SKINS[1], HAIRS[1], C("#9aa48a"), C("#5a5148"), dict(lanyard=True, smile=0)),
    "guard":             (SKINS[3], HAIRS[0], C("#3a5a7a"), C("#2e3a4a"), dict(cap=INK, lanyard=True, stick=True)),
    "queue_uncle":       (SKINS[2], HAIRS[3], C("#6b5a44"), C("#d8d3c3"), dict(thermos=True, folder=True, beard=True)),
    "queue_aunty":       (SKINS[1], HAIRS[0], C("#b04a6b"), C("#7a3550"), dict(scarf=C("#d87a9a"), folder=True, bag=True, dress=True)),
    "queue_student":     (SKINS[1], HAIRS[0], TOKENOR, C("#3a5a7a"), dict(headphones=True, phone=True, backpack=True)),
    "queue_mother":      (SKINS[1], HAIRS[0], FGREEN, C("#4a6b52"), dict(scarf=C("#a8c8b0"), toddler=True, bag=True, dress=True)),
    "queue_elder":       (SKINS[2], HAIRS[4], C("#d8d3c3"), C("#8a7a5f"), dict(cap=PAPER, stick=True, beard=True, glasses=True)),
    "shortcut_guy":      (SKINS[1], HAIRS[0], C("#3a3a42"), C("#2b2b30"), dict(sunglasses=True, folder=True)),
    "copy_shop_owner":   (SKINS[2], HAIRS[1], C("#d8c3a0"), C("#5a5148"), dict(apron=True, pen_ear=True)),
    "chai_vendor":       (SKINS[3], HAIRS[0], C("#d87a3a"), C("#6b5a44"), dict(thermos=True)),
    "player_young_man":  (SKINS[1], HAIRS[0], INK, C("#3a5a7a"), dict(backpack=True, folder=True)),
    "player_young_woman":(SKINS[0], HAIRS[1], STAMPRED, C("#3a3f4a"), dict(backpack=True, folder=True, bun=True)),
    "player_older_man":  (SKINS[2], HAIRS[3], FGREEN, C("#6b5a44"), dict(glasses=True, folder=True)),
    "player_older_woman":(SKINS[1], HAIRS[3], C("#7b6fa8"), C("#5a4a6b"), dict(scarf=C("#b8a8d8"), folder=True, dress=True)),
}

def character_sprite(cid, w=256, h=384):
    skin, hair, top, bottom, kw = CHARACTERS[cid]
    img = new(w, h)
    draw_person(img, w/2, h-14, h-46, skin, hair, top, bottom, **kw)
    return img

def walk_sheet(cid, frames=8, fw=192, fh=256):
    skin, hair, top, bottom, kw = CHARACTERS[cid]
    img = new(fw*frames, fh)
    for i in range(frames):
        draw_person(img, fw*i + fw/2, fh-10, fh-36, skin, hair, top, bottom, phase=i/frames, **kw)
    return img

def filey_sprite(w=512, h=512):
    img = new(w, h); d = ImageDraw.Draw(img)
    cx, cy = w/2, h*0.56
    d.ellipse([cx-150, cy+118, cx+160, cy+152], fill=(40, 35, 25, 80))
    # tail
    d.polygon([(cx-96, cy+18), (cx-212, cy+74), (cx-196, cy+104), (cx-80, cy+66)], fill=rgba(C("#7d8894")))
    for i in range(3):
        d.line([(cx-100, cy+34+i*14), (cx-198, cy+82+i*9)], fill=rgba(C("#5a6672")), width=4)
    # body
    d.ellipse([cx-130, cy-72, cx+118, cy+96], fill=rgba(C("#aeb8c2")))
    d.ellipse([cx-96, cy-34, cx+92, cy+92], fill=rgba(C("#c9d2da")))
    # wing
    d.polygon([(cx-88, cy-40), (cx+52, cy-58), (cx+30, cy+52), (cx-70, cy+66)], fill=rgba(C("#8a97a3")))
    for i in range(4):
        d.arc([cx-84+i*8, cy-44+i*16, cx+48-i*6, cy+30+i*10], 20, 160, fill=rgba(C("#6b7885")), width=4)
    d.rectangle([cx-84, cy+40, cx+34, cy+56], fill=rgba(C("#4a5560")))  # wing bar
    # iridescent neck + head
    d.ellipse([cx+52, cy-118, cx+150, cy+8], fill=rgba(C("#3a9a8a")))
    d.ellipse([cx+70, cy-92, cx+138, cy-6], fill=rgba(C("#7b6fa8"), 150))
    d.ellipse([cx+84, cy-168, cx+176, cy-76], fill=rgba(C("#8a97a3")))
    d.polygon([(cx+168, cy-130), (cx+216, cy-116), (cx+168, cy-102)], fill=rgba(C("#e8b84a")))
    d.ellipse([cx+162, cy-138, cx+182, cy-120], fill=rgba(PAPER))
    d.ellipse([cx+120, cy-140, cx+146, cy-114], fill=rgba(C("#e8734a")))
    d.ellipse([cx+128, cy-132, cx+139, cy-121], fill=rgba(DARK))
    d.ellipse([cx+131, cy-130, cx+136, cy-125], fill=rgba(PAPER))
    # legs + paper clip on one leg
    for lx in (cx-28, cx+34):
        d.line([(lx, cy+88), (lx, cy+132)], fill=rgba(C("#e8734a")), width=8)
        for toe in (-16, 0, 16):
            d.line([(lx, cy+132), (lx+toe, cy+146)], fill=rgba(C("#e8734a")), width=6)
    d.rounded_rectangle([cx+22, cy+104, cx+48, cy+140], radius=12, outline=rgba(C("#c9ced4")), width=6)
    d.rounded_rectangle([cx+29, cy+112, cx+42, cy+134], radius=7, outline=rgba(C("#8a97a3")), width=4)
    return img

# ---------------------------------------------------------------- bosses
def boss_base(d, cx, cy, body_col):
    d.ellipse([cx-150, cy+150, cx+155, cy+186], fill=(40, 35, 25, 80))
    for sgn in (-1, 1):  # stubby arms
        d.line([(cx+sgn*118, cy+30), (cx+sgn*178, cy+84)], fill=rgba(shade(body_col, 0.85)), width=34)
        d.ellipse([cx+sgn*178-24, cy+60, cx+sgn*178+24, cy+108], fill=rgba(shade(body_col, 0.8)))
    for sgn in (-1, 1):  # feet
        d.ellipse([cx+sgn*70-42, cy+142, cx+sgn*70+46, cy+176], fill=rgba(shade(body_col, 0.72)))

def boss_face(d, cx, cy, mood="grumpy", eye_col=DARK):
    for sgn in (-1, 1):
        d.ellipse([cx+sgn*52-30, cy-34, cx+sgn*52+30, cy+26], fill=rgba(PAPER), outline=rgba(DARK), width=4)
        d.ellipse([cx+sgn*52-13, cy-16, cx+sgn*52+13, cy+12], fill=rgba(eye_col))
        d.ellipse([cx+sgn*52-5, cy-13, cx+sgn*52+4, cy-4], fill=rgba(PAPER))
        if mood == "grumpy":
            d.line([(cx+sgn*84, cy-52), (cx+sgn*24, cy-34)], fill=rgba(DARK), width=11)
        elif mood == "silly":
            d.arc([cx+sgn*52-30, cy-52, cx+sgn*52+30, cy-16], 200, 340, fill=rgba(DARK), width=8)
    if mood == "grumpy":
        d.arc([cx-42, cy+52, cx+42, cy+96], 200, 340, fill=rgba(DARK), width=9)
        for i in range(4):
            d.polygon([(cx-36+i*24, cy+66), (cx-24+i*24, cy+66), (cx-30+i*24, cy+84)], fill=rgba(PAPER), outline=rgba(DARK))
    elif mood == "silly":
        d.pieslice([cx-46, cy+34, cx+46, cy+104], 0, 180, fill=rgba(C("#7a2a2a")))
        d.ellipse([cx-26, cy+66, cx+26, cy+96], fill=rgba(C("#e8738a")))
    else:
        d.ellipse([cx-24, cy+48, cx+24, cy+88], fill=rgba(C("#7a2a2a")))
    for sgn in (-1, 1):
        d.ellipse([cx+sgn*104-24, cy+26, cx+sgn*104+24, cy+54], fill=rgba(C("#f2a18a"), 130))

def boss_sprite(kind):
    S = 512; img = new(S, S); d = ImageDraw.Draw(img); cx, cy = 256, 252
    if kind == "boss_photocopy":
        boss_base(d, cx, cy, PAPER)
        for i in range(7):
            off = (i-3)*7
            rrect(d, [cx-122+off, cy-168+i*10, cx+122+off, cy+150], 10,
                  fill=rgba(mix(PAPER, CONCRETE, i*0.06)), outline=rgba(CONCRETE), width=3)
        for r in range(5):
            d.line([(cx-92, cy-128+r*26), (cx+92-(r % 3)*30, cy-128+r*26)], fill=rgba(C("#9aa4ae")), width=7)
        boss_face(d, cx, cy+6, "silly")
        for sgn in (-1, 1):  # staple glasses
            d.rectangle([cx+sgn*52-38, cy-42, cx+sgn*52+38, cy+34], outline=rgba(C("#8a97a3")), width=7)
    elif kind == "boss_wrong_stamp":
        boss_base(d, cx, cy, C("#8a6238"))
        rrect(d, [cx-58, cy-196, cx+58, cy-58], 46, fill=rgba(C("#a87848")), outline=rgba(C("#6b4a2f")), width=5)
        rrect(d, [cx-138, cy-66, cx+138, cy+150], 22, fill=rgba(C("#6b4a2f")), outline=rgba(C("#4a3320")), width=5)
        rrect(d, [cx-138, cy+108, cx+138, cy+150], 16, fill=rgba(STAMPRED))
        for i in range(6):
            x = cx-110+i*44
            d.polygon([(x, cy+148), (x+16, cy+148), (x+8, cy+182)], fill=rgba(STAMPRED))
        boss_face(d, cx, cy+16, "grumpy", STAMPRED)
    elif kind == "boss_blurry_photo":
        boss_base(d, cx, cy, PAPER)
        rrect(d, [cx-128, cy-178, cx+128, cy+156], 12, fill=rgba(PAPER), outline=rgba(CONCRETE), width=4)
        rrect(d, [cx-104, cy-154, cx+104, cy+96], 8, fill=rgba(C("#9fc4d8")))
        for i in range(26):  # pixel smear
            px, py = cx+RNG.randint(-96, 70), cy+RNG.randint(-140, 70)
            d.rectangle([px, py, px+RNG.randint(18, 44), py+RNG.randint(12, 30)],
                        fill=rgba(RNG.choice([SKINS[1], HAIRS[0], INK, C("#7fb2cc")]), 190))
        boss_face(d, cx, cy-16, "silly")
        d.rectangle([cx-104, cy+112, cx+104, cy+138], fill=rgba(C("#e8e2d2")))
    elif kind == "boss_wrong_spelling":
        boss_base(d, cx, cy, FOLDERY)
        d.ellipse([cx-138, cy-140, cx+138, cy+158], fill=rgba(mix(FOLDERY, PAPER, 0.35)), outline=rgba(shade(FOLDERY, 0.7)), width=4)
        for ch in "ABCDEFGHKMNPRSTWXYZ":
            lx, ly = cx+RNG.randint(-112, 92), cy+RNG.randint(-118, 118)
            text_center(d, lx, ly, ch, font(RNG.randint(30, 52), bold=True, serif=True),
                        RNG.choice([INK, STAMPRED, APPGREEN, TOKENOR]))
        d.polygon([(cx-70, cy-128), (cx+70, cy-128), (cx, cy-238)], fill=rgba(STAMPRED))  # dunce cap
        d.rectangle([cx-78, cy-140, cx+78, cy-118], fill=rgba(shade(STAMPRED, 0.8)))
        boss_face(d, cx, cy+18, "silly")
    elif kind == "boss_challan":
        boss_base(d, cx, cy, PAPER)
        pts = [(cx-104, cy-190), (cx+104, cy-190), (cx+118, cy+90)]
        for i in range(6, -1, -1):
            pts.append((cx-118+i*40, cy+128+(18 if i % 2 else -6)))
        pts.append((cx-118, cy+90))
        d.polygon(pts, fill=rgba(mix(PAPER, FOLDERY, 0.18)), outline=rgba(CONCRETE))
        for r in range(6):
            d.line([(cx-80, cy-150+r*30), (cx+80-(r % 2)*36, cy-150+r*30)], fill=rgba(C("#9aa4ae")), width=7)
        d.ellipse([cx+28, cy-196, cx+128, cy-96], fill=None, outline=rgba(STAMPRED), width=9)  # bank stamp ring
        boss_face(d, cx, cy+30, "grumpy")
    elif kind == "boss_lunch_break":
        boss_base(d, cx, cy, C("#9aa4ae"))
        for i in range(7):
            y0 = cy-168+i*46
            rrect(d, [cx-150, y0, cx+150, y0+42], 14, fill=rgba(shade(C("#aeb8c2"), 1.0-0.05*(i % 2))), outline=rgba(C("#6b7885")), width=3)
        d.rectangle([cx-150, cy+140, cx+150, cy+162], fill=rgba(C("#6b7885")))
        # hanging tag
        d.line([(cx+92, cy-60), (cx+138, cy+6)], fill=rgba(C("#6b4a2f")), width=5)
        rrect(d, [cx+88, cy+2, cx+196, cy+64], 10, fill=rgba(FOLDERY), outline=rgba(shade(FOLDERY, 0.7)), width=3)
        d.ellipse([cx+104, cy+12, cx+122, cy+30], fill=rgba(PAPER), outline=rgba(DARK), width=2)
        for r in range(2): d.line([(cx+104, cy+38+r*13), (cx+182, cy+38+r*13)], fill=rgba(INK), width=5)
        boss_face(d, cx-16, cy-6, "silly")
    elif kind == "boss_system_down":
        boss_base(d, cx, cy, C("#d8d3c3"))
        rrect(d, [cx-152, cy-176, cx+152, cy+96], 26, fill=rgba(C("#c9c2ae")), outline=rgba(C("#8a8272")), width=5)
        rrect(d, [cx-126, cy-150, cx+126, cy+62], 16, fill=rgba(C("#2e4a5a")))
        for i in range(8):  # spinning wheel
            a = i*math.tau/8
            d.ellipse([cx+math.cos(a)*44-13, cy-44+math.sin(a)*44-13, cx+math.cos(a)*44+13, cy-44+math.sin(a)*44+13],
                      fill=rgba(mix(C("#7fd4f2"), PAPER, i/8)))
        boss_face(d, cx, cy+118, "grumpy")
        for sgn in (-1, 1):  # cable tentacles
            pts = [(cx+sgn*130, cy+70), (cx+sgn*196, cy+40), (cx+sgn*186, cy-34), (cx+sgn*214, cy-84)]
            d.line(pts, fill=rgba(DARK), width=13, joint="curve")
            d.rectangle([cx+sgn*214-12, cy-112, cx+sgn*214+12, cy-82], fill=rgba(C("#5a6672")))
        speckle(d, (cx-150, cy-176, cx+150, cy-120), 40, C("#a89a7a"), 120, 4)  # dust
    elif kind == "boss_late_fee":
        boss_base(d, cx, cy, FOLDERY)
        d.ellipse([cx-132, cy-118, cx+132, cy+158], fill=rgba(mix(FOLDERY, TOKENOR, 0.4)), outline=rgba(shade(TOKENOR, 0.75)), width=4)
        for i in range(9):  # coin scales
            a = i/8*math.pi
            px, py = cx+math.cos(a)*118, cy+118-math.sin(a)*40
            d.ellipse([px-26, py-26, px+26, py+26], fill=rgba(C("#f7cf5a")), outline=rgba(C("#c9962a")), width=4)
            text_center(d, px, py, "Rs", font(20, bold=True), C("#8a6420"))
        # calendar horns + ticker flame
        for sgn in (-1, 1):
            rrect(d, [cx+sgn*96-34, cy-196, cx+sgn*96+34, cy-118], 8, fill=rgba(PAPER), outline=rgba(STAMPRED), width=4)
            d.rectangle([cx+sgn*96-34, cy-196, cx+sgn*96+34, cy-168], fill=rgba(STAMPRED))
        d.polygon([(cx-30, cy-118), (cx, cy-208), (cx+16, cy-146), (cx+38, cy-188), (cx+42, cy-112)], fill=rgba(TOKENOR))
        d.polygon([(cx-14, cy-116), (cx+4, cy-168), (cx+22, cy-114)], fill=rgba(C("#ffd94a")))
        boss_face(d, cx, cy-6, "grumpy", STAMPRED)
    elif kind == "boss_token_dragon":
        # serpent of paper tokens
        for i in range(9):
            t = i/8
            px = cx - 168 + t*300
            py = cy + 96 - math.sin(t*math.pi*1.25)*150
            rrect(d, [px-44, py-58, px+44, py+58], 12, fill=rgba(mix(PAPER, TOKENOR, 0.14+0.1*(i % 2))),
                  outline=rgba(TOKENOR), width=4)
            text_center(d, px, py-8, str(41+i), font(42, bold=True, mono=True), INK)
            for r in range(2): d.line([(px-28, py+22+r*16), (px+28, py+22+r*16)], fill=rgba(C("#9aa4ae")), width=5)
        hx, hy = cx+132, cy-58
        d.ellipse([hx-66, hy-62, hx+72, hy+58], fill=rgba(mix(PAPER, TOKENOR, 0.25)), outline=rgba(TOKENOR), width=5)
        for sgn in (-1, 1):
            d.polygon([(hx+sgn*34, hy-52), (hx+sgn*58, hy-104), (hx+sgn*8, hy-62)], fill=rgba(TOKENOR))
            d.ellipse([hx+sgn*30-19, hy-32, hx+sgn*30+19, hy+6], fill=rgba(DARK))
            text_center(d, hx+sgn*30, hy-13, "7", font(30, bold=True, mono=True), C("#ffd94a"))
        d.arc([hx-34, hy+6, hx+40, hy+52], 10, 170, fill=rgba(DARK), width=8)
        d.polygon([(hx+6, hy+34), (hx+30, hy+34), (hx+34, hy+66), (hx+18, hy+56), (hx+8, hy+66)], fill=rgba(C("#e8738a")))
    else:  # boss_wrong_window
        boss_base(d, cx, cy, C("#8a97a3"))
        rrect(d, [cx-140, cy-172, cx+140, cy+156], 18, fill=rgba(mix(CONCRETE, INK, 0.25)), outline=rgba(C("#5a6672")), width=5)
        for r in range(4):
            for i in range(4):
                wx, wy = cx-118+i*62, cy-148+r*72
                open_ = (r*4+i) % 5 == 0
                d.rectangle([wx, wy, wx+48, wy+56], fill=rgba(C("#ffe9a8") if open_ else C("#5a7a9a")), outline=rgba(DARK), width=3)
                for s in range(3): d.line([(wx+3, wy+12+s*16), (wx+45, wy+12+s*16)], fill=rgba(shade(C("#5a7a9a"), 0.7)), width=4)
        for i in range(6):  # many arms pointing different ways
            a = math.pi*(0.08+0.17*i)
            ex, ey = cx+math.cos(a)*218, cy+60-math.sin(a)*170
            d.line([(cx+math.cos(a)*128, cy+40-math.sin(a)*80), (ex, ey)], fill=rgba(C("#6b7885")), width=24)
            d.ellipse([ex-20, ey-20, ex+20, ey+20], fill=rgba(SKINS[2]))
        boss_face(d, cx, cy+66, "silly")
    return img

BOSSES = ["boss_photocopy", "boss_wrong_stamp", "boss_blurry_photo", "boss_wrong_spelling",
          "boss_challan", "boss_lunch_break", "boss_system_down", "boss_late_fee",
          "boss_token_dragon", "boss_wrong_window"]

# ---------------------------------------------------------------- props
def prop_canvas(w=320, h=320):
    img = new(w, h); return img, ImageDraw.Draw(img)

def prop_shadow(d, cx, y, rx=105):
    d.ellipse([cx-rx, y-13, cx+rx, y+13], fill=(40, 35, 25, 75))

def make_props():
    P = {}
    # ceiling fan body + blades (separate, rotatable)
    img, d = prop_canvas(); prop_shadow(d, 160, 300, 60)
    d.rectangle([148, 20, 172, 150], fill=rgba(C("#5a5148")))
    d.ellipse([118, 138, 202, 196], fill=rgba(C("#7d8894")), outline=rgba(C("#5a6672")), width=4)
    d.ellipse([144, 196, 176, 224], fill=rgba(C("#ffe9a8")), outline=rgba(C("#c9962a")), width=3)
    P["fan_body"] = img
    img, d = prop_canvas()
    for a in (0.15, 2.25, 4.35):
        ex, ey = 160+math.cos(a)*138, 160+math.sin(a)*138
        px, py = -math.sin(a)*30, math.cos(a)*30
        d.polygon([(160, 160), (ex+px, ey+py), (ex-px, ey-py)], fill=rgba(C("#9aa4ae"), 225), outline=rgba(C("#6b7885")))
    d.ellipse([134, 134, 186, 186], fill=rgba(C("#5a6672")))
    P["fan_blades"] = img
    # token machine + ticket
    img, d = prop_canvas(); prop_shadow(d, 160, 302)
    iso_box(d, 96, 298, 128, 56, 238, TOKENOR, INK)
    rrect(d, [112, 84, 208, 150], 10, fill=rgba(DARK)); text_center(d, 160, 117, "47", font(44, bold=True, mono=True), TOKENOR)
    d.ellipse([138, 172, 182, 216], fill=rgba(APPGREEN), outline=rgba(shade(APPGREEN, 0.65)), width=4)
    d.rectangle([122, 238, 198, 292], fill=rgba(PAPER), outline=rgba(CONCRETE), width=3)
    text_center(d, 160, 265, "48", font(34, bold=True, mono=True), INK)
    P["token_machine"] = img
    img, d = prop_canvas(320, 200)
    rrect(d, [30, 40, 290, 160], 12, fill=rgba(PAPER), outline=rgba(TOKENOR), width=5)
    for x in range(52, 290, 26): d.ellipse([x, 32, x+12, 48], fill=(0, 0, 0, 0))
    text_center(d, 160, 86, "TOKEN", font(30, bold=True), TOKENOR)
    text_center(d, 160, 130, "47", font(46, bold=True, mono=True), INK)
    P["token_ticket"] = img
    # display board
    img, d = prop_canvas(480, 240); prop_shadow(d, 240, 224, 190)
    rrect(d, [24, 30, 456, 200], 16, fill=rgba(DARK), outline=rgba(C("#5a6672")), width=6)
    text_center(d, 150, 92, "NOW", font(34, bold=True), C("#9aa4ae"))
    text_center(d, 150, 148, "SERVING", font(30, bold=True), C("#9aa4ae"))
    text_center(d, 340, 118, "47", font(104, bold=True, mono=True), TOKENOR)
    P["display_board"] = img
    # stamps / pad / ink
    for name, col in [("stamp_a", STAMPRED), ("stamp_b", INK)]:
        img, d = prop_canvas(); prop_shadow(d, 160, 298, 110)
        rrect(d, [126, 46, 194, 158], 32, fill=rgba(C("#a87848")), outline=rgba(C("#6b4a2f")), width=4)
        rrect(d, [62, 158, 258, 252], 16, fill=rgba(C("#6b4a2f")), outline=rgba(C("#4a3320")), width=4)
        rrect(d, [62, 240, 258, 272], 10, fill=rgba(col))
        P[name] = img
    img, d = prop_canvas(320, 220); prop_shadow(d, 160, 198, 125)
    rrect(d, [36, 70, 284, 180], 14, fill=rgba(C("#3a3f4a")))
    rrect(d, [56, 86, 264, 164], 10, fill=rgba(STAMPRED))
    speckle(d, (60, 90, 260, 160), 60, shade(STAMPRED, 0.75), 110, 5)
    P["stamp_pad"] = img
    img, d = prop_canvas(256, 256)
    for i in range(16):
        a, r = RNG.uniform(0, math.tau), RNG.uniform(8, 74)
        x, y = 128+math.cos(a)*r, 128+math.sin(a)*r*0.8
        d.ellipse([x-16, y-12, x+16, y+12], fill=rgba(STAMPRED, 200))
    P["ink_blot"] = img
    # photocopier / printer / receipt printer
    img, d = prop_canvas(420, 360); prop_shadow(d, 210, 338, 165)
    iso_box(d, 70, 334, 270, 90, 190, C("#dfe3e8"), C("#aeb8c2"))
    d.rectangle([92, 158, 318, 206], fill=rgba(shade(C("#dfe3e8"), 0.88)), outline=rgba(C("#8a97a3")), width=3)
    d.rectangle([92, 206, 318, 218], fill=rgba(C("#b8f2c8")))
    d.rectangle([140, 268, 280, 348], fill=rgba(PAPER), outline=rgba(CONCRETE), width=3)
    for r in range(4): d.line([(156, 288+r*15), (264-(r % 2)*34, 288+r*15)], fill=rgba(C("#9aa4ae")), width=5)
    d.ellipse([306, 226, 334, 254], fill=rgba(APPGREEN))
    P["photocopier"] = img
    img, d = prop_canvas(420, 300); prop_shadow(d, 210, 282, 160)
    d.rectangle([120, 40, 300, 150], fill=rgba(PAPER), outline=rgba(CONCRETE), width=3)
    for r in range(5): d.line([(140, 66+r*18), (280-(r % 2)*40, 66+r*18)], fill=rgba(C("#9aa4ae")), width=6)
    iso_box(d, 70, 278, 280, 80, 120, C("#c9ced4"), C("#8a97a3"))
    d.ellipse([312, 196, 340, 224], fill=rgba(APPGREEN))
    P["printer"] = img
    img, d = prop_canvas(300, 360); prop_shadow(d, 150, 338, 105)
    iso_box(d, 66, 334, 168, 64, 130, C("#3c4652"), C("#2b333c"))
    pts = [(96, 210), (204, 210), (204, 70)]
    for i in range(4, -1, -1): pts.append((96+i*27, 56+(12 if i % 2 else 0)))
    pts.append((96, 70)); d.polygon(pts, fill=rgba(PAPER), outline=rgba(CONCRETE))
    for r in range(6): d.line([(110, 92+r*19), (190-(r % 2)*28, 92+r*19)], fill=rgba(C("#9aa4ae")), width=5)
    P["receipt_printer"] = img
    # fingerprint scanner, camera, ring light, webcam
    img, d = prop_canvas(360, 280); prop_shadow(d, 180, 258, 140)
    rrect(d, [50, 130, 310, 240], 24, fill=rgba(C("#3c4652")), outline=rgba(DARK), width=4)
    d.ellipse([110, 142, 250, 228], fill=rgba(C("#7fd4f2")), outline=rgba(C("#2e7a9a")), width=5)
    for i in range(5): d.arc([128+i*11, 152+i*7, 232-i*11, 220-i*5], 200, 520, fill=rgba(C("#1f5a7a")), width=5)
    d.ellipse([282, 150, 306, 174], fill=rgba(APPGREEN))
    P["fingerprint_scanner"] = img
    img, d = prop_canvas(360, 420); prop_shadow(d, 180, 398, 130)
    for lx in (80, 180, 280): d.line([(180, 220), (lx, 396)], fill=rgba(DARK), width=11)
    rrect(d, [96, 108, 264, 226], 18, fill=rgba(DARK), outline=rgba(C("#5a6672")), width=4)
    d.ellipse([142, 128, 218, 204], fill=rgba(C("#5a7a9a")), outline=rgba(PAPER), width=6)
    d.ellipse([164, 148, 196, 180], fill=rgba(C("#bfe0ee")))
    d.rectangle([216, 84, 252, 112], fill=rgba(C("#5a6672")))
    P["camera_tripod"] = img
    img, d = prop_canvas(320, 420); prop_shadow(d, 160, 398, 90)
    d.ellipse([36, 30, 284, 278], fill=None, outline=rgba(PAPER), width=34)
    d.ellipse([36, 30, 284, 278], fill=None, outline=rgba(CONCRETE), width=4)
    d.line([(160, 278), (160, 396)], fill=rgba(DARK), width=10)
    P["ring_light"] = img
    # shutter, clock, tube light
    img, d = prop_canvas(420, 380); prop_shadow(d, 210, 356, 180)
    for i in range(8):
        y0 = 30+i*40
        d.rectangle([40, y0, 380, y0+36], fill=rgba(shade(C("#aeb8c2"), 1.0-0.06*(i % 2))), outline=rgba(C("#6b7885")), width=3)
    d.rectangle([40, 344, 380, 362], fill=rgba(C("#6b7885")))
    P["shutter"] = img
    img, d = prop_canvas(320, 320)
    d.ellipse([26, 26, 294, 294], fill=rgba(PAPER), outline=rgba(INK), width=12)
    for i in range(12):
        a = i*math.tau/12
        d.line([(160+math.cos(a)*104, 160+math.sin(a)*104), (160+math.cos(a)*120, 160+math.sin(a)*120)], fill=rgba(INK), width=6)
    d.line([(160, 160), (160, 84)], fill=rgba(INK), width=11)
    d.line([(160, 160), (216, 184)], fill=rgba(INK), width=9)
    d.line([(160, 160), (104, 214)], fill=rgba(STAMPRED), width=5)
    d.ellipse([148, 148, 172, 172], fill=rgba(STAMPRED))
    P["clock"] = img
    img, d = prop_canvas(480, 140)
    glow = new(480, 140); ImageDraw.Draw(glow).rounded_rectangle([30, 34, 450, 106], 36, fill=(255, 248, 210, 130))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(18))); d = ImageDraw.Draw(img)
    rrect(d, [40, 52, 440, 88], 18, fill=rgba(PAPER), outline=rgba(CONCRETE), width=4)
    for x in (40, 412): d.rectangle([x, 48, x+28, 92], fill=rgba(C("#8a97a3")))
    P["tubelight"] = img
    # chairs x4, bench, desk, cabinet, notice board, water cooler, AC
    for name, col in [("plastic_chair_orange", TOKENOR), ("plastic_chair_green", FGREEN),
                      ("plastic_chair_blue", INK), ("plastic_chair_red", STAMPRED)]:
        img, d = prop_canvas(280, 340); prop_shadow(d, 140, 318, 95)
        plastic_chair(d, 66, 262, 2.6, col); P[name] = img
    img, d = prop_canvas(480, 260); prop_shadow(d, 240, 238, 205)
    bench(d, 40, 220, 400); P["bench"] = img
    img, d = prop_canvas(480, 340); prop_shadow(d, 240, 318, 195)
    iso_box(d, 60, 314, 340, 100, 150, C("#8a6238"), C("#a87848"))
    d.rectangle([92, 196, 220, 300], fill=rgba(shade(C("#8a6238"), 0.85)), outline=rgba(C("#6b4a2f")), width=3)
    d.rectangle([252, 196, 368, 244], fill=rgba(shade(C("#8a6238"), 0.85)), outline=rgba(C("#6b4a2f")), width=3)
    d.rectangle([120, 132, 250, 162], fill=rgba(PAPER), outline=rgba(CONCRETE), width=2)
    d.rectangle([290, 116, 360, 162], fill=rgba(FOLDERY), outline=rgba(shade(FOLDERY, 0.7)), width=2)
    P["desk"] = img
    img, d = prop_canvas(300, 440); prop_shadow(d, 150, 418, 110)
    iso_box(d, 66, 414, 168, 64, 340, C("#9aa48a"), shade(C("#9aa48a"), 1.1))
    for i in range(4):
        y0 = 96+i*80
        d.rectangle([84, y0, 216, y0+64], fill=rgba(shade(C("#9aa48a"), 0.9)), outline=rgba(C("#6b7a5f")), width=3)
        d.rectangle([122, y0+10, 178, y0+30], fill=rgba(PAPER))
        d.line([(128, y0+46), (172, y0+46)], fill=rgba(DARK), width=6)
    P["file_cabinet"] = img
    img, d = prop_canvas(460, 360); prop_shadow(d, 230, 338, 190)
    rrect(d, [36, 36, 424, 316], 12, fill=rgba(C("#8a6238")))
    rrect(d, [56, 56, 404, 296], 8, fill=rgba(C("#c9a876")))
    for i in range(9):
        nx, ny = 76+(i % 3)*112, 76+(i//3)*72
        d.rectangle([nx, ny, nx+92, ny+58], fill=rgba(RNG.choice([PAPER, C("#ffe9a8"), C("#d8ecd8"), C("#f8d8d8")])), outline=rgba(CONCRETE), width=2)
        d.ellipse([nx+40, ny+3, nx+52, ny+15], fill=rgba(STAMPRED))
        for r in range(2): d.line([(nx+10, ny+28+r*14), (nx+82-(r*22), ny+28+r*14)], fill=rgba(C("#9aa4ae")), width=4)
    P["notice_board"] = img
    img, d = prop_canvas(280, 440); prop_shadow(d, 140, 418, 95)
    iso_box(d, 76, 414, 128, 56, 240, C("#dfe7ec"), C("#b8c8d2"))
    d.ellipse([88, 66, 192, 190], fill=rgba(C("#9fd0e8"), 215), outline=rgba(C("#5a9ab8")), width=4)
    d.rectangle([112, 176, 168, 210], fill=rgba(C("#5a9ab8")))
    for i, col in enumerate((STAMPRED, INK)):
        d.rectangle([104+i*52, 262, 132+i*52, 296], fill=rgba(col))
    P["water_cooler"] = img
    img, d = prop_canvas(460, 220); prop_shadow(d, 230, 198, 190)
    rrect(d, [30, 44, 430, 168], 22, fill=rgba(C("#e8ecef")), outline=rgba(C("#aeb8c2")), width=4)
    for i in range(4): d.line([(58, 118+i*13), (402, 118+i*13)], fill=rgba(C("#aeb8c2")), width=5)
    d.rectangle([368, 66, 408, 92], fill=rgba(C("#bfe0ee")))
    P["ac_unit"] = img
    # paper goods
    img, d = prop_canvas(340, 300); prop_shadow(d, 170, 278, 135)
    for i in range(9):
        y0 = 246-i*22
        d.polygon([(56+(i % 3)*6, y0), (284-(i % 2)*8, y0-14), (296, y0+8), (68, y0+22)],
                  fill=rgba([FOLDERY, FGREEN, STAMPRED, INK, PAPER][i % 5]), outline=rgba(DARK))
    P["stack_of_files"] = img
    img, d = prop_canvas(340, 280); prop_shadow(d, 170, 258, 130)
    d.polygon([(56, 70), (150, 46), (150, 74), (284, 74), (284, 240), (56, 240)], fill=rgba(FOLDERY), outline=rgba(shade(FOLDERY, 0.65)))
    d.rectangle([92, 120, 248, 160], fill=rgba(PAPER))
    for r in range(2): d.line([(108, 134+r*14), (232-r*30, 134+r*14)], fill=rgba(C("#9aa4ae")), width=5)
    P["folder_closed"] = img
    img, d = prop_canvas(460, 300); prop_shadow(d, 230, 278, 190)
    d.polygon([(230, 84), (424, 56), (424, 252), (230, 276)], fill=rgba(shade(FOLDERY, 0.92)), outline=rgba(shade(FOLDERY, 0.65)))
    d.polygon([(230, 84), (36, 56), (36, 252), (230, 276)], fill=rgba(FOLDERY), outline=rgba(shade(FOLDERY, 0.65)))
    for sgn in (-1, 1):
        for r in range(6):
            d.line([(230+sgn*26, 104+r*26), (230+sgn*158, 88+r*26)], fill=rgba(PAPER), width=9)
    P["folder_open"] = img
    img, d = prop_canvas(300, 400); prop_shadow(d, 150, 378, 105)
    rrect(d, [56, 46, 244, 366], 14, fill=rgba(C("#8a6238")))
    rrect(d, [72, 76, 228, 348], 8, fill=rgba(PAPER))
    rrect(d, [112, 30, 188, 84], 10, fill=rgba(C("#8a97a3")), outline=rgba(C("#5a6672")), width=3)
    for r in range(7):
        d.rectangle([90, 108+r*32, 108, 126+r*32], outline=rgba(APPGREEN), width=4)
        if r < 4: d.line([(92, 118+r*32), (99, 126+r*32), (110, 106+r*32)], fill=rgba(APPGREEN), width=5)
        d.line([(122, 118+r*32), (212-(r % 3)*26, 118+r*32)], fill=rgba(C("#9aa4ae")), width=6)
    P["clipboard"] = img
    img, d = prop_canvas(360, 160)
    d.polygon([(36, 108), (268, 52), (284, 76), (66, 132)], fill=rgba(INK))
    d.polygon([(268, 52), (332, 40), (284, 76)], fill=rgba(C("#c9ced4")))
    d.polygon([(316, 44), (332, 40), (322, 56)], fill=rgba(DARK))
    d.rectangle([58, 96, 96, 122], fill=rgba(FOLDERY))
    P["pen"] = img
    img, d = prop_canvas(360, 220); prop_shadow(d, 180, 198, 140)
    d.polygon([(46, 150), (300, 84), (322, 116), (76, 186)], fill=rgba(STAMPRED), outline=rgba(shade(STAMPRED, 0.65)))
    d.polygon([(46, 150), (76, 186), (330, 150), (322, 116)], fill=rgba(C("#8a97a3")))
    d.rectangle([44, 146, 86, 192], fill=rgba(DARK))
    P["stapler"] = img
    img, d = prop_canvas(300, 300); prop_shadow(d, 150, 278, 110)
    d.ellipse([36, 238, 264, 282], fill=rgba(C("#dfe7ec")), outline=rgba(C("#aeb8c2")), width=4)
    d.polygon([(78, 110), (222, 110), (206, 248), (94, 248)], fill=rgba(C("#f2d8a8"), 160), outline=rgba(C("#c9a876")), width=4)
    d.polygon([(82, 142), (218, 142), (206, 248), (94, 248)], fill=rgba(C("#c97a3a")))
    for i in range(5):
        x = 108+i*22
        d.arc([x, 66-((i*13) % 22), x+30, 116], 200, 340, fill=rgba(C("#b8c8d2"), 190), width=6)
    P["tea_glass"] = img
    img, d = prop_canvas(320, 320); prop_shadow(d, 160, 298, 105)
    rrect(d, [76, 96, 244, 286], 18, fill=rgba(C("#6b4a2f")), outline=rgba(C("#4a3320")), width=4)
    d.arc([104, 40, 216, 130], 180, 360, fill=rgba(C("#4a3320")), width=13)
    d.rectangle([76, 168, 244, 190], fill=rgba(FOLDERY))
    d.rectangle([140, 158, 180, 202], fill=rgba(C("#c9962a")), outline=rgba(C("#8a6420")), width=3)
    P["briefcase"] = img
    # street props
    img, d = prop_canvas(480, 340); rickshaw(d, 240, 316, 2.9); P["rickshaw"] = img
    img, d = prop_canvas(460, 300); motorbike(d, 230, 282, 2.7); P["motorbike"] = img
    img, d = prop_canvas(460, 320); prop_shadow(d, 230, 300, 185)
    for wx in (110, 350):
        d.ellipse([wx-72, 156, wx+72, 300], fill=None, outline=rgba(DARK), width=9)
        for a in range(0, 360, 45):
            d.line([(wx, 228), (wx+math.cos(math.radians(a))*66, 228+math.sin(math.radians(a))*66)], fill=rgba(C("#9aa4ae")), width=3)
    d.line([(110, 228), (214, 132), (330, 140), (350, 228), (226, 238), (110, 228)], fill=rgba(APPGREEN), width=11)
    d.line([(196, 122), (240, 122)], fill=rgba(DARK), width=11)
    d.line([(330, 140), (316, 104), (352, 96)], fill=rgba(DARK), width=9)
    P["bicycle"] = img
    img, d = prop_canvas(420, 520); prop_shadow(d, 210, 498, 150); tree(d, 210, 492, 3.4); P["tree"] = img
    img, d = prop_canvas(360, 360)
    p = filey_sprite(360, 360); img.alpha_composite(p); P["pigeon_perched"] = img
    img, d = prop_canvas(420, 420); prop_shadow(d, 210, 398, 150)
    d.pieslice([36, 60, 384, 330], 180, 360, fill=rgba(STAMPRED))
    for i in range(5):
        a = math.pi*(i/4)
        d.line([(210, 84), (210+math.cos(a)*172, 196)], fill=rgba(shade(STAMPRED, 0.7)), width=5)
    d.line([(210, 84), (210, 356)], fill=rgba(C("#6b4a2f")), width=9)
    d.arc([210, 330, 262, 392], 0, 180, fill=rgba(C("#6b4a2f")), width=9)
    P["umbrella"] = img
    img, d = prop_canvas(520, 420); prop_shadow(d, 260, 398, 220)
    iso_box(d, 90, 394, 330, 84, 170, CREAM, TOKENOR)
    awning(d, 84, 232, 344, TOKENOR, 44)
    for px in (104, 398): d.line([(px, 252), (px, 394)], fill=rgba(C("#6b4a2f")), width=9)
    d.ellipse([150, 292, 252, 356], fill=rgba(C("#8a97a3")), outline=rgba(C("#5a6672")), width=4)  # chai pot
    d.rectangle([188, 268, 216, 300], fill=rgba(C("#5a6672")))
    for i in range(4):
        x = 162+i*24
        d.arc([x, 214-((i*17) % 26), x+34, 272], 200, 340, fill=rgba(C("#b8c8d2"), 200), width=7)
    for i in range(4):
        gx = 292+i*34
        d.polygon([(gx, 318), (gx+24, 318), (gx+20, 352), (gx+4, 352)], fill=rgba(C("#c97a3a")), outline=rgba(C("#8a5a2a")), width=2)
    P["chai_stall"] = img
    img, d = prop_canvas(300, 460); prop_shadow(d, 150, 438, 80); lamp(d, 128, 434, 3.4); P["lamp_post"] = img
    img, d = prop_canvas(420, 300); prop_shadow(d, 210, 278, 170); signboard(d, 60, 60, 300, 130, INK); P["signboard"] = img
    img, d = prop_canvas(360, 260); prop_shadow(d, 180, 238, 145)
    for i in range(4):
        d.rectangle([56, 196-i*44, 304, 232-i*44], fill=rgba([C("#c9a876"), FOLDERY, FGREEN, STAMPRED][i]), outline=rgba(DARK), width=2)
        d.rectangle([76, 206-i*44, 170, 222-i*44], fill=rgba(PAPER))
    P["file_stack_tall"] = img
    img, d = prop_canvas(320, 320); prop_shadow(d, 160, 298, 105)
    d.polygon([(92, 120), (228, 120), (212, 296), (108, 296)], fill=rgba(FGREEN), outline=rgba(shade(FGREEN, 0.65)))
    d.ellipse([92, 100, 228, 142], fill=rgba(shade(FGREEN, 0.8)))
    for i in range(5):
        d.ellipse([118+i*20, 66-(i % 3)*16, 148+i*20, 104-(i % 3)*16], fill=rgba(PAPER), outline=rgba(CONCRETE), width=2)
    P["dustbin"] = img
    img, d = prop_canvas(320, 380); prop_shadow(d, 160, 358, 100)
    d.polygon([(96, 252), (224, 252), (206, 356), (114, 356)], fill=rgba(C("#b05a3a")), outline=rgba(C("#7a3a24")))
    tree(d, 160, 268, 1.7)
    P["potted_plant"] = img
    img, d = prop_canvas(460, 320); prop_shadow(d, 230, 298, 190)
    for i in range(3):
        x0 = 50+i*128
        d.line([(x0, 120), (x0+104, 120)], fill=rgba(C("#8b939c")), width=8)
        d.line([(x0, 176), (x0+104, 176)], fill=rgba(C("#8b939c")), width=7)
        for px in (x0, x0+52, x0+104): d.line([(px, 108), (px, 292)], fill=rgba(C("#6b7885")), width=8)
    P["railing"] = img
    img, d = prop_canvas(380, 340); prop_shadow(d, 190, 318, 150)
    iso_box(d, 70, 314, 230, 74, 150, C("#7d8894"), C("#5a6672"))
    for i in range(5): d.line([(96+i*42, 176), (96+i*42, 290)], fill=rgba(C("#4a5560")), width=7)
    d.rectangle([150, 122, 220, 158], fill=rgba(C("#ffe9a8")))
    P["generator"] = img
    img, d = prop_canvas(320, 300); prop_shadow(d, 160, 278, 120)
    d.rectangle([70, 96, 250, 268], fill=rgba(C("#2b333c")), outline=rgba(DARK), width=4)
    d.rectangle([84, 110, 236, 238], fill=rgba(C("#bfe0ee")))
    d.rectangle([138, 268, 182, 290], fill=rgba(DARK))
    P["monitor"] = img
    img, d = prop_canvas(460, 200); prop_shadow(d, 230, 178, 195)
    rrect(d, [36, 62, 424, 158], 16, fill=rgba(C("#e8e2d2")), outline=rgba(CONCRETE), width=4)
    for r in range(3):
        for i in range(12):
            rrect(d, [56+i*30, 80+r*26, 80+i*30, 100+r*26], 5, fill=rgba(PAPER), outline=rgba(CONCRETE), width=2)
    P["keyboard"] = img
    return P

# ---------------------------------------------------------------- UI / brand
def stamp_text(img, cx, cy, s, size, col, angle=-8, box=True):
    layer = new(img.width, img.height); d = ImageDraw.Draw(layer)
    f = font(size, bold=True)
    tw = d.textlength(s, font=f)
    if box:
        rrect(d, [cx-tw/2-26, cy-size*0.78, cx+tw/2+26, cy+size*0.78], 14, outline=rgba(col, 225), width=max(4, size//9))
    text_center(d, cx, cy, s, f, rgba(col, 225))
    speckle(d, (cx-tw/2-24, cy-size*0.76, cx+tw/2+24, cy+size*0.76), 90, (255, 255, 255), 90, 3)
    img.alpha_composite(layer.rotate(angle, center=(cx, cy), resample=Image.BICUBIC))
    return img

def make_brand():
    B = {}
    img = new(1600, 800); d = ImageDraw.Draw(img)
    # paper tag
    layer = new(1600, 800); ld = ImageDraw.Draw(layer)
    rrect(ld, [90, 130, 1510, 680], 46, fill=rgba(CREAM), outline=rgba(shade(CREAM, 0.72)), width=6)
    ld.ellipse([140, 180, 216, 256], fill=(0, 0, 0, 0), outline=rgba(CONCRETE), width=10)
    speckle(ld, (110, 150, 1490, 660), 500, shade(CREAM, 0.86), 60, 3)
    img.alpha_composite(layer.rotate(-2, center=(800, 400), resample=Image.BICUBIC)); d = ImageDraw.Draw(img)
    text_center(d, 800, 330, "DAFTER", font(230, bold=True, serif=True), INK)
    stamp_text(img, 800, 545, "QUEST", 180, STAMPRED, angle=-4)
    d = ImageDraw.Draw(img)
    text_center(d, 800, 748, "Paperwork, conquered.", font(50, serif=True), shade(INK, 1.25))
    img.alpha_composite(filey_sprite(260, 260), (1265, 8))
    B["logo_dafter"] = img
    # logo mark: stamp + pigeon
    img = new(640, 640); d = ImageDraw.Draw(img)
    d.ellipse([36, 36, 604, 604], fill=rgba(CREAM), outline=rgba(INK), width=14)
    d.ellipse([76, 76, 564, 564], outline=rgba(STAMPRED), width=7)
    img.alpha_composite(filey_sprite(430, 430), (105, 70))
    stamp_text(img, 320, 516, "DAFTER", 84, STAMPRED, angle=-6)
    B["logo_mark"] = img
    B["favicon"] = B["logo_mark"].resize((512, 512), Image.LANCZOS)
    # OG image
    img = district_scene("city_hub").resize((1200, 630), Image.LANCZOS)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 428, 1200, 630], fill=rgba(INK, 218))
    text_center(d, 600, 492, "DAFTER QUEST", font(84, bold=True, serif=True), PAPER)
    text_center(d, 600, 566, "Paperwork, conquered.", font(42, serif=True), FOLDERY)
    B["og_image"] = img
    # loading art
    img = district_scene("id_center"); d = ImageDraw.Draw(img)
    d.rectangle([0, 700, 1600, 900], fill=rgba(INK, 200))
    text_center(d, 800, 782, "DAFTER QUEST", font(88, bold=True, serif=True), PAPER)
    text_center(d, 800, 850, "Joining the queue…", font(40), FOLDERY)
    B["loading_art"] = img
    return B

def make_ui():
    U = {}
    img = new(1200, 760); d = ImageDraw.Draw(img)
    rrect(d, [24, 24, 1176, 736], 30, fill=rgba(PAPER), outline=rgba(shade(CREAM, 0.7)), width=5)
    for y in range(110, 700, 52): d.line([(70, y), (1130, y)], fill=rgba(C("#d8e2ec")), width=3)
    d.line([(110, 40), (110, 720)], fill=rgba(C("#f2b8b8")), width=3)
    speckle(d, (30, 30, 1170, 730), 300, shade(CREAM, 0.88), 55, 3)
    U["ui_panel_paper"] = img
    img = new(1200, 760); d = ImageDraw.Draw(img)
    d.polygon([(30, 120), (430, 70), (430, 150), (1170, 150), (1170, 720), (30, 720)], fill=rgba(FOLDERY), outline=rgba(shade(FOLDERY, 0.65)))
    rrect(d, [90, 220, 1110, 660], 18, fill=rgba(PAPER))
    U["ui_panel_folder"] = img
    for name, col, label in [("ui_button_token", TOKENOR, "TOKEN"), ("ui_button_stamp", STAMPRED, "STAMP"),
                             ("ui_button_disabled", CONCRETE, "WAIT")]:
        img = new(600, 200); d = ImageDraw.Draw(img)
        rrect(d, [14, 26, 586, 186], 34, fill=rgba(shade(col, 0.72)))
        rrect(d, [14, 12, 586, 172], 34, fill=rgba(col), outline=rgba(shade(col, 0.62)), width=5)
        for x in range(46, 580, 44): d.ellipse([x, 2, x+20, 24], fill=(0, 0, 0, 0))
        text_center(d, 300, 94, label, font(64, bold=True), PAPER)
        U[name] = img
    # route line tile + pins
    img = new(256, 64); d = ImageDraw.Draw(img)
    for x in range(8, 256, 52): d.ellipse([x, 18, x+28, 46], fill=rgba(FOLDERY), outline=rgba(TOKENOR), width=4)
    U["ui_route_line"] = img
    for i in range(1, 13):
        img = new(128, 160); d = ImageDraw.Draw(img)
        d.polygon([(64, 154), (26, 84), (102, 84)], fill=rgba(STAMPRED))
        d.ellipse([14, 6, 114, 106], fill=rgba(STAMPRED), outline=rgba(shade(STAMPRED, 0.65)), width=5)
        d.ellipse([30, 22, 98, 90], fill=rgba(PAPER))
        text_center(d, 64, 58, str(i), font(46, bold=True), INK)
        U[f"ui_pin_{i:02d}"] = img
    return U

ICONS = ["token", "folder", "stamp", "pen", "clock", "coin", "heart", "star", "check", "cross",
         "lock", "map", "camera", "fingerprint", "document", "chai", "rain", "sound_on",
         "sound_off", "share", "print", "settings", "wallet", "certificate", "queue", "route",
         "speed", "pause", "info", "glossary", "power", "bank"]

def make_icon(name, S=256):
    img = new(S, S); d = ImageDraw.Draw(img); c = S/2
    if name == "token":
        rrect(d, [28, 66, 228, 190], 16, fill=rgba(PAPER), outline=rgba(TOKENOR), width=9)
        text_center(d, c, 128, "47", font(74, bold=True, mono=True), INK)
    elif name == "folder":
        d.polygon([(28, 76), (112, 52), (112, 84), (228, 84), (228, 204), (28, 204)], fill=rgba(FOLDERY), outline=rgba(shade(FOLDERY, 0.65)), width=5)
    elif name == "stamp":
        rrect(d, [104, 30, 152, 108], 22, fill=rgba(C("#a87848")))
        rrect(d, [52, 108, 204, 190], 14, fill=rgba(C("#6b4a2f"))); rrect(d, [52, 182, 204, 208], 9, fill=rgba(STAMPRED))
    elif name == "pen":
        d.polygon([(44, 212), (176, 62), (206, 88), (84, 226)], fill=rgba(INK))
        d.polygon([(176, 62), (224, 36), (206, 88)], fill=rgba(C("#c9ced4")))
    elif name == "clock":
        d.ellipse([30, 30, 226, 226], fill=rgba(PAPER), outline=rgba(INK), width=11)
        d.line([(128, 128), (128, 66)], fill=rgba(INK), width=11); d.line([(128, 128), (176, 150)], fill=rgba(INK), width=9)
    elif name == "coin":
        d.ellipse([36, 36, 220, 220], fill=rgba(C("#f7cf5a")), outline=rgba(C("#c9962a")), width=10)
        text_center(d, c, c, "Rs", font(72, bold=True), C("#8a6420"))
    elif name == "heart":
        d.polygon([(128, 222), (40, 118), (222, 118)], fill=rgba(STAMPRED))
        d.ellipse([34, 48, 130, 144], fill=rgba(STAMPRED)); d.ellipse([126, 48, 222, 144], fill=rgba(STAMPRED))
    elif name == "star":
        pts = [(128+math.cos(-math.pi/2+i*math.pi/5)*(96 if i % 2 == 0 else 42),
                128+math.sin(-math.pi/2+i*math.pi/5)*(96 if i % 2 == 0 else 42)) for i in range(10)]
        d.polygon(pts, fill=rgba(FOLDERY), outline=rgba(TOKENOR))
    elif name == "check":
        d.line([(48, 136), (104, 196), (212, 60)], fill=rgba(APPGREEN), width=30, joint="curve")
    elif name == "cross":
        d.line([(62, 62), (194, 194)], fill=rgba(STAMPRED), width=30); d.line([(194, 62), (62, 194)], fill=rgba(STAMPRED), width=30)
    elif name == "lock":
        rrect(d, [52, 112, 204, 222], 18, fill=rgba(FOLDERY), outline=rgba(shade(FOLDERY, 0.65)), width=5)
        d.arc([76, 36, 180, 150], 180, 360, fill=rgba(C("#5a6672")), width=17)
        d.ellipse([112, 146, 144, 178], fill=rgba(DARK)); d.rectangle([122, 166, 134, 198], fill=rgba(DARK))
    elif name == "map":
        d.polygon([(30, 56), (92, 36), (164, 60), (226, 40), (226, 200), (164, 222), (92, 196), (30, 218)],
                  fill=rgba(mix(CREAM, FGREEN, 0.3)), outline=rgba(FGREEN), width=5)
        for x in (92, 164): d.line([(x, 40), (x, 200)], fill=rgba(FGREEN), width=4)
        d.ellipse([112, 92, 146, 126], fill=rgba(STAMPRED)); d.polygon([(129, 150), (114, 118), (144, 118)], fill=rgba(STAMPRED))
    elif name == "camera":
        rrect(d, [28, 76, 228, 206], 20, fill=rgba(DARK))
        d.rectangle([92, 48, 164, 80], fill=rgba(DARK))
        d.ellipse([82, 96, 174, 188], fill=rgba(C("#5a7a9a")), outline=rgba(PAPER), width=7)
        d.ellipse([112, 126, 144, 158], fill=rgba(C("#bfe0ee")))
    elif name == "fingerprint":
        for i in range(6):
            d.arc([44+i*15, 30+i*13, 212-i*15, 228-i*11], 190, 530, fill=rgba(INK), width=10)
    elif name == "document":
        d.polygon([(62, 26), (164, 26), (204, 66), (204, 230), (62, 230)], fill=rgba(PAPER), outline=rgba(CONCRETE), width=5)
        d.polygon([(164, 26), (164, 66), (204, 66)], fill=rgba(CREAM), outline=rgba(CONCRETE))
        for r in range(5): d.line([(84, 100+r*26), (184-(r % 2)*36, 100+r*26)], fill=rgba(C("#9aa4ae")), width=8)
    elif name == "chai":
        d.polygon([(66, 84), (190, 84), (176, 216), (80, 216)], fill=rgba(C("#f2d8a8"), 170), outline=rgba(C("#c9a876")), width=6)
        d.polygon([(70, 118), (186, 118), (176, 216), (80, 216)], fill=rgba(C("#c97a3a")))
        for i in range(3): d.arc([86+i*36, 26, 118+i*36, 78], 200, 340, fill=rgba(C("#9aa4ae")), width=8)
    elif name == "rain":
        d.ellipse([44, 52, 150, 138], fill=rgba(C("#9aa4ae"))); d.ellipse([104, 36, 224, 142], fill=rgba(C("#aeb8c2")))
        d.rectangle([52, 96, 216, 140], fill=rgba(C("#aeb8c2")))
        for i in range(4): d.line([(70+i*40, 162), (54+i*40, 216)], fill=rgba(C("#5a9ab8")), width=11)
    elif name in ("sound_on", "sound_off"):
        d.polygon([(44, 104), (88, 104), (148, 56), (148, 200), (88, 152), (44, 152)], fill=rgba(INK))
        if name == "sound_on":
            for r in (34, 58): d.arc([150-r, 128-r, 150+r, 128+r], -55, 55, fill=rgba(APPGREEN), width=11)
        else:
            d.line([(168, 92), (224, 164)], fill=rgba(STAMPRED), width=15); d.line([(224, 92), (168, 164)], fill=rgba(STAMPRED), width=15)
    elif name == "share":
        for x, y in [(70, 128), (188, 58), (188, 198)]:
            d.ellipse([x-30, y-30, x+30, y+30], fill=rgba(INK))
        d.line([(94, 112), (164, 72)], fill=rgba(INK), width=13); d.line([(94, 144), (164, 184)], fill=rgba(INK), width=13)
    elif name == "print":
        d.rectangle([72, 30, 184, 96], fill=rgba(PAPER), outline=rgba(CONCRETE), width=5)
        rrect(d, [36, 92, 220, 176], 16, fill=rgba(C("#5a6672")))
        d.rectangle([66, 150, 190, 230], fill=rgba(PAPER), outline=rgba(CONCRETE), width=5)
        for r in range(3): d.line([(82, 172+r*20), (174-r*24, 172+r*20)], fill=rgba(C("#9aa4ae")), width=7)
    elif name == "settings":
        for i in range(8):
            a = i*math.tau/8
            d.line([(128+math.cos(a)*62, 128+math.sin(a)*62), (128+math.cos(a)*98, 128+math.sin(a)*98)], fill=rgba(C("#5a6672")), width=30)
        d.ellipse([58, 58, 198, 198], fill=rgba(C("#8a97a3")))
        d.ellipse([98, 98, 158, 158], fill=rgba(PAPER))
    elif name == "wallet":
        rrect(d, [30, 66, 226, 202], 22, fill=rgba(C("#6b4a2f")), outline=rgba(C("#4a3320")), width=5)
        rrect(d, [140, 108, 226, 162], 14, fill=rgba(C("#8a6238")))
        d.ellipse([168, 122, 194, 148], fill=rgba(C("#f7cf5a")))
        d.rectangle([52, 44, 196, 84], fill=rgba(C("#b8d8a8")), outline=rgba(APPGREEN), width=4)
    elif name == "certificate":
        rrect(d, [28, 48, 228, 196], 10, fill=rgba(PAPER), outline=rgba(C("#c9962a")), width=8)
        for r in range(3): d.line([(56, 88+r*28), (200-r*34, 88+r*28)], fill=rgba(C("#9aa4ae")), width=8)
        d.ellipse([160, 142, 216, 198], fill=rgba(STAMPRED))
        d.polygon([(172, 190), (160, 238), (188, 222), (204, 238), (200, 190)], fill=rgba(INK))
    elif name == "queue":
        for i, col in enumerate([INK, TOKENOR, FGREEN]):
            tiny_person(d, 58+i*70, 222, 1.55, top=col)
    elif name == "route":
        pts = [(44, 208), (96, 140), (150, 168), (206, 66)]
        d.line(pts, fill=rgba(TOKENOR), width=13, joint="curve")
        for x, y in pts: d.ellipse([x-17, y-17, x+17, y+17], fill=rgba(FOLDERY), outline=rgba(TOKENOR), width=5)
    elif name == "speed":
        d.polygon([(142, 24), (64, 142), (118, 142), (96, 232), (196, 106), (138, 106)], fill=rgba(FOLDERY), outline=rgba(TOKENOR))
    elif name == "pause":
        for x in (72, 146): rrect(d, [x, 48, x+38, 208], 12, fill=rgba(INK))
    elif name == "info":
        d.ellipse([32, 32, 224, 224], fill=rgba(INK))
        text_center(d, c, c+4, "i", font(140, bold=True, serif=True), PAPER)
    elif name == "glossary":
        rrect(d, [48, 36, 208, 220], 14, fill=rgba(APPGREEN), outline=rgba(shade(APPGREEN, 0.65)), width=5)
        d.rectangle([72, 36, 84, 220], fill=rgba(shade(APPGREEN, 0.75)))
        text_center(d, 142, 116, "Aa", font(66, bold=True, serif=True), PAPER)
        d.line([(100, 168), (184, 168)], fill=rgba(PAPER), width=8)
    elif name == "power":
        d.polygon([(140, 22), (70, 140), (120, 140), (104, 234), (192, 108), (138, 108)], fill=rgba(FOLDERY), outline=rgba(TOKENOR))
        d.rectangle([44, 222, 212, 240], fill=rgba(C("#5a6672")))
    elif name == "bank":
        d.polygon([(128, 34), (30, 96), (226, 96)], fill=rgba(INK))
        for x in (52, 104, 156):
            d.rectangle([x, 108, x+28, 196], fill=rgba(SANDSTONE), outline=rgba(shade(SANDSTONE, 0.7)), width=3)
        d.rectangle([30, 200, 226, 226], fill=rgba(INK))
    return img

def make_stamps():
    S = {}
    for name, label, col in [("stamp_approved", "APPROVED", APPGREEN), ("stamp_pending", "PENDING", TOKENOR),
                             ("stamp_rejected", "REJECTED", STAMPRED), ("stamp_verified", "VERIFIED", INK),
                             ("stamp_received", "RECEIVED", C("#5a7a9a")), ("stamp_paid", "PAID", APPGREEN),
                             ("stamp_urgent", "URGENT", STAMPRED), ("stamp_attested", "ATTESTED", C("#7b6fa8")),
                             ("stamp_original", "ORIGINAL", INK)]:
        img = new(800, 420)
        stamp_text(img, 400, 210, label, 104, col, angle=-7)
        S[name] = img
    img = new(800, 420)
    stamp_text(img, 400, 210, "SAMPLE", 150, STAMPRED, angle=-24, box=False)
    S["stamp_sample"] = img
    for n in (1, 2, 3):
        img = new(640, 240); d = ImageDraw.Draw(img)
        for i in range(3):
            cx, cy = 110+i*210, 120
            pts = [(cx+math.cos(-math.pi/2+j*math.pi/5)*(92 if j % 2 == 0 else 40),
                    cy+math.sin(-math.pi/2+j*math.pi/5)*(92 if j % 2 == 0 else 40)) for j in range(10)]
            d.polygon(pts, fill=rgba(FOLDERY if i < n else C("#d8d3c3")), outline=rgba(TOKENOR if i < n else CONCRETE))
        S[f"stars_{n}"] = img
    return S

def sample_mark(img, size=64):
    stamp_text(img, img.width//2, img.height//2, "SAMPLE", size, STAMPRED, angle=-24, box=False)
    return img

def make_documents():
    D = {}
    # fictional ID card — Republic of Dafter, no real emblem/layout
    img = new(1000, 640); d = ImageDraw.Draw(img)
    rrect(d, [20, 20, 980, 620], 44, fill=rgba(mix(CREAM, FGREEN, 0.3)), outline=rgba(FGREEN), width=8)
    d.rectangle([20, 20, 980, 140], fill=rgba(FGREEN))
    text_center(d, 500, 80, "REPUBLIC OF DAFTER", font(52, bold=True, serif=True), PAPER)
    rrect(d, [70, 190, 330, 520], 18, fill=rgba(C("#cfe3ee")), outline=rgba(CONCRETE), width=4)
    d.ellipse([140, 240, 260, 370], fill=rgba(SKINS[1])); d.pieslice([140, 232, 260, 340], 180, 360, fill=rgba(HAIRS[0]))
    rrect(d, [116, 372, 284, 510], 40, fill=rgba(INK))
    for r, w in enumerate((420, 340, 460, 280)):
        d.rectangle([400, 220+r*76, 400+w, 252+r*76], fill=rgba(C("#9aa4ae"), 170))
    d.ellipse([790, 440, 920, 570], outline=rgba(STAMPRED, 200), width=8)
    sample_mark(img, 110); D["doc_id_card"] = img
    # passport cover
    img = new(720, 1000); d = ImageDraw.Draw(img)
    rrect(d, [24, 24, 696, 976], 36, fill=rgba(C("#1e4a36")), outline=rgba(C("#123324")), width=8)
    d.ellipse([246, 300, 474, 528], outline=rgba(C("#c9962a")), width=9)
    img.alpha_composite(filey_sprite(300, 300), (210, 264)); d = ImageDraw.Draw(img)
    text_center(d, 360, 650, "DAFTER", font(84, bold=True, serif=True), C("#e8c87a"))
    text_center(d, 360, 736, "PASSPORT", font(56, bold=True, serif=True), C("#e8c87a"))
    sample_mark(img, 96); D["doc_passport_cover"] = img
    # license card
    img = new(1000, 640); d = ImageDraw.Draw(img)
    rrect(d, [20, 20, 980, 620], 44, fill=rgba(mix(CREAM, INK, 0.18)), outline=rgba(INK), width=8)
    d.rectangle([20, 20, 980, 140], fill=rgba(INK))
    text_center(d, 500, 80, "DAFTER DRIVING LICENCE", font(48, bold=True, serif=True), PAPER)
    rrect(d, [70, 190, 330, 520], 18, fill=rgba(C("#cfe3ee")), outline=rgba(CONCRETE), width=4)
    d.ellipse([140, 240, 260, 370], fill=rgba(SKINS[2])); d.pieslice([140, 232, 260, 340], 180, 360, fill=rgba(HAIRS[1]))
    rrect(d, [116, 372, 284, 510], 40, fill=rgba(STAMPRED))
    for r, w in enumerate((400, 330, 440)):
        d.rectangle([400, 230+r*84, 400+w, 262+r*84], fill=rgba(C("#9aa4ae"), 170))
    d.ellipse([760, 420, 920, 580], fill=None, outline=rgba(DARK), width=10)
    d.line([(840, 500), (840, 448)], fill=rgba(DARK), width=10)
    sample_mark(img, 110); D["doc_license_card"] = img
    # blank form
    img = new(900, 1200); d = ImageDraw.Draw(img)
    rrect(d, [16, 16, 884, 1184], 16, fill=rgba(PAPER), outline=rgba(CONCRETE), width=5)
    d.rectangle([16, 16, 884, 130], fill=rgba(INK))
    text_center(d, 450, 74, "DAFTER FORM A", font(54, bold=True), PAPER)
    for r in range(8):
        y = 190+r*112
        d.rectangle([70, y, 300, y+30], fill=rgba(C("#9aa4ae"), 160))
        rrect(d, [70, y+42, 830, y+96], 10, outline=rgba(CONCRETE), width=4)
    sample_mark(img, 120); D["doc_form_blank"] = img
    # receipt
    img = new(640, 960); d = ImageDraw.Draw(img)
    pts = [(40, 30), (600, 30), (600, 880)]
    for i in range(10, -1, -1): pts.append((40+i*56, 916+(18 if i % 2 else 0)))
    pts.append((40, 880)); d.polygon(pts, fill=rgba(PAPER), outline=rgba(CONCRETE))
    text_center(d, 320, 110, "RECEIPT", font(58, bold=True, mono=True), INK)
    for r in range(9):
        d.line([(90, 200+r*62), (420-(r % 3)*60, 200+r*62)], fill=rgba(C("#9aa4ae")), width=9)
        d.rectangle([470, 188+r*62, 552, 214+r*62], fill=rgba(C("#9aa4ae"), 170))
    d.line([(90, 790), (550, 790)], fill=rgba(DARK), width=5)
    sample_mark(img, 92); D["doc_receipt"] = img
    # challan (fictional fee slip)
    img = new(1000, 560); d = ImageDraw.Draw(img)
    rrect(d, [16, 16, 984, 544], 16, fill=rgba(mix(PAPER, FOLDERY, 0.14)), outline=rgba(TOKENOR), width=6)
    text_center(d, 500, 76, "DAFTER FEE SLIP", font(52, bold=True), INK)
    for col_x in (70, 540):
        for r in range(4):
            d.rectangle([col_x, 150+r*88, col_x+170, 178+r*88], fill=rgba(C("#9aa4ae"), 160))
            rrect(d, [col_x, 188+r*88, col_x+390, 232+r*88], 8, outline=rgba(CONCRETE), width=4)
    d.ellipse([760, 330, 930, 500], outline=rgba(APPGREEN, 210), width=9)
    sample_mark(img, 104); D["doc_challan_blank"] = img
    # token
    img = new(720, 440); d = ImageDraw.Draw(img)
    rrect(d, [20, 20, 700, 420], 28, fill=rgba(PAPER), outline=rgba(TOKENOR), width=10)
    text_center(d, 360, 118, "TOKEN", font(64, bold=True), TOKENOR)
    text_center(d, 360, 268, "47", font(170, bold=True, mono=True), INK)
    text_center(d, 360, 384, "Please wait for your number", font(36), C("#5a6672"))
    D["doc_token"] = img
    # certificate frame
    img = new(1600, 1131); d = ImageDraw.Draw(img)
    rrect(d, [20, 20, 1580, 1111], 24, fill=rgba(PAPER), outline=rgba(C("#c9962a")), width=12)
    rrect(d, [64, 64, 1536, 1067], 18, outline=rgba(INK), width=5)
    for x, y in [(64, 64), (1536, 64), (64, 1067), (1536, 1067)]:
        d.ellipse([x-34, y-34, x+34, y+34], fill=rgba(FOLDERY), outline=rgba(TOKENOR), width=5)
    text_center(d, 800, 230, "Certificate of Conquest", font(92, bold=True, serif=True), INK)
    for r, w in enumerate((760, 920, 640)):
        d.line([(800-w/2, 420+r*110), (800+w/2, 420+r*110)], fill=rgba(C("#c9ced4")), width=6)
    d.ellipse([1180, 760, 1420, 1000], outline=rgba(STAMPRED, 210), width=10)
    img.alpha_composite(filey_sprite(300, 300), (150, 720))
    D["doc_certificate_frame"] = img
    # checklist background 1080x1920
    img = new(1080, 1920); d = ImageDraw.Draw(img)
    vgrad(img, mix(CREAM, FOLDERY, 0.2), CREAM, 0, 1920); d = ImageDraw.Draw(img)
    rrect(d, [90, 150, 990, 1820], 36, fill=rgba(C("#8a6238")))
    rrect(d, [130, 230, 950, 1780], 20, fill=rgba(PAPER))
    rrect(d, [390, 96, 690, 260], 28, fill=rgba(C("#8a97a3")), outline=rgba(C("#5a6672")), width=6)
    d.ellipse([500, 126, 580, 206], fill=rgba(C("#5a6672")))
    text_center(d, 540, 380, "MY CHECKLIST", font(76, bold=True, serif=True), INK)
    for r in range(11):
        y = 500+r*112
        rrect(d, [200, y, 262, y+62], 12, outline=rgba(APPGREEN), width=7)
        d.line([(300, y+32), (880-(r % 3)*90, y+32)], fill=rgba(C("#c9ced4")), width=7)
    D["doc_checklist_bg"] = img
    # photo good/bad
    for name, blur, glasses, bg in [("doc_photo_good", False, False, PAPER),
                                   ("doc_photo_bad_blur", True, False, PAPER),
                                   ("doc_photo_bad_glasses", False, True, PAPER),
                                   ("doc_photo_bad_background", False, False, C("#7fb2cc"))]:
        img = new(600, 760); d = ImageDraw.Draw(img)
        rrect(d, [16, 16, 584, 744], 18, fill=rgba(bg), outline=rgba(CONCRETE), width=6)
        d.ellipse([190, 150, 410, 400], fill=rgba(SKINS[1])); d.pieslice([190, 138, 410, 330], 180, 360, fill=rgba(HAIRS[0]))
        rrect(d, [140, 404, 460, 720], 70, fill=rgba(INK))
        for sgn in (-1, 1):
            d.ellipse([300+sgn*52-13, 262, 300+sgn*52+13, 292], fill=rgba(DARK))
        d.arc([258, 306, 342, 368], 15, 165, fill=rgba(C("#8a4a3a")), width=8)
        if glasses:
            for sgn in (-1, 1):
                d.ellipse([300+sgn*54-46, 240, 300+sgn*54+46, 318], outline=rgba(DARK), width=9)
        if blur:
            img = img.filter(ImageFilter.GaussianBlur(9)); d = ImageDraw.Draw(img)
            stamp_text(img, 300, 660, "BLURRY", 72, STAMPRED, angle=-8)
        D[name] = img
    # birth / marriage / tax blanks
    for name, title, col in [("doc_birth_cert_blank", "BIRTH RECORD", FGREEN),
                             ("doc_marriage_cert_blank", "MARRIAGE RECORD", C("#b04a6b")),
                             ("doc_tax_ack_blank", "TAX ACKNOWLEDGMENT", INK)]:
        img = new(1000, 720); d = ImageDraw.Draw(img)
        rrect(d, [20, 20, 980, 700], 20, fill=rgba(PAPER), outline=rgba(col), width=8)
        rrect(d, [52, 52, 948, 668], 14, outline=rgba(shade(col, 1.3)), width=4)
        text_center(d, 500, 140, title, font(56, bold=True, serif=True), col)
        for r in range(4):
            d.line([(140, 270+r*92), (860-(r % 2)*160, 270+r*92)], fill=rgba(C("#c9ced4")), width=6)
        d.ellipse([740, 470, 900, 630], outline=rgba(STAMPRED, 200), width=8)
        sample_mark(img, 100); D[name] = img
    return D

QUEST_CARDS = [
    ("quest_q01", "FIRST ID CARD", FGREEN), ("quest_q02", "PASSPORT", INK),
    ("quest_q03", "DRIVING LICENCE", STAMPRED), ("quest_q04", "NEWBORN", C("#d87a9a")),
    ("quest_q05", "MARRIAGE", C("#b04a6b")), ("quest_q06", "FIRST TAX RETURN", C("#5a7a9a")),
    ("quest_q07", "START A BUSINESS", TOKENOR), ("quest_q08", "ELECTRICITY", FOLDERY),
]

def quest_card(qid, title, col):
    W, H = 600, 800
    img = vgrad(new(W, H), mix(col, PAPER, 0.55), mix(col, PAPER, 0.12), 0, H)
    d = ImageDraw.Draw(img)
    rrect(d, [18, 18, W-18, H-18], 36, outline=rgba(shade(col, 0.7)), width=8)
    cx, cy = 300, 330
    if qid == "quest_q01":
        rrect(d, [110, 200, 490, 460], 28, fill=rgba(mix(CREAM, FGREEN, 0.3)), outline=rgba(FGREEN), width=7)
        d.rectangle([110, 200, 490, 272], fill=rgba(FGREEN))
        d.ellipse([150, 310, 250, 420], fill=rgba(SKINS[1])); d.pieslice([150, 302, 250, 390], 180, 360, fill=rgba(HAIRS[0]))
        for r in range(3): d.rectangle([286, 316+r*44, 452-(r*36), 338+r*44], fill=rgba(C("#9aa4ae"), 180))
    elif qid == "quest_q02":
        rrect(d, [170, 130, 430, 510], 26, fill=rgba(C("#1e4a36")), outline=rgba(C("#123324")), width=7)
        d.ellipse([226, 216, 374, 364], outline=rgba(C("#c9962a")), width=7)
        img.alpha_composite(filey_sprite(210, 210), (195, 186)); d = ImageDraw.Draw(img)
        text_center(d, cx, 446, "DAFTER", font(52, bold=True, serif=True), C("#e8c87a"))
    elif qid == "quest_q03":
        d.polygon([(60, 520), (540, 520), (430, 330), (170, 330)], fill=rgba(C("#5f5a54")))
        for i in range(4):
            y = 356+i*42; w = 12+i*10
            d.rectangle([cx-w/2, y, cx+w/2, y+24], fill=rgba(PAPER))
        rrect(d, [170, 220, 430, 330], 30, fill=rgba(STAMPRED), outline=rgba(DARK), width=5)
        rrect(d, [214, 158, 386, 244], 24, fill=rgba(C("#cfe3ee")), outline=rgba(DARK), width=5)
        for wx in (220, 380): d.ellipse([wx-34, 300, wx+34, 368], fill=rgba(DARK))
        d.ellipse([452, 150, 532, 230], fill=rgba(PAPER), outline=rgba(STAMPRED), width=11)
        text_center(d, 492, 192, "50", font(44, bold=True), DARK)
    elif qid == "quest_q04":
        rrect(d, [110, 320, 490, 500], 40, fill=rgba(PAPER), outline=rgba(C("#d87a9a")), width=8)
        for x in range(140, 480, 42): d.line([(x, 336), (x, 486)], fill=rgba(C("#e8b8cc")), width=9)
        d.ellipse([226, 216, 374, 364], fill=rgba(SKINS[0]))
        d.arc([272, 196, 330, 252], 180, 420, fill=rgba(HAIRS[1]), width=10)
        for sgn in (-1, 1): d.ellipse([300+sgn*36-9, 282, 300+sgn*36+9, 302], fill=rgba(DARK))
        d.arc([276, 306, 324, 344], 15, 165, fill=rgba(C("#8a4a3a")), width=7)
        d.ellipse([238, 312, 272, 340], fill=rgba(C("#f2a18a"), 150)); d.ellipse([328, 312, 362, 340], fill=rgba(C("#f2a18a"), 150))
    elif qid == "quest_q05":
        for i, (rx, rc) in enumerate([(228, C("#f7cf5a")), (372, C("#e8b84a"))]):
            d.ellipse([rx-104, 216, rx+104, 470], outline=rgba(rc), width=30)
            d.polygon([(rx, 150), (rx-40, 216), (rx+40, 216)], fill=rgba(C("#bfe0ee")), outline=rgba(C("#5a9ab8")))
        for i in range(7):
            x, y = 90+i*72, 140+(i % 3)*36
            d.ellipse([x, y, x+26, y+26], fill=rgba(C("#e8738a"), 200))
    elif qid == "quest_q06":
        rrect(d, [168, 120, 432, 520], 28, fill=rgba(C("#3c4652")), outline=rgba(DARK), width=6)
        rrect(d, [196, 152, 404, 252], 12, fill=rgba(C("#dff2e4")))
        text_center(d, cx, 204, "Rs 0", font(58, bold=True, mono=True), APPGREEN)
        for r in range(4):
            for i in range(3):
                rrect(d, [196+i*72, 282+r*58, 256+i*72, 326+r*58], 10,
                      fill=rgba(TOKENOR if (r*3+i) == 11 else PAPER))
    elif qid == "quest_q07":
        building(d, 110, 520, 380, 300, mix(CREAM, TOKENOR, 0.16), TOKENOR, 1, 3, sign=TOKENOR, dep=60)
        awning(d, 118, 392, 364, TOKENOR, 40)
        d.rectangle([160, 430, 440, 520], fill=rgba(C("#a8d2e6"), 210), outline=rgba(TOKENOR), width=5)
        text_center(d, cx, 476, "OPEN", font(54, bold=True), INK)
    else:
        d.polygon([(322, 96), (196, 336), (282, 336), (252, 548), (420, 288), (326, 288)], fill=rgba(FOLDERY), outline=rgba(TOKENOR))
        d.ellipse([150, 120, 450, 420], outline=rgba(FOLDERY, 120), width=10)
        for i in range(8):
            a = i*math.tau/8
            d.line([(cx+math.cos(a)*176, 322+math.sin(a)*176), (cx+math.cos(a)*212, 322+math.sin(a)*212)], fill=rgba(TOKENOR), width=11)
    # title band (empty-ish: title text is fine on card art)
    d.rectangle([18, 612, W-18, H-18], fill=rgba(INK, 235))
    words = title.split()
    if len(title) > 13 and len(words) > 1:
        text_center(d, cx, 676, " ".join(words[:-1]), font(50, bold=True, serif=True), PAPER)
        text_center(d, cx, 736, words[-1], font(50, bold=True, serif=True), FOLDERY)
    else:
        text_center(d, cx, 706, title, font(54, bold=True, serif=True), PAPER)
    return img

# ---------------------------------------------------------------- audio
SR = 22050
NRNG = np.random.default_rng(20261220)

def env(n, a=0.01, d=0.1):
    e = np.ones(n)
    na, nd = min(n, int(a*SR)), min(n, int(d*SR))
    if na: e[:na] = np.linspace(0, 1, na)
    if nd: e[-nd:] *= np.linspace(1, 0, nd)
    return e

def tone(freq, dur, kind="sine", vol=0.5, slide=None, decay=None):
    n = int(dur*SR); t = np.arange(n)/SR
    f = np.linspace(freq, slide, n) if slide else np.full(n, float(freq))
    ph = np.cumsum(f)/SR*math.tau
    if kind == "sine": y = np.sin(ph)
    elif kind == "tri": y = 2*np.abs(2*(ph/math.tau % 1)-1)-1
    elif kind == "square": y = np.sign(np.sin(ph))*0.6
    elif kind == "saw": y = 2*(ph/math.tau % 1)-1
    else: y = np.sin(ph) + 0.35*np.sin(2*ph) + 0.15*np.sin(3*ph)
    if decay: y = y*np.exp(-t/decay)
    return (y*vol*env(n, 0.008, min(0.08, dur*0.4))).astype(np.float64)

def noise(dur, vol=0.4, lp=0.2, hp=False):
    n = int(dur*SR); y = NRNG.standard_normal(n)
    if lp:
        k = max(1, int(lp*SR/100))
        y = np.convolve(y, np.ones(k)/k, mode="same")*math.sqrt(k)
    if hp: y = y - np.convolve(y, np.ones(40)/40, mode="same")
    y = y/max(1e-9, np.max(np.abs(y)))
    return y*vol*env(n, 0.01, min(0.1, dur*0.3))

def mix_at(buf, sig, at):
    i = int(at*SR)
    if i >= len(buf): return buf
    end = min(len(buf), i+len(sig))
    buf[i:end] += sig[:end-i]
    return buf

def seq(notes, beat, kind="rich", vol=0.4, decay=None, gap=0.92):
    total = sum(b for _, b in notes)*beat
    buf = np.zeros(int(total*SR)+SR//4); t = 0.0
    for freq, beats in notes:
        if freq: mix_at(buf, tone(freq, beats*beat*gap, kind, vol, decay=decay), t)
        t += beats*beat
    return buf

NOTE = {n: 440*2**((i-9)/12) for i, n in enumerate(
    ["C4","C#4","D4","D#4","E4","F4","F#4","G4","G#4","A4","A#4","B4"])}
def nf(name):
    octv = int(name[-1]); base = NOTE[name[:-1]+"4"]
    return base*2**(octv-4)
def chord(names, dur, vol=0.16, kind="tri"):
    return sum(tone(nf(n), dur, kind, vol) for n in names)

def music_loop(progression, melody, bpm, bars_melody=None, bass_kind="tri", sparkle=True):
    beat = 60/bpm; bar = beat*4
    total = bar*len(progression)
    buf = np.zeros(int(total*SR))
    for i, (ch, root) in enumerate(progression):
        mix_at(buf, chord(ch, bar, 0.11), i*bar)
        for b in range(4):
            mix_at(buf, tone(nf(root), beat*0.9, bass_kind, 0.30, decay=beat*0.8), i*bar+b*beat)
        for b in range(8):  # soft hats / woodblock ticks
            mix_at(buf, noise(0.045, 0.10 if b % 2 else 0.05, lp=0.02, hp=True), i*bar+b*beat/2)
        mix_at(buf, tone(90, 0.16, "sine", 0.35, slide=48, decay=0.09), i*bar)
        mix_at(buf, tone(90, 0.16, "sine", 0.28, slide=48, decay=0.09), i*bar+2*beat)
    if melody:
        mel = seq([(nf(n) if n else None, b) for n, b in melody], beat, "rich", 0.30, decay=beat*1.6)
        reps = int(total/(len(mel)/SR))+1
        for r in range(reps): mix_at(buf, mel, r*len(mel)/SR)
    if sparkle:
        for i in range(len(progression)*2):
            mix_at(buf, tone(nf(RNG.choice(["C6","E6","G6","A6"])), 0.3, "sine", 0.05, decay=0.12), i*bar/2+beat*0.5)
    # seamless-ish loop crossfade
    fade = int(0.25*SR)
    buf[:fade] = buf[:fade]*np.linspace(0, 1, fade) + buf[-fade:]*np.linspace(1, 0, fade)
    return buf[:-fade]

def make_music():
    M = {}
    prog = [(["C4","E4","G4"], "C3"), (["A3","C4","E4"], "A2"), (["F3","A3","C4"], "F2"), (["G3","B3","D4"], "G2")]*4
    mel = [("E5",1),("G5",1),("A5",2),("G5",1),("E5",1),("D5",2),("E5",1),("G5",1),("C6",2),("B5",1),("A5",1),("G5",2),(None,2)]
    M["music_title"] = music_loop(prog, mel, 100)
    prog2 = [(["F3","A3","C4"], "F2"), (["D3","F3","A3"], "D3"), (["A#3","D4","F4"], "A#2"), (["C4","E4","G4"], "C3")]*4
    mel2 = [("A4",.5),("C5",.5),("F5",1),("E5",.5),("D5",.5),("C5",1),("D5",.5),("F5",.5),("A5",1.5),(None,.5),
            ("G5",.5),("F5",.5),("E5",1),("D5",2),(None,2)]
    M["music_id_center"] = music_loop(prog2, mel2, 105)
    prog3 = [(["D#4","G4","A#4"], "D#3"), (["C4","D#4","G4"], "C3"), (["G#3","C4","D#4"], "G#2"), (["A#3","D4","F4"], "A#2")]*4
    mel3 = [("G4",1.5),("A#4",.5),("D5",2),("C5",1.5),("A#4",.5),("G4",2),("F4",1),("G4",1),("A#4",2),(None,2)]
    M["music_passport"] = music_loop(prog3, mel3, 95)
    prog4 = [(["D3","F3","A3"], "D2"), (["D3","F3","A3"], "D2"), (["A#2","D3","F3"], "A#1"), (["A2","C#3","E3"], "A1")]*4
    mel4 = [("D4",.5),("D4",.5),("F4",.5),("D4",.5),("A4",1),("G4",.5),("F4",.5),("E4",.5),("F4",.5),("D4",2),(None,2)]
    M["music_boss"] = music_loop(prog4, mel4, 140, bass_kind="saw", sparkle=False)
    # victory fanfare ~10s
    buf = np.zeros(int(10*SR)); beat = 0.42
    fan = [("C5",1),("E5",1),("G5",1),("C6",2),("G5",1),("C6",3)]
    mix_at(buf, seq([(nf(n), b) for n, b in fan], beat, "rich", 0.42, decay=beat*2.2), 0)
    for i, ch in enumerate([["C4","E4","G4"],["C4","E4","G4"],["F3","A3","C4"],["C4","E4","G4"]]):
        mix_at(buf, chord(ch, beat*2, 0.20, "rich"), i*beat*2)
    for i in range(6):  # stamp rhythm
        mix_at(buf, tone(80, 0.2, "sine", 0.5, slide=42, decay=0.1), i*beat*1.5)
        mix_at(buf, noise(0.09, 0.25, lp=0.5), i*beat*1.5)
    mix_at(buf, seq([(nf(n), 1) for n in ["E6","G6","C7"]], 0.22, "sine", 0.16, decay=0.3), beat*9)
    M["music_victory"] = buf
    prog5 = [(["C4","E4","G4","B4"], "C3"), (["A3","C4","E4","G4"], "A2"),
             (["F3","A3","C4","E4"], "F2"), (["G3","B3","D4","F4"], "G2")]*3
    mel5 = [("E5",2),("D5",2),("C5",2),(None,2),("A4",2),("B4",2),("C5",4)]
    M["music_waiting"] = music_loop(prog5, mel5, 70, sparkle=False)
    prog6 = [(["G3","B3","D4"], "G2"), (["E3","G3","B3"], "E2"), (["C3","E3","G3"], "C3"), (["D3","F#3","A3"], "D3")]*4
    mel6 = [("B4",1),("D5",1),("G5",2),("F#5",1),("D5",1),("B4",2),("A4",1),("B4",1),("D5",4)]
    M["music_registry"] = music_loop(prog6, mel6, 80)
    return M

def filtered_noise(dur, lo=100, hi=1200, vol=0.5):
    n = int(dur*SR); y = NRNG.standard_normal(n)
    spec = np.fft.rfft(y); freqs = np.fft.rfftfreq(n, 1/SR)
    spec[(freqs < lo) | (freqs > hi)] = 0
    y = np.fft.irfft(spec, n)
    return y/max(1e-9, np.max(np.abs(y)))*vol

def make_ambience():
    A = {}
    dur = 30
    y = filtered_noise(dur, 180, 1100, 0.42)
    t = np.arange(len(y))/SR
    y *= 0.75 + 0.25*np.sin(2*math.pi*0.11*t) + 0.12*np.sin(2*math.pi*0.043*t+1)
    for _ in range(46):  # distant voice-like blips / coughs / shuffles
        at = RNG.uniform(0, dur-1)
        mix_at(y, tone(RNG.uniform(140, 320), RNG.uniform(0.12, 0.4), "tri", RNG.uniform(0.03, 0.09),
                       slide=RNG.uniform(120, 260)), at)
    for _ in range(10):
        mix_at(y, noise(0.3, 0.05, lp=0.6), RNG.uniform(0, dur-1))
    A["amb_hall_crowd"] = y
    y = filtered_noise(dur, 120, 700, 0.26)
    mix_at(y, tone(100, dur, "sine", 0.045), 0); mix_at(y, tone(50, dur, "sine", 0.05), 0)
    for _ in range(16):
        mix_at(y, tone(RNG.uniform(160, 300), 0.25, "tri", 0.035), RNG.uniform(0, dur-1))
    A["amb_hall_quiet"] = y
    y = filtered_noise(dur, 60, 900, 0.34)
    for _ in range(14):  # passing vehicles: noise swell + horn
        at = RNG.uniform(0, dur-4)
        swell = noise(3.2, 0.30, lp=0.35) * np.sin(np.linspace(0, math.pi, int(3.2*SR)))**2
        mix_at(y, swell, at)
        if RNG.random() < 0.6:
            mix_at(y, tone(RNG.choice([370, 440, 494]), 0.35, "square", 0.07), at+RNG.uniform(0.4, 2))
    for _ in range(20):
        mix_at(y, tone(RNG.uniform(900, 1600), 0.09, "sine", 0.025, slide=RNG.uniform(700, 1200)), RNG.uniform(0, dur-1))
    A["amb_street"] = y
    y = filtered_noise(dur, 400, 6500, 0.5)
    y *= 0.85 + 0.15*np.sin(2*math.pi*0.07*np.arange(len(y))/SR)
    for _ in range(60):
        mix_at(y, noise(0.05, RNG.uniform(0.04, 0.12), lp=0.03, hp=True), RNG.uniform(0, dur-1))
    A["amb_rain"] = y
    y = filtered_noise(dur, 300, 2400, 0.20)
    mix_at(y, tone(120, dur, "sine", 0.07), 0); mix_at(y, tone(240, dur, "sine", 0.03), 0)
    y *= 0.9 + 0.1*np.sin(2*math.pi*0.8*np.arange(len(y))/SR)  # fan wobble
    A["amb_fan_hum"] = y
    y = filtered_noise(dur, 40, 500, 0.30)
    for f, v in [(50, 0.22), (100, 0.16), (150, 0.09), (200, 0.05)]:
        mix_at(y, tone(f, dur, "saw", v), 0)
    A["amb_generator"] = y
    y = filtered_noise(20, 500, 4000, 0.16)  # courtyard birds
    for _ in range(36):
        at = RNG.uniform(0, 19)
        mix_at(y, tone(RNG.uniform(2200, 3400), 0.14, "sine", 0.06, slide=RNG.uniform(1600, 2600)), at)
    A["amb_courtyard"] = y
    return A

def make_sfx():
    S = {}
    for i in range(1, 4):
        buf = np.zeros(int(0.55*SR))
        mix_at(buf, tone(RNG.uniform(72, 88), 0.4, "sine", 0.85, slide=40, decay=0.11), 0)
        mix_at(buf, noise(0.1, 0.5, lp=0.45), 0)
        mix_at(buf, noise(0.16, 0.16, lp=0.08, hp=True), 0.015)
        S[f"sfx_stamp_0{i}"] = buf
    S["sfx_paper_slide"] = noise(0.55, 0.4, lp=0.06, hp=True) * np.linspace(0.2, 1, int(0.55*SR)) * np.exp(-np.arange(int(0.55*SR))/SR*3)
    buf = np.zeros(int(0.8*SR))
    for i in range(5): mix_at(buf, noise(0.16, 0.34, lp=0.06, hp=True), i*0.13)
    S["sfx_paper_shuffle"] = buf
    buf = np.zeros(int(1.2*SR))
    for i in range(9): mix_at(buf, noise(0.09, 0.22, lp=0.03, hp=True), i*0.12+RNG.uniform(0, 0.04))
    S["sfx_pen_scratch"] = buf
    buf = np.zeros(int(1.6*SR))
    t = 0.0
    while t < 1.4:
        mix_at(buf, noise(0.035, RNG.uniform(0.2, 0.4), lp=0.05, hp=True), t)
        t += RNG.uniform(0.07, 0.24)
    S["sfx_typing"] = buf
    buf = np.zeros(int(1.7*SR))
    for i in range(7):
        mix_at(buf, tone(620, 0.07, "square", 0.10), i*0.19)
        mix_at(buf, noise(0.08, 0.2, lp=0.2), i*0.19)
    mix_at(buf, noise(0.22, 0.4, lp=0.04, hp=True), 1.38)
    S["sfx_token_print"] = buf
    S["sfx_ticket_tear"] = noise(0.4, 0.55, lp=0.03, hp=True)
    buf = np.zeros(int(1.4*SR))
    mix_at(buf, tone(880, 0.7, "sine", 0.4, decay=0.28), 0)
    mix_at(buf, tone(659, 0.9, "sine", 0.4, decay=0.34), 0.32)
    S["sfx_bell_ding"] = buf
    buf = np.zeros(int(2.6*SR))
    mix_at(buf, noise(1.2, 0.22, lp=0.5), 0)
    mix_at(buf, tone(220, 1.2, "saw", 0.05, slide=330), 0)
    mix_at(buf, noise(0.7, 0.3, lp=0.06, hp=True), 1.5)
    mix_at(buf, tone(1175, 0.4, "sine", 0.25, decay=0.15), 2.25)
    S["sfx_copier"] = buf
    buf = np.zeros(int(0.8*SR))
    mix_at(buf, tone(1568, 0.16, "sine", 0.42), 0); mix_at(buf, tone(2093, 0.4, "sine", 0.42, decay=0.16), 0.18)
    S["sfx_scanner_beep"] = buf
    buf = np.zeros(int(0.5*SR))
    mix_at(buf, noise(0.05, 0.6, lp=0.03, hp=True), 0); mix_at(buf, noise(0.07, 0.5, lp=0.03, hp=True), 0.11)
    S["sfx_camera_shutter"] = buf
    buf = np.zeros(int(1.1*SR))
    for i in range(9): mix_at(buf, noise(0.07, 0.3, lp=0.25), i*0.1)
    mix_at(buf, tone(70, 0.4, "sine", 0.7, slide=38, decay=0.13), 0.92)
    S["sfx_shutter_down"] = buf
    buf = np.zeros(int(0.9*SR))
    mix_at(buf, noise(0.5, 0.18, lp=0.4), 0)
    mix_at(buf, tone(190, 0.12, "tri", 0.4, decay=0.05), 0.55)
    mix_at(buf, noise(0.06, 0.4, lp=0.1, hp=True), 0.55)
    S["sfx_door"] = buf
    S["sfx_click_ui"] = tone(740, 0.09, "tri", 0.4, decay=0.035)
    S["sfx_success"] = seq([(nf(n), 1) for n in ["C5", "E5", "G5", "C6"]], 0.13, "rich", 0.4, decay=0.22)
    S["sfx_fail"] = seq([(nf(n), 1) for n in ["A3", "F3", "D3"]], 0.24, "tri", 0.42, decay=0.3)
    buf = np.zeros(int(1.0*SR))
    for i, n in enumerate(["E6", "G6", "C7"]):
        mix_at(buf, tone(nf(n), 0.6, "sine", 0.34, decay=0.2), i*0.11)
    S["sfx_star"] = buf
    S["sfx_sigh"] = filtered_noise(0.9, 500, 2400, 0.4) * np.sin(np.linspace(0, math.pi, int(0.9*SR)))**1.5
    buf = np.zeros(int(0.8*SR))
    for at in (0, 0.34):
        mix_at(buf, filtered_noise(0.22, 300, 1800, 0.65) * np.exp(-np.arange(int(0.22*SR))/SR*14), at)
    S["sfx_cough"] = buf
    buf = filtered_noise(1.6, 160, 900, 0.5)
    for i in range(14):
        mix_at(buf, tone(RNG.uniform(150, 260), 0.5, "tri", 0.08, slide=RNG.uniform(110, 190)), RNG.uniform(0, 0.9))
    S["sfx_crowd_groan"] = buf
    buf = filtered_noise(1.8, 300, 2200, 0.42)
    for i in range(20):
        mix_at(buf, tone(RNG.uniform(320, 720), 0.35, "tri", 0.07, slide=RNG.uniform(420, 900)), RNG.uniform(0, 1.2))
    S["sfx_crowd_cheer"] = buf
    buf = np.zeros(int(2.2*SR))
    mix_at(buf, tone(100, 0.5, "sine", 0.4, slide=42), 0)
    mix_at(buf, noise(0.3, 0.25, lp=0.3), 0.05)
    for at in (0.7, 1.05, 1.4):
        mix_at(buf, noise(0.05, 0.3, lp=0.05, hp=True), at)
    S["sfx_power_cut"] = buf
    buf = np.zeros(int(4.5*SR))
    for at in (0.2, 1.1):  # two coughs then steady hum
        mix_at(buf, filtered_noise(0.55, 50, 600, 0.7), at)
        mix_at(buf, tone(46, 0.55, "saw", 0.3, slide=58), at)
    hum = sum(tone(f, 2.4, "saw", v) for f, v in [(50, 0.2), (100, 0.14), (150, 0.08)])
    mix_at(buf, hum * np.linspace(0, 1, len(hum)), 2.0)
    S["sfx_generator_start"] = buf
    buf = np.zeros(int(1.2*SR))
    mix_at(buf, tone(1047, 0.5, "sine", 0.4, decay=0.2), 0)
    mix_at(buf, tone(784, 0.7, "sine", 0.4, decay=0.26), 0.3)
    S["sfx_board_chime"] = buf
    buf = filtered_noise(3.2, 30, 420, 0.85) * np.exp(-np.arange(int(3.2*SR))/SR*1.1)
    mix_at(buf, noise(0.4, 0.5, lp=0.2), 0)
    S["sfx_thunder"] = buf
    buf = np.zeros(int(1.6*SR))
    for at, f in [(0, 520), (0.34, 460), (0.72, 540), (1.02, 440)]:
        mix_at(buf, tone(f, 0.26, "sine", 0.34, slide=f*0.82, decay=0.14), at)
    S["sfx_pigeon_coo"] = buf
    buf = np.zeros(int(1.1*SR))
    for i in range(7):
        mix_at(buf, noise(0.11, 0.42, lp=0.12, hp=True), i*0.13)
    S["sfx_pigeon_flap"] = buf
    for i, f in enumerate([370, 440, 494], 1):
        buf = np.zeros(int(0.85*SR))
        mix_at(buf, tone(f, 0.62, "square", 0.30), 0)
        mix_at(buf, tone(f*1.26, 0.62, "square", 0.16), 0)
        S[f"sfx_horn_0{i}"] = buf
    buf = np.zeros(int(1.5*SR))
    for i in range(4):
        mix_at(buf, noise(0.14, 0.34, lp=0.3), i*0.34)
        mix_at(buf, tone(120, 0.14, "sine", 0.3, slide=70, decay=0.06), i*0.34)
    S["sfx_footstep_tile"] = buf
    buf = np.zeros(int(1.0*SR))
    mix_at(buf, tone(196, 0.5, "saw", 0.3, slide=147, decay=0.3), 0)
    mix_at(buf, noise(0.5, 0.2, lp=0.2), 0)
    S["sfx_boss_roar"] = buf
    buf = np.zeros(int(0.7*SR))
    mix_at(buf, tone(140, 0.45, "sine", 0.8, slide=55, decay=0.13), 0)
    mix_at(buf, noise(0.18, 0.45, lp=0.3), 0)
    S["sfx_boss_hit"] = buf
    buf = seq([(nf(n), 1) for n in ["G4", "E4", "C4", "G3"]], 0.2, "tri", 0.4, decay=0.3)
    mix_at(buf, noise(0.7, 0.3, lp=0.06, hp=True), 0.75)
    S["sfx_boss_defeat"] = buf
    buf = np.zeros(int(1.3*SR))
    for i in range(6): mix_at(buf, noise(0.07, 0.3, lp=0.25), i*0.17)
    mix_at(buf, tone(1568, 0.35, "sine", 0.3, decay=0.14), 1.0)
    S["sfx_printer_run"] = buf
    buf = np.zeros(int(0.9*SR))
    mix_at(buf, noise(0.45, 0.3, lp=0.08, hp=True), 0)
    mix_at(buf, tone(880, 0.3, "sine", 0.3, decay=0.12), 0.5)
    S["sfx_umbrella_open"] = buf
    return S

def write_audio(sig, rel, bitrate="96k"):
    sig = np.asarray(sig, dtype=np.float64)
    peak = np.max(np.abs(sig)) if len(sig) else 0
    if peak > 0.92: sig = sig * (0.92/peak)
    pcm = (np.clip(sig, -1, 1) * 32767).astype("<i2")
    out = ASSETS / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    wav_path = out.with_suffix(".wav")
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    mp3_path = out.with_suffix(".mp3")
    try:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav_path),
                        "-codec:a", "libmp3lame", "-b:a", bitrate, str(mp3_path)],
                       check=True, timeout=120)
        wav_path.unlink()
        return mp3_path
    except Exception:
        return wav_path

# ---------------------------------------------------------------- main
def main():
    no_audio = "--no-audio" in sys.argv
    written = []
    def W(img, rel):
        written.append(save(img, rel)); print(" ", rel, img.size)

    print("city districts…")
    for dist in DISTRICTS:
        W(district_scene(dist), f"city/{dist}.png")
        W(district_mask(), f"city/{dist}_mask.png")
    print("interiors…")
    for name in INTERIORS:
        W(interior(name), f"interiors/{name}.png")
    print("characters…")
    W(character_sprite("munshi", 512, 640), "characters/guide/munshi.png")
    W(filey_sprite(512, 512), "characters/guide/filey.png")
    W(walk_sheet("munshi"), "characters/guide/char_munshi_walk_se.png")
    for cid in CHARACTERS:
        if cid == "munshi": continue
        W(character_sprite(cid), f"characters/npc/{cid}.png")
        W(walk_sheet(cid), f"characters/npc/char_{cid}_walk_se.png")
    print("bosses…")
    for boss in BOSSES:
        W(boss_sprite(boss), f"characters/bosses/{boss}.png")
    print("props…")
    for name, img in make_props().items():
        W(img, f"props/prop_{name}.png")
    print("brand / ui / icons / stamps / documents / quest cards…")
    for name, img in make_brand().items():
        W(img, f"brand/{name}.png")
    for name, img in make_ui().items():
        W(img, f"ui/{name}.png")
    icons = {}
    for name in ICONS:
        icons[name] = make_icon(name)
        W(icons[name], f"ui/icon_{name}.png")
    sheet = new(256*8, 256*4)
    for i, name in enumerate(ICONS):
        sheet.alpha_composite(icons[name], ((i % 8)*256, (i//8)*256))
    W(sheet, "ui/ui_icon_sheet.png")
    for name, img in make_stamps().items():
        W(img, f"ui/{name}.png")
    for name, img in make_documents().items():
        W(img, f"ui/{name}.png")
    for qid, title, col in QUEST_CARDS:
        W(quest_card(qid, title, col), f"ui/{qid}.png")

    audio_written = []
    if not no_audio:
        print("audio…")
        for name, sig in make_music().items():
            p = write_audio(sig, f"audio/music/{name}", "128k"); audio_written.append(p)
            print(" ", p.relative_to(ASSETS), f"{len(sig)/SR:.1f}s")
        for name, sig in make_ambience().items():
            p = write_audio(sig, f"audio/ambience/{name}", "96k"); audio_written.append(p)
            print(" ", p.relative_to(ASSETS), f"{len(sig)/SR:.1f}s")
        for name, sig in make_sfx().items():
            p = write_audio(sig, f"audio/sfx/{name}", "96k"); audio_written.append(p)
            print(" ", p.relative_to(ASSETS), f"{len(sig)/SR:.2f}s")

    write_assets_md(written, audio_written)
    total = sum(p.stat().st_size for p in written + audio_written)
    print(f"\nDone: {len(written)} images + {len(audio_written)} audio files, "
          f"{total/1024/1024:.1f} MB total.")

def write_assets_md(images, audio):
    lines = [
        "# Dafter Quest — procedural asset pack",
        "",
        "Every file below was generated by `tools/generate_assets.py` (Python + Pillow + numpy;",
        "ffmpeg encodes the MP3s when available, otherwise `.wav` files are left instead).",
        "The game works fully offline with this pack — no external requests.",
        "",
        "## Regenerate",
        "",
        "```bash",
        "pip install pillow numpy   # ffmpeg optional, for MP3 encoding",
        "python3 tools/generate_assets.py            # everything",
        "python3 tools/generate_assets.py --no-audio # images only",
        "```",
        "",
        "Generation is deterministic (fixed seed), so re-running reproduces the same files.",
        "",
        "## Replacing with AI key art",
        "",
        "These procedural images are drop-in placeholders in the plan's palette and naming.",
        "To upgrade any asset, generate AI art with the prompts in Part C of the design plan",
        "(STYLE BLOCK + ISO RULES prepended; master city painting first as style reference),",
        "export at the same filename (PNG or WebP — update the path in `data/manifest.json`",
        "if the extension changes), and keep transparent backgrounds for characters, bosses,",
        "props, stamps and icons. Walk sheets are 8 frames of 192x256 in one row; keep that",
        "layout (or mirror `*_walk_se` horizontally for the SW direction). All documents are",
        "fictional (Republic of Dafter) and SAMPLE-marked — keep it that way with AI art too:",
        "no real emblems, seals, logos or number layouts.",
        "",
        "Audio is synthesized (chord/melody loops, filtered-noise ambience, physical SFX).",
        "Replace any file with a recorded/generated MP3 of the same name; music and ambience",
        "are designed to loop.",
        "",
        "## Files",
        "",
    ]
    groups = {}
    for p in images + audio:
        rel = str(p.relative_to(ASSETS))
        groups.setdefault(str(Path(rel).parent), []).append((rel, p.stat().st_size))
    for group in sorted(groups):
        lines.append(f"### assets/{group}/  ({len(groups[group])} files)")
        lines.append("")
        for rel, size in sorted(groups[group]):
            lines.append(f"- `{rel}` — {size/1024:.0f} KB")
        lines.append("")
    total = sum(s for g in groups.values() for _, s in g)
    lines.append(f"**Total: {sum(len(g) for g in groups.values())} files, {total/1024/1024:.1f} MB.**")
    (ASSETS / "ASSETS.md").write_text("\n".join(lines) + "\n")

if __name__ == "__main__":
    main()
