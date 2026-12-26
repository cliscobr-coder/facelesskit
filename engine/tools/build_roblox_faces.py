"""Build the "roblox" face set from the user's real Roblox faces (sticky_notes, 8 Dec 2026).

    py -3.12 tools/get_faces.py            (downloads raw/<id>.png)
    py -3.12 tools/build_roblox_faces.py   (-> assets/generated/faces_roblox/<mood>.png, + _m1.._m3 copies)

A plan with "faces": "roblox" renders every character with this set, including their resting face.
Mood -> face id (the user's labels in brackets).
"""
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, "assets", "generated", "faces_roblox")
MAP = {
    "neutral": 6557922777,    # mean/normal
    "angry": 6553092811,  # user 8 Dec: angry
    "blank": 7802853361,  # 2nd batch: wide-eyed stare
    "happy": 6375861659,      # happy
    "grin": 118808229283867,  # 2nd batch: big toothy grin
    "talk": 6443746699,       # happy normal
    "joy": 10150887492,       # laugh
    "smug": 78056758297724,  # 2nd batch: sly smile
    "love": 6443709454,       # goofy smile
    "blushing": 6443709454,   # goofy smile
    "evil": 137259549474101,  # 2nd batch: sly smile, mirrored
    "dizzy": 346556360,  # 2nd batch: goofy
    "sus": 316543791,  # 2nd batch: side-eye, unimpressed
    "shock": 6375863850,      # shocked
    "scream": 7802852009,     # shocked
    "terror": 6443708737,     # shocked
    "worried": 6443747109,  # 2nd batch: anxious
    "teary": 6443758038,  # 2nd batch: welling up
    "cry": 6443732008,        # cry
    "sad": 6443708849,        # sad (cry/tears)
    "sob": 6443708849,
    "pain": 6375863539,       # slap
    "furious": 83468249646042,  # user 8 Dec: furious, gritted teeth
    "caught": 98789916228983,  # user 8 Dec: caught (side-glance right, sweat)
    "caught2": 78325032479055,  # user 8 Dec: caught (side-glance left)
    "lie": 6443709163,  # user 8 Dec: whenever anyone lies
    "red": 7802853058,  # user 8 Dec: turned bright red
    "smile": 10150909824,  # user 8 Dec: "I don't like you"
    "sleep": 118871014422268,  # 2nd batch: asleep, drooling
    "innocent": 93490526233476,  # user sent with "IDK": whistling look-away = the liar face
}
WOW = (10151062442, 7802852757)   # "waw": not mapped to a mood yet


def main():
    for mood, aid in MAP.items():
        im = Image.open(os.path.join(DIR, "raw", "%d.png" % aid)).convert("RGBA").resize((1024, 1024), Image.LANCZOS)
        for suf in ("", "_m1", "_m2", "_m3"):
            im.save(os.path.join(DIR, mood + suf + ".png"))
    print("ok", len(MAP), "moods ->", DIR)


if __name__ == "__main__":
    main()
