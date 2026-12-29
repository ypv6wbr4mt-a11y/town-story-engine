"""Narration with a different voice per character (moon_race, 2026-12-28). ElevenLabs only.

    python audio_tools/cast_voices.py <clip_dir> <voices.json> [--redo jax,kai]

voices.json: {"voices": {who: {voice, stability, style, speed, pitch (semitones), tempo}}, "lines": [[who, text(, gap
seconds before(, exact seconds long))]], "tail"}. Each line is recorded once (kept in <clip>/audio/lines/, re-recorded only when its text or
recording settings change), then trimmed, pitched, sped up, levelled and joined.
Writes audio/vo.wav (48 kHz), script.txt and timings.json (word times + "lines": [[who, start, end]]), so
`make_video.py voice` and vo_gaps.py are not needed.
"""
import argparse, hashlib, json, os, subprocess, sys, urllib.error, urllib.request, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "audio_tools")]
import settings  # noqa: E402
import make_voice as MV  # noqa: E402
import narrate as N  # noqa: E402
SR = 48000
GAP = 0.2


def record(v, text, path):
    key = settings.key("ELEVENLABS_API_KEY")
    if not key:
        sys.exit("no ELEVENLABS_API_KEY in keys.env")
    auth = {} if key == "proxy-injected" else {"xi-api-key": key}
    body = dict(text=text, model_id="eleven_multilingual_v2",
                voice_settings=dict(stability=v.get("stability", 0.4), similarity_boost=0.8, style=v.get("style", 0.3),
                                    use_speaker_boost=True, speed=v.get("speed", 1.0)))
    req = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/" + v["voice"], json.dumps(body).encode(),
                                 {**auth, "Content-Type": "application/json", "Accept": "audio/mpeg"})
    try:
        data = urllib.request.urlopen(req, timeout=120).read()
    except urllib.error.HTTPError as e:
        sys.exit("ElevenLabs said no (HTTP %d): %s" % (e.code, e.read()[:300].decode("utf8", "replace")))
    with open(path, "wb") as f:
        f.write(data)
    MV.remove_breaths(path)


def load(path, sr, af=None):
    cmd = ["ffmpeg", "-v", "error", "-i", path] + (["-af", af] if af else []) + ["-f", "s16le", "-ac", "1", "-ar", str(sr), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.int16).astype(np.float32) / 32768


def trim(a, sr):
    hop = sr // 100
    n = len(a) // hop
    rms = np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(1))
    on = np.where(rms > rms.max() * 0.03)[0]
    return a[max(0, on[0] - 2) * hop:min(n, on[-1] + 6) * hop]


def level(a, target=0.11):
    loud = np.abs(a) > 0.02
    g = target / (np.sqrt((a[loud] ** 2).mean()) + 1e-9)
    return np.tanh(a * g * 1.0) if np.abs(a * g).max() > 0.98 else a * g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clip"); ap.add_argument("voices"); ap.add_argument("--redo", default="")
    a = ap.parse_args()
    cfg = json.load(open(a.voices, encoding="utf8"))
    d = os.path.join(a.clip, "audio", "lines")
    os.makedirs(d, exist_ok=True)
    redo = set(a.redo.split(",")) - {""}
    align = N.aligner()
    out, words, times, lines, t = [], [], [], [], 0.0
    for i, ln in enumerate(cfg["lines"]):
        who, text = ln[:2]
        gap = 0.0 if i == 0 else (ln[2] if len(ln) > 2 else GAP)
        v = cfg["voices"][who]
        h = hashlib.sha1(json.dumps([text] + [v.get(k) for k in ("voice", "stability", "style", "speed")]).encode()).hexdigest()[:10]
        path = os.path.join(d, "%s_%s.mp3" % (who, h))
        if not os.path.exists(path) or who in redo or str(i) in redo:
            record(v, text, path)
        af = "rubberband=pitch=%.4f:tempo=%.4f" % (2 ** (v.get("pitch", 0) / 12.0), v.get("tempo", 1.0))
        x = load(path, SR, af)
        x = N.tidy(trim(x, SR), SR, 0.22)
        if len(ln) > 3 and ln[3]:                            # 4th value: make the line last exactly this long (s)
            k = len(x) / SR / ln[3]
            if abs(k - 1) > .15:
                print("  line %d has to change speed x%.2f" % (i, k))
            q = os.path.join(d, "_fit.wav")
            with wave.open(q, "w") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
                w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
            x = load(q, SR, "rubberband=tempo=%.5f" % k)
            n = int(round(ln[3] * SR))
            x = np.pad(x, (0, max(0, n - len(x))))[:n]
        x = level(x)
        tmp = os.path.join(d, "_tmp.wav")
        with wave.open(tmp, "w") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
        toks = text.split()
        dur = len(x) / SR
        raw = align(load(tmp, N.SR), toks)
        T = N.fill(raw, toks, dur)
        t += gap
        out += [np.zeros(int(round(gap * SR)), np.float32), x]
        words += toks
        times += [[round(t + s, 3), round(t + e, 3)] for s, e in T]
        lines.append([who, round(t, 3), round(t + dur, 3)])
        print("%6.2f-%6.2f %-9s %.1f wps %s%s" % (t, t + dur, who, len(toks) / dur, text[:60], "  UNALIGNED %d" % sum(z is None for z in raw) if None in raw else ""))
        t += dur
    tail = cfg.get("tail", 0.3)
    out.append(np.zeros(int(tail * SR), np.float32))
    y = np.concatenate(out)
    with wave.open(os.path.join(a.clip, "audio", "vo.wav"), "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
    json.dump(dict(words=words, times=times, duration=round(len(y) / SR, 3), lines=lines),
              open(os.path.join(a.clip, "timings.json"), "w"))
    open(os.path.join(a.clip, "script.txt"), "w", encoding="utf8").write(" ".join(words))
    print("total %.1fs, %d words" % (len(y) / SR, len(words)))


if __name__ == "__main__":
    main()
