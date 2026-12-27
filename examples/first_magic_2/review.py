"""review.py <out.jpg> <every n frames> <parts...>: contact sheet of the finished full-size frames, to look at every clip."""
import glob, os, sys
from PIL import Image, ImageDraw
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "bounce", "clips", "first_magic_2", "web"); out, n = sys.argv[1], int(sys.argv[2])
L = [f for p in sys.argv[3:] for f in sorted(glob.glob(os.path.join(W, "hd_" + p, "*.jpg"))) if (int(os.path.basename(f)[:-4]) - 1) % n == n // 2]
c = 12; w, h = 160, 284; s = Image.new("RGB", (w * c, h * -(-len(L) // c)))
for i, f in enumerate(L): m = Image.open(f); m.draft("RGB", (w * 2, h * 2)); m = m.resize((w, h)); ImageDraw.Draw(m).text((3, 3), f.split("hd_")[1][:-4], fill="yellow"); s.paste(m, (i % c * w, i // c * h))
s.save(out, quality=88); print(len(L), "pictures")
