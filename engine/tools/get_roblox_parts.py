"""Download the Roblox parts the engine uses, with YOUR OWN free Roblox API key (one time, about 5-15 minutes).

    python tools/get_roblox_parts.py           download + build everything that is missing
    python tools/get_roblox_parts.py --check   only say what is missing

Why: Roblox clothing, hair, faces, models and animations belong to Roblox and their creators, so they are not
shipped inside this folder. Roblox lets you download them yourself with an Open Cloud API key
(ROBLOX_API_KEY in keys.env, permission "legacy-asset:manage", steps in CHARACTERS.md). Nothing here uses your
password or your browser login.

What it makes:
  assets/cache/<id>.bin                  the raw Roblox items (list: assets/roblox_parts.json)
  assets/models/<id>/                    the free Roblox models some sets use
  assets/generated/faces_roblox/         the Roblox face set ("faces": "roblox")
  assets/generated/faces_classic/        the classic face set
  assets/avatars_classic/<name>/         every character in avatars_classic/*.json
"""
import glob
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "rbx"))
A = os.path.join(ROOT, "assets")
LIST = json.load(open(os.path.join(A, "roblox_parts.json"), encoding="utf8"))


def specs():
    return [p for p in sorted(glob.glob(os.path.join(ROOT, "avatars_classic", "*.json")))
            if os.path.basename(p) != "picks.json"]


def missing():
    out = []
    n = sum(not os.path.exists(os.path.join(A, "cache", "%d.bin" % i)) for i in LIST["cache"])
    if n:
        out.append(("items", "%d Roblox items not downloaded yet" % n))
    m = [i for i in LIST["models"] if i not in LIST.get("gone", [])
         and not os.path.exists(os.path.join(A, "models", str(i), "model.json"))]
    if m:
        out.append(("models", "%d models" % len(m)))
    if not os.path.exists(os.path.join(A, "generated", "faces_roblox", "neutral.png")):
        out.append(("faces_roblox", "Roblox faces"))
    if not os.path.exists(os.path.join(A, "generated", "faces_classic", "neutral.png")):
        out.append(("faces_classic", "classic faces"))
    c = [p for p in specs() if not os.path.exists(os.path.join(A, "avatars_classic",
                                                                 os.path.basename(p)[:-5], "avatar.json"))]
    if c:
        out.append(("chars", "%d characters" % len(c)))
    return out


def run(*args):
    r = subprocess.run([sys.executable] + list(args), cwd=ROOT)
    return r.returncode == 0


def main():
    for d in ("cache", "models", "avatars_classic", os.path.join("generated", "faces_roblox"),
              os.path.join("generated", "faces_classic"), os.path.join("..", "out")):
        os.makedirs(os.path.join(A, d), exist_ok=True)
    todo = dict(missing())
    if not todo:
        print("ALL ROBLOX PARTS READY")
        return 0
    if "--check" in sys.argv:
        for v in todo.values():
            print("  [MISSING] " + v)
        return 1
    import fetch
    import settings
    if not settings.key("ROBLOX_API_KEY"):
        print("NEED A ROBLOX API KEY: add your free ROBLOX_API_KEY to keys.env first (steps in CHARACTERS.md).")
        return 2
    bad = []
    ids = LIST["cache"]
    print("1/4 downloading %d Roblox items (one time)..." % len(ids), flush=True)
    import time
    for k, i in enumerate(ids):
        for attempt in range(5):  # Roblox sometimes drops a connection: wait and try again
            try:
                fetch.fetch(i)
                break
            except fetch.NeedKey as e:
                print("STOP: " + str(e))
                return 2
            except Exception as e:
                if attempt == 4:  # a single item Roblox no longer serves: keep going
                    bad.append(i)
                    print("  could not get item %d: %s" % (i, str(e)[:120]), flush=True)
                else:
                    time.sleep(2 + 3 * attempt)
        if k % 50 == 49:
            print("  %d / %d" % (k + 1, len(ids)), flush=True)
    print("2/4 models...", flush=True)
    todo_m = [str(i) for i in LIST["models"] if i not in LIST.get("gone", [])
              and not os.path.exists(os.path.join(A, "models", str(i), "model.json"))]
    if todo_m:
        run("-m", "rbx.model", *todo_m)
    print("3/4 faces...", flush=True)
    run(os.path.join("tools", "get_faces.py")) and run(os.path.join("tools", "build_roblox_faces.py"))
    run(os.path.join("tools", "classic_faces.py"))
    print("4/4 characters...", flush=True)
    import build_avatar
    for p in specs():
        name = os.path.basename(p)[:-5]
        if os.path.exists(os.path.join(A, "avatars_classic", name, "avatar.json")):
            continue
        try:
            build_avatar.build(p, out_root=os.path.join(A, "avatars_classic"))
        except Exception as e:
            print("  could not build %s: %s" % (name, str(e)[:160]), flush=True)
    left = missing()
    if left:
        print("STILL MISSING: " + ", ".join(v for _, v in left))
        if bad:
            print("Items Roblox would not send: " + " ".join(map(str, bad)))
        return 1
    print("ALL ROBLOX PARTS READY")
    return 0


if __name__ == "__main__":
    sys.exit(main())
