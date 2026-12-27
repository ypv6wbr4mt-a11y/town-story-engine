"""Frames + captions + title card + sound -> out.mp4 (THE FIRST MAGIC, part 2) and scenes/scene_01..06.mp4 (separate clips
without captions). python assemble.py"""
import json, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import film as F  # noqa: E402
import post as P  # noqa: E402  (bounce/tools, put on the path by film.py)
W, H, FPS = 1080, 1920, F.FPS; WEB = os.path.join(F.CLIP, "web"); AUD = os.path.join(F.CLIP, "audio", "final_audio.wav"); CZ = os.path.join(F.ROOT, "bounce", "render", "web", "node_modules", "@fontsource", "cinzel", "files")
FR = []
for p in F.PARTS: FR += [os.path.join(WEB, "hd_" + p["id"], "%04d.jpg" % (i + 1)) for i in range(int(round(p["t"][1] * FPS)) - int(round(p["t"][0] * FPS)))]
NF = int(round(F.END * FPS)); FR += [None] * (NF - len(FR))   # after the cut to black: the title card
P.STYLES["word"] = dict(P.STYLES["word"], base=.76)
def caps():
    w = json.load(open(os.path.join(F.CLIP, "audio", "words.json"))); out = []
    for a, b in zip(w, w[1:]): b["t0"] = max(b["t0"], a["t0"] + .10) if b["t0"] - a["t0"] < .10 else b["t0"]          # every word stays up long enough to see
    for i, x in enumerate(w):
        n = w[i + 1]["t0"] if i + 1 < len(w) else 1e9; out.append((x["t0"], min(n, x["t1"] + .22), x["w"].replace("…", "").strip().lower()))
    return out
CAPS = caps() if os.path.exists(os.path.join(F.CLIP, "audio", "words.json")) else []
def font():
    from fontTools.ttLib import TTFont
    o = os.path.join(F.ROOT, "assets", "fonts", "Cinzel-Black.ttf")
    if not os.path.exists(o): f = TTFont(os.path.join(CZ, "cinzel-latin-900-normal.woff2")); f.flavor = None; f.save(o)
    return o
def end_card(t):
    im = Image.new("RGB", (W, H)); u = t - F.BLACK - .3
    if u < 0: return im
    a = min(1, u / .3); z = 1 + .02 * u; L = Image.new("RGB", im.size); d = ImageDraw.Draw(L); c = lambda q: tuple(int(v * a) for v in q)  # noqa: E731
    for y, txt, size, col in ((.385, "THE FIRST MAGIC", 78, (226, 222, 255)), (.455, "PART 3", 176, (255, 214, 110)), (.575, "COMING SOON", 92, (255, 214, 110))): d.text((W / 2, H * .48 + (H * y - H * .48) * z), txt, font=ImageFont.truetype(font(), int(size * z)), anchor="mm", fill=c(col))
    w = 330 * min(1, u / .6); d.line([(W / 2 - w, H * .523), (W / 2 + w, H * .523)], fill=c((200, 150, 60)), width=4)
    g = L.filter(ImageFilter.GaussianBlur(30)); return Image.fromarray(np.clip(np.asarray(L).astype(int) + np.asarray(g).astype(int) * 8 // 10, 0, 255).astype(np.uint8))
def frame(i, captions):
    t = i / FPS; im = Image.open(FR[i]).convert("RGB") if FR[i] else end_card(t)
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
    miss = [f for f in FR if f and not os.path.exists(f)]; assert not miss, "%d frames are not drawn yet, first: %s" % (len(miss), miss[0])
    font(); S = os.path.join(F.CLIP, "scenes"); C = os.path.join(F.CLIP, "cap_parts"); os.makedirs(S, exist_ok=True); os.makedirs(C, exist_ok=True); T = F.SCENE_T
    jobs = [(T[i], T[i + 1], os.path.join(C, "%02d.mp4" % (i + 1)), True, False) for i in range(6)] + [(T[i], T[i + 1], os.path.join(S, "scene_%02d.mp4" % (i + 1)), False, True) for i in range(6)]
    with ProcessPoolExecutor(4) as ex:
        for o in ex.map(encode, jobs): print(os.path.relpath(o, F.CLIP), flush=True)
    open(os.path.join(C, "list.txt"), "w").write("".join("file '%02d.mp4'\n" % (i + 1) for i in range(6)))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", os.path.join(C, "list.txt"), "-i", AUD, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "lowpass=15000,alimiter=limit=0.6:attack=2:release=60:level=disabled", "-c:a", "aac", "-b:a", "256k", "-t", "%g" % F.END, "-movflags", "+faststart", os.path.join(F.CLIP, "out.mp4")], check=True)
    print("DONE", os.path.join(F.CLIP, "out.mp4"))
