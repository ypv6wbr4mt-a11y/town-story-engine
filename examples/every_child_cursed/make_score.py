"""Original music for "Every Child Is Born With a Curse", built from plain maths (nothing downloaded, no copyright).
Music box, strings, bass and drums in D minor; every scene has its own mood and the drop-outs follow the story.
    python examples/every_child_cursed/make_score.py   -> bounce/clips/every_child_cursed/audio/music.wav"""
import json, os, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
CLIP = os.path.join(ROOT, "bounce", "clips", "every_child_cursed")
SR = 44100
tm = json.load(open(os.path.join(CLIP, "timings.json")))
LINES = [x.split() for x in open(os.path.join(HERE, "beats.txt"), encoding="utf8") if x.strip()]
ST, k = [], 0
for l in LINES:
    ST.append(tm["times"][k][0]); k += len(l)
END = tm["duration"]
N = int(END * SR) + SR
L, R = np.zeros(N, np.float32), np.zeros(N, np.float32)
rs = np.random.RandomState(3)
f = lambda m: 440 * 2 ** ((m - 69) / 12)  # noqa: E731
BPM = 92; Q = 60 / BPM; BAR = 4 * Q
CH = dict(Dm=(50, 53, 57), Bb=(46, 50, 53), Gm=(43, 46, 50), A=(45, 49, 52), F=(41, 45, 48), C=(48, 52, 55), Eb=(51, 55, 58))


def put(x, t, g, pan=0.0):
    i = int(t * SR)
    if i < 0 or i >= N:
        return
    x = x[: N - i]
    L[i:i + len(x)] += x * g * (1 - max(0, pan)); R[i:i + len(x)] += x * g * (1 + min(0, pan))


C_ = {}
def memo(fn):
    def g(*a):
        if (fn, a) not in C_:
            C_[(fn, a)] = fn(*a).astype(np.float32)
        return C_[(fn, a)]
    return g


def lp(x, fc, order=2):
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / (1 + (fr / fc) ** (2 * order)), len(x))


@memo
def box(m):                                            # music box / celesta
    t = np.arange(int(1.9 * SR)) / SR; w = 2 * np.pi * f(m)
    return (np.sin(w * t) * np.exp(-t * 3) + .35 * np.sin(3.01 * w * t) * np.exp(-t * 7) + .15 * np.sin(5.4 * w * t) * np.exp(-t * 14)) * np.minimum(1, t / .002)


@memo
def pad(ch, dark):                                     # strings, one bar + tail
    d = BAR + 1.0; t = np.arange(int(d * SR)) / SR; x = np.zeros_like(t)
    for m in ch + (ch[0] + 12,):
        for det in (-.08, .07):
            p = f(m + det) * t; x += 2 * (p % 1) - 1
    e = np.minimum(1, t / .5) * np.minimum(1, (d - t) / 1.0)
    return lp(x, 520 if dark else 1100) * e / 8


@memo
def low(m, d):
    t = np.arange(int(d * SR)) / SR; w = 2 * np.pi * f(m)
    return (np.sin(w * t) + .4 * np.tanh(2 * np.sin(2 * w * t))) * np.minimum(1, t / .01) * np.minimum(1, (d - t) / .06)


@memo
def stac(m):                                           # short plucked strings (the running pulse)
    t = np.arange(int(.32 * SR)) / SR; p = f(m) * t
    return lp(2 * (p % 1) - 1 + 2 * ((p * 1.006) % 1) - 1, 1500) * np.exp(-t * 11) * np.minimum(1, t / .004)


@memo
def drum(kind):
    t = np.arange(int(.9 * SR)) / SR; n = rs.randn(len(t))
    if kind == "taiko":
        return np.sin(2 * np.pi * np.cumsum(52 + 60 * np.exp(-t * 26)) / SR) * np.exp(-t * 6) + lp(n, 700) * np.exp(-t * 34) * .7
    if kind == "tick":
        return (n - lp(n, 6000)) * np.exp(-t * 70) * .5
    return lp(n, 5200) * np.exp(-t * 15) * .8 + np.sin(2 * np.pi * 185 * t) * np.exp(-t * 22) * .4


# (from line, to line, chords, pad, box, bass, pulse, drums, dark)
SCENES = [(0, 7, "Dm Bb Gm A", .8, .7, .6, 0, 0, 1), (8, 9, "Dm Eb Dm A", 1, .35, .7, 0, .25, 1), (10, 16, "Dm Bb F A", .6, .5, .7, .6, .5, 0),
          (17, 18, "Dm Eb Dm Eb", 1, .3, .8, 0, .3, 1), (19, 23, "Dm F C Gm", .7, 1, .3, 0, 0, 1), (24, 27, "Gm Bb F A", .7, .8, .5, .25, .2, 0),
          (28, 29, "Dm Bb Dm A", .8, .9, .3, 0, 0, 1), (30, 32, "Gm Dm Eb A", 1, .3, .8, .5, .5, 0), (33, 36, "Dm Eb Dm A", .9, .5, .7, .3, .2, 1),
          (37, 38, "Dm Dm Bb A", .5, .5, .2, 0, 0, 1), (39, 43, "Dm Eb Gm A", 1, 0, 1, .9, .9, 0), (44, 46, "Dm Bb Eb A", 1, 0, 1, .7, .9, 0),
          (47, 48, "Dm Bb Gm A", 1, .5, .6, 0, .2, 1), (49, 53, "Dm Bb Gm A", 1, .3, 1, .6, .8, 0), (54, 55, "Dm Eb Dm A", .9, .7, .6, .3, .2, 1),
          (56, 60, "Dm Bb Gm A", 1, 0, 1, 1, 1, 0), (61, 64, "Dm Eb Gm A", 1, 0, 1, .8, 1, 0), (65, 65, "Bb F Gm A", .8, 1, .4, 0, 0, 0),
          (66, 66, "F C Dm Bb", .6, 1, 0, 0, 0, 0), (67, 69, "Dm Eb Dm Eb", 1, .4, .7, 0, .2, 1), (70, 73, "Dm Bb Gm A", 1, .8, .8, .3, .4, 0),
          (74, 74, "Dm Eb Dm A", 1, 0, 1, .7, .9, 0), (75, 75, "Dm Bb Dm Dm", 1, .9, .8, 0, .4, 1)]
ARP = (0, 1, 2, 3, 2, 1, 2, 4)
HOLES = [ST[44] - 1.0, ST[40] - .55, ST[61] - .45, ST[75] - 1.1]     # a breath of silence just before the big moments
for (a, b, cs, gp, gb, gl, gs, gd, dark) in SCENES:
    t0, t1 = max(0, ST[a] - .1), (ST[b + 1] - .1 if b + 1 < len(ST) else END)
    names, i, t = cs.split(), 0, t0
    while t < t1 - .3:
        ch = CH[names[i % 4]]; notes = [m + 24 for m in ch] + [ch[0] + 36, ch[1] + 36]
        left = min(1.0, (t1 - t) / BAR)
        if gp:
            x = pad(ch, dark); n = int((BAR * left + .8) * SR); y = x[:n].copy(); m = min(len(y), int(.7 * SR)); y[-m:] *= np.linspace(1, 0, m)
            put(y, t, .30 * gp, .15 * (-1) ** i)
        for e in range(8):
            te = t + e * Q / 2
            if te > t1 - .15:
                break
            if gb and (gb > .6 or e % 2 == 0):
                put(box(notes[ARP[e]]), te + rs.uniform(0, .012), .13 * gb * (1 if e % 4 == 0 else .7), .5 * (-1) ** e)
            if gs:
                for h in (0, Q / 4):
                    put(stac(ch[0] - 12 + (12 if e in (3, 6) else 0) + (7 if e == 7 else 0)), te + h, .20 * gs * (1 if e % 2 == 0 and h == 0 else .6))
            if gd:
                if e in (0, 3) or (gd > .7 and e == 5):
                    put(drum("taiko"), te, .55 * gd)
                if gd > .45 and e in (2, 6):
                    put(drum("snare"), te, .22 * gd, .1)
                if gd > .7:
                    put(drum("tick"), te, .10 * gd, -.3); put(drum("tick"), te + Q / 4, .06 * gd, .3)
        if gl:
            for h in (0, 2):
                if t + h * Q < t1 - .2:
                    d = min(2 * Q * .92, t1 - t - h * Q); put(low(ch[0] - 12, round(d, 2)), t + h * Q, .16 * gl)
        t += BAR; i += 1
# room echo, breath holes, ending
for X in (L, R):
    for d, g in ((.21, .22), (.37, .15), (.61, .09)):
        n = int(d * SR); X[n:] += X[:-n].copy() * g
g = np.ones(N, np.float32)
for h, n in zip(HOLES, (.95, .5, .42, .95)):
    a, b = int(h * SR), int((h + n) * SR); r = int(.12 * SR); g[a:b] = 0; g[a - r:a] = np.linspace(1, 0, r)
e = int(END * SR); r = int(2.6 * SR); g[e - r:e] *= np.linspace(1, 0, r); g[e:] = 0
M = np.stack([L * g, R * g], 1)[:e]
M = np.tanh(M / np.percentile(np.abs(M), 99.7) * .9) * .8
w = wave.open(os.path.join(CLIP, "audio", "music.wav"), "w"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((M * 32767).astype(np.int16).tobytes()); w.close()
print("score: %.1f s" % (e / SR))
