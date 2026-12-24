"""Voice + an original Christmas theme for the "stolen_christmas" story (all music is synthesised here, no samples).

    python audio_tools/christmas_theme.py <clip_dir> <out_dir>

1. Adds small dramatic pauses to audio/vo.wav (once; the untouched voice is kept as audio/vo_nopause.wav) and moves
   the word times in timings.json to match.
2. Composes the theme so each section starts with its part of the story -> audio/music.wav
3. Writes <out_dir>/voice_only.mp3, voice_with_theme.mp3 and theme_only.mp3
"""
import json
import os
import shutil
import subprocess
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
clip, out = sys.argv[1], sys.argv[2]
A = os.path.join(clip, "audio")
os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(7)

# ---------------------------------------------------------------- 1. dramatic pauses (seconds added before the phrase)
PAUSES = [("We hang lights", .25), ("I'm Max.", .25), ("That night,", .3), ("\"He's coming", .2), ("But here's the", .25),
          ("Then the big", .35), ("Mum froze.", .5), ("Everyone, except", .2), ("I ran to", .25), ("So I chased", .3),
          ("And there they", .25), ("Two golden", .35), ("\"Why do you", .2), ("He sat down,", .4), ("\"I built this", .25),
          ("Alone.", .3), ("I could hear", .25), ("And in forty", .15), ("That's when I", .4), ("So I grabbed", .2),
          ("\"After everything", .25), ("So he opened", .3), ("Nobody moved.", .3), ("Then Lily", .35),
          ("Forty years of presents.", .3), ("But under", .45), ("Far away", .35), ("\"Next Christmas,\"", .2),
          ("And on my", .4), ("Eleven fifty-nine.", .3)]
VOICE_ONLY = "--voice-only" in sys.argv     # short script: pauses + voice_only.mp3, no music
if VOICE_ONLY:
    PAUSES = [("I'm Max.", .2), ("BONG.", .4), ("Mum froze.", .35), ("Outside stood", .2), ("\"WHO'S THERE?\"", .3),
              ("\"Why do you", .2), ("He sat", .3), ("He didn't", .35), ("He opened every", .2), ("Lily gave", .3),
              ("Then I found", .35), ("Far away,", .3), ("\"Next Christmas,", .2), ("And my broken", .35), ("Eleven fifty-nine.", .25)]
vo_p, orig, tj, tj0 = (os.path.join(A, "vo.wav"), os.path.join(A, "vo_nopause.wav"),
                       os.path.join(clip, "timings.json"), os.path.join(clip, "timings_nopause.json"))
if not os.path.exists(orig):
    shutil.copy(vo_p, orig)
    shutil.copy(tj, tj0)
vo, _ = sf.read(orig)
tm = json.load(open(tj0))
W, T = tm["words"], [list(t) for t in tm["times"]]


def find(phrase, after=0):
    p = phrase.split()
    for i in range(after, len(W)):
        if W[i:i + len(p)] == p:
            return i
    raise SystemExit("not in script: " + phrase)


parts, last, shift, idx = [], 0, 0.0, 0
newT = [t[:] for t in T]
env = np.sqrt(np.convolve(vo ** 2, np.ones(480) / 480, "same"))
for ph, extra in PAUSES:
    idx = find(ph, idx)
    s = T[idx][0]
    lo, hi = int(max(T[idx - 1][0], s - .3) * SR), int((s + .08) * SR)   # quietest spot next to the word start
    cut = lo + int(np.argmin(env[lo:hi]))
    if 20 * np.log10(env[cut] + 1e-9) > -45:
        print("  no silent gap before %r, left alone" % ph)
        continue
    parts += [vo[last:cut], np.zeros(int(extra * SR))]
    last, shift = cut, shift + extra
    for k in range(idx, len(W)):
        newT[k] = [T[k][0] + shift, T[k][1] + shift]
parts.append(vo[last:])
vo = np.concatenate(parts)
T = newT
DUR = len(vo) / SR
sf.write(vo_p, vo, SR)
json.dump(dict(words=W, times=[[round(a, 3), round(b, 3)] for a, b in T], duration=round(DUR, 3)), open(tj, "w"), indent=0)


def at(phrase, occ_after=0):
    return T[find(phrase, occ_after)][0]


if VOICE_ONLY:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vo_p, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-b:a", "256k",
                    os.path.join(out, "voice_only.mp3")], check=True)
    print("voice only: %.1f s" % DUR)
    sys.exit(0)

# ---------------------------------------------------------------- 2. the theme
TAIL = 1.6
N = int((DUR + TAIL) * SR)
dry, wet = np.zeros((N, 2)), np.zeros((N, 2))
cache = {}


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def bp(x, lo=None, hi=None):
    if lo:
        x = sosfilt(butter(2, lo, "high", fs=SR, output="sos"), x)
    if hi:
        x = sosfilt(butter(2, hi, "low", fs=SR, output="sos"), x)
    return x


def tone(kind, m, d):
    k = (kind, m, round(d, 2))
    if k in cache:
        return cache[k]
    f = hz(m)
    if kind == "cel":                       # celesta / glockenspiel
        t = np.arange(int(1.6 * SR)) / SR
        y = np.sin(2 * np.pi * f * t) * np.exp(-3.2 * t) + .35 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-9 * t) \
            + .12 * np.sin(2 * np.pi * 6.7 * f * t) * np.exp(-22 * t)
    elif kind == "piz":                     # plucked strings
        t = np.arange(int(.5 * SR)) / SR
        y = sum(np.sin(2 * np.pi * f * h * t) * np.exp(-(7 + 5 * h) * t) / h for h in range(1, 7))
    elif kind == "bell":                    # big tower bell
        t = np.arange(int(5 * SR)) / SR
        y = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-q * t) for r, a, q in
                [(.5, .6, .6), (1, 1, .9), (1.19, .55, 1.2), (1.5, .4, 1.6), (2, .6, 2), (2.74, .3, 3), (4.1, .15, 5)])
    elif kind == "pno":
        t = np.arange(int((d + .9) * SR)) / SR
        y = sum(np.sin(2 * np.pi * f * h * (1 + 2e-4 * h * h) * t) * np.exp(-(1.2 + .9 * h) * t) / h ** 1.4 for h in range(1, 9))
    else:                                   # str = string section, brs = brass, bas = bass, bsn = bassoon
        rel = {"str": .35, "brs": .15, "bas": .1, "bsn": .06}[kind]
        atk = {"str": .12, "brs": .04, "bas": .02, "bsn": .02}[kind]
        n = int((d + rel) * SR)
        t = np.arange(n) / SR
        y = np.zeros(n)
        nh = min(int(9000 / f), 24)
        for det in ((-.0035, 0, .004) if kind == "str" else (0,)):
            vib = .0025 * f / 5.2 * np.sin(2 * np.pi * 5.2 * t + det * 900) * np.minimum(t * 2, 1)
            ph = 2 * np.pi * f * (1 + det) * t + 2 * np.pi * vib
            for h in range(1, nh + 1):
                roll = {"str": h ** -1.5, "brs": h ** -1.1 * np.exp(-h / 9), "bas": h ** -2.0,
                        "bsn": (1 if h in (2, 3) else .5) * h ** -1.2}[kind]
                y += roll * np.sin(h * ph + h * det * 700)
        y *= np.minimum(t / atk, 1) * np.clip((d + rel - t) / rel, 0, 1)
    f_in = min(len(y), 96)
    y[:f_in] *= np.linspace(0, 1, f_in)
    f_out = min(len(y), 480)
    y[-f_out:] *= np.linspace(1, 0, f_out)
    cache[k] = y / (np.abs(y).max() + 1e-9)
    return cache[k]


def put(y, t, g, pan=0.0, rev=.35):
    i = int(t * SR)
    if i < 0 or i >= N:
        return
    y = y[:N - i]
    st = np.stack([y * np.cos((pan + 1) * np.pi / 4), y * np.sin((pan + 1) * np.pi / 4)], 1) * g
    dry[i:i + len(y)] += st
    wet[i:i + len(y)] += st * rev


def note(kind, m, t, d, g, pan=0.0, rev=.35):
    put(tone(kind, m, d), t, g, pan, rev)


_t = np.arange(int(.16 * SR)) / SR
SLEIGH = bp(rng.standard_normal(len(_t)), 6500) * np.exp(-28 * _t) \
    + .25 * sum(np.sin(2 * np.pi * f * _t) for f in (5200, 6830, 8110)) * np.exp(-30 * _t)
SLEIGH /= np.abs(SLEIGH).max()
_t = np.arange(int(.05 * SR)) / SR
TICK = (np.sin(2 * np.pi * 2900 * _t) + .6 * np.sin(2 * np.pi * 4700 * _t)) * np.exp(-140 * _t)
TOCK = (np.sin(2 * np.pi * 2100 * _t) + .6 * np.sin(2 * np.pi * 3500 * _t)) * np.exp(-130 * _t)
_t = np.arange(int(.9 * SR)) / SR
TIMP = np.sin(2 * np.pi * (73 * _t + 1.2 * (1 - np.exp(-20 * _t)))) * np.exp(-5 * _t)


def swell(t1, d, g):                        # shimmering rise that lands on t1
    n = int(d * SR)
    put(bp(rng.standard_normal(n), 3500, 12000) * np.linspace(0, 1, n) ** 3, t1 - d, g, 0, .6)


# chords: (bass note, chord tones). Home key D major; Mr Tock's side is B minor.
C = dict(D=(38, (62, 66, 69)), Bm=(35, (62, 66, 71)), G=(43, (62, 67, 71)), A=(45, (61, 64, 69)), Em=(40, (64, 67, 71)),
         Fs=(42, (61, 66, 70)), Gm=(43, (62, 67, 70)), F=(41, (60, 65, 69)), Bb=(46, (62, 65, 70)), Fsm=(42, (61, 66, 69)))
# melodies: one row = one bar of eighth notes, 0 = rest. Written for this story.
HOME = [(78, 0, 81, 79, 0, 74, 76, 0), (74, 0, 78, 85, 0, 83, 81, 0), (83, 0, 79, 81, 0, 86, 83, 0), (76, 81, 0, 80, 81, 0, 85, 0),
        (86, 0, 81, 83, 0, 78, 79, 0), (81, 0, 76, 78, 0, 73, 74, 0), (71, 74, 0, 79, 78, 0, 76, 0), (73, 0, 76, 74, 0, 0, 0, 0)]
HOME_CH = ["D", "Bm", "G", "A", "D", "Fsm", "G", "A"]
TOCK_M = [(59, 0, 0, 66, 65, 0, 62, 0), (61, 0, 58, 0, 59, 0, 0, 0), (62, 0, 0, 69, 68, 0, 65, 0), (66, 0, 64, 61, 58, 0, 0, 0)]
TOCK_CH = ["Bm", "Fs", "G", "Fs"]


def section(t0, t1, style, beat=.5):
    """Fill t0..t1 with whole bars; the beat is stretched a hair so the last bar ends exactly on t1."""
    bars = max(1, round((t1 - t0) / (4 * beat)))
    b = (t1 - t0) / bars / 4
    e = b / 2
    for i in range(bars):
        t = t0 + i * 4 * b
        if style in ("bright", "full"):
            full = style == "full"
            bass, ch = C[HOME_CH[i % 8]]
            for j, m in enumerate(HOME[i % 8]):
                if m:
                    note("cel", m + (12 if not full else 0), t + j * e, 0, .26, .25, .5)
                    if full:
                        note("brs", m - 12, t + j * e, e * 1.3, .17, -.2, .4)
                        note("str", m, t + j * e, e * 1.6, .15, .1, .5)
            for j in range(8):
                put(SLEIGH, t + j * e, .17 if j % 2 == 0 else .09, .4, .2)
            for j in range(4):
                note("piz", ch[j % 3], t + j * b + e, 0, .16, -.4)
            for j in (0, 2):
                note("bas", bass + (7 if j == 2 and not full else 0), t + j * b, b * 1.4, .3, 0, .1)
            for m in ch:
                note("str", m, t, 4 * b, .1 if full else .05, -.3 + .3 * (m % 3), .6)
            if full:
                put(TIMP, t, .5, 0, .4)
                put(TIMP, t + 3 * b, .28, 0, .4)
                if i % 2 == 0:
                    note("bell", ch[0] + 12, t, 0, .1, .5, .6)
        elif style in ("sneaky", "heist"):
            bass, ch = C[TOCK_CH[i % 4]]
            for j, m in enumerate(TOCK_M[i % 4]):
                if m:
                    note("bsn", m - 12, t + j * e, e * .8, .24, -.25, .35)
                    note("piz", m + 12, t + j * e, 0, .16, .3, .45)
            for j in range(4):
                put(TICK if j % 2 == 0 else TOCK, t + j * b, .16, .5 - (j % 2), .3)
            note("bas", bass, t, b * 1.5, .28, 0, .1)
            if style == "heist":
                for j in range(16):
                    note("cel", ch[j % 3] + 12 + 12 * (j % 6 > 2), t + j * e / 2, 0, .08, np.sin(j), .6)
                for m in ch:
                    note("str", m, t, 4 * b, .07, 0, .6)
        elif style == "chase":
            bass, ch = C[["Bm", "G", "Em", "Fs"][i % 4]]
            for j in range(16):
                note("str", ch[(0, 1, 2, 1)[j % 4]] - (12 if j % 8 < 4 else 0), t + j * e / 2, e * .3, .15 if j % 4 else .22, -.3, .25)
            for j, m in enumerate([(0, 0, 74, 0, 78, 0, 83, 0), (81, 0, 0, 79, 0, 74, 0, 0), (76, 0, 79, 0, 83, 0, 86, 0), (85, 0, 0, 82, 0, 78, 0, 0)][i % 4]):
                if m:
                    note("brs", m - 12, t + j * e, e * 1.6, .2, .2, .4)
            for j in range(4):
                put(TIMP, t + j * b, .42 if j % 2 == 0 else .2, 0, .3)
                put(SLEIGH, t + j * b + e, .1, .4, .2)
            note("bas", bass, t, 4 * b, .26, 0, .1)
        elif style in ("tender", "warm"):
            seq = ["Bm", "G", "D", "A"] if style == "tender" else ["G", "A", "Bm", "D"]
            bass, ch = C[seq[i % 4]]
            for j, m in enumerate((bass + 12, ch[0], ch[1], ch[2], ch[1] + 12, ch[2], ch[1], ch[0])):
                note("pno", m, t + j * e, e * 2, .17, -.15, .5)
            for m in ch:
                note("str", m, t, 4 * b, .07 if style == "tender" else .11, .2, .7)
            mel = [(78, 0, 0, 74, 0, 0, 73, 0), (74, 0, 0, 0, 71, 0, 0, 0), (69, 0, 0, 74, 0, 0, 78, 0), (76, 0, 0, 0, 0, 0, 0, 0)][i % 4]
            for j, m in enumerate(mel):
                if m:
                    note("cel" if style == "tender" else "str", m, t + j * e, b * 1.4, .17, .2, .7)
        elif style == "dark":
            bass, ch = C[["Bm", "Gm", "Bm", "Fs"][i % 4]]
            for m in (bass, bass + 12, ch[0] - 12, ch[1] - 12):
                note("str", m, t, 4 * b, .13, 0, .7)
            for j in range(4):
                put(TICK if j % 2 == 0 else TOCK, t + j * b, .15, .5 - (j % 2), .4)
            for j, m in enumerate([(83, 0, 0, 0, 82, 0, 0, 0), (79, 0, 0, 0, 0, 0, 0, 0)][i % 2]):
                if m:
                    note("cel", m, t + j * e, 0, .16, .3, .9)


bong, free = at("BONG."), at("Mum froze.")
heist, chase = at("I ran to"), at("So I chased")
eyes, sat, real = at("Two golden"), at("He sat down,"), at("That's when I realized.")
woosh, joy2, env_t = at("WHOOSH!"), at("Nobody moved."), at("But under")
tick2 = at("tick.")
section(0.0, at("That night,"), "bright")
section(at("That night,"), at("Then the big"), "sneaky")
note("bell", 50, bong, 0, .75, 0, .8)                                   # the big clock
put(TIMP, bong, .6, 0, .7)
for i, t in enumerate(np.arange(free, heist - .3, .5)):                 # everyone frozen: only ticking
    put(TICK if i % 2 == 0 else TOCK, t, .2, .5 - (i % 2), .6)
for m in (47, 54, 74):
    note("str", m, free, heist - free, .06, 0, .9)
section(heist, chase, "heist")
section(chase, eyes, "chase")
section(eyes, sat, "sneaky")
section(sat, real, "tender", .6)
section(real, at("So he opened"), "warm", .55)
swell(woosh, max(1.0, woosh - at("So he opened")), .35)
note("bell", 62, woosh, 0, .4, 0, .8)
section(woosh, joy2, "full")
lily = at("So, who's") if "So," in W else at("\"So, who's")
section(joy2, lily, "warm", .55)
section(lily, env_t, "full")
section(env_t, at("And on my"), "dark", .6)
for m in (47, 54):
    note("str", m, at("And on my"), 1.8, .08, 0, .9)
put(TICK, T[find("tick.")][1] - .05, .5, 0, .5)                         # the broken watch wakes up
end = DUR
put(TOCK, end + .12, .5, 0, .5)
note("cel", 78, end + .12, 0, .22, 0, 1.0)
note("cel", 83, end + .12, 0, .22, 0, 1.0)

ir_t = np.arange(int(2.2 * SR)) / SR
ir = np.stack([bp(rng.standard_normal(len(ir_t)), 250, 7000) * np.exp(-2.9 * ir_t) for _ in range(2)], 1)
ir /= np.sqrt((ir ** 2).sum(0))
rv = np.stack([fftconvolve(wet[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
music = np.stack([bp((dry + rv)[:, c], 35) for c in (0, 1)], 1)
music = np.tanh(music / np.percentile(np.abs(music), 99.8) * .8)
music[-int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR))[:, None]
sf.write(os.path.join(A, "music.wav"), music * .9, SR)

# ---------------------------------------------------------------- 3. the two mixes
voN = np.concatenate([vo, np.zeros(N - len(vo))])
lvl = np.sqrt(np.convolve(voN ** 2, np.ones(4800) / 4800, "same"))
talk = np.convolve((lvl > .02).astype(float), np.hanning(14400) / np.hanning(14400).sum(), "same")   # 1 while talking
v_rms = np.sqrt((voN[lvl > .02] ** 2).mean())
UNDER = 13.0                                                                                         # dB under the voice
bed = music * (v_rms * 10 ** (-UNDER / 20) / np.sqrt((music ** 2).mean())) * (10 ** ((1 - talk) * 5 / 20))[:, None]
mix = bed + voN[:, None]
for name, y in (("voice_only", vo), ("voice_with_theme", mix), ("theme_only", music)):
    w = os.path.join(A, "_" + name + ".wav")
    sf.write(w, y / max(1.0, np.abs(y).max() / .98), SR)
    j = subprocess.run(["ffmpeg", "-hide_banner", "-i", w, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null",
                        "-"], capture_output=True, text=True).stderr
    m = json.loads(j[j.rindex("{"):j.rindex("}") + 1])
    gain = -14 - float(m["input_i"])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", w, "-af", "volume=%.2fdB,alimiter=limit=0.82:level=false" % gain,
                    "-ar", str(SR), "-b:a", "256k", os.path.join(out, name + ".mp3")], check=True)
print("voice %.1f s, with theme %.1f s" % (DUR, N / SR))
print("sections:", {k: round(v, 2) for k, v in dict(bong=bong, heist=heist, chase=chase, eyes=eyes, sat=sat, realise=real,
                                                    whoosh=woosh, envelope=env_t, tick=tick2, end=end).items()})
