"""Emotional Japanese-style anime theme for "Everyone Has an Element" (instrumental, no singing).
Run: python examples/five_elements/make_song.py <out_dir>   -> theme_song.mp3, theme_instrumental.wav
Add "soft" to keep the gentle opening (piano, flute, koto) flowing for the whole track, with no drums or chorus.
Piano, koto, bamboo flute (shakuhachi style), strings, taiko and a rock band for the chorus, all synthesised here."""
import os, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
SR = 44100; BPM = 104; B = 60 / BPM; BAR = 4 * B
rng = np.random.default_rng(5)
# the melody: (start bar, "midi:beats ..."), 0 = rest. The feeling of each phrase on its right.
L = [
 (4, "65:0.5 67:0.5 69:1.5 67:0.5 65:1 69:0.5 70:0.5 65:3"),  # only one light
 (6, "65:0.5 67:0.5 69:1 72:0.5 69:1.5 67:0.5 65:0.5 67:0.5 69:0.5 67:2"),  # is allowed in this town
 (8, "67:0.5 69:0.5 70:1.5 69:0.5 67:1 65:0.5 67:0.5 69:0.5 65:2.5"),  # I hid my trembling hand
 (10, "65:0.5 67:0.5 70:1.5 69:0.5 67:1 69:1 67:1 69:2"),  # and could tell no one
 (12, "70:1 69:1 70:0.5 72:0.5 70:1 69:0.5 72:0.5 72:1 76:2"),  # then I heard your voice
 (14, "74:1 74:1 72:0.5 70:1.5 73:1 76:3"),  # I won't run any more
 (16, "74:0.5 76:0.5 77:1.5 74:1 72:0.5 72:1 76:1 72:2"),  # o fire, o water, o wind
 (18, "72:1 76:1.5 72:0.5 69:0.5 72:0.5 74:1.5 74:2.5"),  # o earth, o lightning
 (20, "74:0.5 76:0.5 77:1.5 74:1 76:0.5 79:1 76:1 76:2"),  # the stolen colours, now
 (22, "76:1 77:1 76:0.5 73:1 76:0.5 74:0.5 72:0.5 74:3"),  # give back to every heart
 (24, "74:0.5 76:0.5 77:1.5 74:1 72:0.5 72:1.5 76:1.5 72:1"),  # the tears, the pain, all of it
 (26, "72:1 76:1.5 72:0.5 69:0.5 72:0.5 74:1.5 74:2.5"),  # I hold it close and run
 (28, "74:0.5 76:0.5 77:1.5 74:1 76:0.5 79:1 76:1 76:2"),  # break the Stone with these hands
 (30, "76:1 77:1 76:1 73:0.5 76:0.5 74:0.5 76:0.5 74:3"),  # take back the light
 (32, "69:1.5 70:0.5 69:1 67:1 65:1 62:3"),  # five lights
 (34, "62:1.5 65:0.5 64:1 62:1 63:1 68:5"),  # and the sixth... whose?
]
CH = "Bb C Am Dm Dm Bb F C Gm Dm Bb A Gm Am Bb A Bb C Am Dm Bb C A Dm Bb C Am Dm Bb C A Dm Dm Gm Bb Dm".split()
SOFT = "soft" in sys.argv[2:]
if SOFT:                                    # bars 0-7 as in the full song, then the same two parts flow on, and a last chord
    NB = 8 * int((sys.argv[sys.argv.index("soft") + 1:] or [2])[0]) + 4             # "soft 4" = four times round
    CH = CH[:8] * (NB // 8) + CH[:4] + ["Dm"]; L = [(b, L[k][1]) for q in range(0, NB - 4, 8) for b, k in ((q + 4, 0), (q + 6, 1))]
ROOT = dict(A=45, F=41, G=43, C=48, D=50, B=46); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
N = int(((NB + 1 if SOFT else 36) * BAR + 3) * SR)

def filt(x, f, kind, o=2): return sosfilt(butter(o, f, kind, fs=SR, output="sos"), x)
def saw(f, n, det=0): p = (np.arange(n) * f * 2 ** (det / 1200) / SR + rng.random()) % 1; return 2 * p - 1
def env(n, a, r): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.minimum(1, (n / SR - t) / r)
def add(buf, x, t, g=1.):
    i = int(t * SR); m = min(len(x), len(buf) - i)
    if m > 0: buf[i:i + m] += x[:m] * g

def koto(m, d=1.6):                                                        # plucked string (Karplus-Strong)
    n, p = int(d * SR), int(SR / hz(m)); y = np.zeros(n); y[:p] = filt(rng.uniform(-1, 1, p), 6500, "lowpass")
    for i in range(p + 1, n, p): m_ = min(p, n - i); y[i:i + m_] = .4985 * (y[i - p:i - p + m_] + y[i - p - 1:i - p - 1 + m_])
    return y / (np.abs(y).max() + 1e-9) * env(n, .001, .2)

def flute(m, d):                                                           # breathy bamboo flute, slides up into the note
    n = int(d * SR); t = np.arange(n) / SR
    mm = m - .9 * np.exp(-t * 14) + .3 * np.clip((t - .35) / .5, 0, 1) * np.sin(2 * np.pi * 5 * t); ph = 2 * np.pi * np.cumsum(hz(mm)) / SR
    air = filt(rng.normal(size=n), [hz(m) * .8, hz(m) * 2.6], "bandpass")
    return (np.sin(ph) + .28 * np.sin(2 * ph) + .1 * np.sin(3 * ph) + air * .22) * env(n, .06, .14)

def piano(m, d, v=1.):
    n = int(d * SR); t = np.arange(n) / SR; f = hz(m)
    return v * sum(a * np.sin(2 * np.pi * f * k * (1 + .0004 * k * k) * t) * np.exp(-t * (1.3 + .8 * k)) for k, a in ((1, 1), (2, .5), (3, .28), (4, .14), (5, .07))) * env(n, .003, .08)

def band():
    T = {k: np.zeros(N) for k in ("gl", "gr", "bass", "kick", "sn", "hat", "flute", "str", "pno", "koto", "taiko")}
    t = lambda d: np.arange(int(d * SR)) / SR
    kick = np.sin(2 * np.pi * np.cumsum(46 + 110 * np.exp(-t(.35) * 34)) / SR) * np.exp(-t(.35) * 11)
    sn = filt(rng.normal(size=len(t(.35))), 1300, "highpass") * np.exp(-t(.35) * 13) * .5 + np.sin(2 * np.pi * 185 * t(.35)) * np.exp(-t(.35) * 22) * .7
    hh = filt(rng.normal(size=len(t(.09))), 7500, "highpass") * np.exp(-t(.09) * 50)
    cr = filt(rng.normal(size=len(t(2.6))), 4500, "highpass") * np.exp(-t(2.6) * 1.7)
    tk = np.sin(2 * np.pi * np.cumsum(58 + 40 * np.exp(-t(.9) * 16)) / SR) * np.exp(-t(.9) * 4.6)
    def strings(m, tt, d, g, a=.18):
        n = int(d * SR); v = .12 * np.sin(2 * np.pi * 5.2 * np.arange(n) / SR)
        x = sum(2 * ((np.cumsum(hz(m + v + c / 100)) / SR + rng.random()) % 1) - 1 for c in (-10, -3, 4, 11)); add(T["str"], x * env(n, a, .25), tt, g)
    def chug(r, tt, d, side): n = int(d * SR); return add(T["gr" if side else "gl"], sum(saw(hz(r + k), n, c) for k in (0, 7, 12) for c in ((-6, 5) if side else (-4, 8))) * env(n, .006, .06), tt)
    for b, c in enumerate(CH):
        r = ROOT[c[0]]; tri = [0, 3 if c.endswith("m") else 4, 7]; r += (-2 if c == "Bb" and ROOT["B"] == 48 else 0); t0 = b * BAR
        lo = r - 12 if r >= 46 else r                                       # bass root
        sec = "intro" if b < 4 else "v1" if b < 8 else "v2" if b < 12 else "pre" if b < 16 else "chorus" if b < 32 else "outro"
        if SOFT: sec = "outro" if b == NB else "intro" if b % 8 < 4 else "v1"
        full = sec == "chorus"; v = {"intro": .7, "v1": .75, "v2": .85, "pre": .95, "chorus": .8, "outro": .6}[sec]
        up = [r + 12 + k for k in tri] + [r + 24]
        for e in range(4 if sec == "outro" else 8):                          # rolling piano
            stp = B if sec == "outro" else B / 2; add(T["pno"], piano(up[[0, 2, 3, 1, 2, 3, 1, 2][e]], 1.6, v * (1 if e % 4 == 0 else .7)), t0 + e * stp)
        add(T["pno"], piano(lo, 2.6, v), t0)
        if full:
            for q in (0, 1.5, 3): [add(T["pno"], piano(r + 24 + k, 1.2, .55), t0 + q * B) for k in tri]
        if sec != "v1":                                                      # strings: low swell -> high line
            for k in tri: strings(r + 12 + k, t0, BAR, {"intro": .45, "v2": .55, "pre": .8 + .15 * (b - 12), "chorus": 1, "outro": .5}[sec], .5 if sec != "chorus" else .12)
            if full: strings(r + 36 + tri[b % 3], t0, 2 * B, .8); strings(r + 36 + tri[(b + 1) % 3], t0 + 2 * B, 2 * B, .8)
        if sec in ("intro", "v2", "chorus", "outro"):                        # koto flourishes in the hirajoshi scale
            for e, k in enumerate((74, 76, 77, 81) if b % 2 else (81, 77, 76, 74)): add(T["koto"], koto(k), t0 + (2 + e * .5 if sec != "outro" else e) * B, .8 if e % 2 == 0 else .55)
        if sec in ("v2", "pre") or full:
            for e in range(8 if full else 4): n = int((B / 2 if full else B) * .95 * SR); add(T["bass"], (.5 * saw(hz(lo - (12 if lo > 45 else 0)), n) + np.sin(2 * np.pi * hz(lo - (12 if lo > 45 else 0)) * np.arange(n) / SR)) * env(n, .005, .05), t0 + e * (B / 2 if full else B), 1 if full else .7)
        if full:
            for s_ in (0, 1.5, 2, 3.5): add(T["kick"], kick, t0 + s_ * B)
            for s_ in ((1, 3) if b % 4 != 3 else (1, 2.5, 3, 3.5, 3.75)): add(T["sn"], sn, t0 + s_ * B)
            for e in range(8): add(T["hat"], hh, t0 + e * B / 2, .5 if e % 2 else .3)
            if b % 4 == 0: add(T["hat"], cr, t0, .9)
            for side in (0, 1): chug(r - 12 if r >= 48 else r, t0, BAR * .98, side)
            add(T["taiko"], tk, t0, .9); add(T["taiko"], tk, t0 + 2.5 * B, .6)
        elif not SOFT and (sec == "v2" and b >= 10 or sec == "pre"):
            add(T["kick"], kick, t0, .7); add(T["kick"], kick, t0 + 2 * B, .7); add(T["sn"], sn, t0 + 2 * B, .3)
        if b == 14 and not SOFT: [add(T["taiko"], tk, t0 + e * B, .4 + .1 * e) for e in range(4)]
        if b == 15 and not SOFT: [add(T["taiko"], tk, t0 + e * B / 2, .4 + .08 * e) for e in range(8)]; [add(T["sn"], sn, t0 + (2 + e / 4) * B, .1 * e + .1) for e in range(8)]
        if b in (0, 32): add(T["taiko"], tk, t0, .8)
    hook = [(74, .5), (76, .5), (77, 1.5), (74, .5), (72, 1), (72, 1), (76, 1), (72, 2), (72, .5), (72, .5), (76, 1.5), (72, .5), (69, .5), (72, .5), (74, 4)]
    for start in (range(0, NB, 8) if SOFT else (0,)):
        tt = start * BAR
        for m, d in hook: add(T["flute"], flute(m, d * B * .98), tt); tt += d * B
    for m, a, d in () if SOFT else ((81, 23, 1), (84, 23.25, 1), (86, 23.5, 2), (81, 31, 1), (84, 31.25, 1), (86, 31.5, 2), (74, 33.25, 1), (72, 33.5, 2)): add(T["flute"], flute(m, d * B), a * BAR, .7)
    for bar, line in L:                                                    # the tune: flute alone, then flute + strings, then everyone
        tt, notes = bar * BAR, [k.split(":") for k in line.split()]
        for j, (m, d) in enumerate(notes):
            m, d = int(m), float(d) * B
            if m:
                hold = d * (1.0 if j + 1 < len(notes) else .96)
                add(T["flute"], flute(m, hold + .05), tt, 1.0 if SOFT or bar < 16 or bar >= 32 else .75)
                if 8 <= bar < 16 and not SOFT: strings(m - 12, tt, hold + .08, 1.1, .07)
                if 16 <= bar < 32: strings(m, tt, hold + .06, 2.3, .04); strings(m + 12, tt, hold + .06, .9, .05); strings(m - 12, tt, hold + .06, 1.2, .04)
                if bar >= 24 and bar < 32: add(T["koto"], koto(m + 12), tt, .7)
            tt += d
    for m in () if SOFT else (50, 56, 63): strings(m, 35 * BAR, 4, 1.1, .8)                  # the sixth flame: a wrong, dark chord
    gtr = lambda x: filt(filt(np.tanh(filt(x, 120, "highpass") * 1.2), 3600, "lowpass", 4), 90, "highpass")
    T["gl"], T["gr"] = gtr(T["gl"]), gtr(T["gr"]); T["bass"] = np.tanh(filt(T["bass"], 700, "lowpass") * 1.1); T["str"] = filt(filt(T["str"], 4200, "lowpass"), 180, "highpass")
    mx = {"gl": (.07, .1), "gr": (.07, .9), "bass": (.2, .5), "kick": (.5, .5), "sn": (.3, .52), "hat": (.12, .6), "flute": (.17, .42), "str": (.022, .5), "pno": (.13, .45), "koto": (.13, .66), "taiko": (.42, .5)}
    y = np.zeros((N, 2)); send = np.zeros(N)
    for k, (g, q) in mx.items():
        y[:, 0] += T[k] * g * np.cos(q * np.pi / 2) * 1.41; y[:, 1] += T[k] * g * np.sin(q * np.pi / 2) * 1.41
        send += T[k] * g * {"flute": 1, "str": .8, "pno": .6, "koto": .7, "sn": .3, "taiko": .3}.get(k, 0)
    return y + verb(send, 2.4, .35)

def verb(x, d=1.5, wet=.2):
    n = int(d * SR); t = np.arange(n) / SR; o = np.zeros((len(x), 2))
    for c in (0, 1): o[:, c] = fftconvolve(filt(x, 300, "highpass"), filt(rng.normal(size=n) * np.exp(-t * 5 / d), 6000, "lowpass"))[:len(x)]
    return o / (np.abs(o).max() + 1e-9) * np.abs(x).max() * wet

fade = np.ones(N); fade[-int(1.5 * SR):] = np.linspace(1, 0, int(1.5 * SR)); fade = fade[:, None]
ins = band()
rms = lambda x: np.sqrt(np.mean(x[np.abs(x).max(1) > .01] ** 2))
ins *= .2 / rms(ins)
sf.write(OUT + "/theme_instrumental.wav", np.tanh(ins) * fade * .95, SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", OUT + "/theme_instrumental.wav", "-af", "loudnorm=I=-12:TP=-1:LRA=12", "-ar", "44100", "-b:a", "192k", OUT + "/theme_song.mp3"], check=True)
print("song %.1fs" % (N / SR))
