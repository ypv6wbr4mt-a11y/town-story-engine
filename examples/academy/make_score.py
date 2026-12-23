"""Orchestral-style score (instrumental) + sound effects for "In This Academy", made entirely in code: free to use anywhere.
Run after make_plan.py + vo_gaps.py: python examples/academy/make_score.py   -> bounce/clips/academy/audio/music.wav, assets/sfx/ac_*_0.wav"""
import os
import sys
import wave

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SR = 48000
R = np.random.default_rng(7)
N = {n: i for i, n in enumerate("C C# D Eb E F F# G G# A Bb B".split())}


def hz(note):
    return 440 * 2 ** ((N[note[:-1]] + 12 * (int(note[-1]) + 1) - 69) / 12)


def lp(x, f, o=2):
    return sosfilt(butter(o, min(f, SR * .45), "low", fs=SR, output="sos"), x)


def hp(x, f, o=2):
    return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)


def bp(x, a, b):
    return sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x)


def T(d):
    return np.arange(int(d * SR)) / SR


def env(d, a, r, hold=1.0):
    t = T(d)
    return np.clip(t / max(a, 1e-3), 0, 1) ** 1.3 * np.clip((d - t) / max(r, 1e-3), 0, 1) ** 1.3 * hold


def saws(f, d, n=6, det=.006, vib=.0025):
    """n players a little out of tune with each other, each with their own vibrato."""
    t, out = T(d), 0
    for i in range(n):
        ff = f * (1 + det * (i / (n - 1) - .5) * 2)
        ph = 2 * np.pi * ff * t + vib * ff / 5.2 * np.sin(2 * np.pi * (5 + .5 * R.random()) * t + R.random() * 6) + R.random() * 6
        x = (ph / (2 * np.pi)) % 1.0
        dt = ff / SR
        y = 2 * x - 1
        y = np.where(x < dt, y - (2 * x / dt - (x / dt) ** 2 - 1), y)                        # soft corner: no harsh aliasing
        z = (x - 1) / dt
        y = np.where(x > 1 - dt, y - (z ** 2 + 2 * z + 1), y)
        out = out + y
    return out / n


def strings(f, d, g=1.0, a=.18, bright=2600):
    return lp(saws(f, d + .35), min(bright, f * 9)) * env(d + .35, a, .4) * g


def spicc(f, g=1.0, d=.2):
    t = T(d)
    return (lp(saws(f, d, 4, .004, 0), 3400) * np.exp(-t * 15) + bp(R.standard_normal(len(t)), 1500, 5000) * np.exp(-t * 90) * .12) * np.clip(t / .006, 0, 1) * np.clip((d - t) / .02, 0, 1) * g


def brass(f, d, g=1.0, a=.07):
    s = saws(f, d + .2, 4, .003, .0015)
    e = env(d + .2, a, .25)
    return (lp(s, f * 2.5 + 200) * .6 + lp(s, f * 7 + 300) * e ** 2 * .7) * e * g


def bell(f, g=1.0, d=2.2):
    t = T(d)
    return sum(np.sin(2 * np.pi * f * m * t) * a * np.exp(-t * k) for m, a, k in ((1, 1, 2.4), (2.0, .35, 4), (3.98, .3, 7), (6.8, .1, 12))) * g * np.clip(t / .002, 0, 1)


def drum(f=55, g=1.0, d=1.1, snap=.35):
    t = T(d)
    return (np.sin(2 * np.pi * (f * t + f * .9 * (1 - np.exp(-t * 22)) / 22)) * np.exp(-t * 5.2) + lp(R.standard_normal(len(t)), 900) * np.exp(-t * 28) * snap) * g


def cymbal(d, g=.3, swell=True):
    t = T(d)
    return hp(R.standard_normal(len(t)), 4200) * ((t / d) ** 2.6 if swell else np.exp(-t * 2.4)) * np.clip((d - t) / .03, 0, 1) * g


class Mix:
    def __init__(self, dur):
        self.b = np.zeros((int((dur + 3) * SR), 2))

    def add(self, t, x, pan=0.0):
        i = int(t * SR)
        x = x[:max(0, len(self.b) - i)]
        self.b[i:i + len(x), 0] += x * np.cos((pan + 1) * np.pi / 4)
        self.b[i:i + len(x), 1] += x * np.sin((pan + 1) * np.pi / 4)


def reverb(b, secs=2.4, wet=.3, cut=5200):
    t = T(secs)
    out = b.copy()
    for c in (0, 1):
        ir = lp(R.standard_normal(len(t)), cut) * np.exp(-t * 6.0 / secs) * np.clip(t / .015, 0, 1)
        out[:, c] += fftconvolve(b[:, c], ir / np.sqrt((ir ** 2).sum()))[:len(b)] * wet
    return out


def save(path, b, peak=.89):
    b = b / max(1e-9, np.abs(b).max())
    b = np.tanh(b * 1.25) / np.tanh(1.25) * peak
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, "wb") as w:
        w.setnchannels(b.shape[1] if b.ndim > 1 else 1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((b * 32767).astype("<i2").tobytes())
    print(os.path.relpath(path, ROOT), "%.2fs" % (len(b) / SR))


# ---------------------------------------------------------------------------------------------- the score
CH = {"Dm": ("D2", "A2", "D3", "F3", "A3", "D4"), "Bb": ("Bb1", "F2", "D3", "F3", "Bb3", "D4"), "F": ("F2", "C3", "F3", "A3", "C4", "F4"), "C": ("C2", "G2", "E3", "G3", "C4", "E4"),
      "Gm": ("G2", "D3", "G3", "Bb3", "D4", "G4"), "A": ("A1", "E2", "C#3", "E3", "A3", "C#4"), "Edim": ("E2", "Bb2", "E3", "G3", "Bb3", "C#4"), "D": ("D2", "A2", "D3", "F#3", "A3", "D4")}


def score(st, end):
    m = Mix(end)

    def chord(t, d, c, g=1.0, low=True, br=0.0):
        for i, n in enumerate(CH[c]):
            m.add(t, strings(hz(n), d, .15 * g * (1.2 if i < 2 else 1)), (-.5, .5, -.3, .1, .3, -.1)[i])
        if low:
            m.add(t, strings(hz(CH[c][0]) / 2, d, .2 * g, bright=500))
        if br:
            for n in CH[c][:4]:
                m.add(t, brass(hz(n), d * .9, .17 * br), .25)

    def ost(t0, t1, cs, step=.25, g=1.0, per=1.0, pat=(2, 4, 5, 4)):
        """A driving string pattern over the chords cs (one every `per` seconds)."""
        k, t = 0, t0
        while t < t1 - .05:
            c = CH[cs[int((t - t0) / per + 1e-6) % len(cs)]]
            m.add(t, spicc(hz(c[pat[k % len(pat)]]) * (2 if step < .2 else 1), .36 * g * (1.35 if k % 4 == 0 else .85)), -.35)
            m.add(t, spicc(hz(c[2 if k % 2 else 0]), .3 * g), .4)
            k, t = k + 1, t + step

    def drums(ts, g=1.0, f=55):
        for t in ts:
            m.add(t, drum(f, .75 * g))

    def tune(t, notes, g=1.0, kind=brass):
        for n, d in notes:
            if n:
                m.add(t, kind(hz(n), d, .3 * g), .2)
                m.add(t, strings(hz(n) * 2, d, .11 * g), -.2)
            t += d
    # 0-1 grand opening, then it turns dark on "two"
    drums([0, .75, 1.72, 2.5, 3.1], 1.2, 48)
    m.add(0, cymbal(2.5, .3, False))
    chord(0, 1.72, "Dm", 1.1, br=1.1); chord(1.72, st[1] - 1.72, "Bb", 1.1, br=1.0)
    ost(0, st[1], ["Dm", "Dm", "Bb", "Bb"], .25, 1.0, .86)
    tune(0, [("D4", .86), ("A4", .86), ("F4", .8), ("E4", .8)], .8)
    chord(st[1], 1.9, "Gm", .7); chord(st[1] + 1.9, st[2] - st[1] - 1.9, "Edim", .75)
    ost(st[1], st[1] + 2.0, ["Gm"], .5, .7)
    drums([st[1], st[1] + 1, st[1] + 2.3], .7)
    m.add(st[2] - 1.0, cymbal(1.0, .25))
    # 2-5 majestic
    L = st[6] - st[2]
    prog, per = ["Dm", "Bb", "F", "C", "Dm", "Bb", "Gm", "A"], L / 8
    for i, c in enumerate(prog):
        chord(st[2] + i * per, per, c, .85, br=.55)
        drums([st[2] + i * per, st[2] + (i + .5) * per], .8 if i % 2 == 0 else .6)
    ost(st[2], st[6], prog, per / 4, 1.0, per)
    m.add(st[2], cymbal(2.0, .22, False))
    tune(st[2], [("A4", per), ("D5", per * 1.5), ("C5", per * .5), ("A4", per), ("F4", per), ("G4", per * .5), ("F4", per * .5), ("E4", per * 2)], .7)
    # 6-7 his turn: heartbeat, one low note, a lonely bell
    for t in np.arange(st[6], st[8] - .2, .92):
        m.add(t, drum(44, .8, .5, .1)); m.add(t + .22, drum(44, .5, .5, .1))
    chord(st[6], st[7] - st[6], "Dm", .42); chord(st[7], st[8] - st[7], "Edim", .5)
    for i, n in enumerate(("D5", "A5", "F5", "E5", "D5", "C#5", "Bb4", "A4", "G4", "C#5")):
        if st[6] + i * .5 < st[8]:
            m.add(st[6] + i * .5, bell(hz(n), .13), .3 if i % 2 else -.3)
    # 8-10 two powers: it climbs and goes wild
    chord(st[8], st[9] - st[8], "Gm", .7, br=.3)
    ost(st[8], st[9], ["Gm", "A"], .25, .85)
    m.add(st[9] - 1.1, cymbal(1.1, .35))
    for i, c in enumerate(("Edim", "A", "Edim", "A")):
        q = (st[11] - st[9]) / 4
        chord(st[9] + i * q, q, c, .85 + .1 * i, br=.8)
        drums([st[9] + i * q + k * q / 3 for k in range(3)], .95)
    ost(st[9], st[11], ["Edim", "A"], .125, .9, .5, (2, 3, 4, 5, 4, 3))
    n = T(st[11] - st[9])                                                                       # rising strings
    f = 220 * 2 ** (n / n[-1] * 1.6)
    m.add(st[9], lp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .4 + np.sin(2 * np.pi * np.cumsum(f * 1.007) / SR), 2600) * (n / n[-1]) ** 1.5 * .16)
    # 11-14 the secret: deep and old
    m.add(st[11], drum(38, 1.2, 2.0))
    chord(st[11], st[12] - st[11], "Dm", .5)
    for i, x in enumerate(("D5", "F5", "Eb5", "D5", "A4")):
        m.add(st[11] + .3 + i * .5, bell(hz(x), .12), -.2)
    drums([st[12]], 1.2, 42); chord(st[12], st[13] - st[12], "Bb", .85, br=.9); m.add(st[12], cymbal(2.4, .2, False))
    q = (st[14] - st[13]) / 3
    for i, c in enumerate(("Gm", "Edim", "A")):
        chord(st[13] + i * q, q, c, .5 + .12 * i)
        drums([st[13] + i * q], .6, 42)
        for k, x in enumerate((5, 4, 3)):
            m.add(st[13] + i * q + k * q / 3, bell(hz(CH[c][x]) * 2, .1), .3)
    m.add(st[14] - .8, cymbal(.8, .25))
    chord(st[14], st[15] - st[14], "Dm", .95, br=1.0); drums([st[14], st[14] + .5], 1.2, 40)
    # 15 the second power: the big rise
    q = (st[16] - st[15]) / 6
    for i, c in enumerate(("Dm", "Bb", "Gm", "F", "C", "D")):
        chord(st[15] + i * q, q, c, .6 + .11 * i, br=.2 + .18 * i)
        drums([st[15] + i * q + k * q / (2 if i < 3 else 3) for k in range(2 if i < 3 else 3)], .5 + .11 * i)
    ost(st[15], st[16], ["Dm", "Bb", "Gm", "F", "C", "D"], q / 4, .9, q)
    tune(st[15] + 2 * q, [("D4", q), ("A4", q), ("G4", q * .5), ("E4", q * .5), ("F#4", q)], .85)
    m.add(st[16] - 1.6, cymbal(1.6, .35))
    # 16 everybody out: racing
    q = (st[17] - st[16]) / 4
    for i, c in enumerate(("Dm", "Edim", "Gm", "A")):
        chord(st[16] + i * q, q, c, .75, br=.8)
    drums(np.arange(st[16], st[17] - .1, q / 3), 1.0)
    ost(st[16], st[17], ["Dm", "Edim", "Gm", "A"], q / 6, .95, q, (2, 3, 4, 3, 5, 4))
    # 17 the whisper: almost nothing, one rising breath, then silence at the cut to black
    chord(st[17], st[18] - st[17] - .35, "Dm", .34)
    for t in np.arange(st[17] + .1, st[18] - .5, .8):
        m.add(t, drum(42, .7, .5, .1))
    m.add(st[18] - 1.3, cymbal(1.22, .22))
    b = reverb(m.b, 2.4, .32)
    i = int(st[18] * SR)
    k = int(.09 * SR)
    b[i - k:i] *= np.linspace(1, 0, k)[:, None]
    b[i:] = 0
    e = Mix(end)                                                                                 # PART 2?: one last dark chord
    for x in CH["Dm"][:5]:
        e.add(st[18] + .35, strings(hz(x), 1.2, .16, .02), 0); e.add(st[18] + .35, brass(hz(x), .8, .2, .02), .2)
    e.add(st[18] + .35, drum(40, 1.3, 1.6))
    b += reverb(e.b, 2.0, .35)
    b = b[:int(end * SR)]
    b[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))[:, None]
    return b


# ---------------------------------------------------------------------------------------------- sound effects
def effects():
    o = os.path.join(ROOT, "assets", "sfx", "ac_%s_0.wav")
    V = lambda x, wet=.3, s=1.6: reverb(np.stack([x, x], 1), s, wet)
    pad = lambda x, d: np.concatenate([x, np.zeros(int(d * SR))])
    t = T(2.2)
    save(o % "boom", V(np.sin(2 * np.pi * (34 * t + 70 * (1 - np.exp(-t * 14)) / 14)) * np.exp(-t * 2.3) + lp(R.standard_normal(len(t)), 420) * np.exp(-t * 7) * .8, .25))
    t = T(1.8)                                                                                   # energy: rising electric hum with crackles
    f = 90 * 2 ** (t * 1.1)
    cr = (R.random(len(t)) > .9988) * R.standard_normal(len(t))
    x = lp(saws(110, 1.8, 5, .02, .01), 1600) * .5 + np.sin(2 * np.pi * np.cumsum(f) / SR + 2 * np.sin(2 * np.pi * 31 * t)) * .5 + hp(fftconvolve(cr, np.exp(-T(.012) * 500))[:len(t)], 1200) * 1.2
    save(o % "energy", V(x * np.clip(t / .5, 0, 1) * np.clip((1.8 - t) / .5, 0, 1)))
    t = T(2.3)                                                                                   # stone door: grinding, then a thud
    g = bp(np.cumsum(R.standard_normal(len(t))) * .02 + R.standard_normal(len(t)), 45, 700) * (.6 + .4 * lp(R.standard_normal(len(t)), 14) / .02 * .2)
    x = g * np.clip(t / .15, 0, 1) * np.clip((2.0 - t) / .2, 0, 1)
    x = x / np.abs(x).max() * .7
    x[int(1.9 * SR):] += drum(42, 1.0, 2.3)[:len(x) - int(1.9 * SR)]
    save(o % "stone_door", V(pad(x, .5)))
    t = T(2.9)                                                                                   # alarm: two-tone academy siren
    f = np.where((t % .9) < .45, 620, 465)
    x = lp(np.sign(np.sin(2 * np.pi * np.cumsum(lp(f.astype(float) - 465, 40) + 465) / SR)), 2100) * np.clip(t / .03, 0, 1) * np.clip((2.9 - t) / .2, 0, 1)
    save(o % "alarm", V(x, .35))
    t = T(2.4)                                                                                   # machine: whirring up, ticking relays
    f = 60 + 190 * (t / 2.4) ** 1.6
    x = lp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 900) * .4 + np.sin(2 * np.pi * np.cumsum(f * 6.02) / SR) * .22
    x = x * (.75 + .25 * np.sin(2 * np.pi * np.cumsum(5 + 7 * t) / SR)) * np.clip(t / .2, 0, 1) * np.clip((2.4 - t) / .3, 0, 1)
    save(o % "machine", V(x))
    x = np.zeros(int(2.6 * SR))                                                                  # announcement: ding-dong-ding
    for i, n in enumerate(("F5", "A5", "D5")):
        b = bell(hz(n), .8, 1.8)
        x[int(i * .3 * SR):][:len(b)] += b[:len(x) - int(i * .3 * SR)]
    save(o % "chime", V(x, .35))
    x = np.zeros(int(2.6 * SR))                                                                  # clock: tick, tock, slowing down
    p, d = 0.0, .22
    for i in range(9):
        c = bp(R.standard_normal(int(.05 * SR)), 1500 if i % 2 else 2300, 5200) * np.exp(-T(.05) * 110) + bell(1900 if i % 2 else 2500, .3, .05)
        k = int(p * SR)
        x[k:k + len(c)] += c[:len(x) - k]
        p, d = p + d, d * 1.12
    save(o % "ticking", V(x, .3))


if __name__ == "__main__":
    effects()
    sys.path.insert(0, os.path.join(ROOT, "bounce", "tools"))
    import plan_story
    seg = plan_story.load(os.path.join(ROOT, "bounce", "clips", "academy"))[1]
    st, end = [s[1] for s in seg], seg[-1][2]
    print("beats at", [round(x, 2) for x in st], "end", round(end, 2))
    b = score(st, end)
    save(os.path.join(ROOT, "bounce", "clips", "academy", "audio", "music.wav"), b)
