"""Download real Roblox face images by asset id (sticky_notes, 8 Dec 2026: the user's chosen faces).

    py -3.12 tools/get_faces.py

Each id may be the image itself or a Face/Decal item that points to one: both are followed. Saves
assets/generated/faces_roblox/raw/<id>.png and prints what each one is.
"""
import io
import os
import re
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "rbx"))
import fetch as F  # noqa: E402

IDS = [6443732008, 10150887492, 6375863850, 7802852009, 6443708737, 6443709163, 6443709454, 6553092869,
       6553092811, 6443708849, 10685555064, 10151062442, 7802852757, 6557922777, 6375861659, 6443709596,
       10150909824, 6443746699, 6375863539, 93490526233476,
       6443747109, 118871014422268, 17305929634, 118808229283867, 78056758297724, 137259549474101, 7802853361,
       6443758038, 346556360, 316543791, 98789916228983, 78325032479055, 83468249646042, 7802853058]
OUT = os.path.join(ROOT, "assets", "generated", "faces_roblox", "raw")


def image_of(aid, depth=0):
    data = F.fetch(aid)
    k = F.kind(data)
    if k in ("png", "jpg"):
        return Image.open(io.BytesIO(data)).convert("RGBA")
    if k == "model" and depth < 2:
        txt = data.decode("utf8", "replace")
        m = re.search(r'<(?:Content|url) name="Texture">\s*(?:<url>)?([^<]+)', txt)
        if m and F.asset_id(m.group(1)):
            return image_of(F.asset_id(m.group(1)), depth + 1)
    raise RuntimeError("%d: not an image (%s)" % (aid, k))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for aid in IDS:
        try:
            im = image_of(aid)
            im.save(os.path.join(OUT, "%d.png" % aid))
            print("ok", aid, im.size)
        except Exception as e:
            print("FAIL", aid, str(e)[:160])
