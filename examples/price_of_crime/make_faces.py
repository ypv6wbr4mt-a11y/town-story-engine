"""Extra faces for the film, in the style of assets/generated/faces: mad, madtalk, slytalk, worry, worrytalk, fear."""
import os
from PIL import Image, ImageDraw
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "generated", "faces"); N = Image.open(os.path.join(D, "smug.png")).width; K = 4 * N / 165; I = (22, 22, 22, 255)
def draw(name, brow, lid, mouth, pup=(6, 4), pr=6):
    m = Image.new("RGBA", (4 * N, 4 * N), (0, 0, 0, 0)); d = ImageDraw.Draw(m); L = lambda p, w=4: (d.line([(x * K, y * K) for x, y in p], fill=I, width=int(w * K), joint="curve"), [d.ellipse([(x - w / 2) * K, (y - w / 2) * K, (x + w / 2) * K, (y + w / 2) * K], fill=I) for x, y in p])
    for s, cx in ((1, 55), (-1, 109)):
        d.ellipse([(cx - 24) * K, 55 * K, (cx + 24) * K, 99 * K], fill=I); d.ellipse([(cx - 20) * K, 59 * K, (cx + 20) * K, 95 * K], fill=(255, 255, 255, 255)); px, py = cx + pup[0] * (1 if pup[0] else 0), 77 + pup[1]; d.ellipse([(px - pr) * K, (py - pr) * K, (px + pr) * K, (py + pr) * K], fill=I)
        if lid:                                                       # upper lid cuts the eye along the brow line
            a, b = lid; o, i = (cx - s * 25, a), (cx + s * 25, b); d.polygon([(o[0] * K, 50 * K), (i[0] * K, 50 * K), (i[0] * K, i[1] * K), (o[0] * K, o[1] * K)], fill=(0, 0, 0, 0)); L([o, i], 4.5)
        a, b = brow; L([(cx - s * 21, a), (cx + s * 19, b)], 5)
    if mouth == "frown": L([(68, 127), (74, 121), (82, 119), (90, 121), (96, 127)])
    if mouth == "flat": L([(70, 122), (94, 120)])
    if mouth == "wave": L([(64, 124), (70, 119), (76, 124), (82, 119), (88, 124), (94, 119), (100, 124)], 3.5)
    if mouth in ("open", "teeth", "small"):
        w, h = dict(open=(13, 9), teeth=(17, 8), small=(7, 9))[mouth]; d.rounded_rectangle([(82 - w) * K, (121 - h) * K, (82 + w) * K, (121 + h) * K], radius=h * .9 * K, fill=I); d.rounded_rectangle([(82 - w + 3) * K, (121 - h + 3) * K, (82 + w - 3) * K, (121 + h - 3) * K], radius=h * .6 * K, fill=(92, 14, 26, 255))
        if mouth != "small": d.rectangle([(82 - w + 5) * K, (121 - h + 3) * K, (82 + w - 5) * K, (121 - h + 6.5) * K], fill=(255, 255, 255, 255))
        d.ellipse([75 * K, 124 * K, 89 * K, (121 + h - 3) * K], fill=(240, 96, 110, 255)) if h > 8 else None
    m.resize((N, N), Image.LANCZOS).save(os.path.join(D, name + ".png"))
draw("mad", (44, 56), (62, 72), "frown"); draw("madtalk", (44, 56), (62, 72), "open"); draw("slytalk", (47, 53), (70, 73), "teeth"); draw("sly", (47, 53), (70, 73), "flat")
draw("worry", (50, 41), None, "wave", pr=5); draw("worrytalk", (50, 41), None, "open", pr=5); draw("fear", (46, 36), None, "small", pup=(0, 0), pr=3.5); draw("feartalk", (46, 36), None, "open", pup=(0, 0), pr=3.5)
