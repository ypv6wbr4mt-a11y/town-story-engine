"""sheets.py: puts the look_<part> pictures on joined sheets A/B/C.jpg (web folder)."""
import glob, os
from PIL import Image, ImageDraw
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "bounce", "clips", "first_magic", "web")
for out, ps in (("A", "s1a s1b s1c s1d s1e s2"), ("B", "s3a s3b s3c s4a s4b s4c s4d"), ("C", "s5a s5b s5c s5d s5e s6a s6b")):
    ims = [(p, f) for p in ps.split() for f in sorted(glob.glob(os.path.join(W, "look_" + p, "*.jpg")))]
    c = 7; s = Image.new("RGB", (280 * c, 498 * -(-len(ims) // c)))
    for i, (p, f) in enumerate(ims):
        m = Image.open(f).resize((280, 498)); ImageDraw.Draw(m).text((6, 6), p + " " + os.path.basename(f)[:-4], fill="yellow"); s.paste(m, (i % c * 280, i // c * 498))
    s.save(os.path.join(W, out + ".jpg"), quality=88); print(out, len(ims))
