"""Draw a story piece by piece and carry on where it stopped (slow computers, sessions that can end).

    python bounce/tools/render_resume.py bounce/clips/<name> [--res 1080x1920] [--samples 5] [--quality fast] [--jobs 2]

Finished beats (all frames there, plan unchanged) are skipped; progress goes to <clip>/progress.txt."""
import argparse, glob, hashlib, json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("clip"); ap.add_argument("--res", default="1080x1920"); ap.add_argument("--samples", default="5")
ap.add_argument("--quality", default="fast"); ap.add_argument("--jobs", type=int, default=2)
a = ap.parse_args()
clip = os.path.abspath(a.clip)
sys.path.insert(0, HERE)
import plan_story
FPS, SEGS, frames_of, _ = plan_story.load(clip)
beats = json.load(open(os.path.join(clip, "plan.json")))["beats"]
log = lambda m: open(os.path.join(clip, "progress.txt"), "a").write(time.strftime("%H:%M:%S ") + m + "\n")


def one(i):
    d = os.path.join(clip, "segs", str(i)); f0, f1 = frames_of(*SEGS[i][1:3])
    tag = hashlib.md5((json.dumps(beats[i]) + str((f0, f1, a.res, a.samples, a.quality))).encode()).hexdigest()
    ok = os.path.join(d, "done.txt")
    if os.path.exists(ok) and open(ok).read() == tag and len(glob.glob(d + "/frames/*.png")) == f1 - f0:
        return True
    t = time.time()
    for _try in (1, 2):
        out = os.path.join(d); os.makedirs(d, exist_ok=True)
        r = subprocess.run([sys.executable, os.path.join(HERE, "..", "run.py"), os.path.join(clip, "story.py"), "--fps", str(FPS), "--res", a.res,
                            "--samples", a.samples, "--quality", a.quality, "--sheet-only", "--out", out] + (["--dof", "-1"] if a.quality == "fast" else []),
                           env=dict(os.environ, SEG=str(i)), capture_output=True, text=True)
        if len(glob.glob(d + "/frames/*.png")) == f1 - f0:
            open(ok, "w").write(tag); log("beat %d done: %d frames, %.0f s" % (i, f1 - f0, time.time() - t))
            return True
        log("beat %d FAILED (try %d): %s" % (i, _try, (r.stdout + r.stderr)[-300:]))
    return False


res = list(ThreadPoolExecutor(a.jobs).map(one, range(len(SEGS))))
log("ALL DONE" if all(res) else "SOME FAILED %s" % [i for i, x in enumerate(res) if not x])
