"""Talking mouths for every face (2026-12-05): <face>_m1 (small open), _m2 (wide open "ah"), _m3 (round "oo").

The face PNGs (assets/generated/faces, 1024x1024, transparent) keep their eyes, brows, blush and tears; only the mouth
is erased and redrawn in the same cartoon style (black outline, dark mouth, pink tongue). plan_story's lip sync swaps
between the face and these while the speaker's words are spoken.  usage: py -3.12 bounce/tools/mouth_faces.py
"""
import glob
import os

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
FACES = os.path.join(HERE, "..", "..", "assets", "generated", "faces")
BOX = (290, 630, 734, 930)                 # where mouths live (x0, y0, x1, y1)
INK, DARK, TONGUE, TEETH = (17, 17, 17, 255), (74, 15, 26, 255), (232, 96, 122, 255), (250, 250, 250, 255)
SHAPES = {"m1": (150, 92, False), "m2": (196, 140, True), "m3": (108, 120, False)}   # w, h, show teeth


def mouthless(im):
    a = np.array(im.convert("RGBA")).astype(int)
    x0, y0, x1, y1 = BOX
    reg = a[y0:y1, x0:x1]
    r, g, b, al = reg[..., 0], reg[..., 1], reg[..., 2], reg[..., 3]
    blush = (r > 200) & (g > 122) & (g < 190) & (b > 90) & (b < 190) & (r - g > 45)
    tear = (b > 180) & (r < 150)
    kill = (al > 10) & ~blush & ~tear
    ys, xs = np.nonzero(kill)
    centre = (x0 + int(xs.mean()), y0 + int(ys.mean())) if len(xs) > 30 else (512, 740)
    reg[kill, 3] = 0
    a[y0:y1, x0:x1] = reg
    return Image.fromarray(a.astype(np.uint8), "RGBA"), centre


def draw(im, centre, shape):
    w, h, teeth = SHAPES[shape]
    cx, cy = centre
    cy = max(700, min(780, cy))
    d = ImageDraw.Draw(im)
    box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    d.ellipse(box, fill=INK)
    inner = (box[0] + 16, box[1] + 16, box[2] - 16, box[3] - 16)
    d.ellipse(inner, fill=DARK)
    tw, th = (inner[2] - inner[0]) * 0.62, (inner[3] - inner[1]) * 0.45
    d.ellipse((cx - tw / 2, inner[3] - th, cx + tw / 2, inner[3] + th * 0.25), fill=TONGUE)
    if teeth:
        d.rectangle((inner[0] + 26, inner[1] + 2, inner[2] - 26, inner[1] + 24), fill=TEETH)
    # re-clip the tongue to the mouth
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).ellipse(inner, fill=255)
    return im, mask


def build():
    n = 0
    for p in sorted(glob.glob(os.path.join(FACES, "*.png"))):
        name = os.path.splitext(os.path.basename(p))[0]
        if "_m" in name[-3:]:
            continue
        base, centre = mouthless(Image.open(p))
        for shape in SHAPES:
            im = base.copy()
            layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
            layer, mask = draw(layer, centre, shape)
            # tongue may poke past the dark inside: keep only the outline ellipse area
            w, h, _ = SHAPES[shape]
            outer = Image.new("L", im.size, 0)
            cx, cy = centre[0], max(700, min(780, centre[1]))
            ImageDraw.Draw(outer).ellipse((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), fill=255)
            layer.putalpha(Image.fromarray(np.minimum(np.array(layer.split()[3]), np.array(outer))))
            im.alpha_composite(layer)
            im.save(os.path.join(FACES, "%s_%s.png" % (name, shape)))
            n += 1
    print("wrote", n, "mouth faces")


if __name__ == "__main__":
    build()
