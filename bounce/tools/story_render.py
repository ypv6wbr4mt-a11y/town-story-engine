"""Render a segmented story clip end to end.

    python bounce/tools/story_render.py <clip_dir> [--res 540x960] [--samples 12] [--quality preview|final]
                                        [--segs 0,3,5] [--only-post] [--upscale 1080x1920]

<clip_dir>/story.py defines SEGMENTS and build(index); timings.json holds word times; audio/vo.wav the voice.
Steps: each segment -> run.py (frames in <clip>/segs/<i>/frames) -> joined into <clip>/frames (absolute numbering)
-> word captions (1-2 words, just below the middle) -> sfx.json from the segments' "sfx" effects + impacts
-> audio mix (audio_tools/mix.py) -> <clip>/out.mp4.
"""
import argparse
import glob
import importlib.util
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
ROOT = os.path.dirname(B)
sys.path.insert(0, HERE)
import post  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("clip")
ap.add_argument("--res", default="540x960")
ap.add_argument("--samples", type=int, default=12)
ap.add_argument("--quality", default=None)
ap.add_argument("--upscale", default=None, help="WxH: scale the drawn frames up (e.g. drawn at 720x1280 -> 1080x1920) "
                "before the captions go on, so the words stay sharp; for slow computers")
ap.add_argument("--blur", default=None, help="motion blur shutter; 0 = none (twice as fast on slow computers)")
ap.add_argument("--segs", default=None)
ap.add_argument("--only-post", action="store_true")
ap.add_argument("--ambience", action="store_true", help="add per-set ambience beds (off by default: user 2026-11-18)")
ap.add_argument("--jobs", type=int, default=3, help="segments rendered at the same time")
ap.add_argument("--grade", default="vivid", help="colour grade preset from grade.py, or none")
ap.add_argument("--music-db", default="15", help="music bed level under the voice, dB")
args = ap.parse_args()
clip = os.path.abspath(args.clip)

spec = importlib.util.spec_from_file_location("story", os.path.join(clip, "story.py"))
story = importlib.util.module_from_spec(spec)
spec.loader.exec_module(story)
FPS = story.FPS
segs = list(range(len(story.SEGMENTS))) if not args.segs else [int(s) for s in args.segs.split(",")]

def _upscale(job):
    from PIL import Image
    path, wh = job
    w, h = (int(v) for v in wh.lower().split("x"))
    im = Image.open(path)
    if im.size != (w, h):
        im.resize((w, h), Image.LANCZOS).save(path, compress_level=1)


# ------------------------------------------------------------------ 1. render segments
if not args.only_post:
    from concurrent.futures import ThreadPoolExecutor

    def render_seg(i):
        out = os.path.join(clip, "segs", str(i))
        tag = "%s %s %s" % (args.res, args.samples, os.path.getmtime(os.path.join(clip, "plan.json")))
        marker = os.path.join(out, "rendered.ok")      # finished earlier with the same plan and settings: keep it
        if os.path.exists(marker) and open(marker).read() == tag:
            print("segment %d %s ok (already drawn)" % (i, story.SEGMENTS[i][0]), flush=True)
            return True
        cmd = [sys.executable, os.path.join(B, "run.py"), os.path.join(clip, "story.py"), "--fps", str(FPS),
               "--res", args.res, "--samples", str(args.samples), "--sheet-only", "--out", out]
        if args.blur is not None:
            cmd += ["--blur", args.blur]
        if args.quality:
            cmd += ["--quality", args.quality]
        env = dict(os.environ, SEG=str(i))
        r = subprocess.run(cmd, env=env, capture_output=True, text=True)
        ok = "done ->" in r.stdout
        print("segment %d %s %s" % (i, story.SEGMENTS[i][0], "ok" if ok else "FAILED"), flush=True)
        for ln in r.stdout.splitlines():
            if ln.startswith("drawing stopped"):
                print("   ", ln, flush=True)
        if ok:
            open(marker, "w").write(tag)
        if not ok:
            print(r.stdout[-2000:], r.stderr[-2000:], flush=True)
        return ok

    with ThreadPoolExecutor(max(1, args.jobs)) as ex:
        results = list(ex.map(render_seg, segs))
    if not all(results):
        sys.exit(1)

# ------------------------------------------------------------------ 2. join frames
fdir = os.path.join(clip, "frames")
os.makedirs(fdir, exist_ok=True)
for f in glob.glob(os.path.join(fdir, "*.png")):
    os.remove(f)
import foley  # noqa: E402
sfx, pairs, amb = [], [], []
prev_set = None
for i, (name, t0, t1, set_name, fn) in enumerate(story.SEGMENTS):
    f0, f1 = story.frames_of(t0, t1)
    src = sorted(glob.glob(os.path.join(clip, "segs", str(i), "frames", "*.png")))
    if len(src) != f1 - f0:
        print("segment %d has %d frames, expected %d" % (i, len(src), f1 - f0))
    for k, s in enumerate(src[: f1 - f0]):
        pairs.append((s, os.path.join(fdir, "%04d.png" % (f0 + k + 1))))
    bake = json.load(open(os.path.join(clip, "segs", str(i), "bake.json")))
    base = f0 / FPS
    fx, bed = foley.segment(bake, base, set_name, prev_set)
    sfx += fx
    if bed and args.ambience:          # ambience beds read as hiss/noise to the user: off unless asked for
        amb.append(bed)
    prev_set = set_name
    for e in bake.get("effects", []):
        if e["kind"] == "sfx":
            sfx.append([round(base + e["t"], 3), e["name"], e.get("gain", 1.0), e.get("dur")])
if args.grade != "none":
    import grade
    grade.grade_files(pairs, args.grade)
else:
    for s, d in pairs:
        shutil.copyfile(s, d)
if args.upscale:
    from multiprocessing import Pool
    with Pool(max(1, os.cpu_count() or 1)) as pool:
        pool.map(_upscale, [(d, args.upscale) for _, d in pairs])
# smooth scene changes: plan beat "fade_out": 0.9 (its last 0.9 s sinks to black), "fade_in": [0.4, 0.6] (black until
# 0.4 s into the beat, then up over 0.6 s; a plain number = from the beat's start). The words stay bright.
from PIL import Image as _Im  # noqa: E402
for i, bt in enumerate(json.load(open(os.path.join(clip, "plan.json"), encoding="utf8"))["beats"]):
    if not (bt.get("fade_out") or bt.get("fade_in")):
        continue
    f0, f1 = story.frames_of(*story.SEGMENTS[i][1:3])
    fi = bt.get("fade_in") or 0
    a_, d_ = fi if isinstance(fi, list) else (0.0, fi)
    for f in range(f0, f1):
        u = 1.0
        if d_:
            u = min(u, max(0.0, ((f - f0) / FPS - a_) / d_))
        if bt.get("fade_out"):
            u = min(u, (f1 - 1 - f) / (bt["fade_out"] * FPS))
        p_ = os.path.join(fdir, "%04d.png" % (f + 1))
        if u < 1.0 and os.path.exists(p_):
            u = u * u * (3 - 2 * u)
            _Im.open(p_).convert("RGB").point(lambda v, u=u: int(v * u + 0.5)).save(p_, compress_level=1)
sfx.sort(key=lambda e: e[0])
json.dump(sfx, open(os.path.join(clip, "sfx.json"), "w"))
json.dump(amb, open(os.path.join(clip, "amb.json"), "w"))

# ------------------------------------------------------------------ 3. word captions (one word at a time, lowercase)
tm = json.load(open(os.path.join(clip, "timings.json")))
words, times = tm["words"], tm["times"]
cp = os.path.join(clip, "captions.json")       # a dub (tools/dub.py): staging keeps the source words, captions
if os.path.exists(cp):                         # show the spoken language
    c = json.load(open(cp, encoding="utf8"))
    words, times = c["words"], c["times"]
caps = []
pp = os.path.join(clip, "plan.json")
beats_ = json.load(open(pp, encoding="utf8"))["beats"]
fade_ends = [story.SEGMENTS[i][2] for i, bt in enumerate(beats_) if bt.get("fade_out")]
fade_ends += [story.SEGMENTS[i][1] for i, bt in enumerate(beats_) if i and bt.get("look") == "black"]   # cut to black
low = [story.SEGMENTS[i][1:3] for i, bt in enumerate(beats_) if bt.get("caption") == "low"]
for k, w in enumerate(words):
    t0 = times[k][0]
    t1 = times[k + 1][0] if k + 1 < len(words) else tm["duration"]
    t1 = min(t1, max(times[k][1] + 0.6, t0 + 0.35))    # long silent stretches (plan "vo_gaps"): no caption hangs
    t1 = min([t1] + [e for e in fade_ends if e > t0])      # a word never hangs over the dark after a fade
    text = w.strip("\".,!?;:¿¡'‘’“”").lower()
    text = {"i": "I", "i'm": "I'm", "i'll": "I'll", "i've": "I've", "i'd": "I'd"}.get(text.replace("’", "'"), text)
    if text:
        caps.append([t0, t1, text, "word_low" if any(a <= t0 + 0.02 < b for a, b in low) else "word"])
data = dict(fps=FPS, captions=caps, effects=[])
post.captions(fdir, data)

# ------------------------------------------------------------------ 4. audio + encode
subprocess.run([sys.executable, os.path.join(ROOT, "audio_tools", "mix.py"), "%.3f" % tm["duration"]], cwd=clip,
               check=True, env=dict(os.environ, MUSIC_DB=args.music_db))
post.sheet(fdir, clip, FPS, per=FPS * 3, cols=8, w=120)
silent = os.path.join(clip, "silent.mp4")
post.encode(fdir, silent, FPS)
out = os.path.join(clip, "out.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", os.path.join(clip, "audio", "final_audio.wav"),
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
print("done ->", out)
