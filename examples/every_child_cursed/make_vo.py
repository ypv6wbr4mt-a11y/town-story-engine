"""Narration for "Every Child Is Born With a Curse": the saved ElevenLabs voice, one request per scene plus one per
inserted line (with the neighbouring text as context, so the pitch stays the same). Existing part files are kept, so
one part can be redone by deleting it. Every part is tidied, pitched, sped up and word-aligned on its own (in
parallel), then the beats are cut apart and joined in story order with small dramatic pauses.
    python examples/every_child_cursed/make_vo.py [tempo=1.2] [max_pause=0.38]      -> audio/vo.wav, timings.json"""
import json, os, subprocess, sys, urllib.request, wave
from multiprocessing import Pool
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [ROOT, os.path.join(ROOT, "audio_tools")]
import make_voice as MV, settings
import narrate as N
CLIP = os.path.join(ROOT, "bounce", "clips", "every_child_cursed")
A = os.path.join(CLIP, "audio")
D = json.load(open(os.path.join(HERE, "vo_lines.json"), encoding="utf8"))
L, INS, ORDER = D["main"], {int(k): v for k, v in D["inserts"].items()}, D["order"]
SC = [(0, 10), (10, 19), (19, 32), (32, 45), (45, 53), (53, 62), (62, len(L))]
TEMPO = float(sys.argv[1]) if len(sys.argv) > 1 else 1.2
MAXP = float(sys.argv[2]) if len(sys.argv) > 2 else 0.38
GAP = json.load(open(os.path.join(HERE, "gaps.json"))) if os.path.exists(os.path.join(HERE, "gaps.json")) else {}
cfg = settings.load()["voice"]
SR = 48000


def fetch(path, text, prev, nxt):
    if os.path.exists(path):
        return
    key = settings.key("ELEVENLABS_API_KEY")
    body = dict(text=text, model_id="eleven_multilingual_v2", seed=11, previous_text=prev, next_text=nxt,
                voice_settings=dict(stability=cfg["stability"], similarity_boost=0.8, style=cfg["style"],
                                    use_speaker_boost=True, speed=min(1.2, cfg["speed"])))
    h = {"Content-Type": "application/json", "Accept": "audio/mpeg"}
    if key != "proxy-injected":
        h["xi-api-key"] = key
    r = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/" + cfg["elevenlabs_voice"],
                               json.dumps(body).encode(), h)
    try:
        d = urllib.request.urlopen(r, timeout=300).read()
    except urllib.error.HTTPError as e:
        sys.exit("ElevenLabs HTTP %d %s" % (e.code, e.read()[:300]))
    open(path, "wb").write(d)
    MV.remove_breaths(path)
    print("voiced", os.path.basename(path), len(text), "characters")


def pcm(cmd, sr):
    b = subprocess.run(["ffmpeg", "-v", "error"] + cmd + ["-f", "s16le", "-ac", "1", "-ar", str(sr), "-"],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, np.int16).astype(np.float32) / 32768


def prep(job):
    """-> [(tag, [samples], [[s, e] per word])] per beat of this part."""
    path, tags, texts = job
    a = N.tidy(pcm(["-i", path], SR), SR, MAXP)
    tmp = path + ".wav"
    w = wave.open(tmp, "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    af = "rubberband=pitch=%.4f:tempo=%.4f,loudnorm=I=-17:TP=-2:LRA=9" % (2 ** (cfg.get("pitch", 0) / 12), TEMPO)
    a = pcm(["-i", tmp, "-af", af], SR)
    lo = pcm(["-i", tmp, "-af", af], N.SR)
    toks = " ".join(texts).split()
    raw = N.aligner()(lo, toks)
    miss = sum(1 for x in raw if x is None)
    T = N.fill(raw, toks, len(a) / SR)
    env = np.abs(a[: len(a) // 480 * 480]).reshape(-1, 480).max(1)              # 10 ms peaks
    out, k, c0 = [], 0, 0.0
    for j, (tag, tx) in enumerate(zip(tags, texts)):
        n = len(tx.split())
        if j + 1 < len(tags):                      # cut in the quietest spot between the two beats
            lo_, hi_ = T[k + n - 1][1] - 0.12, T[k + n][0] + 0.12
            q = env[int(lo_ * 100):int(hi_ * 100) + 1]
            m = np.nonzero(q <= q.min() + 0.004)[0]
            c1 = lo_ + (m[len(m) // 2]) / 100
        else:
            c1 = len(a) / SR
        out.append((tag, a[int(c0 * SR):int(c1 * SR)], [[max(0, s - c0), min(e, c1) - c0] for s, e in T[k:k + n]]))
        k, c0 = k + n, c1
    return out, miss, os.path.basename(path)


if __name__ == "__main__":
    P = os.path.join(A, "parts"); os.makedirs(P, exist_ok=True)
    jobs = []
    for k, (a, b) in enumerate(SC):
        p = os.path.join(P, "s%d.mp3" % k)
        fetch(p, " ".join(L[a:b]), " ".join(L[max(0, a - 3):a]), " ".join(L[b:b + 2]))
        jobs.append((p, [("m", i) for i in range(a, b)], L[a:b]))
    for i, tx in INS.items():
        p = os.path.join(P, "i%d.mp3" % i)
        fetch(p, tx, " ".join(L[max(0, i - 2):i + 1]), " ".join(L[i + 1:i + 3]))
        jobs.append((p, [("i", i)], [tx]))
    got = {}
    with Pool(4) as pool:
        for out, miss, nm in pool.imap_unordered(prep, jobs):
            print(nm, "unaligned words:", miss)
            for tag, s, t in out:
                got[tag] = (s, t)
    buf, times, words, t0 = [], [], [], 0.0
    for j, (kind, i) in enumerate(ORDER):
        s, t = got[(kind, i)]
        tx = L[i] if kind == "m" else INS[i]
        g = float(GAP.get(str(j), 0.08))                                      # silence before beat j
        f = min(240, len(s) // 2); s = s.copy(); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f)
        buf += [np.zeros(int(g * SR), np.float32), s]
        t0 += int(g * SR) / SR
        times += [[round(t0 + x, 3), round(t0 + max(y, x + 0.03), 3)] for x, y in t]
        words += tx.split()
        t0 += len(s) / SR
    tail = float(GAP.get("tail", 0.5)); buf.append(np.zeros(int(tail * SR), np.float32)); t0 += tail
    a = np.concatenate(buf)
    w = wave.open(os.path.join(A, "vo.wav"), "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    json.dump(dict(words=words, times=times, duration=round(len(a) / SR, 3)), open(os.path.join(CLIP, "timings.json"), "w"))
    open(os.path.join(CLIP, "script.txt"), "w", encoding="utf8").write(" ".join(words))
    print("%.1f s, %d words, %d beats" % (len(a) / SR, len(words), len(ORDER)))
