"""A quiet original space bed for "The 24-Hour Moon Race" part 1 -> bounce/clips/moon_race_1/audio/music.wav
Pads + soft bass + plucked arp (A minor, 100 BPM). It drives in scene 1, thins out in the garage, stops dead for the
floating spanner, and is only pads and slow bells for the night scene. Section times come from plan.json/timings.json."""
import json, os, sys, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
C = os.path.join(ROOT, "bounce", "clips", "moon_race_1")
sys.path[:0] = [os.path.join(ROOT, "bounce", d) for d in ("tools", "core", "moves", "camera")]
import plan_story
P = plan_story.Plan(C)
B = P.p["beats"]
start = lambda text: next(b["_t0"] for b in B if b["text"].startswith(text))
team, won, night = start("Their only hope"), start("Because I've"), start("Jax? If we")
hush = next((b["_t0"], b["_t1"]) for b in B if not b["text"])
SR, D = 48000, P.duration + .5
n = int(D * SR); t = np.arange(n) / SR; out = np.zeros(n + SR * 6)
beat = 60 / 100; bar = 4 * beat
CH = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (261.63, 329.63, 392.0), (196.0, 246.94, 293.66)]
def put(x, at, g):
    i = int(at * SR); out[i:i + len(x)] += g * x[:max(0, len(out) - i)]
def pad(ch, d):
    u = np.arange(int(d * SR)) / SR; e = np.minimum(1, u / 1.0) * np.minimum(1, (d - u) / 1.2)
    return e * sum(np.sin(2 * np.pi * f * k * u + p) / k ** 1.8 for f in ch for k, p in ((.5, 0), (.5015, 1), (1, .5), (1.003, 2), (2, 1))) / 6
def pluck(f, d=.5):
    u = np.arange(int(d * SR)) / SR
    return np.minimum(1, u / .004) * np.exp(-u * 9) * (np.sin(2 * np.pi * f * u) + .35 * np.sin(4 * np.pi * f * u) + .1 * np.sin(6 * np.pi * f * u))
def bell(f):
    u = np.arange(int(3 * SR)) / SR
    return np.minimum(1, u / .003) * np.exp(-u * 1.7) * (np.sin(2 * np.pi * f * u) + .3 * np.sin(2 * np.pi * f * 2.76 * u) * np.exp(-u * 4))
def kick():
    u = np.arange(int(.3 * SR)) / SR
    return np.sin(2 * np.pi * np.cumsum(46 + 90 * np.exp(-u * 32)) / SR) * np.exp(-u * 13)
k = 0
while k * bar < D:
    at, ch = k * bar, CH[k % 4]
    put(pad(ch, bar + 1.2), at, .32)
    for s in range(16):
        a = at + s * beat / 4
        if a < night and (a < team or s % 2 == 0):
            put(pluck(ch[(0, 1, 2, 1, 2, 0, 1, 2)[s % 8]] * (2 if s % 4 else 1)), a, .20 if a < team else .15)
        if s % 4 == 0 and a < night:
            put(pluck(ch[0] / 4 if ch[0] > 200 else ch[0] / 2, .6), a, .5)
            if a < team: put(kick(), a, .55)
        if a >= night and s in (0, 6, 10):
            put(bell(ch[(0, 2, 1)[(0, 6, 10).index(s)]] * 2), a, .12)
    k += 1
out = out[:n]
g = np.ones(n)                                                # stop dead for the spanner, swell back in after
g *= 1 - np.clip((t - won) / .5, 0, 1) * .55
w = (t > hush[0] - .1) & (t < hush[1]); g[w] = 0
g[t >= hush[1]] = np.clip((t[t >= hush[1]] - hush[1]) / 2.5, 0, 1)
g *= np.clip((D - t) / 1.4, 0, 1)
out *= np.convolve(g, np.ones(1200) / 1200, "same"); out *= .7 / np.abs(out).max()
w = wave.open(os.path.join(C, "audio", "music.wav"), "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
print("music.wav %.1fs; team %.1f, hush %.1f-%.1f, night %.1f" % (D, team, *hush, night))
