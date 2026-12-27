"""The whole soundtrack of The First Magic, made in code: orchestra that keeps building, magic, crowds, voices.
-> audio/words.json (caption times), audio/final_audio.wav (stereo, 48 kHz, F.END long). Run after make_lines.py and film.py."""
import importlib.util, json, math, os, subprocess, sys, wave
import numpy as np
from scipy.signal import fftconvolve, resample_poly
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "audio_tools")]
import film as F  # noqa: E402
import make_lines as ML  # noqa: E402
_s = importlib.util.spec_from_file_location("score_kit", os.path.join(F.ROOT, "examples", "academy", "make_score.py")); K = importlib.util.module_from_spec(_s); _s.loader.exec_module(K)
SR, END, BLACK = 48000, F.END, F.BLACK; N = int(END * SR); A = os.path.join(F.CLIP, "audio"); R = K.R; T, lp, hp, bp, hz = K.T, K.lp, K.hp, K.bp, K.hz
noise = lambda d: R.standard_normal(int(d * SR))  # noqa: E731
norm = lambda x, p=1.0: x * p / (np.abs(x).max() + 1e-9)  # noqa: E731
MUS, SFX = K.Mix(END), K.Mix(END); ST = F.SCENE_T
S = lambda t, x, g=1.0, pan=0.0: SFX.add(max(0, t), x * g, pan)  # noqa: E731
fade = lambda x, a=.02, r=.1: x * np.clip(T(len(x) / SR)[:len(x)] / a, 0, 1) * np.clip((len(x) / SR - np.arange(len(x)) / SR) / r, 0, 1)  # noqa: E731

# ------------------------------------------------------------------ sounds
def whoosh(d=.8, lo=250, hi=2600): t = T(d); return norm(bp(noise(d), lo, hi) * np.sin(np.pi * t / d) ** 3)
def boom(d=2.2): t = T(d); return norm(np.sin(2 * np.pi * (34 * t + 60 * (1 - np.exp(-t * 14)) / 14)) * np.exp(-t * 2.2) + lp(noise(d), 500) * np.exp(-t * 18) * 2)
def riser(d): t = T(d); u = t / d; x = noise(d); return norm(sum(bp(x, 260 * 2 ** (k * .9), 500 * 2 ** (k * .9)) * np.exp(-((u * 5 - k) ** 2)) for k in range(6)) * u ** 2)
def thunder(d=3.6):
    t = T(d); crack = hp(noise(d), 900) * np.exp(-t * 12); body = lp(noise(d), 240, 3) * 5 * np.exp(-t * 1.2) * (.6 + .4 * np.abs(lp(noise(d), 5, 1) * 60).clip(0, 1.6)); return norm(np.tanh(1.4 * (crack + body)))
def fire(d):                                               # roar + crackles
    t = T(d); r = lp(noise(d), 600) * (1 + .5 * lp(noise(d), 9, 1) * 40).clip(.3, 2); c = (R.random(len(t)) > .9994) * R.standard_normal(len(t)) * 6; c = hp(fftconvolve(c, np.exp(-T(.01) * 600))[:len(t)], 1500); return fade(norm(r * 2 + bp(noise(d), 600, 2400) * .25 + c), .08, .6)
def zap(d=.5): t = T(d); g = (R.random(int(d * 40) + 2)[(t * 40).astype(int)] > .4); return norm((np.sign(np.sin(2 * np.pi * 100 * t)) * bp(noise(d), 900, 7000)) * g * np.exp(-t * 4))
def ice(d=2.4):                                            # glass that grows: many tiny high rings speeding up, then a crack
    x = np.zeros(int(d * SR))
    for _ in range(70):
        i = int(R.random() ** .7 * (d - .4) * SR); f = R.uniform(1800, 6500); q = T(.35); y = np.sin(2 * np.pi * f * q) * np.exp(-q * R.uniform(12, 30)) * R.uniform(.2, 1); x[i:i + len(y)] += y[:len(x) - i]
    t = T(d); return norm(x + bp(noise(d), 2500, 7000) * np.exp(-t * 7) * 1.6)
def shimmer(d=2.0, root="D5", up=1):                       # magic dust: a run of small bells
    sc = [0, 3, 7, 10, 12, 15, 19, 22, 24, 27]; x = np.zeros(int((d + 1.6) * SR)); n = int(d * 11)
    for k in range(n):
        q = K.bell(hz(root) * 2 ** (sc[(k if up else n - k) % len(sc)] / 12), .5 * (1 - .5 * k / n), 1.5); i = int(k / n * d * SR); x[i:i + len(q)] += q[:len(x) - i]
    return norm(x)
def hum(d, f=110): t = T(d); return fade(norm(lp(K.saws(f, d, 5, .02, .01), 1200) + .5 * np.sin(2 * np.pi * f * 2 * t + 2 * np.sin(2 * np.pi * 7 * t))), .4, .5)
def roar(d=2.0):                                           # dragon
    t = T(d); f = 95 + 70 * np.sin(np.pi * t / d) + 12 * lp(noise(d), 25) * 20; x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (.6 + .4 * np.sin(2 * np.pi * 31 * t)); return norm((bp(x, 160, 1500) + bp(noise(d), 300, 2600) * .5) * np.sin(np.pi * t / d) ** .7)
def flap(): t = T(.45); return norm(lp(noise(.45), 420) * np.sin(np.pi * t / .45) ** 2)
def crowd(d, bright=1.0): x = noise(d); m = (1 + 12 * lp(noise(d), 6, 1)).clip(.4, 1.7); return fade(norm(sum(bp(x, f, f * 1.35) * g for f, g in ((330, 1), (620, 1.2), (1050, .9 * bright), (1900, .5 * bright), (2900, .2 * bright))) * m), .5, .6)
def claps(d, n=260): 
    x = np.zeros(int(d * SR))
    for _ in range(int(n * d)): i = int(R.random() * (len(x) - 1500)); x[i:i + 1200] += bp(R.standard_normal(1200), 900, 3200) * np.exp(-np.arange(1200) / 160) * R.uniform(.2, 1)
    return fade(norm(x), .4, .7)
def pages(d, n): 
    x = np.zeros(int(d * SR))
    for _ in range(n): q = noise(.16) * np.sin(np.pi * T(.16) / .16) ** 2; i = int(R.random() ** 1.4 * (len(x) - len(q))); x[i:i + len(q)] += hp(q, 1500) * R.uniform(.2, 1)
    return norm(x)
def heart(): t = T(.6); g = lambda s, a: a * np.sin(2 * np.pi * 54 * (t - s).clip(0)) * np.exp(-(t - s).clip(0) * 16) * (t >= s); return norm(g(0, 1) + g(.22, .7))  # noqa: E731
def alarm(d=2.2): t = T(d); f = np.where((t % .8) < .4, 620, 465); return fade(norm(lp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 1700)), .03, .2)
def powerdown(d=1.2): t = T(d); return norm(lp(np.sign(np.sin(2 * np.pi * np.cumsum(520 * np.exp(-t * 3.4) + 28) / SR)), 900) * np.exp(-t * 2))
def wind(d): x = noise(d); m = 1 + 14 * lp(noise(d), .8, 1) * 6; return fade(norm(bp(x, 160, 700) * np.clip(m, .35, 1.8)), .6, .8)
def lib(n): w = wave.open(os.path.join(F.ROOT, "assets", "sfx", n + ".wav")); d = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels()).mean(1) / 32768; return norm(resample_poly(d, SR // 100, w.getframerate() // 100))
def voice(n): w = wave.open(os.path.join(A, "lines", n + ".wav")); return np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.0

# ------------------------------------------------------------------ effects, on the picture
S(0, wind(14.8), .10); S(0, whoosh(2.2, 120, 1500), .5); S(.1, roar(1.8), .22, -.4); S(1.9, whoosh(1.2), .32); S(4.0, whoosh(1.6), .28); [S(.1 + k * .42, flap(), .30, -.3 + .05 * k) for k in range(9)]; S(2.2, crowd(4.0), .10)
S(6.3, crowd(8.4), .12); S(6.4, fire(2.1), .20, -.2); S(8.4, thunder(2.2), .24, .2); S(8.7, zap(.6), .10); S(9.6, zap(.4), .08); S(10.5, whoosh(1.5), .25); S(10.8, pages(2.0, 14), .12, .3); S(12.8, shimmer(1.4, "D5"), .07, .3); S(12.6, whoosh(.9), .2)
S(14.5, whoosh(1.9, 160, 2000), .36); S(14.7, wind(3.4), .12); S(16.05, boom(), .5); S(16.05, shimmer(1.2, "A4"), .13); S(18.0, crowd(3.4), .08); S(19.15, shimmer(1.2, "F5"), .13); S(19.4, voice("y2"), .16, .2); S(21.4, whoosh(2.0, 160, 2200), .3); S(21.5, wind(4.4), .10); S(23.55, boom(), .45); S(23.55, shimmer(1.8, "D5"), .13)
S(25.9, crowd(2.8), .13); S(28.5, boom(1.4), .40); S(29.0, hum(1.6, 147), .10); S(31.2, riser(.8), .24); S(32.0, boom(), .85); S(32.0, fire(3.3), .55); S(32.0, whoosh(1.0, 100, 1800), .5); S(33.6, crowd(1.8, 1.4), .24); S(33.7, voice("y3"), .20, -.4); S(33.9, voice("y2"), .16, .4)
S(35.2, riser(.8), .24); S(36.0, thunder(3.4), .85); [S(36.1 + k * .36, zap(.45), .24, (-1) ** k * .4) for k in range(8)]; S(37.7, crowd(1.7, 1.4), .24); S(37.8, voice("y1"), .20, .4)
S(39.1, riser(.8), .24); S(39.95, boom(), .75); S(39.95, ice(2.6), .42); S(40.6, roar(2.0), .40); [S(40.8 + k * .5, flap(), .34) for k in range(9)]; S(42.4, crowd(3.0, 1.6), .42); S(42.4, claps(3.0), .20); S(42.5, voice("y1"), .30, -.4); S(42.7, voice("y2"), .28, .4); S(42.9, voice("y3"), .28); S(43.5, roar(1.6), .25)
S(45.4, crowd(5.6, .5), .05); S(51.3, hum(1.2, 110), .16); S(52.3, powerdown(1.3), .26); S(53.0, wind(2.0), .05); S(54.2, boom(1.4), .28); S(56.2, boom(1.4), .34)
S(57.4, voice("x1"), .24, -.45); S(58.9, voice("x2"), .30, .45); S(59.2, voice("x3"), .28, -.2); S(57.4, crowd(5.6, 1.1), .12); S(63.4, crowd(2.0, .5), .04); S(64.25, shimmer(.9, "D4", 0), .14); S(64.3, hum(1.3, 73), .22); [S(63.5 + k * .8, heart(), .40) for k in range(3)]
S(65.6, wind(2.0), .16); S(65.7, K.bell(196, 1.0, 2.6), .12); S(69.45, shimmer(1.0, "D4"), .12); S(70.5, lib("ac_stone_door_0"), .42); S(67.5, wind(5.7), .05); S(73.1, whoosh(2.2, 140, 1800), .30); S(73.3, shimmer(2.0, "A4"), .08); S(73.4, pages(4.2, 34), .11); [S(75.8 + k * .33, lib("metal_%d" % (k % 5)), .07, -.3) for k in range(6)]
S(77.7, hum(3.0, 73), .16); [S(77.9 + k * .75, heart(), .42) for k in range(4)]; S(79.9, riser(.95), .28); S(80.8, boom(), .8); S(80.85, pages(2.2, 170), .38); S(80.85, whoosh(1.6, 200, 3200), .42); S(80.9, shimmer(2.2, "D5"), .14); S(81.7, wind(4.2), .10)
S(86.3, shimmer(1.6, "D4"), .15); S(86.4, hum(8.2, 73), .22); S(87.2, boom(), .55); S(87.4, lp(noise(7.0), 90) * 6 * np.linspace(.3, 1, int(7 * SR)), .35); [S(88.1 + i * .16, whoosh(.6, 300 + i * 120, 2600 + i * 300), .28, (-1) ** i * .5) for i in range(7)]; S(88.2, fire(2.2), .2, -.5); S(88.4, ice(2.2), .16, .5); S(88.7, zap(.6), .2); S(90.0, whoosh(2.2, 180, 2600), .3); S(91.9, thunder(2.6), .3); S(91.4, riser(3.2), .34); [S(92.0 + k * .5, zap(.4), .16, (-1) ** k * .5) for k in range(5)]
S(94.68, boom(), 1.0); S(94.7, thunder(3.2), .6); S(94.7, alarm(2.7), .10); S(97.6, boom(), .5); S(97.65, shimmer(1.6, "D5"), .14); S(97.8, crowd(2.4, .6), .12); S(103.0, riser(.75), .2); S(103.75, boom(), .55); S(103.75, shimmer(1.2, "D5"), .15); S(104.9, whoosh(1.0), .3); S(105.0, hum(1.7, 73), .2)
S(106.7, thunder(3.4), .55); S(106.7, wind(13.4), .13); S(108.2, thunder(2.8), .34, .4); S(109.32, boom(1.6), .5); S(112.5, whoosh(1.0, 90, 700), .24); S(113.7, hum(6.3, 55), .22); S(113.7, boom(1.6), .4); S(114.4, wind(3), .1); S(118.2, riser(1.9), .30); [S(114.6 + k * .95, heart(), .45) for k in range(6)]
[S(66.0 + k * .333, lib("step_concrete_%d" % (k % 5)), .13) for k in range(5, 13)]; [S(45.5 + k * .333, lib("step_tile_%d" % (k % 5)), .16) for k in range(13)]; [S(61.0 + k * .333, lib("step_tile_%d" % (k % 5)), .14) for k in range(7)]; [S(109.5 + k * .125, lib("step_concrete_%d" % (k % 5)), .06 + .006 * k) for k in range(18)]

# ------------------------------------------------------------------ the score, D minor: a theme that starts small and ends huge
CH = dict(K.CH); CH["Cm"] = ("C2", "G2", "Eb3", "G3", "C4", "Eb4"); m = MUS
def chord(t, d, c, g=1.0, br=0.0, choir=0.0):
    for i, n in enumerate(CH[c]): m.add(t, K.strings(hz(n), d, .15 * g * (1.2 if i < 2 else 1)), (-.5, .5, -.3, .1, .3, -.1)[i])
    m.add(t, K.strings(hz(CH[c][0]) / 2, d, .2 * g, bright=500))
    if br: [m.add(t, K.brass(hz(n), d * .9, .17 * br), .25) for n in CH[c][:4]]
    if choir:                                              # "aah": saws through three vowel bands
        for n, p in zip(CH[c][2:], (-.6, .6, -.25, .25)): x = K.saws(hz(n) * 2, d + .5, 5, .008, .006); m.add(t, (bp(x, 600, 900) + .7 * bp(x, 1000, 1350) + .3 * bp(x, 2500, 3100)) * K.env(d + .5, .25, .5) * .30 * choir, p)
def ost(t0, t1, cs, per, step, g=1.0, pat=(2, 4, 5, 4)):
    k, t = 0, t0
    while t < t1 - .04:
        c = CH[cs[int((t - t0) / per + 1e-6) % len(cs)]]; m.add(t, K.spicc(hz(c[pat[k % len(pat)]]) * 2, .36 * g * (1.35 if k % 4 == 0 else .85)), -.35); m.add(t, K.spicc(hz(c[2 if k % 2 else 0]), .3 * g), .4); k += 1; t = t0 + k * step
def drums(ts, g=1.0, f=55): [m.add(t, K.drum(f, .75 * g)) for t in ts]
def tune(t, notes, g=1.0, kind=K.brass):
    for n, d in notes:
        if n: m.add(t, kind(hz(n), d, .3 * g), .2); m.add(t, K.strings(hz(n) * 2, d, .11 * g), -.2)
        t += d
def bells(t, ns, step, g=.12): [m.add(t + k * step, K.bell(hz(n), g), .3 * (-1) ** k) for k, n in enumerate(ns) if n]
def block(t0, t1, cs, g0, g1, br0=0, br1=0, choir=0, div=0, og=.8, dr=0):
    q = (t1 - t0) / len(cs)
    for i, c in enumerate(cs):
        u = i / max(1, len(cs) - 1); chord(t0 + i * q, q, c, g0 + (g1 - g0) * u, br0 + (br1 - br0) * u, choir)
        if dr: drums([t0 + i * q + k * q / dr for k in range(dr)], .5 + .5 * (g0 + (g1 - g0) * u), 50)
    if div: ost(t0, t1, cs, q, q / div, og)
    return q
THEME = [("D4", 2), ("A4", 2), ("G4", 1), ("F4", 1), ("E4", 2), ("F4", 2), ("D5", 2), ("C5", 1), ("Bb4", 1), ("A4", 4)]
th = lambda t, q, g, kind=K.brass, n=99: tune(t, [(a, b * q) for a, b in THEME[:n]], g, kind)  # noqa: E731
# 1 wonder: flying over Eldoria
m.add(0, K.cymbal(2.4, .26, False)); drums([0], 1.2, 44); q = block(0, 6.3, ["Dm", "Bb", "F", "C"], .85, .9, .6, .7, .5, 6, .55, 2); th(0, q / 4, .75, n=9)
q = block(6.3, 14.7, ["Dm", "F", "Gm", "Bb", "F", "A"], .55, .75, .1, .4, 0, 6, .75, 1); bells(6.6, ["D5", "F5", "A5", "D5", "G5", "Bb4", "D5", "F5", "A5", "C5", "E5", "C#5"], .68, .10)
m.add(14.1, K.cymbal(1.9, .26)); block(14.7, 16.05, ["Bb"], .8, .8, .5, .5, .4, 6, .7, 2); drums([16.05, 16.4], 1.3, 44); m.add(16.05, K.cymbal(2.4, .3, False)); chord(16.05, 1.95, "D", 1.1, 1.0, .9); tune(16.05, [("D4", .45), ("A4", .45), ("D5", 1.0)], 1.0)
block(18.0, 21.45, ["Bb", "Gm"], .45, .5); bells(18.3, ["D5", "F5", "Bb4", "F5", "D5", "G5", "D5", "Bb4"], .42, .10); m.add(22.4, K.cymbal(1.15, .3)); block(21.45, 23.55, ["Gm", "A"], .7, .9, .4, .7, .3, 6, .85, 2); chord(23.55, 2.3, "Dm", 1.05, .9, .9); drums([23.55, 24.7], 1.2, 44)
# 2 the Awakening
q = block(25.9, 28.4, ["Dm", "Bb"], .5, .6, .1, .2, .5); drums([28.5], 1.2, 42); chord(28.5, 2.2, "Gm", .8, .5, .4); ost(30.0, 32.0, ["A"], 2, .167, .6)
for a, b, cs in ((32.0, 35.2, ["Dm", "Bb", "Gm"]), (36.0, 39.1, ["Gm", "F", "Bb"]), (39.95, 45.4, ["Dm", "Bb", "F", "C", "D"])):
    m.add(a - .85, K.cymbal(.85, .28)); m.add(a, K.cymbal(2.0, .26, False)); q = block(a, b, cs, .95, 1.05, .8, 1.0, .6, 6, .9, 2)
tune(32.0, [("D4", .8), ("A4", .8), ("F4", .8), ("G4", .8)], .8); tune(36.0, [("G4", .8), ("D5", .8), ("C5", .7), ("Bb4", .8)], .85); th(39.95, .34, .95); chord(35.2, .8, "A", .5); chord(39.1, .85, "A", .5)
# 3 nobody: a lonely tune, then nothing
block(45.4, 50.1, ["Dm", "Gm"], .34, .38); bells(45.8, ["D5", "A5", "G5", "F5", "E5", "F5", "D5", "C#5"], .56, .13); chord(50.1, 2.2, "Edim", .40); ost(50.4, 52.3, ["Edim"], 2, .3167, .35); chord(54.2, 3.0, "Dm", .42, .2); drums([54.2, 56.2], .9, 40)
block(57.2, 61.1, ["Gm", "Edim"], .34, .36); block(61.1, 64.25, ["Bb", "A"], .42, .40); tune(61.2, [("D4", .9), ("F4", .5), ("E4", .8), ("C#4", .8)], .28, K.strings); chord(64.3, 1.4, "Dm", .6, .35, .5); drums([64.3], 1.0, 40)
# 4 the forbidden library: a mystery that opens up
chord(65.6, 2.0, "Dm", .42, 0, .5); block(67.5, 70.6, ["Dm", "Edim"], .34, .40); bells(67.8, ["D5", "F5", "Eb5", "A4", "D5", "G5", "E5", "C#5"], .38, .10); m.add(69.5, K.cymbal(1.2, .2)); chord(70.6, 2.6, "Gm", .6, .3, .5)
m.add(72.2, K.cymbal(1.0, .24)); drums([73.2], 1.2, 44); q = block(73.2, 77.7, ["Dm", "F", "Bb", "C"], .85, .9, .6, .7, .9, 4, .5, 1); th(73.2, q / 4, .55, n=9)
chord(77.7, 3.0, "Edim", .40, 0, .3); m.add(79.9, K.cymbal(.95, .3)); drums([80.9, 81.4], 1.3, 42); m.add(80.9, K.cymbal(2.2, .3, False)); chord(80.9, 1.3, "Dm", 1.05, 1.0, 1.0); block(82.2, 86.0, ["Dm", "Edim"], .28, .30, 0, 0, .25)
# 5 the first magic: the biggest climb in the film
q = block(86.0, 94.6, ["Dm", "Bb", "Gm", "F", "C", "Bb", "Gm", "A"], .55, 1.15, .2, 1.15, .8, 6, .95, 2); th(88.15, q / 4 * 1.0, .9); drums(np.arange(90.3, 94.5, q / 4), .7, 60); m.add(92.6, K.cymbal(2.0, .36))
drums([94.68, 95.1, 95.9, 96.7], 1.4, 42); m.add(94.68, K.cymbal(2.6, .34, False)); block(94.68, 97.55, ["Dm", "Edim"], 1.0, .95, 1.0, 1.0, 1.0, 8, .8); chord(97.6, 2.5, "D", 1.0, .9, 1.0); drums([97.6], 1.3, 44); block(100.3, 103.75, ["Bb", "Gm"], .45, .5, .1, .2, .6); bells(100.6, ["D5", "A5", "G5", "F5", "E5", "F5", "D5"], .45, .10)
chord(103.75, 1.2, "Dm", .9, .8, .9); drums([103.75], 1.2, 42); m.add(104.0, K.cymbal(1.0, .28)); chord(104.95, 1.6, "D", 1.1, 1.1, 1.1); drums([104.95, 105.5, 106.05], 1.2, 48); tune(104.95, [("A4", .4), ("D5", 1.1)], 1.0)
# 6 the enemy wakes: low, slow, then it closes in and stops dead
chord(106.7, 2.1, "Cm", .8, .8, .5); drums([106.7, 107.7], 1.2, 38); chord(108.75, 1.7, "Edim", .40); ost(109.4, 112.4, ["Dm", "Cm"], 1.5, .1875, .55, (2, 3, 2, 4)); chord(109.4, 3.0, "Dm", .4); block(112.4, 116.0, ["Cm", "Dm"], .5, .6, .35, .5, .6); tune(112.6, [("D4", 1.0), ("Eb4", 1.0), ("C4", 1.4)], .35)
q = block(116.0, BLACK, ["Gm", "Edim", "A"], .45, .62, .2, .4, .5); drums(np.arange(116.0, BLACK - .1, .69), .75, 42); ost(118.2, BLACK, ["A"], 2, .1625, .7); m.add(BLACK - 1.6, K.cymbal(1.55, .30))
b = K.reverb(m.b, 2.6, .34); i = int(BLACK * SR); k = int(.06 * SR); b[i - k:i] *= np.linspace(1, 0, k)[:, None]; b[i:] = 0
e = K.Mix(END); [(e.add(BLACK + .3, K.strings(hz(x), 1.0, .16, .02)), e.add(BLACK + .3, K.brass(hz(x), .8, .22, .02), .2)) for x in CH["Dm"][:5]]; e.add(BLACK + .3, K.drum(40, 1.4, 1.6)); b += K.reverb(e.b, 2.0, .35); MUS = b[:N]
fx = K.reverb(SFX.b, 1.8, .16); i = int(BLACK * SR); fx[i:] *= np.exp(-np.arange(len(fx) - i) / SR * 14)[:, None]; SFX = fx[:N]

# ------------------------------------------------------------------ voices + caption times
import narrate as NA  # noqa: E402
al = NA.aligner(); words = []; VO = K.Mix(END)
for name, who, text, _ in ML.LINES:
    if name not in F.LINES: continue
    at = F.LINES[name][0]; x = voice(name); d = len(x) / SR
    if who != "crystal":                                   # the crystal's words are already lettering in the picture
        toks = text.split()
        try: tm = al(resample_poly(x, 1, 2), toks)
        except Exception as ex: print("aligner", name, ex); tm = [None] * len(toks)
        words += [dict(w=w, t0=round(at + p, 3), t1=round(at + q, 3), line=name) for w, (p, q) in zip(toks, NA.fill(tm, toks, d))]
    VO.add(at, x * {"crystal": 1.15, "book": 1.15, "ancient": 1.1}.get(who, 1.0))
json.dump(sorted(words, key=lambda w: w["t0"]), open(os.path.join(A, "words.json"), "w"), indent=0)
VO = K.reverb(VO.b, 1.2, .05)[:N]
rms = lambda q: math.sqrt((q ** 2).mean() + 1e-12)  # noqa: E731
e = np.sqrt(fftconvolve(VO.mean(1) ** 2, np.ones(4800) / 4800, "same").clip(0)); g = (e > .012).astype(float); g = fftconvolve(g, np.hanning(9600) / np.hanning(9600).sum(), "same").clip(0, 1); on = g > .5
clean = lambda q: np.stack([hp(z - .4 * lp(z, 75, 1), 32) for z in q.T], 1)  # noqa: E731
v = rms(VO[on]); MUS = clean(MUS); SFX = clean(SFX); MUS *= v * .80 / rms(MUS); SFX *= v * .62 / rms(SFX)
loud = np.zeros(N)                                         # lines spoken over the biggest moments: everything else steps further back
for q in ("n1a", "c2a", "c2b", "c2c", "c5a", "c5b"): loud[int((F.LINES[q][0] - .1) * SR):int((F.LINES[q][0] + F.envelope(q)[0] + .1) * SR)] = 1
loud = fftconvolve(loud, np.hanning(9600) / np.hanning(9600).sum(), "same").clip(0, 1); bed = MUS * (1 - (.66 + .15 * loud) * g)[:, None] + SFX * (1 - (.62 + .19 * loud) * g)[:, None]; mix = np.tanh((VO + bed) * 1.05)
with wave.open(os.path.join(A, "premaster.wav"), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix * .9, -1, 1) * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(A, "premaster.wav"), "-af", "loudnorm=I=-14:TP=-1.2:LRA=11,aresample=48000,apad,atrim=0:%g" % END, "-ar", "48000", os.path.join(A, "final_audio.wav")], check=True)
db = lambda q: 20 * math.log10(rms(q))  # noqa: E731
print("music by scene (dB):", [round(db(MUS[int(p * SR):int(q * SR)]), 1) for p, q in zip(ST, ST[1:])])
sp, bg = bp(VO.mean(1), 300, 3400), bp(bed.mean(1), 300, 3400); bad = 0
for name, (at, _) in F.LINES.items():
    a, z = int(at * SR), int((at + F.envelope(name)[0]) * SR); q = 20 * math.log10(rms(sp[a:z]) / rms(bg[a:z])); bad += q < 7; print("  %-4s voice over background %5.1f dB%s" % (name, q, "  TOO BURIED" if q < 7 else ""))
print("SOUND READY", len(words), "words,", bad, "buried lines")
