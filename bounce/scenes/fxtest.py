"""Element powers check: python bounce/run.py bounce/scenes/fxtest.py --fps 24 --sheet-only -> auras, streams, pillars, ring, burst."""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim, shots as C, act as A  # noqa


def build():
    S = anim.Scene("fxtest", duration=1.0, set_name=os.environ.get("SET", "baseplate"))
    els = ("fire", "water", "wind", "earth", "lightning")
    who = [S.actor("k%d" % i, avatar=("remy", "zoe", "jax", "theo", "mia")[i], x=6 - 3 * i, y=0, yaw=0) for i in range(5)]
    for a in who:
        A.pose(a, 0, {"rarm.swing": 88})
    S.fx = []
    for i, e in enumerate(els):
        S.fx.append(dict(mode="aura", el=e, on="k%d.r" % i, t0=0, t1=.35, size=.9))
        S.fx.append(dict(mode="pillar", el=e, on=[8 - 4 * i, -4, 0], h=8, size=1.4, t0=.35, t1=.7))
        S.fx.append(dict(mode="stream", el=e, **{"from": "k%d.r" % i, "to": [6 - 3 * i, 7, 7]}, t0=.7, t1=1))
    S.fx += [dict(mode="aura", el="dark", on=[0, 4, .4], h=1.6, size=1.4, t0=0, t1=.35), dict(mode="ring", on="k2.chest", radius=2.4, size=.5, t0=.35, t1=.7)]
    S.fx.append(dict(mode="burst", on=[0, -8, 5], size=9, t0=.7, t1=1))
    S.wear = [dict(who="k0", kind="mask", show=0), dict(who="k1", kind="beard", show=0), dict(who="k4", kind="eyes", show=0)]
    C.shot(S, 0, who, size="wide", height="chest", az=0, move="hold")
    C.shot(S, .35, who, size="wide", height="chest", az=0, move="hold")
    C.shot(S, .7, who, size="wide", height="high", az=0, move="hold")
    return S
