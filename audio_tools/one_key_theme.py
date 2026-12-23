"""Theme song + instrumentals for "In This Town, Everyone Gets One Key" (original tune, 110 BPM, A minor).

    python audio_tools/one_key_theme.py song  <vocal_dir> <out_dir>     sung theme + the same track with no singing
    python audio_tools/one_key_theme.py score <clip_dir>  <out_dir>     no-singing score that follows the narration

Instruments: fluidsynth + the FluidR3 GM soundfont. Singing: spoken lines (<name>.mp3 + ElevenLabs character timings
<name>.json) moved onto the melody with the WORLD vocoder.
"""
import json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import mido
import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

SR = 44100
BEAT = 60 / 110
BAR = 4 * BEAT
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
CH = {"Am": (33, [57, 60, 64]), "F": (29, [57, 60, 65]), "Dm": (38, [57, 62, 65]), "E": (28, [56, 59, 64])}
PROG = ["Am", "F", "Dm", "E"]
BOX = {"Am": [81, 88, 84, 88, 83, 88, 84, 76], "F": [81, 89, 84, 89, 81, 84, 77, 84],
       "Dm": [81, 86, 89, 86, 81, 86, 77, 81], "E": [80, 88, 83, 88, 80, 83, 76, 80]}
# stem: (program, gain, pan, reverb)
STEMS = dict(box=(10, .55, .2, .45), pad=(48, .50, 0, .4), choir=(52, .40, -.1, .5), cello=(42, .5, -.25, .3),
             bass=(38, .60, 0, 0), stac=(45, .5, .3, .25), drums=(0, .75, 0, .12), tune=(8, .55, -.15, .4))


def write_midi(path, prog, notes, drum):
    m = mido.MidiFile(ticks_per_beat=480); tr = mido.MidiTrack(); m.tracks.append(tr)
    tr.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(110)))
    c = 9 if drum else 0
    if not drum:
        tr.append(mido.Message("program_change", program=prog, channel=c))
    ev = []
    for b, d, n, v in notes:
        ev += [(b, 1, n, v), (b + d * .97, 0, n, 0)]
    last = 0
    for b, on, n, v in sorted(ev):
        t = int(round(b * 480))
        tr.append(mido.Message("note_on" if on else "note_off", note=int(n), velocity=int(v), channel=c, time=t - last)); last = t
    m.save(path)


def arrange(levels, tune=None):
    """levels: energy per bar. 0 music box, 1 + strings/cello, 2 + pulse and heartbeat drum, 3 everything, -1 silent."""
    N = {k: [] for k in STEMS}
    for i, lv in enumerate(levels):
        b = i * 4; root, chord = CH[PROG[i % 4]]
        if lv < 0:
            continue
        for j, n in enumerate(BOX[PROG[i % 4]]):
            if lv != 0 or j % 2 == 0 or i % 2:
                N["box"].append((b + j / 2, .9, n, (74 if j % 4 == 0 else 58) - 6 * (lv == 3)))
        if lv >= 1:
            N["pad"] += [(b, 4.1, n, 52 + 12 * lv) for n in chord]
            N["cello"].append((b, 4, root + 12 if root + 12 >= 36 else root + 24, 60 + 8 * lv))
        if lv >= 2:
            N["stac"] += [(b + j / 2, .4, chord[(0, 2, 1, 2)[j % 4]] - 0, 88 if j % 2 == 0 else 66) for j in range(8)]
            N["bass"] += [(b + o, d, root, 92) for o, d in ((0, 1.3), (1.5, .9), (2.5, 1.3))]
            N["drums"] += [(b + o, .2, 36, v) for o, v in ((0, 112), (1.5, 88), (2.5, 100))]
            N["drums"] += [(b + o, .2, 39 if lv == 2 else 38, 78 + 12 * (lv == 3)) for o in (1, 3)]
        if lv >= 3:
            N["choir"] += [(b, 4.1, n + (12 if n < 60 else 0), 84) for n in chord]
            N["drums"] += [(b + j / 2, .1, 42, 70 if j % 2 == 0 else 48) for j in range(8)]
            if i % 4 == 3:
                N["drums"] += [(b + 3 + j / 4, .2, 45 - 2 * (j > 1), 84 + 8 * j) for j in range(4)]
            if i == 0 or levels[i - 1] < 3:
                N["drums"].append((b, 2, 49, 100))
    N["tune"] = tune or []
    return N


def render(N, seconds):
    n = int(seconds * SR); L = np.zeros((n, 2)); rng = np.random.default_rng(5)
    t = np.arange(int(1.9 * SR)) / SR
    ir = rng.standard_normal((len(t), 2)) * np.exp(-t * 3.4)[:, None]
    ir = sosfilt(butter(2, [250, 5200], "band", fs=SR, output="sos"), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
    tmp = tempfile.mkdtemp()

    def one(k):
        if not N[k]:
            return None
        mid, wav = os.path.join(tmp, k + ".mid"), os.path.join(tmp, k + ".wav")
        write_midi(mid, STEMS[k][0], N[k], k == "drums")
        subprocess.run(["fluidsynth", "-ni", "-q", "-R", "0", "-C", "0", "-g", "0.6", "-r", str(SR), "-F", wav, SF2, mid],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        a, _ = sf.read(wav); a = a[:n]; a = np.pad(a, ((0, n - len(a)), (0, 0)))
        _, g, pan, rv = STEMS[k]
        a = a / (np.percentile(np.abs(a[np.abs(a) > 1e-4]), 95) + 1e-9) * .22 * g
        a = a * [1 - max(0, pan), 1 + min(0, pan)]
        return a + rv * fftconvolve(a, ir, axes=0)[:n]
    with ThreadPoolExecutor(4) as ex:
        for a in ex.map(one, N):
            if a is not None:
                L += a
    return L


def clink(f=2637, d=1.4):
    t = np.arange(int(d * SR)) / SR
    return sum(np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) * g for r, k, g in
               ((1, 5, 1), (2.76, 8, .5), (5.4, 13, .3), (1.51, 7, .3))) * .25


def finish(path, x, lufs=-14):
    x = x / (np.abs(x).max() + 1e-9) * .8
    sf.write(path + ".tmp.wav", x, SR)
    for out, args in ((path + ".wav", []), (path + ".mp3", ["-b:a", "192k"])):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path + ".tmp.wav", "-af",
                        "acompressor=threshold=-16dB:ratio=2:attack=15:release=150,loudnorm=I=%d:TP=-1.2:LRA=9" % lufs,
                        "-ar", "48000", *args, out], check=True)
    os.remove(path + ".tmp.wav")


# melody: (syllable, beats, midi note). A leading "+" continues the same word.
A3, B3, C4, D4, E4, F4, G4, Gs4, A4, B4, C5 = 57, 59, 60, 62, 64, 65, 67, 68, 69, 71, 72
LINES = {
 "v1": [("Gold", 1, A3), ("key", 1, C4), ("fall", .5, E4), ("+ing", .5, D4), ("from", .5, C4), ("a", .5, C4),
        ("pur", 1, C4), ("+ple", 1, A3), ("sky", 2, C4)],
 "v2": [("One", 1, D4), ("for", .5, D4), ("the", .5, D4), ("he", 1, F4), ("+ro", 1, D4),
        ("one", 1, E4), ("for", .5, D4), ("the", .5, D4), ("lie", 2, B3)],
 "v3": [("I", .5, A3), ("locked", 1, C4), ("eve", .5, E4), ("+ry", .5, D4), ("door", 1.5, C4),
        ("to", .5, C4), ("keep", .5, F4), ("you", 1, E4), ("safe", 2, C4)],
 "v4": [("But", .5, D4), ("I", .5, D4), ("ne", .5, F4), ("+ver", .5, F4), ("saw", 1, A4), ("the", 1, F4),
        ("look", .5, E4), ("on", .5, E4), ("your", 1, Gs4), ("face", 2, B4)],
 "c1": [("One", 1, E4), ("key", 1, A4), ("one", 1, E4), ("key", 1, C5),
        ("eve", .5, C5), ("+ry", .5, B4), ("+one", .5, A4), ("gets", .5, A4), ("one", .5, G4), ("key", 1.5, A4)],
 "c2": [("He", 1, F4), ("+ro", .5, F4), ("or", .5, F4), ("vil", 1, A4), ("+lain", 1, F4),
        ("which", .5, E4), ("one", .5, E4), ("will", .5, Gs4), ("you", .5, A4), ("be", 2, B4)],
 "c3": [("One", 1, E4), ("key", 1, A4), ("one", 1, E4), ("key", 1, C5),
        ("you", .5, A4), ("gave", .5, C5), ("it", .5, B4), ("all", .5, A4), ("to", .5, G4), ("me", 1.5, A4)],
 "c4": [("The", .5, F4), ("cage", 1, A4), ("was", .5, A4), ("ne", .5, A4), ("+ver", .5, G4), ("locked", 1, F4),
        ("You", .5, E4), ("were", .5, Gs4), ("ne", .5, B4), ("+ver", .5, A4), ("free", 2, A4)],
}


def sing(d, name, shift=0):
    """Returns (audio, seconds of lead-in before beat 0, midi error in cents)."""
    import pyworld as pw
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(d, name + ".mp3"), "-f", "f32le", "-ac", "1", "-ar",
                          str(SR), "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64)
    f0, tt = pw.harvest(x, SR, f0_floor=90, f0_ceil=600); sp = pw.cheaptrick(x, f0, tt, SR); ap = pw.d4c(x, f0, tt, SR)
    al = json.load(open(os.path.join(d, name + ".json"))); chars = "".join(al["characters"]).lower()
    s, e = al["character_start_times_seconds"], al["character_end_times_seconds"]
    pos, seg = 0, []
    for syl, _, _ in LINES[name]:
        i = chars.index(syl.lower().lstrip("+"), pos); pos = i + len(syl.lstrip("+")); seg.append([s[i], e[pos - 1]])
        while pos < len(chars) and chars[pos].isalpha() and False:
            pos += 1
    # letters between listed syllables (silent letters etc.) belong to the syllable before
    for a, b in zip(seg, seg[1:]):
        a[1] = b[0] if b[0] - a[1] < .12 else a[1]
    F = .005; lead = .1; total = sum(l[1] for l in LINES[name]) * BEAT
    src, tgt, on = [], [], []
    m = int((lead + total) / F); src = np.full(m, -1.); tgt = np.zeros(m); beat = 0.
    for (a, b), (_, bt, note) in zip(seg, LINES[name]):
        t0 = lead + beat * BEAT; room = bt * BEAT; ln = b - a; out = min(room, max(ln * 3.2, .2)) if room > ln else room
        i0, i1 = int(t0 / F), min(m, int((t0 + out) / F)); u = np.arange(i1 - i0) * F
        h = min(.07, ln * .3); k = min(.05, ln * .2)              # keep the first/last bits at normal speed (consonants)
        src[i0:i1] = np.interp(u, [0, min(h, out * .3), max(out - k, out * .7), out], [a, a + h, b - k, b])
        q = note + shift + (.25 * np.sin(2 * np.pi * 5.4 * u) * np.clip((u - .3) / .3, 0, 1))
        tgt[i0:min(m, int((t0 + room) / F))] = note + shift; tgt[i0:i1] = q; beat += bt
    tgt[:int(lead / F)] = LINES[name][0][2] + shift
    k = 9; tgt = np.convolve(np.pad(tgt, k // 2, "edge"), np.ones(k) / k, "valid")[:m]     # quick slides between notes
    ix = np.clip((src / F).round().astype(int), 0, len(f0) - 1); mute = src < 0
    nf = np.where((f0[ix] > 0) & ~mute, 440 * 2 ** ((tgt - 69) / 12), 0.)
    nsp = sp[ix].copy(); nsp[mute] = 1e-12
    y = pw.synthesize(nf, nsp, ap[ix].copy(), SR, F * 1000)
    g, _ = pw.harvest(y, SR, f0_floor=90, f0_ceil=1000); mm = min(len(g), m); ok = (g[:mm] > 0) & (nf[:mm] > 0)
    cents = float(np.median(np.abs(1200 * np.log2(g[:mm][ok] / nf[:mm][ok]))))
    y = sosfilt(butter(2, 130, "high", fs=SR, output="sos"), y); y /= np.sqrt((y[np.abs(y) > .01] ** 2).mean()) + 1e-9
    return y, lead, cents


def song(vd, od):
    levels = [0, 0, 1, 1] + [1] * 4 + [2] * 4 + [3] * 16 + [1, 0, 0]
    PLACE = [("v1", 4), ("v2", 6), ("v3", 8), ("v4", 10)] + [(c, b + 2 * i) for b in (12, 20) for i, c in enumerate(("c1", "c2", "c3", "c4"))]
    dur = len(levels) * BAR + 1.5
    names = list(LINES); V = {}
    with ThreadPoolExecutor(4) as ex:
        for n, a, lo, hi in zip(names, ex.map(lambda n: sing(vd, n), names), ex.map(lambda n: sing(vd, n, -12), names),
                                ex.map(lambda n: sing(vd, n, 12) if n[0] == "v" else sing(vd, n, -5), names)):
            V[n] = (a, lo, hi); print(n, "tuning error %.0f cents" % a[2])
    vox = np.zeros((int(dur * SR), 2)); tune = []

    def put(y, t, g, pan=0):
        i = int(t * SR); y = y[:len(vox) - i]; vox[i:i + len(y)] += y[:, None] * g * np.array([1 - max(0, pan), 1 + min(0, pan)])
    for n, bar in PLACE:
        t = bar * BAR; a, lo, _ = V[n]; put(a[0], t - a[1], 1)
        if n[0] == "c":                                            # wide doubles + a low octave behind the chorus
            put(a[0], t - a[1] + .018, .32, -.9); put(a[0], t - a[1] + .027, .32, .9); put(lo[0], t - lo[1], .28 if bar < 20 else .42)
        b = bar * 4
        for _, d, note in LINES[n]:
            tune.append((b, d, note + 12, 80)); b += d
    tail = V["c4"][0][0]; j = int((sum(l[1] for l in LINES["c4"][:7 - 1]) * BEAT + .1) * SR)
    put(tail[j:] * np.minimum(1, np.arange(len(tail) - j) / 800), 28.25 * BAR, .45)          # last whisper: "you were never free"
    d1 = int(.75 * BEAT * SR); echo = np.zeros_like(vox); echo[d1:] += vox[:-d1, ::-1] * .2; echo[2 * d1:] += vox[:-2 * d1] * .09
    inst = render(arrange(levels), dur); instT = render(arrange(levels, tune), dur)
    end = (30.5 * BAR); c = clink()
    for tr in (inst, instT):
        i = int(end * SR); q = c[:len(tr) - i]; tr[i:i + len(q)] += q[:, None] * .5
    act = np.abs(vox).sum(1) > .02
    r = np.sqrt((inst[act] ** 2).mean()); vv = vox + echo; vv *= r * 1.35 / np.sqrt((vv[act] ** 2).mean())
    finish(os.path.join(od, "one_key_theme_song"), inst + vv); finish(os.path.join(od, "one_key_theme_instrumental"), instT)
    sf.write(os.path.join(vd, "vox_only.wav"), vv / np.abs(vv).max() * .8, SR)
    print("song %.1fs" % dur)


def score(clip, od):
    T = json.load(open(os.path.join(clip, "timings.json"))); W = [w.lower().strip("',.") for w in T["words"]]; ts = T["times"]

    def at(phrase, last=False):
        p = phrase.lower().split(); hits = [i for i in range(len(W)) if W[i:i + len(p)] == p]
        return ts[hits[-1 if last else 0]][0]
    end = T["duration"]
    marks = [(0, 2), (at("at ten"), 1), (at("but mine"), 1), (at("then the locksmith"), 2), (at("so he took"), 1),
             (at("i was winning") - 3.0, 3), (at("until he said"), 1), (at("so i did"), 0), (at("the cage was never"), 0),
             (at("and her key"), 1), (at("in this town", True), 2), (at("which one she was"), 0)]
    lv = []
    for i in range(int(end / BAR) + 2):
        mid = i * BAR + BAR * .4; lv.append([l for t, l in marks if t <= mid][-1])
    x = render(arrange(lv), end)
    t = np.arange(len(x)) / SR; g = np.ones(len(x))
    s0, s1 = at("so i did") + .75, at("the cage was never")      # the silence after the key drops
    g = np.interp(t, [0, s0, s0 + .15, s1 - .1, s1 + .5, end - 1.3, end], [1, 1, 0, 0, 1, 1, .0]); x *= g[:, None]
    for when, f, k in ((s0 + .25, 2637, .5), (end - 1.5, 1760, .35)):
        c = clink(f); i = int(when * SR); c = c[:len(x) - i]; x[i:i + len(c)] += c[:, None] * k * .5
    finish(os.path.join(od, "one_key_story_score"), x, -16)
    print("score %.1fs, energy per bar %s, silence %.1f-%.1f" % (end, lv, s0, s1))


if __name__ == "__main__":
    os.makedirs(sys.argv[3], exist_ok=True)
    {"song": song, "score": score}[sys.argv[1]](sys.argv[2], sys.argv[3])
