"""Dark pop type beat generator (procedural, no samples).
Usage: python3 audio_tools/dark_pop_beat.py out.wav [bars]
96 BPM, A minor, progression Am - F - Dm - E. Dark synth pad + plucky arp only (no drums/bass).
Output loops seamlessly, so mix.py can tile it under any length of narration.
"""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 44100
BPM = 96
BEAT = 60 / BPM
BAR = BEAT * 4
BARS = int(sys.argv[2]) if len(sys.argv) > 2 else 8
LEN = int(SR * BAR * BARS) + SR * 2
rng = np.random.default_rng(7)


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def lp(x, cut, order=2):
    return sosfilt(butter(order, cut, "low", fs=SR, output="sos"), x)


def hp(x, cut, order=2):
    return sosfilt(butter(order, cut, "high", fs=SR, output="sos"), x)


def place(buf, sig, t):
    i = int(t * SR)
    n = min(len(sig), len(buf) - i)
    if n > 0:
        buf[i:i + n] += sig[:n]


def kick():
    n = int(SR * 0.5)
    t = np.arange(n) / SR
    f = 45 + 110 * np.exp(-t * 30)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 7) * 1.0


def snare():
    n = int(SR * 0.35)
    t = np.arange(n) / SR
    noise = hp(rng.standard_normal(n), 1500) * np.exp(-t * 14)
    tone = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25)
    clap = hp(rng.standard_normal(n), 900) * np.exp(-t * 40)
    return (noise * 0.45 + tone * 0.35 + clap * 0.25)


def hat(open_=False):
    n = int(SR * (0.25 if open_ else 0.05))
    t = np.arange(n) / SR
    return hp(rng.standard_normal(n), 8000, 4) * np.exp(-t * (12 if open_ else 80)) * 0.18


def bass808(midi, dur):
    n = int(SR * dur)
    t = np.arange(n) / SR
    f = hz(midi)
    x = np.sin(2 * np.pi * f * t)
    x = np.tanh(x * 2.2) * 0.55
    env = np.minimum(1, t / 0.005) * np.exp(-t * 1.1)
    rel = np.ones(n)
    r = int(SR * 0.04)
    rel[-r:] = np.linspace(1, 0, r)
    return x * env * rel


def saw(f, n):
    t = np.arange(n) / SR
    return 2 * ((f * t) % 1) - 1


def pad(midis, dur):
    n = int(SR * dur)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for m in midis:
        for d in (-0.12, 0.0, 0.12):
            x += saw(hz(m) * 2 ** (d / 12), n)
    x = lp(x / (len(midis) * 3), 900)
    a = int(SR * 0.4)
    env = np.ones(n)
    env[:a] = np.linspace(0, 1, a)
    env[-a:] = np.linspace(1, 0, a)
    return x * env * 0.22


def pluck(midi, dur=0.35):
    n = int(SR * dur)
    t = np.arange(n) / SR
    f = hz(midi)
    x = (np.sign(np.sin(2 * np.pi * f * t)) * 0.5 + np.sin(2 * np.pi * 2 * f * t) * 0.5)
    x = lp(x, 2500) * np.exp(-t * 9)
    return x * 0.16


# Am - F - Dm - E  (roots, chord tones)
prog = [
    (45, [57, 60, 64]),   # Am
    (41, [57, 60, 65]),   # F
    (38, [57, 62, 65]),   # Dm
    (40, [56, 59, 64]),   # E
]
arp_pattern = [0, 2, 1, 2, 0, 2, 1, 2]

drums = np.zeros(LEN)
bass = np.zeros(LEN)
pads = np.zeros(LEN)
lead = np.zeros(LEN)

K, S = kick(), snare()
for bar in range(BARS):
    t0 = bar * BAR
    root, chord = prog[bar % 4]
    intro = True  # pad + arp only (user chose intro-only sound)
    pads_sig = pad(chord, BAR + 0.4)
    place(pads, pads_sig, t0)
    for i, idx in enumerate(arp_pattern):
        place(lead, pluck(chord[idx] + 12), t0 + i * BEAT / 2)
    if intro:
        continue
    # kick: 1, the "and" of 2, 3
    for b in (0, 1.5, 2.75 if bar % 2 else 2.0):
        place(drums, K, t0 + b * BEAT)
    for b in (1, 3):
        place(drums, S, t0 + b * BEAT)
    # hats: 8ths, with 16th rolls at bar end
    for i in range(8):
        place(drums, hat(open_=(i == 7 and bar % 2)), t0 + i * BEAT / 2)
    if bar % 2:
        for j in range(4):
            place(drums, hat() * 0.8, t0 + 3.5 * BEAT + j * BEAT / 8)
    # 808 follows the kick
    place(bass, bass808(root, BEAT * 1.4), t0)
    place(bass, bass808(root, BEAT * 1.2), t0 + 1.5 * BEAT)
    place(bass, bass808(root + (3 if bar % 2 else 0), BEAT * 1.2), t0 + 2.75 * BEAT if bar % 2 else t0 + 2.0 * BEAT)

# sidechain pads/lead against kick for pumping feel
duck = np.ones(LEN)
for bar in range(BARS if False else 0):
    for b in (0, 1.5, 2.0, 2.75):
        i = int((bar * BAR + b * BEAT) * SR)
        n = int(SR * 0.25)
        seg = 1 - 0.5 * np.exp(-np.arange(n) / SR * 12)
        if i + n < LEN:
            duck[i:i + n] = np.minimum(duck[i:i + n], seg)

# simple stereo: pads wide via short delay, lead slightly offset
d = int(SR * 0.012)
padL, padR = pads * duck, np.concatenate([np.zeros(d), pads[:-d]]) * duck
leadL = lead * duck * 1.0
leadR = np.concatenate([np.zeros(int(SR * BEAT * 0.75)), lead[:-int(SR * BEAT * 0.75)]]) * 0.5 * duck + lead * 0.7 * duck

L = drums * 0.8 + bass + padL + leadL
R = drums * 0.8 + bass + padR + leadR
mix = np.stack([L, R], axis=1)
loop_n = int(SR * BAR * BARS)
# seamless loop: fold the tail that rings past the last bar back onto the start
tail = mix[loop_n:]
mix = mix[:loop_n].copy()
mix[:len(tail)] += tail[:loop_n]
mix = np.tanh(mix * 1.1)
mix /= np.max(np.abs(mix)) * 1.12
wavfile.write(sys.argv[1], SR, (mix * 32767).astype(np.int16))
print("wrote", sys.argv[1], f"{len(mix)/SR:.1f}s")
