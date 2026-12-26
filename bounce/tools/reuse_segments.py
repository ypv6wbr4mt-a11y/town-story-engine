"""Reuse already-drawn segments after a plan change: only new or changed scenes get drawn again.

    python bounce/tools/reuse_segments.py bounce/clips/<name> <res> <samples>     e.g. ... 720x1280 6

Moves <clip>/segs to <clip>/segs_old (once), bakes every segment of the new plan (fast, no Blender), and copies
the frames of any old segment whose animation is the same (within tiny timing differences: at most 3 frames off)
into the new segment, marked as drawn for story_render.py with the same <res> and <samples>. Prints the rest
("TODO"), which story_render.py then draws. Delete segs_old when the video is done.
"""
import glob, json, os, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
C = os.path.abspath(sys.argv[1])
RES, SAMPLES = sys.argv[2], sys.argv[3]
def load(path):
    b = json.load(open(path))
    b.pop("name", None); b.pop("events", None)            # names and footstep events only change the sound
    b["effects"] = [e for e in b.get("effects", []) if e.get("kind") != "sfx"]
    return b
def close(a, b, tol=0.03):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return abs(a - b) <= tol
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(close(a[k], b[k], tol) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(close(x, y, tol) for x, y in zip(a, b))
    return a == b
old = C + "/segs_old"
if not os.path.isdir(old):
    os.rename(C + "/segs", old)
os.makedirs(C + "/segs", exist_ok=True)
olds = []
for d in glob.glob(old + "/*"):
    if os.path.exists(d + "/rendered.ok") and os.path.exists(d + "/bake.json"):
        olds.append((load(d + "/bake.json"), d))
sys.path.insert(0, C)
import importlib.util
spec = importlib.util.spec_from_file_location("story", C + "/story.py"); st = importlib.util.module_from_spec(spec); spec.loader.exec_module(st)
tag = "%s %s %s" % (RES, SAMPLES, os.path.getmtime(C + "/plan.json"))
todo = []
for i in range(len(st.SEGMENTS)):
    out = "%s/segs/%d" % (C, i)
    os.makedirs(out, exist_ok=True)
    subprocess.run([sys.executable, ROOT + "/bounce/run.py", C + "/story.py", "--fps", str(st.FPS), "--curves", "--out", out],
                   env=dict(os.environ, SEG=str(i)), capture_output=True, check=True)
    nb = load(out + "/bake.json")
    def same(ob):
        if len(ob["frames"]) != len(nb["frames"]) or ob["set"] != nb["set"]:
            return False
        rest = all(close(ob.get(k), nb.get(k), 0.06) for k in set(ob) | set(nb) if k != "frames")
        bad = sum(1 for x, y in zip(ob["frames"], nb["frames"]) if not close(x, y, 0.06))
        return rest and bad <= 3           # a face or turn landing one frame earlier: looks the same
    hit = next((d for ob, d in olds if same(ob)), None)
    if hit:
        src = hit + "/frames"
        if os.path.isdir(out + "/frames"):
            shutil.rmtree(out + "/frames")
        shutil.copytree(src, out + "/frames")
        open(out + "/rendered.ok", "w").write(tag)
        print("seg %d %s: reused from %s" % (i, st.SEGMENTS[i][0], os.path.basename(hit)))
    else:
        todo.append(i)
        print("seg %d %s: must draw" % (i, st.SEGMENTS[i][0]))
print("TODO", ",".join(map(str, todo)))
