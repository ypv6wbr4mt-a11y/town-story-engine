"""Quick look at a story without drawing every frame: a few stills per beat -> <clip>/stills/sheet_NN.jpg

    python bounce/tools/stills.py bounce/clips/<name> [--segs 0,3] [--res 360x640] [--jobs 2] [--per 1]

--per N = stills per shot (1 = its middle; 2 = early + late). Every still is labelled with beat, second and word."""
import argparse, glob, importlib.util, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
ROOT = os.path.dirname(B)
sys.path[:0] = [ROOT, os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera"), HERE]
import anim, settings  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("clip"); ap.add_argument("--segs"); ap.add_argument("--res", default="360x640")
ap.add_argument("--jobs", type=int, default=2); ap.add_argument("--per", type=int, default=1)
ap.add_argument("--samples", default="4"); ap.add_argument("--quality", default="fast")
a = ap.parse_args()
clip = os.path.abspath(a.clip)
sp = importlib.util.spec_from_file_location("story", os.path.join(clip, "story.py"))
st = importlib.util.module_from_spec(sp); sp.loader.exec_module(st)
tm = json.load(open(os.path.join(clip, "timings.json")))
segs = [int(s) for s in a.segs.split(",")] if a.segs else range(len(st.SEGMENTS))
out = os.path.join(clip, "stills"); os.makedirs(out, exist_ok=True)


def one(i):
    S = st.build(i)
    data = S.bake(st.FPS)
    d = os.path.join(out, "b%02d" % i); os.makedirs(d, exist_ok=True)
    for f in glob.glob(d + "/*.png"):
        os.remove(f)
    anim.save(data, d + "/bake.json")
    n = len(data["frames"])
    cuts = sorted({max(0, int(round(c[0] * st.FPS))) for c in S.cuts} | {0}) + [n]
    fr = []
    for c0, c1 in zip(cuts, cuts[1:]):
        for k in range(a.per):
            fr.append(min(n, 1 + int(c0 + (c1 - c0) * (k + .6) / (a.per + .2))))
    fr = sorted(set(fr))
    r = subprocess.run([settings.blender_exe(), "-b", "--python", os.path.join(B, "render", "blender_render.py"), "--", d + "/bake.json", d,
                        "--res", a.res, "--samples", a.samples, "--quality", a.quality, "--blur", "0", "--dof", "-1", "--frames",
                        ",".join(map(str, fr)) + ","[: len(fr) == 1]], capture_output=True, text=True)
    if "RENDERED" not in r.stdout:
        print("beat", i, "FAILED", r.stdout[-1500:], r.stderr[-1500:])
    return i


list(ThreadPoolExecutor(a.jobs).map(one, segs))
W, H = 216, 384
tiles = []
for i in segs:
    for f in sorted(glob.glob(os.path.join(out, "b%02d" % i, "*.png"))):
        t = st.SEGMENTS[i][1] + int(os.path.basename(f)[:4]) / st.FPS
        w = [x for x, (s, e) in zip(tm["words"], tm["times"]) if s <= t][-1:] or [""]
        im = Image.open(f).convert("RGB").resize((W, H))
        ImageDraw.Draw(im).text((5, 4), "b%d %.1fs %s" % (i, t, w[0]), fill="white", stroke_width=2, stroke_fill="black")
        tiles.append(im)
for f in glob.glob(os.path.join(out, "sheet_*.jpg")):
    os.remove(f)
for k in range(0, len(tiles), 14):
    part = tiles[k:k + 14]
    s = Image.new("RGB", (W * 7, H * ((len(part) + 6) // 7)))
    for j, im in enumerate(part):
        s.paste(im, ((j % 7) * W, (j // 7) * H))
    s.save(os.path.join(out, "sheet_%02d.jpg" % (k // 14)), quality=88)
print(len(tiles), "stills ->", out)
