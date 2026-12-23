"""Close-up sheets of every clip, to go through each one by eye before a video is sent (user rule 2026-12-22).

    python bounce/tools/clip_sheets.py <clip_dir> [--every 4]        -> <clip_dir>/clip_sheets/00.jpg, 01.jpg, ...

Look for anything going through the ground, walls, objects or other people, floating feet, covered faces, odd light.
"""
import argparse
import glob
import os

from PIL import Image, ImageDraw

W, H, COLS, ROWS = 270, 480, 7, 3

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("--every", type=int, default=4)
    a = ap.parse_args()
    out = os.path.join(a.clip, "clip_sheets")
    os.makedirs(out, exist_ok=True)
    for f in glob.glob(os.path.join(out, "[0-9][0-9].jpg")):
        os.remove(f)
    pics = []
    for d in sorted(glob.glob(os.path.join(a.clip, "segs", "*", "frames")), key=lambda p: int(p.split(os.sep)[-2])):
        fs = sorted(glob.glob(os.path.join(d, "*.png")))
        pics += [("clip %s  picture %d" % (d.split(os.sep)[-2], k + 1), fs[k]) for k in range(0, len(fs), a.every)]
    for n in range(0, len(pics), COLS * ROWS):
        im = Image.new("RGB", (W * COLS, H * ROWS))
        dr = ImageDraw.Draw(im)
        for j, (name, f) in enumerate(pics[n:n + COLS * ROWS]):
            x, y = j % COLS * W, j // COLS * H
            im.paste(Image.open(f).convert("RGB").resize((W, H)), (x, y))
            dr.rectangle([x, y, x + 120, y + 14], fill=(0, 0, 0))
            dr.text((x + 3, y + 1), name, fill=(255, 255, 255))
        im.save(os.path.join(out, "%02d.jpg" % (n // (COLS * ROWS))), quality=88)
    print("%d pictures -> %s" % (len(pics), out))
