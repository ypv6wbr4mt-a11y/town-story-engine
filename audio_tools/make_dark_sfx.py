"""Builds the dark-story sound effects from plain maths (no downloads): thunder, boom, heartbeat, hum, glass, riser, chain,
flame, stone. Writes assets/sfx/<name>_N.wav.   python audio_tools/make_dark_sfx.py"""
import os, wave
import numpy as np
SR = 48000
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "sfx")
rs = np.random.RandomState(4)
T = lambda d: np.arange(int(d * SR)) / SR  # noqa: E731


def band(d, lo, hi):
    n = int(d * SR)
    f = np.fft.rfft(rs.randn(n)); fr = np.fft.rfftfreq(n, 1 / SR)
    f *= 1 / (1 + (lo / np.maximum(fr, 1)) ** 4) / (1 + (fr / hi) ** 4)
    x = np.fft.irfft(f, n)
    return x / np.abs(x).max()


def sweep(f, d):
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def save(n, x, peak=0.85):
    x = x / np.abs(x).max() * peak
    k = int(0.02 * SR); x[-k:] *= np.linspace(1, 0, k)
    w = wave.open(os.path.join(OUT, n + ".wav"), "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()


for i in (1, 2, 3):                                            # a crack, then rolling rumble
    d = 2.6; t = T(d)
    roll = sum(np.exp(-((t - c) / w) ** 2) * g for c, w, g in [(0.15, .12, 1), (.5 + .1 * i, .22, .8), (1.05, .3, .5), (1.6, .4, .3)])
    save("thunder_%d" % i, band(d, 300, 5000) * np.exp(-t * 16) * 0.8 + band(d, 28, 190) * roll * 1.4)
t = T(1.6); save("boom_1", sweep(38 + 75 * np.exp(-t * 9), 1.6) * np.exp(-t * 3) + band(1.6, 60, 900) * np.exp(-t * 14) * .5)
t = T(0.9)
beat = lambda c, g: g * np.where(t >= c, np.sin(2 * np.pi * (48 + 30 * np.exp(-(t - c) * 20)) * (t - c)) * np.exp(-np.maximum(t - c, 0) * 13), 0)  # noqa: E731
save("heartbeat_1", beat(0.01, 1) + beat(0.27, 0.75))
t = T(2.0); e = np.sin(np.pi * t / 2.0) ** 0.7
save("magic_hum_1", e * sum(g * np.sin(2 * np.pi * f * t + 1.5 * np.sin(2 * np.pi * 5 * t)) for f, g in ((110, 1), (165, .6), (220.7, .5), (331, .25), (663, .1))), .6)
for i in (1, 2):
    d = 0.9; t = T(d); x = band(d, 2500, 12000) * np.exp(-t * 18)
    for k in range(16):
        c, f = rs.uniform(0, .35), rs.uniform(2200, 7500)
        x += np.where(t >= c, np.sin(2 * np.pi * f * (t - c)) * np.exp(-np.maximum(t - c, 0) * 28), 0) * rs.uniform(.15, .4)
    save("glass_%d" % i, x, .7)
t = T(1.5); u = t / 1.5; save("riser_1", (sweep(90 + 700 * u ** 2.5, 1.5) * .5 + band(1.5, 300, 4000) * .5) * u ** 2, .7)
d = 0.8; t = T(d); x = np.zeros_like(t)
for k in range(11):
    c = k * .055 + rs.uniform(0, .02)
    for f in rs.uniform(900, 4200, 4):
        x += np.where(t >= c, np.sin(2 * np.pi * f * (t - c)) * np.exp(-np.maximum(t - c, 0) * 42), 0)
save("chain_1", x, .65)
t = T(0.9); save("flame_1", band(.9, 80, 1400) * np.sin(np.pi * np.minimum(1, t / .9)) ** .6 * (1 + .4 * np.sin(2 * np.pi * 11 * t)), .75)
t = T(0.7); save("stone_1", band(.7, 60, 1200) * (np.exp(-t * 9) + .5 * np.exp(-np.abs(t - .22) * 30)), .8)
print("ok")
