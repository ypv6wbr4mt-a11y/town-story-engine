"""Original space music for the whole of "The 24-Hour Moon Race" -> bounce/clips/moon_race/audio/music.wav
Pads + bass + plucked arp + soft drums (A minor, 100 BPM). MODES says what plays from each line on; times come from
plan.json/timings.json. python examples/moon_race/make_music.py"""
import os, sys, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
C = os.path.join(ROOT, "bounce", "clips", "moon_race")
sys.path[:0] = [os.path.join(ROOT, "bounce", d) for d in ("tools", "core", "moves", "camera")]
import plan_story
P = plan_story.Plan(C); B = P.p["beats"]
#          pad  arp  eighths-only  bass  kick  hat  bell  drone
M = dict(drive=(.32, .20, 0, .5, .55, 0, 0, 0), light=(.32, .15, 1, .5, 0, 0, 0, 0), calm=(.32, 0, 0, 0, 0, 0, .12, 0), race=(.28, .24, 0, .6, .75, .10, 0, 0),
         sad=(.34, 0, 0, .25, 0, 0, .08, 0), tense=(.22, .10, 1, .35, .45, .05, 0, .22), awe=(.42, 0, 0, .2, 0, 0, .16, .10), wonder=(.42, .14, 1, .4, 0, 0, .14, 0),
         figure=(.2, 0, 0, .15, 0, 0, .05, .34), end=(.32, .22, 0, .6, .75, .10, 0, .15), off=(0,) * 8)
PLAN = [("In this universe", "drive"), ("Their only hope", "light"), ("Because I've already", "off~"), ("I've got a list", "light"), ("Jax? If we", "calm"), ("12 cities. 24", "drive"), ("3… 2", "off"), ("There's no sound", "race"),
        ("LOOK OUT", "tense"), ("Is everybody", "sad"), ("Fixed!", "tense"), ("Jax had one", "sad"), ("Hold on to something.", "race"), ("Dad? Where", "sad"), ("Kai, that's a wall.", "tense"), ("Long ago", "race"),
        ("And then the floor", "tense"), ("Lava doesn't", "awe"), ("Ten minutes", "tense"), ("Nine minutes", "race"), ("Wait… this", "awe"), ("Two minutes", "tense"), ("Guys? That", "awe"), ("One window", "wonder"),
        ("Then why does", "awe"), ("I told you", "off~"), ("Congratulations", "figure"), ("Welcome home", "awe"), ("But Vex has", "light"), ("So... we won", "awe"), ("This race also", "tense"), ("And the loser", "figure"),
        ("Jax? The lights", "sad"), ("It was the smallest light on the Moon. And", "calm"), ("Leave it", "light"), ("Four teenagers.", "end"), ("Zane, do we", "off"), ("Guys… I", "end")]
sec = []
for text, mode in PLAN:
    i = next(i for i, b in enumerate(B) if b["text"].startswith(text) and (not sec or b["_t0"] > sec[-1][0] or i == 0))
    sec.append((B[i]["_t0"], mode.strip("~")))
last = B[-1]["_t0"]                                            # black card: silence, then only the booms
sec.append((last, "off"))
at_ = lambda a: M[[m for t0, m in sec if t0 <= a + 1e-6][-1]]
SR, D = 48000, P.duration + .5
n = int(D * SR); t = np.arange(n) / SR
beat = 60 / 100; bar = 4 * beat
CH = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (261.63, 329.63, 392.0), (196.0, 246.94, 293.66)]
out = np.zeros(n + SR * 8); pads = np.zeros(n + SR * 8); dron = np.zeros(n + SR * 8)
rng = np.random.default_rng(3)


def put(x, a, g, o=None):
    o = out if o is None else o
    i = int(a * SR)
    if g and i < n: o[i:i + len(x)] += g * x[:max(0, len(o) - i)]


def pad(ch, d):
    u = np.arange(int(d * SR)) / SR; e = np.minimum(1, u / 1.0) * np.minimum(1, (d - u) / 1.2)
    return e * sum(np.sin(2 * np.pi * f * k * u + p) / k ** 1.8 for f in ch for k, p in ((.5, 0), (.5015, 1), (1, .5), (1.003, 2), (2, 1))) / 6


def pluck(f, d=.5):
    u = np.arange(int(d * SR)) / SR
    return np.minimum(1, u / .004) * np.exp(-u * 9) * (np.sin(2 * np.pi * f * u) + .35 * np.sin(4 * np.pi * f * u) + .1 * np.sin(6 * np.pi * f * u))


def bell(f):
    u = np.arange(int(3 * SR)) / SR
    return np.minimum(1, u / .003) * np.exp(-u * 1.7) * (np.sin(2 * np.pi * f * u) + .3 * np.sin(2 * np.pi * f * 2.76 * u) * np.exp(-u * 4))


u = np.arange(int(.3 * SR)) / SR
KICK = np.sin(2 * np.pi * np.cumsum(46 + 90 * np.exp(-u * 32)) / SR) * np.exp(-u * 13)
h = rng.normal(size=int(.06 * SR)); HAT = np.diff(np.concatenate([[0], h])) * np.exp(-np.arange(len(h)) / SR * 70) * .6
PADS = [pad(c, bar + 1.2) for c in CH]
k = 0
while k * bar < D:
    a0, ch = k * bar, CH[k % 4]
    put(PADS[k % 4], a0, 1.0, pads)
    for s in range(16):
        a = a0 + s * beat / 4
        _, arp, eighth, bass, kick, hat, bl, _ = at_(a)
        if not eighth or s % 2 == 0:
            put(pluck(ch[(0, 1, 2, 1, 2, 0, 1, 2)[s % 8]] * (2 if s % 4 else 1)), a, arp)
        if s % 4 == 0:
            put(pluck(ch[0] / 4 if ch[0] > 200 else ch[0] / 2, .6), a, bass)
            put(KICK, a, kick)
        if s % 4 == 2: put(HAT, a, hat)
        if s in (0, 6, 10): put(bell(ch[(0, 2, 1)[(0, 6, 10).index(s)]] * 2), a, bl)
    k += 1
dr = sum(np.sin(2 * np.pi * f * t + p) for f, p in ((55, 0), (55.4, 1), (82.4, 2), (110.3, .4))) / 4 * (.8 + .2 * np.sin(2 * np.pi * .23 * t))
gp, gd = np.zeros(n), np.zeros(n); on = np.ones(n)
for i, (a, m) in enumerate(sec):
    q = slice(int(a * SR), n if i + 1 == len(sec) else int(sec[i + 1][0] * SR))
    gp[q], gd[q], on[q] = M[m][0], M[m][7], float(m != "off")
sm = lambda g, s: np.convolve(np.pad(g, int(s * SR / 2), mode="edge"), np.ones(int(s * SR)) / int(s * SR), "same")[int(s * SR / 2):][:n] if s < .1 else np.interp(t, t[::4800], np.convolve(np.pad(g[::4800], 10, mode="edge"), np.ones(int(s * 10)) / int(s * 10), "same")[10:-10])
y = (out[:n] + pads[:n] * sm(gp, .8) + dr * sm(gd, .8)) * sm(on, .3) * np.clip((D - t) / 1.0, 0, 1)
y *= .7 / np.abs(y).max()
w = wave.open(os.path.join(C, "audio", "music.wav"), "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((y * 32767).astype(np.int16).tobytes()); w.close()
print("music.wav %.1fs, %d sections" % (D, len(sec)), [(round(a), m) for a, m in sec])
