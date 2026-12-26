"""Group spoken words into short caption phrases with one key word ("punch" captions).

punch(words, times, duration, keywords=None) -> [[t0, t1, "is the *police* officer", "punch"], ...]
A phrase is 1-3 words. It ends at a full stop, comma, question or exclamation mark, a pause over 0.25 s, or when it
has run for 1.1 s. Its key word comes from `keywords` (plan.json "keywords": ["frog", "princess", ...]) when one is
in the phrase, else a number, else the longest word that is not a small word.
"""
import re

SMALL = set("""a an the and or but so to of in on at by for with from up as is are was were be been it its it's
i i'm i'd i've me my we our you your he him his she her they them their this that there then than what who
when how one just very did do does had has have not no yes if into out over off all every""".split())
END = tuple('.,!?;:"')


def _clean(w):
    return w.strip('"“”.,!?;:¿¡()')


def _key(ph, keywords):
    low = [_clean(w).lower() for w in ph]
    if keywords:
        kw = {k.lower() for k in keywords}
        for i, w in enumerate(low):
            if w in kw or w.rstrip("s") in kw:
                return i
    for i, w in enumerate(low):
        if re.fullmatch(r"\d[\d,]*", w):
            return i
    best, bl = None, 0
    for i, w in enumerate(low):
        if w not in SMALL and "'" not in w and "’" not in w and len(w) >= bl and len(w) >= 3:
            best, bl = i, len(w)
    return best if best is not None else len(ph) - 1


def punch(words, times, duration, keywords=None):
    groups, cur = [], []
    for k, w in enumerate(words):
        if not _clean(w):
            continue
        cur.append(k)
        t_start = times[cur[0]][0]
        nxt = times[k + 1][0] if k + 1 < len(words) else duration
        gap = nxt - times[k][1] if len(times[k]) > 1 else 0.0
        if (w.rstrip('"”').endswith(END) or len(cur) == 3 or gap > 0.25 or nxt - t_start > 1.1):
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    caps = []
    for gi, g in enumerate(groups):
        ph = [words[k] for k in g]
        ki = _key(ph, keywords)
        text = " ".join(("*%s*" % _clean(w)) if i == ki else _clean(w) for i, w in enumerate(ph))
        t0 = times[g[0]][0]
        t1 = times[groups[gi + 1][0]][0] if gi + 1 < len(groups) else duration
        caps.append([t0, t1, text, "punch"])
    return caps
