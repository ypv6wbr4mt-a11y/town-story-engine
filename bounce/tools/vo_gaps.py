"""Silent stretches in the narration (time_is_money, 2026-12-15): insert silence before chosen beats so the picture
can play a moment with no words (a reveal, a silent ending), and pad the end.

    python bounce/tools/vo_gaps.py bounce/clips/<name>

Reads plan.json "vo_gaps": {"<beat index>": seconds, ...} (silence added before that beat's first word, split at
the middle of the natural pause there) and "vo_tail": seconds (silence after the last word). Works from the
untouched voice (audio/vo_nogap.wav + timings_nogap.json, saved on the first run), so it can be rerun after any
change. Rewrites audio/vo.wav and timings.json. Silent plan beats ({"text": ""}) need no entry of their own: give
the gap to the next spoken beat and use "lead" there.
"""
import json
import os
import shutil
import sys
import wave

import numpy as np

clip = sys.argv[1]
A = os.path.join(clip, "audio")
vo, vo0 = os.path.join(A, "vo.wav"), os.path.join(A, "vo_nogap.wav")
tp, tp0 = os.path.join(clip, "timings.json"), os.path.join(clip, "timings_nogap.json")
if not os.path.exists(vo0) or os.path.getmtime(vo) > os.path.getmtime(vo0) + 1:   # a fresh voice: re-base
    shutil.copyfile(vo, vo0)
    shutil.copyfile(tp, tp0)
plan = json.load(open(os.path.join(clip, "plan.json"), encoding="utf8"))
tm = json.load(open(tp0))
f = wave.open(vo0)
sr, ch, sw = f.getframerate(), f.getnchannels(), f.getsampwidth()
a = np.frombuffer(f.readframes(f.getnframes()), np.int16).reshape(-1, ch)
f.close()

# global word index of every beat's first word
starts, k = {}, 0
for i, b in enumerate(plan["beats"]):
    n = len(b["text"].split())
    if n:
        starts[i] = k
    k += n
gaps = sorted(((starts[int(i)], float(s)) for i, s in (plan.get("vo_gaps") or {}).items() if int(i) in starts), reverse=True)
times = [list(t) for t in tm["times"]]
for wi, sec in gaps:                          # from the end, so earlier cut points stay valid
    if wi == 0:
        cut = 0.0
    else:
        cut = (times[wi - 1][1] + times[wi][0]) / 2
    s = int(round(cut * sr))
    a = np.concatenate([a[:s], np.zeros((int(round(sec * sr)), ch), np.int16), a[s:]])
    for t in times[wi:]:
        t[0] = round(t[0] + sec, 3)
        t[1] = round(t[1] + sec, 3)
tail = float(plan.get("vo_tail", 0.0))
if tail:
    a = np.concatenate([a, np.zeros((int(round(tail * sr)), ch), np.int16)])
w = wave.open(vo, "w")
w.setnchannels(ch); w.setsampwidth(sw); w.setframerate(sr)
w.writeframes(a.tobytes()); w.close()
os.utime(vo0)                                 # keep the base newer than the output we just wrote
tm["times"] = times
tm["duration"] = round(len(a) / sr, 3)
json.dump(tm, open(tp, "w"))
print("vo_gaps: %d gap(s), tail %.1fs -> %.2fs" % (len(gaps), tail, tm["duration"]))
