"""The orchestra score at its NORMAL speed under a sped-up cut: each block of scenes plays its own music from its first note, and the
next block takes over exactly on a scene change (the old one rings out for 0.35 s).
Run: python examples/academy2/fit_music.py <music.wav> <out.wav> <speed> <seconds>"""
import sys, wave
import numpy as np
src, out, sp, end = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
w = wave.open(src); sr, ch = w.getframerate(), w.getnchannels()
assert w.getsampwidth() == 2
x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, ch).astype(float)
BLOCKS = [0, 18.99, 30.09, 43.87, 54.19, 56.88]          # scenes 0, 5, 9, 13, 16, 17 start here in the 59 s video
y = np.zeros((int(end * sr), ch)); fi, fo = int(.012 * sr), int(.35 * sr)
for i, a in enumerate(BLOCKS):
    t0 = int(a / sp * sr); last = i + 1 == len(BLOCKS)
    n = (len(y) if last else int(BLOCKS[i + 1] / sp * sr)) - t0
    s = x[int(a * sr):int(a * sr) + n + (0 if last else fo)].copy()
    if i: s[:fi] *= np.linspace(0, 1, fi)[:, None]
    if not last and len(s) > n: s[n:] *= (np.linspace(1, 0, len(s) - n) ** 2)[:, None]
    if last: k = min(len(s), int(.5 * sr)); s[-k:] *= np.linspace(1, 0, k)[:, None]
    s = s[:len(y) - t0]; y[t0:t0 + len(s)] += s
pk = np.abs(y).max(); y *= min(1, 32000 / pk)
o = wave.open(out, "w"); o.setnchannels(ch); o.setsampwidth(2); o.setframerate(sr); o.writeframes(y.astype("<i2").tobytes()); o.close()
r = [float(20 * np.log10(np.sqrt((y[int(t * sr):int((t + 1) * sr)] ** 2).mean()) / 32768 + 1e-9)) for t in range(int(end))]
print("peak", round(pk), "level each second:", [round(v) for v in r])
