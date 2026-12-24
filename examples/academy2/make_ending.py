"""Puts the concluding ending's voice (voice/ending.mp3, already aligned by audio_tools/voice.py in <dir>) after "...in the main hall…".
Everything before it keeps its exact timing. Run: python examples/academy2/make_ending.py <dir with script.txt, timings.json, audio/vo.wav>"""
import json, os, shutil, sys, wave
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
C, E = os.path.join(R, "bounce", "clips", "academy2", ""), os.path.join(sys.argv[1], "")


def rd(p):
    w = wave.open(p)
    return np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels()).astype(float), w.getframerate()


if not os.path.exists(C + "audio/vo_nogap_old.wav"):
    shutil.copy(C + "audio/vo_nogap.wav", C + "audio/vo_nogap_old.wav"); shutil.copy(C + "timings_nogap.json", C + "timings_nogap_old.json")
o, sr = rd(C + "audio/vo_nogap_old.wav"); n, s2 = rd(E + "audio/vo.wav")
assert sr == s2 and o.shape[1] == n.shape[1], (sr, s2, o.shape, n.shape)
new, times = open(E + "script.txt", encoding="utf8").read().strip(), json.load(open(E + "timings.json"))
assert len(new.split()) == len(times)
t = json.load(open(C + "timings_nogap_old.json")); k = [i for i, w in enumerate(t["words"]) if w.startswith("hall")][0] + 1
rm = lambda x: np.sqrt((x[abs(x) > 300] ** 2).mean())
n = n * rm(o[int(30 * sr):int(39.4 * sr)]) / rm(n)
s0 = t["times"][k][0] - times[0][0]                       # the first new word starts exactly where "and every night" did
cut, f, i = int(39.5 * sr), int(.02 * sr), int(round(s0 * sr))
a = o[:cut].copy(); a[-f:] *= np.linspace(1, 0, f)[:, None]
L = np.zeros((i + len(n), o.shape[1])); L[:cut] = a; L[i:] += n
w = wave.open(C + "audio/vo_nogap.wav", "w"); w.setnchannels(o.shape[1]); w.setsampwidth(2); w.setframerate(sr)
w.writeframes(np.clip(L, -32700, 32700).astype("<i2").tobytes()); w.close()
t = dict(t, words=t["words"][:k] + new.split(), times=t["times"][:k] + [[round(x + s0, 3) for x in q] for q in times], duration=round(len(L) / sr, 3))
for p in ("timings_nogap.json", "timings.json"):
    json.dump(t, open(C + p, "w"), ensure_ascii=False)
os.utime(C + "audio/vo.wav", (1, 1))                      # vo_gaps.py: vo_nogap.wav is the base
s = open(R + "/examples/academy2/script.txt", encoding="utf8").read().strip(); h = s.index("main hall…") + len("main hall…")
for p in (R + "/examples/academy2/script.txt", C + "script.txt"):
    open(p, "w", encoding="utf8").write(s[:h] + " " + new + "\n")
print(t["duration"], "s,", len(t["words"]), "words")
