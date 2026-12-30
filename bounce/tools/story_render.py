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
ap.add_argument("--segs", default=None)
ap.add_argument("--only-post", action="store_true")
ap.add_argument("--ambience", action="store_true", help="add per-set ambience beds (off by default: user 2026-11-18)")
ap.add_argument("--jobs", type=int, default=3, help="segments rendered at the same time")
ap.add_argument("--grade", default="vivid", help="colour grade preset from grade.py, or none")
ap.add_argument("--music-db", default="15", help="music bed level under the voice, dB")
ap.add_argument("--keep-joined", action="store_true", help="carry on a joining step that was stopped before the captions")
ap.add_argument("--mark", action="store_true", help="mark --segs as already drawn (after copying their frames in)")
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

    import hashlib
    PL = json.load(open(os.path.join(clip, "plan.json"), encoding="utf8")) if os.path.exists(os.path.join(clip, "plan.json")) else {}
    TM = json.load(open(os.path.join(clip, "timings.json")))["times"] if PL else []

    def seg_tag(i):
        """Same tag = the finished pictures are still right: this beat's staging, its word times, length and the cast."""
        if not PL:
            return "%s %s %s" % (args.res, args.samples, os.path.getmtime(os.path.join(clip, "story.py")))
        b, t0, t1 = PL["beats"][i], story.SEGMENTS[i][1], story.SEGMENTS[i][2]
        k = sum(len(x["text"].split()) for x in PL["beats"][:i])
        tm = [[round(u - t0, 2), round(v - t0, 2)] for u, v in TM[k:k + len(b["text"].split())]]
        f = story.frames_of(t0, t1)
        who = json.dumps(b)
        cast = {r: a for r, a in PL.get("cast", {}).items() if '"%s"' % r in who}
        return "%s %s %s" % (args.res, args.samples, hashlib.sha1(json.dumps([i, b, tm, f[1] - f[0], cast], sort_keys=True).encode()).hexdigest())

    if args.mark:                                         # adopt pictures that are already right (moved from another clip)
        for i in segs:
            open(os.path.join(clip, "segs", str(i), "rendered.ok"), "w").write(seg_tag(i))
        sys.exit("marked %d segments as drawn" % len(segs))

    def render_seg(i):
        out = os.path.join(clip, "segs", str(i))
        tag = seg_tag(i)
        marker = os.path.join(out, "rendered.ok")      # finished earlier with the same plan and settings: keep it
        if os.path.exists(marker) and open(marker).read() == tag:
            print("segment %d %s ok (already drawn)" % (i, story.SEGMENTS[i][0]), flush=True)
            return True
        cmd = [sys.executable, os.path.join(B, "run.py"), os.path.join(clip, "story.py"), "--fps", str(FPS),
               "--res", args.res, "--samples", str(args.samples), "--sheet-only", "--out", out]
        if args.quality:
            cmd += ["--quality", args.quality]
        env = dict(os.environ, SEG=str(i))
        r = subprocess.run(cmd, env=env, capture_output=True, text=True)
        ok = "done ->" in r.stdout
        print("segment %d %s %s" % (i, story.SEGMENTS[i][0], "ok" if ok else "FAILED"), flush=True)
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
old = sorted(glob.glob(os.path.join(fdir, "*.png")), key=os.path.getmtime)
for f in old[-16:] if args.keep_joined else old:       # the newest ones may be half written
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
if args.keep_joined:
    pairs = [(s, d) for s, d in pairs if not os.path.exists(d)]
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
for k, w in enumerate(words):
    t0 = times[k][0]
    t1 = times[k + 1][0] if k + 1 < len(words) else tm["duration"]
    t1 = min(t1, max(times[k][1] + 0.6, t0 + 0.35))    # long silent stretches (plan "vo_gaps"): no caption hangs
    text = w.strip('".,!?;:¿¡').lower()
    if text:
        caps.append([t0, t1, text, "word"])
data = dict(fps=FPS, captions=caps, effects=[])
base = json.load(open(os.path.join(clip, "plan.json"), encoding="utf8")).get("caption_base") \
    if os.path.exists(os.path.join(clip, "plan.json")) else None
if base:                                       # plan "caption_base": this story's caption height (0 top, 1 bottom)
    post.STYLES["word"]["base"] = float(base)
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
