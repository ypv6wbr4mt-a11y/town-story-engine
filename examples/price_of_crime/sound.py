"""Makes the whole soundtrack from scratch (numpy): storm, sirens, helicopters, screens, film score, voices.
-> audio/words.json (caption times), audio/final_audio.wav (stereo, 120.0 s). Run after make_lines.py and film.py."""
import glob, json, math, os, subprocess, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "audio_tools")]
import film as F  # noqa: E402
SR = 48000; N = int(F.END * SR); A = os.path.join(F.CLIP, "audio"); R = np.random.RandomState(5); LIB = os.path.join(F.ROOT, "assets", "sfx")
def T(d): return np.arange(int(d * SR)) / SR
def filt(x, kind, f, o=2): return sosfilt(butter(o, f, kind, fs=SR, output="sos"), x)
lp = lambda x, f, o=2: filt(x, "low", f, o)  # noqa: E731
hp = lambda x, f, o=2: filt(x, "high", f, o)  # noqa: E731
bp = lambda x, a, b, o=2: filt(x, "band", [a, b], o)  # noqa: E731
noise = lambda d: R.randn(int(d * SR))  # noqa: E731
def norm(x, p=1.0): return x * p / (np.abs(x).max() + 1e-9)
def saw(f, d, det=(0, .004, -.004)):
    t = T(d); return sum(2 * ((f * (1 + q) * t + R.rand()) % 1) - 1 for q in det) / len(det)
def adsr(d, a, r): t = T(d); return np.minimum(1, t / a) * np.minimum(1, np.maximum(0, (d - t) / r))
IR = np.stack([hp(noise(2.6) * np.exp(-T(2.6) * 2.6), 180) for _ in range(2)]); IR /= np.sqrt((IR ** 2).sum(1, keepdims=True))
def verb(st, wet): return st + wet * np.stack([fftconvolve(st[i], IR[i])[:st.shape[1]] for i in range(2)])
MUS, SFX, VO = (np.zeros((2, N)) for _ in range(3))
def put(bus, x, t, g=1.0, pan=0.0):
    x = np.atleast_2d(x); x = np.repeat(x, 2, 0) if len(x) == 1 else x; i = int(t * SR)
    if i < 0: x = x[:, -i:]; i = 0
    n = min(x.shape[1], N - i)
    if n > 0: bus[0, i:i + n] += x[0, :n] * g * min(1, 1 - pan); bus[1, i:i + n] += x[1, :n] * g * min(1, 1 + pan)

# ------------------------------------------------------------------ sounds
def thunder(d=4.5, near=1.0):
    t = T(d); crack = hp(noise(d), 900) * np.exp(-t * 13) * near; body = lp(noise(d), 220, 3) * 5 * (np.exp(-t * 1.1) * (.6 + .4 * np.abs(lp(noise(d), 5, 1) * 60).clip(0, 1.6))); sub = np.sin(2 * np.pi * np.cumsum(38 + 26 * np.exp(-t * 3)) / SR) * np.exp(-t * 1.7) * .8
    return norm(np.tanh(1.3 * (crack * .9 + body * np.minimum(1, t / .015) + sub)))
def braam(f=36.7, d=2.6):
    t = T(d); x = saw(f, d) + .9 * saw(f * 2, d) + .5 * saw(f * 3, d) + .35 * saw(f * 4, d); w = np.minimum(1, t / .03) * np.exp(-t * 1.25); y = lp(x, 900) * w * .6 + lp(x, 240) * w; return norm(np.tanh(2.2 * y))
def boom(d=1.8): t = T(d); return norm(np.sin(2 * np.pi * np.cumsum(32 + 70 * np.exp(-t * 16)) / SR) * np.exp(-t * 2.6) + lp(noise(d), 500) * np.exp(-t * 22) * 2)
def taiko(): t = T(.5); return norm(np.sin(2 * np.pi * np.cumsum(58 + 60 * np.exp(-t * 26)) / SR) * np.exp(-t * 9) + bp(noise(.5), 200, 1400) * np.exp(-t * 40))
def riser(d): t = T(d); u = t / d; x = noise(d); y = sum(bp(x, 300 * 2 ** (k * .9), 520 * 2 ** (k * .9)) * np.exp(-((u * 5 - k) ** 2)) for k in range(6)); return norm(y * u ** 2 + .35 * np.sin(2 * np.pi * np.cumsum(180 + 700 * u ** 2) / SR) * u ** 2)
def whoosh(d=.7): t = T(d); return norm(bp(noise(d), 250, 2600) * np.sin(np.pi * t / d) ** 3)
def siren(d): t = T(d); f = 640 + 330 * np.sin(2 * np.pi * .42 * t); x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .5; return norm(bp(x, 400, 1900) * adsr(d, .8, .8))
def heli(d): t = T(d); b = np.exp(-((t * 11.5) % 1) * 9); return norm(lp(noise(d), 420) * 4 * b + .5 * np.sin(2 * np.pi * 62 * t) * b + .15 * lp(noise(d), 1500)) * adsr(d, .7, .7)
def zap(d=.35): t = T(d); return norm((np.sign(np.sin(2 * np.pi * 100 * t)) * bp(noise(d), 800, 7000) + .4 * np.sign(np.sin(2 * np.pi * 50 * t))) * (R.rand(int(d * 40) + 1)[(t * 40).astype(int)] > .4) * np.exp(-t * 5))
def blip(f, d=.12): t = T(d); return np.sin(2 * np.pi * f * t) * np.exp(-t * 22) * np.minimum(1, t / .002)
def alarm(d=1.4): t = T(d); f = np.where((t * 4) % 1 < .5, 740, 555); return norm(lp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 1800) * adsr(d, .01, .15))
def powerdown(d=.9): t = T(d); return norm(lp(saw(1, d) * 0 + np.sign(np.sin(2 * np.pi * np.cumsum(520 * np.exp(-t * 4) + 28) / SR)), 900) * np.exp(-t * 2.4))
def ring(d=1.0): t = T(d); return norm((np.sin(2 * np.pi * 880 * t) + np.sin(2 * np.pi * 1108 * t)) * (np.sin(2 * np.pi * 20 * t) > 0) * adsr(d, .01, .05)) * ((t % 1.4) < .9)
def buzz(d=.8): t = T(d); return norm(lp(np.sign(np.sin(2 * np.pi * 155 * t)), 700)) * adsr(d, .02, .05)
def heart(): t = T(.6); g = lambda s, a: a * np.sin(2 * np.pi * 52 * (t - s).clip(0)) * np.exp(-(t - s).clip(0) * 17) * (t >= s); return norm(g(0, 1) + g(.22, .7))  # noqa: E731
def crowd(d, bright=1): x = noise(d); t = T(d); m = 1 + .3 * lp(noise(d), 6, 1) * 40; y = sum(bp(x * R.uniform(.7, 1), f, f * 1.35) * g for f, g in ((330, 1), (620, 1.2), (1050, .9 * bright), (1900, .5 * bright), (2900, .25 * bright))); return norm(y * m.clip(.3, 1.8)) * adsr(d, .5, .6)
def coins(): x = np.zeros(int(.9 * SR)); [x.__setitem__(slice(i, i + int(.25 * SR)), x[i:i + int(.25 * SR)] + blip(f, .25) * .5) for i, f in ((int(R.rand() * .55 * SR), R.uniform(2900, 5200)) for _ in range(12))]; return norm(x)
def paper(d=.4): t = T(d); return norm(hp(noise(d), 1800) * (.3 + np.abs(lp(noise(d), 30, 1) * 25)).clip(0, 2) * np.sin(np.pi * t / d) ** .7)
def lib(name):
    p = os.path.join(LIB, name + ".wav"); w = wave.open(p); d = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels()).mean(1) / 32768; return norm(resample_poly(d, SR // 100, w.getframerate() // 100))

# ------------------------------------------------------------------ storm: rain bed (muffled indoors) + thunder on every lightning
def bed():
    d = F.END; x = np.stack([hp(noise(d), 500) for _ in range(2)]); hiss = np.stack([lp(c, 7500) for c in x]); low = np.stack([lp(noise(d), 700) * 1.6 for _ in range(2)])
    inside = dict(s03=1, s05b=1, s06=1, s07=2, s09=1, s10=1); t = np.arange(N) / SR; a, b = np.zeros(N), np.zeros(N)
    for p in F.PARTS: k = inside.get(p["id"], 0); m = (t >= p["t"][0]) & (t < p["t"][1]); a[m], b[m] = [(.050, .040), (.009, .050), (.001, .012)][k]
    k = np.ones(2400) / 2400; a, b = fftconvolve(a, k, "same"), fftconvolve(b, k, "same"); f = np.ones(N); f[t < .42] = .25; f[t > 118.3] = np.exp(-(t[t > 118.3] - 118.3) * 1.6); return (hiss * a + low * b) * f
SFX += bed()
for p in F.PARTS:
    inside = p["set"] in ("penthouse", "hqroom", "office")
    for q in p["web"].get("lightning", []):
        lt, k = q; th = thunder(4.2, k if not inside else .35); th = lp(th, 900) if inside else th; put(SFX, th, p["t"][0] + lt + (.0 if k >= .8 else .16), (.62 if k >= .8 else .34) * (.8 if inside else 1), R.uniform(-.35, .35))
S = lambda x, t, g=1.0, pan=0.0: put(SFX, x, t, g, pan)  # noqa: E731
S(thunder(3.0), .05, .55); S(whoosh(1.6), 2.0, .22); S(whoosh(2.1), 4.0, .30); S(whoosh(1.0), 6.0, .20); S(siren(5.5), 5.2, .075, .3); S(heli(6.5), 2.8, .12, -.3)
S(zap(.6), 8.5, .30); S(boom(), 8.55, .60); S(alarm(.5) * 0 + 0, 0)
for k in range(5): S(blip(660 + k * 110, .2), 13.15 + k * .38, .16); S(taiko(), 13.15 + k * .38, .28)
S(crowd(9.6), 12.0, .17); S(crowd(4.0, 1.6), 17.0, .15); S(coins(), 16.9, .15); S(coins(), 18.6, .12, .3); S(siren(3), 12.4, .03, -.5)
for k in range(12): S(blip(1500 + 90 * k, .05), 21.9 + k * .1, .07)
S(lib("ui_confirm_1"), 23.2, .16); S(buzz(.55), 24.2, .13); S(ring(.9), 24.2, .11); S(lib("ui_toggle_1"), 25.3, .2)
S(heli(3.0), 40.75, .08, .3); S(siren(2.4), 40.75, .06, -.3); S(lib("door_open_0"), 47.2, .28, -.4); S(paper(), 48.6, .16); S(paper(.35), 51.3, .24); S(boom(), 54.4, .34)
S(whoosh(2.0), 61.0, .26); S(powerdown(1.8), 61.0, .16); S(lib("metal_heavy_1"), 62.85, .24); [S(blip(1240 + 200 * (k % 3), .09), 63.2 + k * .47, .035, .5 - (k % 3) * .5) for k in range(17)]
S(crowd(1.0), 71.5, .10); S(zap(.4), 72.25, .36); S(powerdown(1.1), 72.4, .42); S(zap(.3), 73.75, .3); S(boom(), 73.85, .75); S(alarm(1.6), 73.9, .15); S(crowd(5.6, .6), 74.4, .10); S(alarm(.8), 80.6, .05); S(siren(4), 77.6, .045, .4)
S(lib("door_open_1"), 82.4, .24, .4); S(paper(.45), 92.2, .24); S(boom(), 93.25, .26); S(paper(.6), 96.45, .34); S(boom(), 96.6, .5)
S(crowd(2.2, .6), 100.75, .07); S(zap(.5), 102.75, .36); S(boom(), 103.05, .7); S(alarm(1.5), 103.1, .15); S(crowd(2.6, .5), 104.6, .09); S(heli(5.6), 104.6, .15, .2); S(siren(5), 105.2, .06, -.4)
S(ring(1.0), 110.0, .15); S(buzz(.8), 110.0, .18); S(lib("ui_toggle_2"), 110.95, .2)
for k in range(11): S(heart(), 111.3 + k * (.80 - .018 * k), .22 + .02 * k)
S(riser(1.15), 116.15, .20); S(thunder(3.0), 117.34, .55)
SURF = dict(alley="step_concrete", city="step_concrete", hqroom="step_tile", office="step_carpet")
for p in F.PARTS:
    d = json.load(open(os.path.join(F.CLIP, "web", p["id"] + ".json")))
    for e in d["events"]:
        if "step" in e["name"] or e["name"] in ("contact", "land"): S(lib("%s_%d" % (SURF.get(p["set"], "step_tile"), R.randint(5))), p["t"][0] + e["t"], .16)

# ------------------------------------------------------------------ the score (D minor), one idea per scene, a hit on every cut
def nt(m): return 440 * 2 ** ((m - 69) / 12)
def pad(ms, d, br=700): return sum(np.stack([lp(saw(nt(m), d, (0, .006, -.005)), br), lp(saw(nt(m), d, (.003, -.007, .001)), br)]) for m in ms) / len(ms) * adsr(d, min(1.0, d / 3), .7)
def spic(m, g=1): d = .22; t = T(d); return lp(saw(nt(m), d), 1500 + 900 * g) * np.exp(-t * 15) * np.minimum(1, t / .004)
def bell(m, d=2.6): t = T(d); return sum(a * np.sin(2 * np.pi * nt(m) * k * t) * np.exp(-t * q) for k, a, q in ((1, 1, 1.6), (2.01, .35, 2.6), (3.9, .15, 5)))
M = lambda x, t, g=1.0, pan=0.0: put(MUS, x, t, g, pan)  # noqa: E731
#      start   roots (one per bar)     minor/major third  drive 0-3
ST = F.SCENE_T
PLAN = [(ST[0], [38, 34, 41, 33], 2), (ST[1], [34, 41, 38, 33], 3), (ST[2], [38, 37, 34, 33], 1), (ST[3], [43, 38, 34, 41], 0), (ST[4], [38, 38, 34, 36], 2), (ST[5], [38, 34, 33, 33], 1),
        (ST[6], [26 + 12, 37, 36, 33], 2), (ST[7], [38, 39, 34, 33], 3), (ST[8], [34, 33, 31, 33], 1), (ST[9], [38, 36, 34, 33], 2), (ST[10], [38, 41, 43, 45], 3), (ST[11], [38, 37, 36, 33], 0)]
THIRD = {38: 3, 34: 4, 41: 4, 33: 4, 37: 3, 43: 3, 36: 4, 39: 4, 31: 3, 45: 4}
for i, (t0, roots, drv) in enumerate(PLAN):
    t1 = ST[i + 1] if i < 11 else 118.3; bar = (t1 - t0) / 4
    if i: M(riser(.9), t0 - .9, .11)
    M(boom(), t0 + (.42 if i == 0 else 0), .42); M(braam(nt(roots[0] - 12)), t0 + (.42 if i == 0 else 0), .34 if drv > 1 else .22)
    for b, r in enumerate(roots):
        s = t0 + b * bar; th = THIRD[r]; M(pad([r, r + 7, r + 12], bar + .5, 420), s, .20); M(pad([r + 24, r + 24 + th, r + 31], bar + .5, 1100 if drv else 750), s, .075 if drv else .095)
        if drv:
            st = bar / round(bar / .235); k = 0; pat = [0, 7, 12, 7, 0, 7, 12 + th, 7] if drv > 1 else [0, 0, 7, 0]
            while k * st < bar - .01:
                acc = 1.35 if k % 4 == 0 else .8
                if not (i == 0 and b == 0 and k * st < 1.0): M(spic(r + 12 + pat[k % len(pat)], acc), s + k * st, (.10 if drv > 1 else .075) * acc, -.35 if k % 2 else .35)
                if drv > 1 and k % 4 == 0: M(taiko(), s + k * st, .20 if drv == 2 else .28)
                if drv == 3 and k % 4 == 3: M(taiko(), s + k * st, .13, .3)
                k += 1
for k, m in enumerate([74, 77, 81, 79, 74, 77, 82, 81]): M(bell(m), 31.6 + k * 1.15, .07, (-1) ** k * .3)          # Jay's theme
for k, m in enumerate([74, 77, 81]): M(bell(m), 101.0 + k * .55, .06)
for k, m in enumerate([74, 77, 73]): M(bell(m - 12, 3), 110.9 + k * 2.1, .085, (-1) ** k * .4)
t = T(6.6); hs = sum(np.sin(2 * np.pi * nt(m) * t + 3 * np.sin(2 * np.pi * 5.2 * t)) for m in (86, 87, 93)) * (t / 6.6) ** 2; M(norm(hs), 111.7, .05)      # nervous high strings
M(braam(nt(26), 3.0), 117.34, .42); t = np.arange(N) / SR; MUS[:, t > 118.3] *= np.exp(-(t[t > 118.3] - 118.3) * 9)
S(boom(2.6), 118.3, .8); put(SFX, verb(np.repeat(np.atleast_2d(norm(bell(50, 1.6)) * .5), 2, 0), .8), 118.45, .16)
MUS = verb(MUS, .28)

# ------------------------------------------------------------------ voices + caption times
import narrate as NA; import make_lines as ML  # noqa: E402
al = NA.aligner(); words = []
for name, who, text in ML.LINES:
    at = F.LINES[name][0]; w = wave.open(os.path.join(A, "lines", name + ".wav")); x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.0; toks = text.split(); d = len(x) / SR
    try: tm = al(resample_poly(x, 1, 2), toks)
    except Exception as e: print("aligner", name, e); tm = [None] * len(toks)
    tm = NA.fill(tm, toks, d); words += [dict(w=k, t0=round(at + a, 3), t1=round(at + b, 3), line=name) for k, (a, b) in zip(toks, tm)]
    room = dict(chamber=.16, hqroom=.05, penthouse=.07, office=.07, alley=.06).get(next(p["set"] for p in F.PARTS if p["t"][0] <= at < p["t"][1]), .05) if who != "narrator" else .02
    st = np.repeat(np.atleast_2d(np.pad(x, (0, int(1.2 * SR)))), 2, 0); put(VO, verb(st, room), at, 1.0 if who != "unknown" else 1.15)
json.dump(words, open(os.path.join(A, "words.json"), "w"), indent=0)
e = np.sqrt(fftconvolve(VO.mean(0) ** 2, np.ones(4800) / 4800, "same").clip(0)); g = (e > .012).astype(float); g = fftconvolve(g, np.hanning(9600) / np.hanning(9600).sum(), "same").clip(0, 1)
tame = lambda q: np.stack([hp(z - .55 * lp(z, 75, 1), 32) for z in q])  # noqa: E731  (less rumble, so phones play it loud and clear)
MUS, SFX = tame(MUS), tame(SFX); MUS = MUS + .5 * np.stack([bp(z, 250, 2500, 1) for z in MUS])
mix = VO * 1.0 + MUS * (.92 * (1 - .55 * g)) + SFX * (.80 * (1 - .45 * g)); mix = np.tanh(mix * 1.05); mix = np.pad(mix, ((0, 0), (0, 0)))[:, :N]
print("levels dB  voice %.1f  music %.1f  effects %.1f" % tuple(20 * math.log10(np.sqrt((q ** 2).mean())) for q in (VO[:, np.repeat(g[None], 2, 0)[0] > .5], MUS * .92, SFX * .8)))
def save(p, x): w = wave.open(p, "w"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x.T, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
save(os.path.join(A, "premaster.wav"), mix)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(A, "premaster.wav"), "-af", "loudnorm=I=-13.5:TP=-1.2:LRA=11,aresample=48000,apad,atrim=0:%g" % F.END, "-ar", "48000", os.path.join(A, "final_audio.wav")], check=True)
print("SOUND READY", len(words), "words")
sp, bg = bp(VO.mean(0), 300, 3400), bp((MUS * (.92 * (1 - .55 * g)) + SFX * (.80 * (1 - .45 * g))).mean(0), 300, 3400)
for name, who, text in ML.LINES:                                         # the voice must stand clear of everything else (dB, speech band)
    a = int(F.LINES[name][0] * SR); b = a + int(F.envelope(name)[0] * SR); q = 10 * math.log10((sp[a:b] ** 2).mean() / (bg[a:b] ** 2).mean()); print("  %-5s voice over background %5.1f dB%s" % (name, q, "   TOO BURIED" if q < 7 else ""))
