"""Smooth motion mode (giant_crush, 10 Dec 2026). The user said the bounce-style characters "feel quick, as if
they have a very fast easing". Turn on with plan.json "motion": "smooth" (or env TSE_MOTION=smooth).

What it changes (only while on; the default bounce style is untouched):
- springs on torso / head / arms / root.z / root.yaw: period x2.4 (5 fr -> 12 fr), damping at least 0.8, launch kick
  cut to 15 %  -> poses glide in over ~0.35-0.45 s and settle without the snap / 15-50 % overshoot.
  Legs keep a near-default spring so walk strides and planted feet still work.
- overlapping action: head trails the body by 3 fr, arms by 2 fr (was 1 fr each).
- keyed bounce eases (pop, snap, wobble, overshoot, back, elastic) become gentle sine / soft curves.
- move timings: pose travel 2 -> 6 fr, point whip 1.5 -> 4 fr, sit / stand / turn / shock timings x1.7.
"""
import os

ON = False
SPRING_SCALE = 2.4
ZETA_MIN = 0.8
KICK_KEEP = 0.15
LEG_SCALE = 1.2
LAG = dict(head=3 / 30.0, larm=2 / 30.0, rarm=2 / 30.0, torso=1 / 30.0)
EASE_MAP = {"pop": "soft_s", "snap": "soft_s", "wobble": "soft_s", "overshoot": "soft_s", "back": "smooth",
            "backout": "cubicout", "elastic": "cubicout", "camfast": "cam", "in": "smooth"}

_applied = False


def soft_spring(channel, sp):
    """(period, zeta, kick) -> softened tuple for this channel."""
    if not ON or not sp:
        return sp
    period, zeta, kick = sp[0], sp[1], (sp[2] if len(sp) > 2 else 0.0)
    g = channel.split(".")[0]
    if g in ("lleg", "rleg"):
        return (period * LEG_SCALE, max(zeta, 0.65), kick * 0.3)
    return (period * SPRING_SCALE, max(zeta, ZETA_MIN), kick * KICK_KEEP)


def _scale(P, keys, k):
    for n in keys:
        if n in P:
            P[n] = P[n] * k


def apply(mode):
    """Switch smooth mode on for this process (idempotent). Call before any actor is built."""
    global ON, _applied
    mode = os.environ.get("TSE_MOTION", mode)
    if mode != "smooth" or _applied:
        return
    ON = _applied = True
    import ease as E
    E.PRESETS["soft_s"] = dict(fn="keyed", a=0.03, ta=0.2, o=0.03, to=0.7, decay=0.2, n=0, snap=1.0)
    E.REMAP.update(EASE_MAP)
    import act, sit, walk, fall
    P = act.P
    P["travel_fr"] = 6.0
    P["gravity_tail_fr"] = 6.0
    P["point_fr"], P["point_hold_fr"], P["point_sink_fr"] = 4.0, 2.0, 9.0
    P["point_over"] = 0.04
    P["point_head_lag_fr"] = 3.5
    P["face_lead_fr"] = 2.0
    P["arm2_lag_fr"] = 1.5
    P["dip_down_fr"], P["dip_up_fr"] = 2.5, 4.5
    _scale(P, ("shock_antic_fr", "shock_up_fr", "shock_arm_lead_fr", "wave_period_fr"), 1.6)
    _scale(sit.P, ("turn_fr_180", "antic_fr", "antic_hold_fr", "drop_fr", "hop_fr", "rebound_fr", "up_antic_fr",
                   "up_antic_hold_fr", "up_legs_fr", "up_fr", "up_settle_fr", "pop_fr", "att_fr", "leg_stagger_fr"),
           1.7)
    sit.P["head_whip"] *= 0.5
    sit.P["impact_pitch"] *= 0.55
    sit.P["arms_fling"] *= 0.5
    sit.P["head_over"] *= 0.4
    W = walk.P
    F = 1 / 30.0
    W["turn_time_180"] = 6 * F
    W["whip_time"] = 3 * F
    W["turn_spring"] = (8 * F, 0.85)
    W["turn_body_lag"], W["turn_head_lag"] = 2 * F, 2.5 * F
    W["stop_in"], W["stop_lead"], W["stop_out"] = 3.5 * F, 3 * F, 5 * F
    for n in ("fall_drop_fr", "slump_fr", "drop_fr", "sit_drop_fr"):
        if n in fall.P:
            fall.P[n] *= 1.5


def tune_actor(a):
    """Overlapping-action lags for a freshly built actor."""
    if ON:
        for g, v in LAG.items():
            a.lag[g] = max(a.lag.get(g, 0.0), v)
