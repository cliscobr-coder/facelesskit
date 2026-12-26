"""Paint classic Roblox shirt/pants templates (585x559) for the frog_pond video's outfits.

    py -3.12 assets/outfits/paint_outfits.py      -> assets/outfits/<name>_shirt.png / <name>_pants.png

Template layout (measured on a real template):
  torso  up (231,8,128,64)  L (165,74,64,128)  front (231,74,128,128)  R (361,74,64,128)  back (427,74,128,128)
         down (231,204,128,64)
  arm A  faces x = 19, 85, 151, 217 at y 355 (64x128); up (217,289,64,64); down (217,485,64,64)
  arm B  faces x = 308, 374, 440, 506 at y 355; up (308,289); down (308,485)
"""
import os
import random

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 585, 559
TORSO = dict(up=(231, 8, 128, 64), L=(165, 74, 64, 128), front=(231, 74, 128, 128), R=(361, 74, 64, 128),
             back=(427, 74, 128, 128), down=(231, 204, 128, 64))
ARM_A = [(x, 355, 64, 128) for x in (19, 85, 151, 217)]
ARM_B = [(x, 355, 64, 128) for x in (308, 374, 440, 506)]
ARM_UP = [(217, 289, 64, 64), (308, 289, 64, 64)]
ARM_DOWN = [(217, 485, 64, 64), (308, 485, 64, 64)]
ARMS = ARM_A + ARM_B


def new():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def fill(d, box, col):
    x, y, w, h = box
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=col)


def shade(d, box, col, k=0.82, band=10):
    """Soft darker band at the bottom of a face (reads as cloth folds at small size)."""
    x, y, w, h = box
    c = tuple(int(v * k) for v in col[:3]) + (255,)
    d.rectangle([x, y + h - band, x + w - 1, y + h - 1], fill=c)


def torso_all(d, col):
    for b in TORSO.values():
        fill(d, b, col)


def arms_all(d, col, top=None, top_h=0):
    for b in ARMS:
        fill(d, b, col)
        if top:
            fill(d, (b[0], b[1], b[2], top_h), top)
    for b in ARM_UP:
        fill(d, b, top or col)
    for b in ARM_DOWN:
        fill(d, b, col)


def cuffs(d, col, h=12, y_from_bottom=0):
    for b in ARMS:
        x, y, w, hh = b
        d.rectangle([x, y + hh - h - y_from_bottom, x + w - 1, y + hh - 1 - y_from_bottom], fill=col)


def legs_all(d, col):
    arms_all(d, col)


def save(img, name):
    img.save(os.path.join(HERE, name + ".png"))


GOLD, GOLD_DK = (246, 196, 62, 255), (196, 142, 30, 255)
WHITE = (250, 248, 244, 255)


# ------------------------------------------------------------------ princess: pink gown, gold trim
def princess():
    pink, pink_dk, pink_lt = (247, 140, 190, 255), (219, 92, 150, 255), (255, 196, 222, 255)
    s = new(); d = ImageDraw.Draw(s)
    torso_all(d, pink)
    fx, fy, fw, fh = TORSO["front"]
    # sweetheart neckline in skin-coloured transparency is not possible: use a white lace yoke
    d.rectangle([fx, fy, fx + fw - 1, fy + 22], fill=pink_lt)
    d.polygon([(fx + 18, fy + 22), (fx + 64, fy + 44), (fx + 110, fy + 22)], fill=pink_lt)
    d.line([(fx + 18, fy + 22), (fx + 64, fy + 44), (fx + 110, fy + 22)], fill=GOLD, width=4)
    # gold necklace + gem
    d.ellipse([fx + 56, fy + 46, fx + 72, fy + 62], fill=(120, 200, 255, 255), outline=GOLD, width=3)
    # bodice lacing
    for i in range(4):
        yy = fy + 70 + i * 12
        d.line([(fx + 52, yy), (fx + 76, yy + 8)], fill=GOLD_DK, width=3)
        d.line([(fx + 76, yy), (fx + 52, yy + 8)], fill=GOLD_DK, width=3)
    # waist belt
    for k in ("front", "L", "R", "back"):
        x, y, w, h = TORSO[k]
        d.rectangle([x, y + h - 18, x + w - 1, y + h - 8], fill=GOLD)
        d.rectangle([x, y + h - 8, x + w - 1, y + h - 1], fill=pink_dk)
    # puff sleeves: light pink top third, pink below, gold cuffs
    arms_all(d, pink, top=pink_lt, top_h=44)
    for b in ARMS:
        x, y, w, h = b
        d.rectangle([x, y + 44, x + w - 1, y + 48], fill=GOLD)
    cuffs(d, GOLD, h=8)
    save(s, "princess_shirt")
    # skirt on the legs: pink, gold hem, little gold stars
    p = new(); d = ImageDraw.Draw(p)
    torso_all(d, pink_dk)
    legs_all(d, pink)
    rnd = random.Random(3)
    for b in ARMS:
        x, y, w, h = b
        for i in range(0, h - 30, 22):
            d.rectangle([x, y + i, x + w - 1, y + i + 10], fill=pink if (i // 22) % 2 else (240, 128, 180, 255))
        d.rectangle([x, y + h - 26, x + w - 1, y + h - 16], fill=GOLD)
        d.rectangle([x, y + h - 16, x + w - 1, y + h - 1], fill=pink_lt)
        for _ in range(3):
            sx, sy = x + rnd.randint(8, w - 8), y + rnd.randint(10, h - 40)
            d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=pink_lt)
    save(p, "princess_pants")


# ------------------------------------------------------------------ princes: tunic, sash, gold buttons, epaulettes
def prince(name, tunic, sash, trousers=WHITE, boots=(30, 26, 30, 255)):
    tdk = tuple(int(v * 0.8) for v in tunic[:3]) + (255,)
    s = new(); d = ImageDraw.Draw(s)
    torso_all(d, tunic)
    fx, fy, fw, fh = TORSO["front"]
    d.rectangle([fx + 50, fy, fx + 78, fy + 14], fill=WHITE)               # collar
    d.polygon([(fx + 50, fy + 14), (fx + 64, fy + 30), (fx + 78, fy + 14)], fill=WHITE)
    d.line([(fx + 64, fy + 30), (fx + 64, fy + fh)], fill=tdk, width=3)    # front seam
    for i in range(5):                                                      # buttons
        yy = fy + 38 + i * 16
        d.ellipse([fx + 70, yy, fx + 80, yy + 10], fill=GOLD, outline=GOLD_DK)
        d.ellipse([fx + 48, yy, fx + 58, yy + 10], fill=GOLD, outline=GOLD_DK)
    d.polygon([(fx, fy + 10), (fx + 20, fy), (fx + fw, fy + fh - 34), (fx + fw, fy + fh - 10),
               (fx + fw - 18, fy + fh - 6), (fx, fy + 30)], fill=sash)     # diagonal sash
    d.ellipse([fx + 84, fy + 70, fx + 104, fy + 90], fill=GOLD, outline=GOLD_DK, width=2)   # medal
    for k in ("front", "L", "R", "back"):                                   # belt
        x, y, w, h = TORSO[k]
        d.rectangle([x, y + h - 16, x + w - 1, y + h - 6], fill=(40, 30, 30, 255))
    d.rectangle([fx + 56, fy + fh - 17, fx + 72, fy + fh - 5], fill=GOLD)
    arms_all(d, tunic)
    for b in ARM_UP:                                                        # gold epaulettes
        fill(d, b, GOLD)
    for b in ARMS:
        x, y, w, h = b
        d.rectangle([x, y, x + w - 1, y + 14], fill=GOLD)
        for j in range(0, w, 8):
            d.line([(x + j + 4, y + 14), (x + j + 4, y + 22)], fill=GOLD, width=3)
    cuffs(d, WHITE, h=18)                                                   # white gloves
    cuffs(d, GOLD, h=4, y_from_bottom=18)
    save(s, name + "_shirt")
    p = new(); d = ImageDraw.Draw(p)
    torso_all(d, trousers)
    legs_all(d, trousers)
    for b in ARMS:
        x, y, w, h = b
        d.rectangle([x, y + h - 46, x + w - 1, y + h - 1], fill=boots)
        d.rectangle([x, y + h - 50, x + w - 1, y + h - 44], fill=GOLD)
    for b in ARM_A[1:2] + ARM_B[1:2]:                                       # side stripe
        x, y, w, h = b
        d.rectangle([x + w // 2 - 3, y, x + w // 2 + 3, y + h - 52], fill=sash)
    save(p, name + "_pants")


# ------------------------------------------------------------------ knight: plate armour
def knight():
    steel, steel_dk, steel_lt = (176, 184, 196, 255), (110, 118, 132, 255), (226, 232, 240, 255)
    s = new(); d = ImageDraw.Draw(s)
    torso_all(d, steel)
    fx, fy, fw, fh = TORSO["front"]
    d.rectangle([fx + 10, fy + 6, fx + fw - 11, fy + 70], fill=steel_lt)   # breastplate
    d.line([(fx + 64, fy + 6), (fx + 64, fy + 70)], fill=steel_dk, width=3)
    for i in range(3):                                                      # tassets
        yy = fy + 78 + i * 16
        d.rectangle([fx + 4, yy, fx + fw - 5, yy + 12], fill=steel if i % 2 else steel_lt, outline=steel_dk)
    d.polygon([(fx + 46, fy + 20), (fx + 82, fy + 20), (fx + 82, fy + 44), (fx + 64, fy + 60), (fx + 46, fy + 44)],
              fill=(200, 40, 50, 255), outline=GOLD, width=3)               # red crest shield
    d.line([(fx + 64, fy + 24), (fx + 64, fy + 54)], fill=GOLD, width=3)
    for (rx, ry) in ((fx + 16, fy + 12), (fx + 110, fy + 12), (fx + 16, fy + 62), (fx + 110, fy + 62)):
        d.ellipse([rx - 3, ry - 3, rx + 3, ry + 3], fill=steel_dk)
    arms_all(d, steel)
    for b in ARMS:
        x, y, w, h = b
        for i in range(0, h, 20):
            d.line([(x, y + i), (x + w - 1, y + i)], fill=steel_dk, width=2)
        d.rectangle([x, y + 52, x + w - 1, y + 70], fill=steel_lt, outline=steel_dk)   # elbow cop
    for b in ARM_UP:
        fill(d, b, steel_lt)
    save(s, "knight_shirt")
    p = new(); d = ImageDraw.Draw(p)
    torso_all(d, steel)
    legs_all(d, steel)
    for b in ARMS:
        x, y, w, h = b
        for i in range(0, h, 22):
            d.line([(x, y + i), (x + w - 1, y + i)], fill=steel_dk, width=2)
        d.rectangle([x, y + 44, x + w - 1, y + 62], fill=steel_lt, outline=steel_dk)   # knee cop
        d.rectangle([x, y + h - 20, x + w - 1, y + h - 1], fill=steel_dk)
    save(p, "knight_pants")


# ------------------------------------------------------------------ pop star: sequin jacket
def popstar():
    purple, purple_dk, black = (150, 70, 230, 255), (100, 40, 170, 255), (24, 22, 30, 255)
    rnd = random.Random(7)
    s = new(); d = ImageDraw.Draw(s)
    torso_all(d, purple)
    fx, fy, fw, fh = TORSO["front"]
    d.rectangle([fx + 44, fy, fx + 84, fy + fh - 1], fill=black)            # open jacket, black tee
    d.polygon([(fx + 44, fy), (fx + 64, fy + 40), (fx + 84, fy)], fill=WHITE)
    d.text((fx + 51, fy + 62), "*", fill=GOLD)
    arms_all(d, purple)
    for b in list(TORSO.values()) + ARMS + ARM_UP:                          # sequins
        x, y, w, h = b
        for _ in range(w * h // 160):
            sx, sy = x + rnd.randint(2, w - 3), y + rnd.randint(2, h - 3)
            if fx + 44 <= sx <= fx + 84 and fy <= sy <= fy + fh:
                continue
            c = rnd.choice([(255, 255, 255, 255), (230, 200, 255, 255), purple_dk, GOLD])
            d.ellipse([sx - 1, sy - 1, sx + 2, sy + 2], fill=c)
    cuffs(d, black, h=10)
    save(s, "popstar_shirt")
    p = new(); d = ImageDraw.Draw(p)
    torso_all(d, black)
    legs_all(d, black)
    for b in ARMS:
        x, y, w, h = b
        d.rectangle([x, y + h - 18, x + w - 1, y + h - 1], fill=WHITE)      # white sneakers
        d.line([(x + w // 2, y), (x + w // 2, y + h - 20)], fill=(200, 200, 210, 255), width=2)
    save(p, "popstar_pants")


# ------------------------------------------------------------------ pond boy: overalls
def pondboy():
    shirt, denim, denim_dk, boot = (250, 206, 70, 255), (60, 110, 190, 255), (40, 80, 150, 255), (60, 150, 80, 255)
    s = new(); d = ImageDraw.Draw(s)
    torso_all(d, shirt)
    fx, fy, fw, fh = TORSO["front"]
    d.rectangle([fx + 22, fy + 46, fx + 105, fy + fh - 1], fill=denim)      # bib
    d.rectangle([fx + 44, fy + 60, fx + 84, fy + 86], fill=denim_dk)        # pocket
    for sx in (fx + 26, fx + 92):                                            # straps
        d.rectangle([sx, fy, sx + 10, fy + 48], fill=denim)
        d.ellipse([sx - 1, fy + 42, sx + 11, fy + 54], fill=GOLD)
    bx, by, bw, bh = TORSO["back"]
    d.line([(bx + 24, by), (bx + 104, by + 60)], fill=denim, width=10)
    d.line([(bx + 104, by), (bx + 24, by + 60)], fill=denim, width=10)
    d.rectangle([bx, by + 60, bx + bw - 1, by + bh - 1], fill=denim)
    for k in ("L", "R"):
        x, y, w, h = TORSO[k]
        d.rectangle([x, y + 60, x + w - 1, y + h - 1], fill=denim)
    arms_all(d, shirt)
    for b in ARMS:                                                          # rolled sleeves -> skin shows (transparent)
        x, y, w, h = b
        d.rectangle([x, y + 40, x + w - 1, y + 48], fill=(230, 180, 50, 255))
        d.rectangle([x, y + 49, x + w - 1, y + h - 1], fill=(0, 0, 0, 0))
    for b in ARM_DOWN:
        fill(d, b, (0, 0, 0, 0))
    save(s, "pondboy_shirt")
    p = new(); d = ImageDraw.Draw(p)
    torso_all(d, denim)
    legs_all(d, denim)
    for b in ARMS:
        x, y, w, h = b
        d.rectangle([x, y + h - 52, x + w - 1, y + h - 1], fill=boot)       # rubber boots
        d.rectangle([x, y + h - 56, x + w - 1, y + h - 50], fill=(40, 110, 60, 255))
        d.line([(x + 6, y + 8), (x + 6, y + h - 60)], fill=denim_dk, width=2)
    save(p, "pondboy_pants")


def soldier():
    """Army camo (giant_crush, 10 Dec 2026): olive base with blotches, belt, boots."""
    rnd = random.Random(7)
    base, cols = (92, 110, 62, 255), [(60, 74, 40, 255), (126, 132, 86, 255), (48, 44, 34, 255)]

    def camo(d, box):
        x, y, w, h = box
        d.rectangle([x, y, x + w - 1, y + h - 1], fill=base)
        for _ in range(int(w * h / 260)):
            cx, cy, r = rnd.uniform(x, x + w), rnd.uniform(y, y + h), rnd.uniform(5, 12)
            d.ellipse([max(x, cx - r), max(y, cy - r * 0.7), min(x + w - 1, cx + r), min(y + h - 1, cy + r * 0.7)],
                      fill=rnd.choice(cols))
    s = new(); d = ImageDraw.Draw(s)
    for b in list(TORSO.values()) + ARMS + ARM_UP + ARM_DOWN:
        camo(d, b)
    fx, fy, fw, fh = TORSO["front"]
    for px in (fx + 14, fx + 78):                                            # chest pockets
        d.rectangle([px, fy + 22, px + 34, fy + 50], outline=(40, 48, 28, 255), width=3)
    d.rectangle([fx + 50, fy + 10, fx + 77, fy + 18], fill=(30, 30, 26, 255))   # name tape
    save(s, "soldier_shirt")
    p = new(); d = ImageDraw.Draw(p)
    for b in list(TORSO.values()) + ARMS:
        camo(d, b)
    for k in ("front", "back", "L", "R"):
        x, y, w, h = TORSO[k]
        d.rectangle([x, y, x + w - 1, y + 12], fill=(36, 32, 26, 255))      # belt
    for b in ARMS:
        x, y, w, h = b
        d.rectangle([x, y + h - 30, x + w - 1, y + h - 1], fill=(28, 24, 20, 255))   # boots
    save(p, "soldier_pants")


def witch():
    """Town witch (giant_crush): deep purple robe with a gold rope belt and stars, black sleeves, black skirt."""
    robe, dark, gold = (74, 36, 110, 255), (24, 18, 30, 255), GOLD
    s = new(); d = ImageDraw.Draw(s)
    torso_all(d, robe)
    fx, fy, fw, fh = TORSO["front"]
    d.polygon([(fx + 44, fy), (fx + 84, fy), (fx + 64, fy + 40)], fill=dark)   # v neck
    for k in ("front", "back", "L", "R"):
        x, y, w, h = TORSO[k]
        d.rectangle([x, y + h - 22, x + w - 1, y + h - 14], fill=gold)
    for (sx, sy) in ((fx + 20, fy + 60), (fx + 100, fy + 74), (fx + 34, fy + 92)):
        d.polygon([(sx, sy - 6), (sx + 2, sy - 2), (sx + 6, sy), (sx + 2, sy + 2), (sx, sy + 6), (sx - 2, sy + 2),
                   (sx - 6, sy), (sx - 2, sy - 2)], fill=gold)
    arms_all(d, robe)
    for b in ARMS:
        x, y, w, h = b
        d.rectangle([x, y + h - 26, x + w - 1, y + h - 1], fill=dark)     # wide dark cuffs
    save(s, "witch_shirt")
    p = new(); d = ImageDraw.Draw(p)
    torso_all(d, robe)
    legs_all(d, robe)
    for b in ARMS:
        x, y, w, h = b
        d.rectangle([x, y + h - 18, x + w - 1, y + h - 1], fill=dark)
    save(p, "witch_pants")


if __name__ == "__main__" and os.environ.get("ONLY"):
    globals()[os.environ["ONLY"]]()
elif __name__ == "__main__":
    princess()
    prince("prince_fr", (40, 70, 170, 255), (220, 40, 50, 255))          # blue, red sash (France)
    prince("prince_red", (180, 30, 40, 255), (30, 60, 140, 255))
    prince("prince_green", (30, 120, 70, 255), GOLD)
    prince("prince_white", (240, 240, 236, 255), (120, 50, 160, 255), trousers=(40, 40, 60, 255))
    knight()
    popstar()
    pondboy()
    print("painted", sorted(f for f in os.listdir(HERE) if f.endswith(".png")))
