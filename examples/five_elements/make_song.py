"""Anime theme song for "Everyone Has an Element". Run: python examples/five_elements/make_song.py <out_dir>
The band is synthesised here; the singer is an ElevenLabs voice re-pitched note by note (WORLD vocoder).
Writes theme_song.mp3, theme_instrumental.wav, theme_vocal.wav."""
import base64, json, os, subprocess, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import numpy as np, pyworld as pw, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
OUT = sys.argv[1]; os.makedirs(OUT + "/lines", exist_ok=True)
SR = 44100; BPM = 172; B = 60 / BPM; BAR = 4 * B
VOICE = "cgSgspJ2msm6clMCkdW9"
rng = np.random.default_rng(5)
# (start bar, [syllable:midi:beats ...]); "+" joins a syllable to the previous word, "_" is a rest
L = [
 (4, "One:69:1 lit:69:.5 +tle:71:.5 light:72:1.5 is:71:.5 all:69:1 they:67:.5 al:69:.5 +low:65:2"),
 (6, "Hide:67:1 what:67:.5 you:69:.5 are:71:1.5 and:69:.5 keep:69:.5 your:67:.5 head:69:1 down:64:2"),
 (8, "I:69:.5 touched:72:1 the:71:.5 Stone:72:1.5 and:71:.5 I:71:.5 felt:72:.5 it:71:.5 break:74:2.5"),
 (10, "There's:71:.5 a:71:.5 storm:72:1 in:71:.5 my:69:.5 hands:71:1 that:68:.5 they:71:.5 can't:74:1 take:76:2"),
 (12, "Run:69:1 through:69:.5 the:71:.5 dark:72:2 run:71:.5 un:71:.5 +der:72:.5 the:71:.5 ground:74:2"),
 (14, "Hear:72:.5 the:72:.5 sto:76:1 +len:74:1 co:72:1 +lours:71:1 pound:71:3"),
 (16, "Fire:76:1.5 wa:76:.5 +ter:72:2 wind:74:1 and:72:1 stone:74:2"),
 (18, "Light:76:1 +ning:74:.5 call:71:1.5 +ing:67:1 bring:72:1 them:71:.5 home:69:2.5"),
 (20, "Five:72:1 lights:72:1 burn:76:1 +ing:74:1 all:74:1 in:76:1 me:79:2"),
 (22, "Break:76:1 the:74:.5 Stone:76:1.5 and:72:1 set:74:1 us:71:1 free:69:2"),
 (24, "Rise:76:1.5 ev:76:.5 +ery:72:2 heart:74:1 can:72:1 shine:74:2"),
 (26, "Take:76:1 back:74:.5 yours:71:1.5 I'll:67:1 take:72:1 back:71:.5 mine:69:2.5"),
 (28, "Five:72:1 lights:72:1 burn:76:1 +ing:74:1 all:74:1 in:76:1 me:79:2"),
 (30, "Break:76:1 the:74:.5 Stone:76:1.5 and:72:1 we'll:74:1 be:74:1 free:76:2"),
 (32, "Five:69:1 lights:69:1 burn:72:1 +ing:71:1 _:0:4 who:69:1 lit:70:1 six:75:5"),
]
CH = ("Am F G Am F G Am E " "Am F G Am F G E E " "F G Am E " "F G Em Am F G Am Am F G Em Am F G Am Am " "Am F Bb Am").split()
CH = CH[4:8] + CH[8:]                      # 4-bar intro, 8 verse, 4 pre, 16 chorus, 4 outro
ROOT = dict(A=45, F=41, G=43, E=40, B=46); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
N = int((36 * BAR + 3) * SR)

def tts(i):
    p = "%s/lines/%02d.json" % (OUT, i)
    if not os.path.exists(p):
        words = []
        for tok in L[i][1].split():
            s = tok.split(":")[0]
            if s == "_": words[-1] += "..."
            elif s[0] == "+": words[-1] += s[1:]
            else: words.append(s)
        txt = " ".join(words).replace("colours", "colors")
        r = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/%s/with-timestamps?output_format=mp3_44100_128" % VOICE,
            data=json.dumps(dict(text=txt + "!", model_id="eleven_multilingual_v2", voice_settings=dict(stability=.6, similarity_boost=.8, style=.2, speed=.75))).encode(),
            headers={"Content-Type": "application/json"})
        for k in range(6):
            try: d = json.loads(urllib.request.urlopen(r, timeout=120).read()); break
            except urllib.error.HTTPError as e:
                if e.code != 429 or k == 5: raise
                time.sleep(2 + 3 * k)
        json.dump(d, open(p, "w"))
    d = json.load(open(p)); mp = p[:-4] + "mp3"; open(mp, "wb").write(base64.b64decode(d["audio_base64"]))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64), d["alignment"]

def sing(i):
    x, al = tts(i); FP = 5.0
    f0, t = pw.harvest(x, SR, f0_floor=90, f0_ceil=500, frame_period=FP)
    sp = pw.cheaptrick(x, f0, t, SR); ap = pw.d4c(x, f0, t, SR)
    # word spans from the character timings
    spans, cur = [], None
    for c, a, b in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if c.isalnum() or c == "'": cur = [cur[0], b] if cur else [a, b]
        elif cur and c in " ": spans.append(cur); cur = None
    if cur: spans.append(cur)
    toks = [k.split(":") for k in L[i][1].split()]
    groups = []
    for k in toks:
        if k[0] == "_": groups.append([k])
        elif k[0][0] == "+": groups[-1].append(k)
        else: groups.append([k])
    assert len([g for g in groups if g[0][0] != "_"]) == len(spans), (i, len(spans), len(groups))
    src, notes, beat, w = [], [], 0.0, 0
    for g in groups:
        if g[0][0] == "_":
            n = int(float(g[0][2]) * B * 1000 / FP); src += [-1] * n; notes += [0] * n; beat += float(g[0][2]); continue
        a, b = spans[w]; w += 1
        lens = [len(k[0].strip("+")) for k in g]; tot = sum(lens); acc = 0
        for k, ln in zip(g, lens):
            s0, s1 = a + (b - a) * acc / tot, a + (b - a) * (acc + ln) / tot; acc += ln
            n0 = len(src); beat += float(k[2]); n = int(round(beat * B * 1000 / FP)) - n0
            i0, i1 = s0 * 1000 / FP, s1 * 1000 / FP
            m = i1 - i0; voiced = f0[int(i0):max(int(i0) + 1, int(i1))] > 0
            on = min(float(np.argmax(voiced)) if voiced.any() else 0, m * .4, 22)         # consonant kept at speed
            e = sp[int(i0):max(int(i0) + 1, int(i1))].sum(1)
            off = min(m * .22, 14)
            head = min(on + 4, n * .4); tail = min(off, n * .3)
            q = np.arange(n, dtype=float)
            pos = np.where(q < head, q * (on + 4) / max(head, 1), np.where(q > n - tail, m - (n - q) * off / max(tail, 1),
                  (on + 4) + (q - head) / max(n - tail - head, 1) * max(m - off - on - 4, 1)))
            src += list(np.clip(i0 + pos, 0, len(f0) - 1)); notes += [int(k[1])] * n
    src, notes = np.array(src), np.array(notes, float); idx = np.clip(np.round(src).astype(int), 0, len(f0) - 1)
    m = notes.copy(); good = m > 0; m = np.interp(np.arange(len(m)), np.flatnonzero(good), m[good])
    m = np.convolve(np.pad(m, 8, "edge"), np.ones(9) / 9, "same")[8:-8]                    # glide between notes
    run = np.zeros(len(m)); 
    for j in range(1, len(m)): run[j] = run[j - 1] + 1 if notes[j] == notes[j - 1] else 0
    vib = .28 * np.clip((run - 45) / 40, 0, 1) * np.sin(2 * np.pi * 5.8 * np.arange(len(m)) * FP / 1000)
    v = f0[idx] > 0; out = []
    for shift, cents in ((0, 0), (0, 14), (0, -13), (99, 6)):
        mm = m + vib + cents / 100
        if shift == 99:                                                       # harmony: a diatonic third below
            sc = np.array([0, 2, 4, 5, 7, 9, 11]); h = notes.copy()
            for u in np.unique(notes[notes > 0]):
                o, d = divmod(int(u), 12); k = int(np.argmin(abs(sc - d))) - 2
                h[notes == u] = (o + k // 7) * 12 + sc[k % 7]
            hg = np.interp(np.arange(len(h)), np.flatnonzero(good), h[good]); mm = np.convolve(np.pad(hg, 8, "edge"), np.ones(9) / 9, "same")[8:-8] + vib
        F = np.where(v, hz(mm), 0.0); S = sp[idx].copy(); S[~good] = 1e-12
        out.append(pw.synthesize(F.astype(np.float64), np.ascontiguousarray(S), np.ascontiguousarray(ap[idx]), SR, FP))
    return out

def filt(x, f, kind, o=2): return sosfilt(butter(o, f, kind, fs=SR, output="sos"), x)
def saw(f, n, det=0): p = (np.arange(n) * f * 2 ** (det / 1200) / SR + rng.random()) % 1; return 2 * p - 1
def env(n, a, r): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.minimum(1, (n / SR - t) / r)
def add(buf, x, t, g=1.):
    i = int(t * SR); m = min(len(x), len(buf) - i)
    if m > 0: buf[i:i + m] += x[:m] * g

def band():
    T = {k: np.zeros(N) for k in ("gl", "gr", "bass", "kick", "sn", "hat", "lead", "pad", "arp", "taiko")}
    t = lambda d: np.arange(int(d * SR)) / SR
    kick = np.sin(2 * np.pi * np.cumsum(48 + 130 * np.exp(-t(.3) * 38)) / SR) * np.exp(-t(.3) * 13)
    sn = filt(rng.normal(size=len(t(.25))), 1400, "highpass") * np.exp(-t(.25) * 19) * .5 + np.sin(2 * np.pi * 195 * t(.25)) * np.exp(-t(.25) * 26) * .7
    hh = filt(rng.normal(size=len(t(.07))), 8000, "highpass") * np.exp(-t(.07) * 65)
    cr = filt(rng.normal(size=len(t(1.8))), 5000, "highpass") * np.exp(-t(1.8) * 2.6)
    tk = np.sin(2 * np.pi * np.cumsum(62 + 45 * np.exp(-t(.7) * 18)) / SR) * np.exp(-t(.7) * 6)
    def pw_ch(r, d, mute, side):
        n = int(d * SR); x = sum(saw(hz(r + k), n, det) for k in (0, 7, 12) for det in ((-6, 5) if side else (-4, 8)))
        return x * (env(n, .003, .02) * (np.exp(-np.arange(n) / SR * 16) if mute else 1))
    def stab(name, m, tt, d, g):
        n = int(d * SR); add(T[name], sum(saw(hz(m), n, k) for k in (-9, 0, 8)) * env(n, .008, .06), tt, g)
    for b, c in enumerate(CH):
        r = ROOT[c[0]]; mi = c.endswith("m"); tri = [0, 3 if mi else 4, 7]; t0 = b * BAR
        sec = "intro" if b < 4 else "verse" if b < 12 else "pre" if b < 16 else "chorus" if b < 32 else "outro"
        for side, k in ((0, "gl"), (1, "gr")):
            if sec == "verse" or (sec == "pre" and b < 14):
                for e in range(8): add(T[k], pw_ch(r, B * .48, e not in (0, 3, 6), side), t0 + e * B / 2, .8)
            elif sec in ("chorus", "intro", "pre"):
                for s, d in ((0, 1.5), (1.5, 1.5), (3, 1)): add(T[k], pw_ch(r, d * B * .96, False, side), t0 + s * B, 1)
            elif b == 32 or b == 35: add(T[k], pw_ch(r, BAR * (1 if b == 32 else 2), False, side), t0, 1)
        if sec != "outro":
            for e in range(8): n = int(B * .47 * SR); add(T["bass"], (saw(hz(r - 12), n) + np.sin(2 * np.pi * hz(r - 12) * np.arange(n) / SR)) * env(n, .003, .03), t0 + e * B / 2)
            for s in ((0, 1, 2, 3) if sec in ("chorus", "pre") else (0, 1.5, 2, 3.5)): add(T["kick"], kick, t0 + s * B)
            for s in ((1, 3) if b % 4 != 3 else (1, 2.5, 3, 3.25, 3.5, 3.75)): add(T["sn"], sn, t0 + s * B)
            if sec == "pre" and b >= 14:
                for e in range(16): add(T["sn"], sn, t0 + e * B / 4, .25 + .04 * e + (b - 14) * .2)
            for e in range(8): add(T["hat"], hh, t0 + e * B / 2, .5 if e % 2 else .3)
            if b % 4 == 0: add(T["hat"], cr, t0, .8)
        if sec in ("intro", "outro") or b % 4 == 0:
            for s in (0, .75, 1.5, 2.5, 3): add(T["taiko"], tk, t0 + s * B, .8 if s else 1)
        for k in tri:
            stab("pad", r + 24 + k, t0, BAR, 1); 
            if sec == "chorus": stab("pad", r + 36 + k, t0, BAR, .5)
        if sec in ("verse", "chorus", "outro"):
            for e in range(16 if sec == "chorus" else 8):
                d = B / 4 if sec == "chorus" else B / 2; m = r + 36 + (tri + [12])[[0, 1, 2, 3, 2, 1, 2, 3][e % 8]]; n = int(.35 * SR); q = np.arange(n) / SR
                add(T["arp"], (np.sin(2 * np.pi * hz(m) * q) + .4 * np.sin(4 * np.pi * hz(m) * q)) * np.exp(-q * 11), t0 + e * d)
    hook = [(76, 1.5), (76, .5), (72, 2), (74, 1), (72, 1), (74, 2), (76, 1), (74, .5), (71, 1.5), (67, 1), (72, 1), (71, .5), (69, 2.5)]
    for st, g in ((0, 1.), (24, .35)):
        tt = st * BAR
        for m, d in hook: stab("lead", m, tt, d * B * .97, g); stab("lead", m + 12, tt, d * B * .97, g * .4); tt += d * B
    for m in (45, 51, 57, 63): stab("pad", m, 35 * BAR, 3, 1.4)               # the sixth flame: a wrong, dark chord
    gtr = lambda x: filt(filt(np.tanh(filt(x, 120, "highpass") * 1.5), 4200, "lowpass", 4), 90, "highpass")
    duck = np.ones(N); 
    mx = {"gl": (.17, .1), "gr": (.17, .9), "bass": (.2, .5), "kick": (.6, .5), "sn": (.38, .52), "hat": (.16, .6), "lead": (.075, .45), "pad": (.021, .5), "arp": (.07, .35), "taiko": (.4, .5)}
    T["gl"], T["gr"] = gtr(T["gl"]), gtr(T["gr"]); T["bass"] = np.tanh(filt(T["bass"], 900, "lowpass") * 1.2)
    T["pad"] = filt(T["pad"], 3800, "lowpass"); T["lead"] = filt(np.tanh(T["lead"] * .8), 6000, "lowpass")
    y = np.zeros((N, 2))
    for k, (g, p) in mx.items(): y[:, 0] += T[k] * g * np.cos(p * np.pi / 2) * 1.41; y[:, 1] += T[k] * g * np.sin(p * np.pi / 2) * 1.41
    return y

def verb(x, d=1.5, wet=.2):
    n = int(d * SR); t = np.arange(n) / SR; o = np.zeros((len(x), 2))
    for c in (0, 1): o[:, c] = fftconvolve(filt(x, 300, "highpass"), filt(rng.normal(size=n) * np.exp(-t * 5 / d), 6000, "lowpass"))[:len(x)]
    return o / (np.abs(o).max() + 1e-9) * np.abs(x).max() * wet

with ThreadPoolExecutor(2) as ex: list(ex.map(tts, range(len(L))))
with ProcessPoolExecutor(4) as ex: SUNG = list(ex.map(sing, range(len(L))))
lead, dl, dr, har = (np.zeros(N) for _ in range(4))
for i, (bar, _) in enumerate(L):
    o = SUNG[i]; g = .12 / (np.sqrt(np.mean(o[0] ** 2)) + 1e-9); ch = 16 <= bar < 32
    for buf, x, k in ((lead, o[0], 1), (dl, o[1], .55 if ch else .2), (dr, o[2], .55 if ch else .2), (har, o[3], .5 if ch else .0)): add(buf, x * g, bar * BAR, k)
comp = lambda x: np.tanh(filt(filt(x, 160, "highpass") + .5 * filt(x, 3000, "highpass"), 13000, "lowpass") * 3) / 2.2
lead, dl, dr, har = map(comp, (lead, dl, dr, har))
voc = np.stack([lead + dl + .7 * har, lead + dr + .7 * har], 1) + verb(lead + har, 1.6, .22)
d = int(1.5 * B * SR); voc[d:] += .16 * voc[:-d, ::-1]
ins = band(); fade = np.ones(N); fade[-int(1.5 * SR):] = np.linspace(1, 0, int(1.5 * SR)); fade = fade[:, None]
rms = lambda x: np.sqrt(np.mean(x[np.abs(x).max(1) > .01] ** 2))
ins *= .16 / rms(ins); voc *= .15 / rms(voc)
sf.write(OUT + "/theme_instrumental.wav", np.tanh(ins * fade), SR); sf.write(OUT + "/theme_vocal.wav", np.tanh(voc * fade), SR)
sf.write(OUT + "/_mix.wav", np.tanh((ins * .8 + voc) * 1.1) * fade * .9, SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", OUT + "/_mix.wav", "-af", "loudnorm=I=-12:TP=-1:LRA=9", "-ar", "44100", "-b:a", "192k", OUT + "/theme_song.mp3"], check=True)
print("song %.1fs" % (N / SR))
