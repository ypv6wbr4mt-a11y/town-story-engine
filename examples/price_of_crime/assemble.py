"""Frames + captions + sound -> out.mp4 (the 2:00 film) and scenes/scene_01.mp4 ... scene_12.mp4 (separate clips, same captions-free
picture + their own sound, ready for CapCut). python assemble.py [--sheet]"""
import json, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import film as F  # noqa: E402
import post as P  # noqa: E402  (bounce/tools, put on the path by film.py)
W, H, FPS = 1080, 1920, F.FPS; WEB = os.path.join(F.CLIP, "web"); AUD = os.path.join(F.CLIP, "audio", "final_audio.wav"); CZ = os.path.join(F.ROOT, "bounce", "render", "web", "node_modules", "@fontsource", "cinzel", "files")
FR = []
for p in F.PARTS: FR += [os.path.join(WEB, "hd_" + p["id"], "%04d.jpg" % (i + 1)) for i in range(int(round((p["t"][1] - p["t"][0]) * FPS)))]
assert len(FR) == int(F.END * FPS), len(FR)
P.STYLES["word"] = dict(P.STYLES["word"], base=.775)
def caps():
    w = json.load(open(os.path.join(F.CLIP, "audio", "words.json"))); out = []
    for i, x in enumerate(w):
        n = w[i + 1]["t0"] if i + 1 < len(w) else 1e9; out.append((x["t0"], min(n, x["t1"] + .22), x["w"].replace("…", "").strip().lower()))
    return out
CAPS = caps() if os.path.exists(os.path.join(F.CLIP, "audio", "words.json")) else []
def font():
    from fontTools.ttLib import TTFont
    o = os.path.join(F.ROOT, "assets", "fonts", "Cinzel-Black.ttf")
    if not os.path.exists(o): f = TTFont(os.path.join(CZ, "cinzel-latin-900-normal.woff2")); f.flavor = None; f.save(o)
    return o
def end_card(im, t):
    u = t - 118.55
    if u < 0: return im
    a = min(1, u / .35); f = ImageFont.truetype(font(), int(96 * (1 + .03 * u))); L = Image.new("RGB", im.size); d = ImageDraw.Draw(L); k = 0 if u > .3 else int(14 * (1 - u / .3))
    for dx, c in ((-k, (255, 30, 50)), (k, (60, 120, 255)), (0, (238, 232, 222))):
        for j, s in enumerate(("TO BE", "CONTINUED…")): d.text((W / 2 + dx, H * .45 + j * 120), s, font=f, anchor="mm", fill=tuple(int(q * a) for q in c))
    g = L.filter(ImageFilter.GaussianBlur(26)); return Image.fromarray(np.clip(np.asarray(im).astype(int) + np.asarray(L) + np.asarray(g) // 2, 0, 255).astype(np.uint8))
def frame(i, captions):
    t = i / FPS; im = end_card(Image.open(FR[i]).convert("RGB"), t)
    if captions:
        live = [(a, b, x, "word") for a, b, x in CAPS if a <= t < b]
        if live: im = im.convert("RGBA"); P._draw_caps(im, live[-1:], t, FPS); im = im.convert("RGB")
    return im.tobytes()
def encode(job):
    a, b, out, captions, t0 = job; n0, n1 = int(round(a * FPS)), int(round(b * FPS)); snd = ["-ss", "%.5f" % a, "-t", "%.5f" % (b - a), "-i", AUD, "-c:a", "aac", "-b:a", "256k", "-ar", "48000"] if t0 else ["-an"]
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-"] + snd + ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-threads", "2", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(n0, n1): p.stdin.write(frame(i, captions))
    p.stdin.close(); assert p.wait() == 0; return out
if __name__ == "__main__":
    miss = [f for f in FR if not os.path.exists(f)]; assert not miss, "%d frames are not drawn yet, first: %s" % (len(miss), miss[0])
    font(); S = os.path.join(F.CLIP, "scenes"); C = os.path.join(F.CLIP, "cap_parts"); os.makedirs(S, exist_ok=True); os.makedirs(C, exist_ok=True); T = F.SCENE_T
    jobs = [(T[i], T[i + 1], os.path.join(C, "%02d.mp4" % (i + 1)), True, False) for i in range(12)] + [(T[i], T[i + 1], os.path.join(S, "scene_%02d.mp4" % (i + 1)), False, True) for i in range(12)]
    with ProcessPoolExecutor(4) as ex:
        for o in ex.map(encode, jobs): print(os.path.relpath(o, F.CLIP), flush=True)
    open(os.path.join(C, "list.txt"), "w").write("".join("file '%02d.mp4'\n" % (i + 1) for i in range(12)))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", os.path.join(C, "list.txt"), "-i", AUD, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", "%g" % F.END, "-movflags", "+faststart", os.path.join(F.CLIP, "out.mp4")], check=True)
    print("DONE", os.path.join(F.CLIP, "out.mp4"))
