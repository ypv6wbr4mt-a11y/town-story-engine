"""Helper of look.sh: picks N frames from every shot of a baked part, and pastes the drawn pictures on one sheet."""
import glob, json, os, sys
if sys.argv[1] == "--sheet":
    from PIL import Image, ImageDraw
    d = sys.argv[2]; fs = sorted(glob.glob(d + "/*.jpg")); ims = [Image.open(f).convert("RGB") for f in fs]
    if ims:
        w, h = ims[0].size; c = min(6, len(ims)); s = Image.new("RGB", (w * c, h * -(-len(ims) // c)))
        for i, im in enumerate(ims): ImageDraw.Draw(im).text((4, 4), os.path.basename(fs[i])[:4], fill=(255, 255, 0)); s.paste(im, (i % c * w, i // c * h))
        s.save(d + ".jpg", quality=88)
else:
    F = json.load(open(sys.argv[1]))["frames"]; N = int(sys.argv[2]); out = []; cuts = [i for i, f in enumerate(F) if i == 0 or f["cut"] != F[i - 1]["cut"]] + [len(F)]
    for a, b in zip(cuts, cuts[1:]): out += sorted({min(b - 1, a + int((b - a) * (k + .5) / N)) + 1 for k in range(N)})
    print(",".join(map(str, out)))
