#!/usr/bin/env python3
"""Classic Roblox-style faces: simple black oval eyes, thin brows, small mouth.
1024x1024 transparent PNG, same names + _m1/_m2/_m3 mouth variants as engine expects."""
import math, os
from PIL import Image, ImageDraw

OUT = "/tmp/faces_classic_new"
os.makedirs(OUT, exist_ok=True)
INK = (15, 15, 15, 255)
TEAR = (90, 170, 235, 255)
BLUSH = (245, 150, 150, 160)
S = 1024
EL, ER, EY = 385, 639, 430   # eye centres
MX, MY = 512, 705            # mouth centre

def arc(d, cx, cy, w, h, a0, a1, width=20):
    d.arc([cx-w/2, cy-h/2, cx+w/2, cy+h/2], a0, a1, fill=INK, width=width)

def eyes(d, kind="oval", dy=0, dx=0):
    for cx in (EL+dx, ER-dx):
        cy = EY+dy
        if kind == "oval":
            d.ellipse([cx-34, cy-56, cx+34, cy+56], fill=INK)
        elif kind == "wide":
            d.ellipse([cx-40, cy-66, cx+40, cy+66], fill=INK)
        elif kind == "dot":
            d.ellipse([cx-26, cy-40, cx+26, cy+40], fill=INK)
        elif kind == "happy":      # ^ ^
            arc(d, cx, cy+18, 110, 100, 200, 340, 22)
        elif kind == "closed":     # gentle curve down
            arc(d, cx, cy-28, 110, 90, 25, 155, 20)
        elif kind == "flat":       # - -
            d.line([cx-48, cy, cx+48, cy], fill=INK, width=20)
        elif kind == "half":       # half-lidded oval
            d.pieslice([cx-36, cy-58, cx+36, cy+58], 0, 180, fill=INK)
            d.line([cx-44, cy, cx+44, cy], fill=INK, width=16)
        elif kind == "x":
            d.line([cx-40, cy-48, cx+40, cy+48], fill=INK, width=20)
            d.line([cx-40, cy+48, cx+40, cy-48], fill=INK, width=20)
        elif kind == "spiral":
            pts = []
            for t in range(0, 720, 8):
                r = 4 + t*0.075
                pts.append((cx + r*math.cos(math.radians(t)), cy + r*math.sin(math.radians(t))))
            d.line(pts, fill=INK, width=14)
        elif kind == "heart":
            d.ellipse([cx-42, cy-42, cx-2, cy+2], fill=(225, 60, 80, 255))
            d.ellipse([cx+2, cy-42, cx+42, cy+2], fill=(225, 60, 80, 255))
            d.polygon([(cx-40, cy-14), (cx+40, cy-14), (cx, cy+52)], fill=(225, 60, 80, 255))
        elif kind == "side":       # looking sideways: ovals shifted
            d.ellipse([cx-30+34, cy-52, cx+30+34, cy+52], fill=INK)

def brows(d, kind=None):
    if not kind:
        return
    y = EY - 118
    if kind == "angry":            # inner ends down
        d.line([EL-58, y-26, EL+52, y+30], fill=INK, width=17)
        d.line([ER+58, y-26, ER-52, y+30], fill=INK, width=17)
    elif kind == "sad":            # inner ends up
        d.line([EL-56, y+24, EL+50, y-30], fill=INK, width=16)
        d.line([ER+56, y+24, ER-50, y-30], fill=INK, width=16)
    elif kind == "raised":
        arc(d, EL, y+26, 120, 70, 205, 335, 15)
        arc(d, ER, y+26, 120, 70, 205, 335, 15)
    elif kind == "one_up":
        arc(d, EL, y+16, 120, 70, 205, 335, 15)
        d.line([ER-54, y+16, ER+54, y+16], fill=INK, width=15)
    elif kind == "flat":
        d.line([EL-54, y, EL+54, y], fill=INK, width=15)
        d.line([ER-54, y, ER+54, y], fill=INK, width=15)

def mouth(d, kind, cx=MX, cy=MY):
    if kind == "smile":
        arc(d, cx, cy-42, 190, 150, 25, 155, 21)
    elif kind == "bigsmile":
        arc(d, cx, cy-55, 240, 190, 20, 160, 23)
    elif kind == "grin":           # open grin with teeth line
        d.pieslice([cx-105, cy-78, cx+105, cy+78], 0, 180, fill=INK)
        d.rectangle([cx-105, cy-6, cx+105, cy+16], fill=(255, 255, 255, 255))
        d.line([cx-105, cy+16, cx+105, cy+16], fill=INK, width=8)
    elif kind == "smirk":
        arc(d, cx+18, cy-30, 170, 120, 35, 140, 20)
    elif kind == "flat":
        d.line([cx-62, cy, cx+62, cy], fill=INK, width=19)
    elif kind == "frown":
        arc(d, cx, cy+58, 180, 140, 205, 335, 21)
    elif kind == "o":              # shocked O (outline)
        d.ellipse([cx-46, cy-66, cx+46, cy+66], outline=INK, width=21)
    elif kind == "open":           # small open
        d.ellipse([cx-42, cy-52, cx+42, cy+52], fill=INK)
    elif kind == "scream":
        d.ellipse([cx-68, cy-96, cx+68, cy+96], fill=INK)
        d.ellipse([cx-40, cy+18, cx+40, cy+88], fill=(190, 70, 85, 255))
    elif kind == "wavy":           # worried ~~
        pts = [(cx-84+i*6, cy + 16*math.sin(i*0.55)) for i in range(29)]
        d.line(pts, fill=INK, width=18)
    elif kind == "grit":           # teeth grit
        d.rounded_rectangle([cx-92, cy-36, cx+92, cy+36], 18, outline=INK, width=18)
        for x in range(cx-46, cx+60, 46):
            d.line([x, cy-34, x, cy+34], fill=INK, width=10)
        d.line([cx-90, cy, cx+90, cy], fill=INK, width=10)
    elif kind == "tongue":
        arc(d, cx, cy-42, 190, 150, 25, 155, 21)
        d.pieslice([cx-38, cy+6, cx+38, cy+82], 0, 180, fill=(240, 120, 140, 255))
    elif kind == "small_o":
        d.ellipse([cx-30, cy-38, cx+30, cy+38], outline=INK, width=18)
    # talk variants
    elif kind == "m1":
        d.ellipse([cx-46, cy-40, cx+46, cy+44], fill=INK)
    elif kind == "m2":
        d.ellipse([cx-62, cy-66, cx+62, cy+72], fill=INK)
        d.rectangle([cx-52, cy-62, cx+52, cy-34], fill=(255, 255, 255, 255))
    elif kind == "m3":
        d.ellipse([cx-36, cy-48, cx+36, cy+48], outline=INK, width=20)

def tears(d, big=False):
    for cx in (EL, ER):
        if big:
            d.polygon([(cx-26, EY+70), (cx+26, EY+70), (cx+16, EY+210), (cx-16, EY+210)], fill=TEAR)
        else:
            d.ellipse([cx-20, EY+78, cx+20, EY+150], fill=TEAR)
            d.polygon([(cx-20, EY+96), (cx+20, EY+96), (cx, EY+52)], fill=TEAR)

def blush(d):
    for cx in (EL-118, ER+118):
        d.ellipse([cx-58, EY+92, cx+58, EY+142], fill=BLUSH)

# name: (eye kind, brow kind, mouth kind, extras)
FACES = {
    "neutral":  ("oval", None, "smile", []),
    "happy":    ("oval", None, "bigsmile", []),
    "joy":      ("happy", None, "bigsmile", []),
    "grin":     ("oval", None, "grin", []),
    "smug":     ("half", "one_up", "smirk", []),
    "sus":      ("side", "one_up", "flat", []),
    "shock":    ("wide", "raised", "o", []),
    "scream":   ("wide", "raised", "scream", []),
    "terror":   ("wide", "sad", "scream", []),
    "angry":    ("oval", "angry", "frown", []),
    "furious":  ("oval", "angry", "grit", []),
    "evil":     ("half", "angry", "grin", []),
    "sad":      ("oval", "sad", "frown", []),
    "worried":  ("oval", "sad", "wavy", []),
    "cry":      ("closed", "sad", "frown", ["tear"]),
    "sob":      ("closed", "sad", "open", ["bigtear"]),
    "teary":    ("oval", "sad", "small_o", ["tear"]),
    "pain":     ("x", "angry", "grit", []),
    "dizzy":    ("spiral", None, "wavy", []),
    "sleep":    ("closed", None, "small_o", []),
    "love":     ("heart", None, "bigsmile", ["blush"]),
    "blushing": ("oval", "raised", "smile", ["blush"]),
    "talk":     ("oval", None, "open", []),
    "blank":    ("dot", None, "flat", []),
}

def draw_face(name, mouth_override=None):
    eye, brow, mth, extras = FACES[name]
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if "blush" in extras:
        blush(d)
    eyes(d, eye)
    brows(d, brow)
    if "tear" in extras:
        tears(d)
    if "bigtear" in extras:
        tears(d, big=True)
    mouth(d, mouth_override or mth)
    return im

n = 0
for name in FACES:
    draw_face(name).save(os.path.join(OUT, name + ".png")); n += 1
    for v in ("m1", "m2", "m3"):
        draw_face(name, v).save(os.path.join(OUT, f"{name}_{v}.png")); n += 1
print("wrote", n, "faces to", OUT)

# contact sheet on yellow head colour
names = list(FACES)
cols, rows, cell = 6, 4, 220
sheet = Image.new("RGB", (cols*cell, rows*(cell+34)), (245, 205, 48))
d = ImageDraw.Draw(sheet)
for i, name in enumerate(names):
    im = Image.open(os.path.join(OUT, name + ".png")).resize((cell, cell))
    x, y = (i % cols)*cell, (i // cols)*(cell+34)
    sheet.paste(im, (x, y), im)
    d.text((x+10, y+cell+8), name, fill=(20, 20, 20))
sheet.save("/home/hatch/workspace/blender-short/rostos-classicos.jpg", quality=92)
print("sheet ok")
