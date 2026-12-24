"""Our own dreamy bell theme for "In This Academy, Part 2" (fast version, 41 s): soft wobbly bells, round bass, tape flutter. Original tune,
made in code, free to use anywhere. Run: python examples/academy2/make_theme.py <out.wav>"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "academy"))
from make_score import SR, Mix, T, hz, lp, reverb, save

K = .8                                        # the fast video: every beat time of the first version x 0.8
END, BLACK, CARD = 51.47 * K, 49.26 * K, 49.26 * K + .35
STEP = .16                                    # six bells a second: very quick
rng = np.random.default_rng(3)


def bell(f, d=1.5, g=1.0):
    """Toy vibraphone: a sine with two soft overtones that wobbles in pitch like an old tape."""
    t, w = T(d), rng.random() * 6.28
    ph = 2 * np.pi * f * (t + .0011 * (np.sin(2 * np.pi * 4.3 * t + w) - np.sin(w)) / 2)
    x = np.sin(ph) * np.exp(-t * 2.6) + .32 * np.sin(2 * ph) * np.exp(-t * 4.5) + .1 * np.sin(4 * ph) * np.exp(-t * 9)
    return x * np.clip(t / .006, 0, 1) * np.clip((d - t) / .1, 0, 1) * g


def bass(f, d, g=1.0):
    t = T(d)
    return np.tanh(1.5 * np.sin(2 * np.pi * f * t) + .25 * np.sin(4 * np.pi * f * t)) * np.clip(t / .015, 0, 1) * np.clip((d - t) / .12, 0, 1) * np.exp(-t * .5) * g


# chord: bass note, bells low to high. One chord = 8 bells (1.3 s)
C = {"F": ("F2", "A3 C4 E4 G4 C5"), "Am": ("A2", "A3 C4 E4 G4 B4"), "Dm": ("D2", "A3 D4 F4 A4 E5"), "Bb": ("Bb1", "Bb3 D4 F4 A4 D5"),
     "Gm": ("G2", "Bb3 D4 F4 G4 D5"), "C": ("C2", "G3 C4 E4 G4 D5"), "A": ("A1", "A3 C#4 E4 G4 Bb4")}
SONG = "F Am Dm Bb F Am Dm Bb A Dm Gm Bb A Dm Dm C Bb Gm C C C F C Dm Bb F Am C F C Dm Bb Dm".split()
PAT = ((0, 2, 4, 1, 3, 2, 4, 3), (1, 3, 2, 4, 0, 3, 4, 2))      # up in leaps, a different shape every second chord
TUNE = {0: "C6 - - A5 - G5 - -", 1: "E5 - G5 - - B5 - -", 2: "A5 - - F5 - - E5 -", 4: "C6 - A5 - - C6 - -", 5: "B5 - - G5 - E5 - -",
        14: "F5 - - A5 - - D6 -", 15: "E5 - G5 - - C6 - -", 16: "D6 - - Bb5 - A5 - -", 17: "G5 - Bb5 - - D6 - -", 18: "E6 - D6 - C6 - G5 -",
        19: "E5 - G5 - - C6 - -", 20: "E6 - D6 - C6 - G5 -", 21: "A5 - C6 - F6 - - C6", 22: "E6 - - D6 - C6 - G5", 23: "A5 - F5 - A5 - D6 -",
        24: "D6 - - C6 - Bb5 - A5", 25: "C6 - A5 - F6 - - C6", 26: "B5 - - C6 - E6 - -", 27: "G5 - E5 - G5 - - -", 28: "A5 - C6 - F6 - - C6",
        29: "E6 - - D6 - C6 - G5", 30: "A5 - F5 - A5 - D6 -", 31: "D6 - - C6 - Bb5 - A5", 32: "A5 - - - F5 - - -"}


def theme():
    m = Mix(END)
    for b, c in enumerate(SONG):
        low, tones = C[c][0], C[c][1].split()
        for k in range(8):
            t = (b * 8 + k) * STEP
            if t > BLACK - .15:
                break
            thin = 8 <= b <= 13                         # the principal's secret: fewer bells
            if not (thin and k in (3, 6)):
                m.add(t, bell(hz(tones[PAT[b % 2][k]]), 1.5, .34 if k % 4 == 0 else .25), .35 if k % 2 else -.35)
            if not thin and k in (2, 6):                 # a soft tap keeps it bouncing
                n = T(.05)
                m.add(t, lp(rng.standard_normal(len(n)), 3500) * np.exp(-n * 110) * .16)
            if k in (0, 3, 6) and not (thin and k):
                m.add(t, bass(hz(low), STEP * (6 if thin else 2.2), .36))
        for k, n in enumerate(TUNE.get(b, "").split()):
            t = (b * 8 + k) * STEP
            if n != "-" and t < BLACK - .3:
                m.add(t, bell(hz(n), 1.8, .27), .1)
    b = reverb(m.b, 1.8, .24, 4200)
    i, k = int(BLACK * SR), int(.09 * SR)
    b[i - k:i] *= np.linspace(1, 0, k)[:, None]
    b[i:] = 0
    e = Mix(END)                                        # PART 3?: one last question
    e.add(CARD, bass(hz("D2"), 1.3, .5))
    for j, n in enumerate("D4 A4 E5 G#5".split()):
        e.add(CARD + j * .13, bell(hz(n), 1.4, .32), .2 * (-1) ** j)
    b = (b + reverb(e.b, 1.8, .3, 4200))[:int(END * SR)]
    b[-int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR))[:, None]
    return b


if __name__ == "__main__":
    save(sys.argv[1], theme(), .8)
