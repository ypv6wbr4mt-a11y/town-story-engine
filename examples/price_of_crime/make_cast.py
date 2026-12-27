"""Makes the new cast of "The Price of Crime" by recolouring and re-dressing bundled characters (no Roblox needed):
poc_jay, poc_victor, poc_ryan, poc_lena, poc_cop1, poc_cop2, poc_crook1, poc_crook2, poc_shadow.
Run: python examples/price_of_crime/make_cast.py"""
import json, os, shutil
import numpy as np
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AV, SP = os.path.join(ROOT, "assets", "avatars_classic"), os.path.join(ROOT, "avatars_classic")
hx = lambda h: np.array([int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)], np.float32)
U = 124.0                                     # atlas pixels per stud
TX, TY = 0.033 * 2048, 0.25 * 1024            # torso front: waist (x) and centre line (y); up the body = +x
FEET = ((0.592, 0.0), (0.788, 0.0))


def recolour(im, skin, new_skin, top, legs, lo=0.35, hi=1.25):
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    L = a @ np.array([.3, .59, .11], np.float32)
    m = np.abs(a - hx(skin)).sum(2) < 60
    m[int(.78 * 1024):, 540:] = True
    out = a.copy()
    xs = np.arange(2048)[None, :].repeat(1024, 0)
    ys = np.arange(1024)[:, None].repeat(2048, 1)
    leg = (xs > 0.582 * 2048) & (ys < 0.63 * 1024)
    for reg, col in ((~leg, top), (leg, legs)):
        if col is None:
            continue
        r = reg & ~m
        med = np.median(L[r]) + 1
        k = np.clip(L / med, lo, hi)[..., None]
        out[r] = (hx(col) * k)[r]
    if new_skin:
        out[m] = hx(new_skin)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def shoes(im, col, sole="#d9dbe0", h=0.42):
    d = ImageDraw.Draw(im)
    for x0 in (0.600, 0.7955):
        x = int(x0 * 2048)
        d.rectangle([x, 0, int(x0 * 2048 + (0.019 * 2048) + h * U), 630], fill=col)
        d.rectangle([x, 0, int(x0 * 2048 + 0.019 * 2048 + 0.1 * U), 630], fill=sole)
    return im


def fr(d, z0, z1, x0, x1, col):
    """Rectangle on the torso front: z = studs above the waist (0..2), x = studs from the centre line."""
    d.rectangle([TX + z0 * U, TY + x0 * U, TX + z1 * U, TY + x1 * U], fill=col)


def poly(d, pts, col):
    d.polygon([(TX + z * U, TY + x * U) for x, z in pts], fill=col)


def hood_acc(col):
    """A pulled-up hood: half shell around the head, open at the face (-z = front in Roblox space)."""
    vs, ns, fs = [], [], []
    nu, nv = 18, 12
    for j in range(nv + 1):
        for i in range(nu + 1):
            a = np.radians(-148 + 296 * i / nu)        # 0 = back
            e = np.radians(-62 + 152 * j / nv)
            r = 0.86 if e < 0 else 0.86 + 0.06 * np.sin(e)
            n = np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)])
            p = n * r * np.array([0.98, 1.0, 1.02]) + np.array([0, 0.03, 0.02])
            if e < 0:                                  # drape onto the shoulders
                p = np.array([np.sin(a) * (0.86 + 0.16 * (-e)), -0.62 * np.sin(-e) / np.sin(1.08) , np.cos(a) * (0.86 + 0.16 * (-e))])
            vs.append(p.tolist()); ns.append(n.tolist())
    for j in range(nv):
        for i in range(nu):
            a, b = j * (nu + 1) + i, j * (nu + 1) + i + 1
            c, d = a + nu + 1, b + nu + 1
            fs += [[a, b, d], [a, d, c], [a, d, b], [a, c, d]]
    c = (hx(col) / 255).tolist()
    return dict(id=1, name="Hood", part="Head", texture=None, tint=c, verts=vs, normals=ns, uvs=[[0, 0]] * len(vs), faces=fs)


def make(name, base, hair, skin_from, skin, top, legs, role, paint=None, tint=None, hood=None, shoe=None, height=None, lohi=(0.35, 1.25)):
    d = os.path.join(AV, name)
    os.makedirs(d, exist_ok=True)
    j = json.load(open(os.path.join(AV, base, "avatar.json")))
    spec = json.load(open(os.path.join(SP, base + ".json")))
    im = recolour(Image.open(os.path.join(AV, base, "body.png")), skin_from, skin, top, legs, *lohi)
    if shoe:
        shoes(im, shoe)
    if paint:
        paint(ImageDraw.Draw(im))
    im.save(os.path.join(d, "body.png"))
    shutil.copy(os.path.join(AV, base, "face.png"), d)
    j["name"] = name
    j["parts"]["Head"]["color"] = (hx(skin) / 255).tolist()
    j["accessories"] = []
    for src, ids in (hair or []):
        for a in json.load(open(os.path.join(AV, src, "avatar.json")))["accessories"]:
            if ids and a["id"] not in ids:
                continue
            a = dict(a)
            if a["texture"]:
                t = Image.open(os.path.join(AV, src, a["texture"]))
                if tint:
                    al = t.convert("RGBA").split()[3]
                    x = np.asarray(t.convert("RGB")).astype(np.float32)
                    l = (x @ np.array([.3, .59, .11], np.float32))
                    k = np.clip(l / (np.median(l[np.asarray(al) > 0]) + 1), .3, 1.6)[..., None]
                    t = Image.merge("RGBA", (*Image.fromarray(np.clip(hx(tint) * k, 0, 255).astype(np.uint8)).split(), al))
                t.save(os.path.join(d, a["texture"]))
            j["accessories"].append(a)
    if hood:
        j["accessories"].append(hood_acc(hood))
    if height:
        j["height"] = height
    json.dump(j, open(os.path.join(d, "avatar.json"), "w"))
    spec.update(name=name, role=role, body_colors={k: skin for k in spec["body_colors"]}, made_by="examples/price_of_crime/make_cast.py", copy_of=base)
    json.dump(spec, open(os.path.join(SP, name + ".json"), "w"), indent=2)
    print("made", name)


def suit(tie, lapel=None, chain=None, shirt="#f1efe8"):
    def p(d):
        poly(d, [(-.30, 2.0), (.30, 2.0), (0, .95)], shirt)
        poly(d, [(-.09, 1.86), (.09, 1.86), (.13, 1.12), (0, .98), (-.13, 1.12)], tie)
        poly(d, [(-.10, 2.0), (.10, 2.0), (.07, 1.82), (-.07, 1.82)], tie)
        if lapel:
            for s in (-1, 1):
                poly(d, [(s * .30, 2.0), (s * .46, 1.75), (s * .36, 1.62), (s * .02, .9), (0, .98)], lapel)
        if chain:
            fr(d, 1.18, 1.38, .52, .78, chain)
        for z in (.35, .65):
            fr(d, z, z + .07, -.035, .035, chain or "#0b0b0d")
    return p


def uniform(d):
    navy = "#0f1830"
    poly(d, [(-.2, 2.0), (.2, 2.0), (0, 1.72)], "#0a0f1e")
    fr(d, .95, 1.75, -.05, .05, "#0a0f1e")
    poly(d, [(.42, 1.52), (.56, 1.62), (.70, 1.52), (.66, 1.28), (.56, 1.18), (.46, 1.28)], "#e8b53a")
    poly(d, [(.49, 1.48), (.63, 1.48), (.56, 1.3)], "#fff0b8")
    fr(d, 1.28, 1.42, -.74, -.4, "#c9d2e6")
    fr(d, .0, .22, -1, 1, "#07080c")
    fr(d, .02, .2, -.14, .14, "#d9b24a")
    for s in (-1, 1):
        fr(d, .85, 1.12, min(s * .35, s * .75), max(s * .35, s * .75), "#16223f")


def coat(d):
    poly(d, [(-.34, 2.0), (.34, 2.0), (0, .85)], "#eceae4")
    poly(d, [(-.09, 1.88), (.09, 1.88), (.12, 1.05), (0, .9), (-.12, 1.05)], "#3a1420")
    for s in (-1, 1):
        poly(d, [(s * .34, 2.0), (s * .62, 1.8), (s * .5, 1.5), (s * .05, .8), (0, .85)], "#7f6138")
    fr(d, .28, .46, -1, 1, "#5a4325")
    fr(d, .26, .48, -.13, .13, "#c9a24a")
    for z in (.62, 1.0, 1.35):
        for x in (-.62, .62):
            fr(d, z, z + .08, x - .04, x + .04, "#3d2c16")


LIGHT = "#F5CDB0"
if __name__ == "__main__":
    make("poc_jay", "jax", [("remy", None)], LIGHT, "#C68A5E", "#24262e", "#1c1e26", "Jay, 16 (black hoodie, dark trousers, white trainers)", shoe="#f6f7fa", lohi=(.3, 1.9))
    make("poc_victor", "principal", [("principal", None)], "#A9714B", "#E9BE98", "#17161b", "#121116", "Victor, the richest criminal", paint=suit("#d9a93a", "#2a2830", "#e8c15a", "#17141a"), height=1.25, lohi=(.4, 1.8))
    make("poc_ryan", "principal", [("doctor", None)], "#A9714B", "#D9A27A", "#9a7a4c", "#23252e", "Detective Ryan (trench coat)", paint=coat, height=1.2, lohi=(.7, 1.2))
    make("poc_lena", "principal", [("nora", None)], "#A9714B", "#EFC3A0", "#18264a", "#10182c", "Officer Lena, Ryan's assistant", paint=uniform, height=1.12, lohi=(.6, 1.4))
    make("poc_cop1", "principal", [("pizza_guy", [95848089772705])], "#A9714B", "#EAB892", "#18264a", "#10182c", "police officer", paint=uniform, tint="#141f3d", height=1.2, lohi=(.6, 1.4))
    make("poc_cop2", "principal", [("pizza_guy", [95848089772705])], "#A9714B", "#8D5A3B", "#18264a", "#10182c", "police officer", paint=uniform, tint="#141f3d", height=1.2, lohi=(.6, 1.4))
    make("poc_crook1", "jax", None, LIGHT, "#EAB892", "#5a1220", "#1c1e26", "criminal in a red hood", hood="#5a1220", lohi=(.4, 1.6))
    make("poc_crook2", "jax", None, LIGHT, "#8D5A3B", "#2c3a2e", "#1c1e26", "criminal in a green hood", hood="#2c3a2e", lohi=(.4, 1.6))
    make("poc_shadow", "principal", None, "#A9714B", "#08080b", "#0b0b10", "#08080c", "the hooded stranger", hood="#0d0d13", height=1.3, lohi=(.6, 1.5))
