"""Give one character thick eyebrows on every expression (sticky_notes, 7 Dec 2026: "give him thick eyebrows").

    py -3.12 tools/thick_brows.py capboy

Writes assets/generated/faces_<avatar>/<expr>.png (all 96 expression faces incl. mouth frames) and replaces
assets/avatars_classic/<avatar>/face.png (backup face_orig.png). The renderer uses faces_<avatar> when it exists.
Brows already drawn in a face (thin lines above the eyes) are thickened; faces with none get bold flat brows.
"""
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INK = (24, 24, 26, 255)


def thicken(im):
    """RGBA face (any size) -> same face with thick brows."""
    W = im.width
    k = W / 1024.0
    a = np.array(im)
    dark = (a[:, :, 3] > 128) & (a[:, :, :3].max(axis=2) < 90)
    lab, n = ndimage.label(dark)
    comps = ndimage.find_objects(lab)
    # eyes: the big components in the eye band; brows: thin, wide components above the eyes
    eyes = [s for s in comps if s and (s[0].stop - s[0].start) > 50 * k and (s[1].stop - s[1].start) > 90 * k
            and 300 * k < (s[0].start + s[0].stop) / 2 < 650 * k]
    eye_top = min((s[0].start for s in eyes), default=int(430 * k))
    brows = [i + 1 for i, s in enumerate(comps) if s and s[0].stop <= eye_top - 8 * k
             and (s[1].stop - s[1].start) > 60 * k and (s[0].stop - s[0].start) < 90 * k]
    out = im.copy()
    if brows:
        m = Image.fromarray((np.isin(lab, brows) * 255).astype(np.uint8))
        size = int(25 * k) | 1
        m = m.filter(ImageFilter.MaxFilter(size)).filter(ImageFilter.MaxFilter(size))   # ~4x thicker, round ends
        ink = Image.new("RGBA", im.size, INK)
        out.paste(ink, (0, 0), m)
    else:
        d = ImageDraw.Draw(out)
        boxes = sorted(eyes, key=lambda s: s[1].start)[:2] or [
            (slice(int(430 * k), 0), slice(int(195 * k), int(470 * k))), (slice(int(430 * k), 0), slice(int(555 * k), int(830 * k)))]
        for s in boxes:
            x0, x1 = s[1].start, s[1].stop
            w = x1 - x0
            y1 = eye_top - int(26 * k)
            y0 = y1 - int(40 * k)
            d.rounded_rectangle((x0 + w * 0.04, y0, x1 - w * 0.04, y1), radius=int(18 * k), fill=INK)
    return out


def main(avatar):
    src = os.path.join(ROOT, "assets", "generated", "faces")
    dst = os.path.join(ROOT, "assets", "generated", "faces_" + avatar)
    os.makedirs(dst, exist_ok=True)
    for f in sorted(os.listdir(src)):
        if f.endswith(".png"):
            thicken(Image.open(os.path.join(src, f)).convert("RGBA")).save(os.path.join(dst, f))
    own = os.path.join(ROOT, "assets", "avatars_classic", avatar, "face.png")
    orig = os.path.join(ROOT, "assets", "avatars_classic", avatar, "face_orig.png")
    if os.path.exists(own):
        if not os.path.exists(orig):
            shutil.copy(own, orig)
        thicken(Image.open(orig).convert("RGBA")).save(own)
    print("ok", dst)


if __name__ == "__main__":
    main(sys.argv[1])
