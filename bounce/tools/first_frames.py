"""The first drawn frame of a beat can still show people in their starting state (standing next to the bed, the default
smile) before the beat's own "at 0" pose / face / sleep takes over. That flickers at the cut. This replaces the first
frame(s) of such beats with the next good one. Run it after drawing, before joining:

    python bounce/tools/first_frames.py <clip_dir>"""
import json
import os
import shutil
import sys

clip = sys.argv[1]
n = 0
for i, b in enumerate(json.load(open(os.path.join(clip, "plan.json"), encoding="utf8"))["beats"]):
    if not any(d.get("at", 0) == 0 and d["do"] in ("face", "pose", "sleep", "shock", "hide") for d in b.get("do", [])):
        continue
    fd, tw = os.path.join(clip, "segs", str(i), "frames"), os.path.join(clip, "segs", str(i), "twos.json")
    good = 2 if b.get("ones") or not os.path.exists(tw) else 3
    for f in range(1, good):
        shutil.copyfile(os.path.join(fd, "%04d.png" % good), os.path.join(fd, "%04d.png" % f))
    n += 1
print("first frames cleaned in", n, "beats")
