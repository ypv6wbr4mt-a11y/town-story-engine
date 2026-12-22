"""Voice + theme song in one track. Run: python examples/five_elements/mix_voice_song.py <clip_dir> <song.wav> <out.mp3>
The voice starts so that "So I broke the Stone." ends just as the chorus (bar 16) begins; the song is ducked under it."""
import json, subprocess, sys
import numpy as np, soundfile as sf
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from scipy.signal import resample_poly
clip, song, out = sys.argv[1:4]
m, sr = sf.read(song); v, vs = sf.read(clip + "/audio/vo.wav"); v = resample_poly(v, sr, vs)
SOFT = "soft" in sys.argv[4:]          # the gentle version: no chorus to line up with
tm = json.load(open(clip + "/timings.json")); BAR = 240 / 104; UNDER = 12
k = [i for i, w in enumerate(tm["words"]) if w == "Stone."][-1]
delay = 16 * BAR - tm["times"][k][1] - .08
delay = 0.0 if SOFT else delay                  # gentle version: he talks from the very first moment
end = delay + tm["duration"]
n = int((end + .2) * sr) if SOFT else int((20 * BAR + 2.6) * sr); m = m[:n].copy()
voice = np.zeros(n); i = int(delay * sr); voice[i:i + len(v)] = v[:n - i]
rms = lambda x: np.sqrt(np.mean(x[np.abs(x) > .01] ** 2))
voice *= .16 / rms(voice)
hop = sr // 100; h = n // hop + 1; t = np.arange(h) / 100                     # song level curve, 100 steps a second
lvl = np.sqrt([np.mean(m[a * hop:(a + 1) * hop + 1] ** 2) if a * hop < n else 1e-4 for a in range(h)])
lvl = gaussian_filter1d(lvl, 100)                                            # even out quiet verse / loud chorus
if SOFT: end += 9                                                          # never rises: the song ends with his last word
talk = gaussian_filter1d(maximum_filter1d(((t > delay - .1) & (t < end)).astype(float), 5), 22)
want = .16 * 10 ** ((-UNDER * talk - (5 if SOFT else 1.5) * (1 - talk)) / 20)
chorus = gaussian_filter1d(((t > 16 * BAR - .1) & (t < end)).astype(float), 10) * (0 if SOFT else 2)   # the chorus still lifts, +2 dB
g = np.interp(np.arange(n) / hop, np.arange(h), want / np.maximum(lvl, .02) * 10 ** (chorus / 20))
fade = np.clip((n - np.arange(n)) / ((.7 if SOFT else 2.6) * sr), 0, 1) ** 1.3   # gentle version: stops with the voice
mix = np.tanh((m * g[:, None] * fade[:, None] + voice[:, None]) * 1.1)
sf.write(clip + "/_vs.wav", mix, sr)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", clip + "/_vs.wav", "-af", "loudnorm=I=-14:TP=-1:LRA=11", "-ar", "44100", "-b:a", "192k", out], check=True)
if SOFT: end -= 9
a, b = int(delay * sr), int(end * sr); mm = (m * g[:, None])
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)))
print("voice %.1f-%.1fs, total %.1fs; song under voice %.1f dB" % (delay, end, n / sr, db(mm[a:b]) - 20 * np.log10(.16)))
