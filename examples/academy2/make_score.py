"""Orchestral-style score (instrumental) + new sound effects for "In This Academy, Part 2", made entirely in code: free to use anywhere.
Run after make_plan.py + vo_gaps.py: python examples/academy2/make_score.py   -> bounce/clips/academy2/audio/music.wav, assets/sfx/ac_{petrify,wake,drain,eerie}_0.wav
The instruments come from Part 1 (examples/academy/make_score.py)."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "academy"))
import make_score as P1
from make_score import CH, SR, Mix, R, T, bell, bp, brass, cymbal, drum, hp, hz, lp, reverb, save, spicc, strings

ROOT = P1.ROOT


def score(st, end):
    m = Mix(end)

    def chord(t, d, c, g=1.0, br=0.0):
        for i, n in enumerate(CH[c]):
            m.add(t, strings(hz(n), d, .15 * g * (1.2 if i < 2 else 1)), (-.5, .5, -.3, .1, .3, -.1)[i])
        m.add(t, strings(hz(CH[c][0]) / 2, d, .2 * g, bright=500))
        if br:
            for n in CH[c][:4]:
                m.add(t, brass(hz(n), d * .9, .17 * br), .25)

    def ost(t0, t1, cs, step, g=1.0, per=1.0, pat=(2, 4, 5, 4)):
        k, t = 0, t0
        while t < t1 - .05:
            c = CH[cs[int((t - t0) / per + 1e-6) % len(cs)]]
            m.add(t, spicc(hz(c[pat[k % len(pat)]]), .36 * g * (1.35 if k % 4 == 0 else .85)), -.35)
            m.add(t, spicc(hz(c[2 if k % 2 else 0]), .3 * g), .4)
            k, t = k + 1, t + step

    def drums(ts, g=1.0, f=55):
        for t in ts:
            m.add(t, drum(f, .75 * g))

    def tune(t, notes, g=1.0):
        for n, d in notes:
            if n:
                m.add(t, brass(hz(n), d, .3 * g), .2)
                m.add(t, strings(hz(n) * 2, d, .11 * g), -.2)
            t += d

    def bells(t, notes, step=.5, g=.12):
        for i, n in enumerate(notes):
            m.add(t + i * step, bell(hz(n), g), .3 if i % 2 else -.3)

    def run(a, b, cs, g0, g1, br0=0.0, br1=0.0, hits=2, f=55):
        """Even chords from beat time a to b, growing from g0 to g1."""
        q = (b - a) / len(cs)
        for i, c in enumerate(cs):
            x = i / max(1, len(cs) - 1)
            chord(a + i * q, q, c, g0 + (g1 - g0) * x, br0 + (br1 - br0) * x)
            drums([a + i * q + k * q / hits for k in range(hits)], .5 + .5 * (g0 + (g1 - g0) * x), f)
        return q
    D = [b - a for a, b in zip(st, st[1:] + [end])]
    # 0 the chase, stopped dead by the stone; 1 a heartbeat
    run(0, 2.7, ["Dm", "Dm", "Bb", "Edim"], .9, 1.0, .7, 1.0, 3)
    ost(0, 2.7, ["Dm", "Bb"], .125, .95, 1.35, (2, 3, 4, 5, 4, 3))
    m.add(0, cymbal(1.6, .28, False)); drums([2.75], 1.5, 38); chord(2.75, st[1] - 2.75, "Edim", .5)
    bells(3.3, ("A5", "Eb5"), .5)
    chord(st[1], D[1], "Dm", .4)
    for t in np.arange(st[1], st[2] - .2, .8):
        m.add(t, drum(44, .8, .5, .1)); m.add(t + .2, drum(44, .5, .5, .1))
    # 2 the door: low and huge; 3 the statues: cold and thin; 4 the photograph
    q = run(st[2], st[3], ["Dm", "Bb", "Gm", "A"], .6, .95, .3, 1.0, 1, 42); m.add(st[3] - 1.2, cymbal(1.2, .3))
    drums([st[3]], 1.4, 38); chord(st[3], D[3] / 2, "Gm", .5); chord(st[3] + D[3] / 2, D[3] / 2, "Edim", .55)
    bells(st[3] + .4, ("D5", "Bb4", "G4", "C#5", "E5", "Bb4"), .55)
    chord(st[4], D[4] * .75, "Bb", .4); bells(st[4] + .3, ("F5", "D5", "A5", "Bb4", "F5", "C#5"), .5, .1)
    m.add(st[4] + D[4] * .8 - 1, cymbal(1, .22)); chord(st[4] + D[4] * .8, D[4] * .2, "Edim", .9, 1.0); drums([st[4] + D[4] * .8], 1.4, 40)
    # 5-6 the villain's march; 7 the blue power goes: it all falls
    run(st[5], st[6], ["Dm", "Edim"], .8, .9, .9, 1.0, 2, 46)
    q = run(st[6], st[7], ["Dm", "Bb", "Gm", "A"], .75, .95, .7, 1.0, 2, 46); ost(st[6], st[7], ["Dm", "Bb", "Gm", "A"], q / 4, .9, q)
    tune(st[6], [("D4", q), ("F4", q * .5), ("E4", q * .5), ("D4", q), ("C#4", q)], .75)
    q = D[7] / 3
    for i, c in enumerate(("Gm", "Edim", "Dm")):
        chord(st[7] + i * q, q, c, .85 - .2 * i, .6 - .25 * i); drums([st[7] + i * q], 1.0 - .2 * i, 42)
    # 8 the mistake: nearly silent, then a spark; 9 hope; 10 they wake up, one chord each
    chord(st[8], D[8], "Dm", .3); bells(st[8] + .5, ("A4", "D5", "E5", "F5"), .45)
    q = run(st[9], st[10], ["Bb", "F", "C", "Dm"], .45, .75, .0, .5, 1); ost(st[9], st[10], ["Bb", "F", "C", "Dm"], q / 4, .7, q)
    tune(st[9], [("D4", q), ("F4", q), ("G4", q), ("A4", q)], .6)
    q = run(st[10], st[11], ["Bb", "C", "Dm", "F"], .7, 1.0, .4, 1.0, 2); ost(st[10], st[11], ["Bb", "C", "Dm", "F"], q / 6, .95, q, (2, 3, 4, 5, 4, 3))
    tune(st[10], [("F4", q), ("G4", q), ("A4", q), ("C5", q)], .8); m.add(st[11] - 1.0, cymbal(1.0, .35))
    # 11 five against one: three great hits; 12 the storm
    q = run(st[11], st[12], ["Dm", "Bb", "A"], 1.0, 1.05, 1.1, 1.2, 4); ost(st[11], st[12], ["Dm", "Bb", "A"], q / 8, .9, q, (2, 3, 4, 5, 4, 3))
    tune(st[11], [("D5", q), ("F5", q), ("E5", q)], .8)
    drums(np.arange(st[12], st[12] + .9, .15), .9); chord(st[12], .95, "Edim", 1.0, 1.0); m.add(st[12], cymbal(.95, .4))
    drums([st[12] + .95], 1.6, 38); chord(st[12] + .95, st[13] - st[12] - .95, "Dm", .55)
    # 13 bright hall: the first happy chord of the story; 14 free, 15 the new rule, 16 heroes: it climbs to the last big chord
    q = run(st[13], st[14], ["D", "Bb", "C", "D"], .9, .9, .8, .9, 2); ost(st[13], st[14], ["D", "Bb", "C", "D"], q / 4, .9, q)
    tune(st[13], [("A4", q), ("Bb4", q), ("C5", q * .5), ("E5", q * .5), ("D5", q)], .8); m.add(st[13], cymbal(2, .22, False))
    q = run(st[14], st[15], ["Bb", "F", "C", "D"], .85, .95, .7, .9, 2); ost(st[14], st[15], ["Bb", "F", "C", "D"], q / 4, .9, q)
    tune(st[14], [("D5", q), ("C5", q), ("E5", q * .5), ("G5", q * .5), ("F#5", q)], .75)
    q = run(st[15], st[16], ["Bb", "Gm", "F", "C"], .55, .9, .2, .8, 1); ost(st[15], st[16], ["Bb", "Gm", "F", "C"], q / 4, .75, q)
    tune(st[15], [("D4", q), ("G4", q), ("A4", q), ("C5", q)], .65); m.add(st[16] - 1.3, cymbal(1.3, .35))
    q = run(st[16], st[17], ["Bb", "C", "D"], 1.0, 1.1, 1.1, 1.2, 4); ost(st[16], st[17], ["Bb", "C", "D"], q / 8, .95, q, (2, 3, 4, 5, 4, 3))
    tune(st[16], [("F5", q), ("G5", q), ("A5", q)], .8); m.add(st[16], cymbal(2.2, .28, False))
    chord(st[17], 1.5, "D", 1.1, 1.1); drums([st[17]], 1.5, 40); m.add(st[17], cymbal(1.9, .26, False)); bells(st[17] + .1, ("D5", "F#5", "A5", "D6"), .16)     # THE END
    b = reverb(m.b, 2.4, .32)[:int(end * SR)]
    b[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR))[:, None]
    return b


def effects():
    o = os.path.join(ROOT, "assets", "sfx", "ac_%s_0.wav")
    V = lambda x, wet=.3, s=1.6: reverb(np.stack([x, x], 1), s, wet)
    pad = lambda x, d: np.concatenate([x, np.zeros(int(d * SR))])

    def cracks(d, dens, seed):
        r = np.random.default_rng(seed)
        x = np.zeros(int(d * SR))
        for i in range(int(d * dens)):
            c = bp(r.standard_normal(int(.06 * SR)), 300 + 1500 * r.random(), 5200) * np.exp(-T(.06) * (60 + 90 * r.random())) * (.3 + r.random())
            j = int(r.random() ** .8 * (d - .07) * SR)
            x[j:j + len(c)] += c
        return x
    t = T(1.1)                                                                                   # turning to stone: crackle climbs, then a dull thud
    x = cracks(1.1, 46, 1) * (.3 + t) + bp(R.standard_normal(len(t)), 60, 500) * np.clip(t / .5, 0, 1) * np.clip((.9 - t) / .1, 0, 1) * .8
    x[int(.62 * SR):] += drum(46, 1.3, 1.0)[:len(x) - int(.62 * SR)]
    save(o % "petrify", V(pad(x, .4), .25))
    t = T(1.3)                                                                                   # waking up: stone breaks, a shine rises out of it
    x = cracks(1.3, 40, 2) * np.exp(-t * 3.5) * 1.1
    for i, n in enumerate(("D5", "F#5", "A5", "D6")):
        b = bell(hz(n), .5, 1.0)[:len(x) - int(i * .07 * SR)]
        x[int(i * .07 * SR):][:len(b)] += b
    save(o % "wake", V(pad(x, .5), .35))
    t = T(1.7)                                                                                   # power being pulled out: a falling whine and rushing air
    f = 760 * 2 ** (-t * 1.5)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR + 1.6 * np.sin(2 * np.pi * 23 * t)) * .5 + bp(R.standard_normal(len(t)), 500, 2600) * .5 * (.5 + .5 * np.sin(2 * np.pi * 13 * t))
    save(o % "drain", V(x * np.clip(t / .15, 0, 1) * np.clip((1.7 - t) / .5, 0, 1), .35))
    x = sum(strings(hz(n), 1.8, .3, .5, 1500) for n in ("D3", "G#3", "D4", "Eb4"))               # a cold, eerie string cluster (no voices)
    save(o % "eerie", V(x, .5, 2.4))


if __name__ == "__main__":
    effects()
    sys.path.insert(0, os.path.join(ROOT, "bounce", "tools"))
    import plan_story
    seg = plan_story.load(os.path.join(ROOT, "bounce", "clips", "academy2"))[1]
    st, end = [s[1] for s in seg], seg[-1][2]
    print("beats at", [round(x, 2) for x in st], "end", round(end, 2))
    save(os.path.join(ROOT, "bounce", "clips", "academy2", "audio", "music.wav"), score(st, end))
