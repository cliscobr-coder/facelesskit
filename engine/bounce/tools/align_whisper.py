"""Word timings for a RECORDED voice with faster-whisper (much more reliable than pocketsphinx on fast speech).

    py -3.12 bounce/tools/align_whisper.py bounce/clips/<name>

Needs audio/vo.wav + timings.json from `make_video.py voice` (it keeps their duration). Whisper hears the words
with times, then they are matched onto the exact script.txt words (difflib); words it missed are filled in
between their neighbours. Rewrites timings.json and prints a report.

It also catches a recording that does NOT match the script: a run of 4+ script words that Whisper never heard
is reported with its time, plus what Whisper heard instead. Ask the user which one to follow (the script, or
the recording: then put the heard words in script.txt and run voice again).

First run downloads the small English model (~480 MB) into the Hugging Face cache; later runs work offline.
Install: py -3.12 -m pip install faster-whisper
"""
import difflib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "audio_tools"))


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def heard_words(wav, prompt, model_name="small.en"):
    import numpy as np
    from faster_whisper import WhisperModel
    # pass PCM, not the path: some faster-whisper/av versions crash opening files (av.open metadata_errors)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    pcm = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    m = WhisperModel(model_name, device="cpu", compute_type="int8")
    segs, _ = m.transcribe(pcm, word_timestamps=True, language="en", initial_prompt=prompt)
    return [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]


def align(clip, model_name="small.en"):
    import narrate as N
    toks = open(os.path.join(clip, "script.txt"), encoding="utf8").read().split()
    wav = os.path.join(clip, "audio", "vo.wav")
    W = heard_words(wav, " ".join(toks[:60]), model_name)
    a, b = [norm(t) for t in toks], [norm(w) for w, _, _ in W]
    T = [None] * len(toks)
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    for i, j, k in sm.get_matching_blocks():
        for q in range(k):
            T[i + q] = [W[j + q][1], W[j + q][2]]
    tj = os.path.join(clip, "timings.json")
    old = json.load(open(tj)) if os.path.exists(tj) else {}
    dur = old.get("duration") if isinstance(old, dict) else None
    if not dur:
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                    wav], capture_output=True, text=True).stdout.strip())
    miss = sum(x is None for x in T)
    # report script stretches the recording does not contain
    problems = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag in ("replace", "delete") and i2 - i1 >= 4:
            at = W[j1][1] if j1 < len(W) else (W[-1][2] if W else 0.0)
            problems.append((round(at, 1), " ".join(toks[i1:i2]), " ".join(w for w, _, _ in W[j1:j2])))
    T = N.fill(T, toks, dur)
    out = dict(old) if isinstance(old, dict) else {}
    out.update(words=toks, times=[[round(s, 3), round(e, 3)] for s, e in T], duration=dur)
    json.dump(out, open(tj, "w"), indent=0)
    print("whisper: matched %d of %d script words" % (len(toks) - miss, len(toks)))
    if problems:
        print("\nTHE RECORDING DOES NOT MATCH THE SCRIPT here (ask the user which to follow):")
        for at, said, heard in problems:
            print("  ~%5.1fs  script: %s\n          heard : %s" % (at, said, heard or "(nothing)"))
    return len(toks) - miss, len(toks), problems


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    align(sys.argv[1])
