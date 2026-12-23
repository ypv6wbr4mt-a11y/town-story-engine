"""The last step of every full-quality video: make one file per app, then check the result.

    python bounce/tools/finish_video.py <clip dir>          (make_video.py final / post run this by themselves)

Reads settings.json "posting" (defaults in settings.py). Writes <name>_TIKTOK.mp4, <name>_YOUTUBE.mp4 ... next to
out.mp4 and finish_report.txt. Returns / exits with the number of problems.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [ROOT, os.path.dirname(os.path.abspath(__file__))]
import settings  # noqa: E402


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    n, k = (v["r_frame_rate"] if v else "0/1").split("/")
    return dict(size="%dx%d" % (v["width"], v["height"]) if v else None, fps=float(n) / float(k),
                frames=int(v.get("nb_frames", 0)) if v else 0, audio=a is not None,
                seconds=float(d["format"]["duration"]), mb=os.path.getsize(path) / 1e6)


def export(clip, posting):
    """One file per app. Same size as out.mp4 = exact copy (no quality lost); another size = scaled, near lossless."""
    out = os.path.join(clip, "out.mp4")
    have = probe(out)["size"]
    name = os.path.basename(os.path.abspath(clip))
    made = []
    for app, o in posting["files"].items():
        dst = os.path.join(clip, "%s_%s.mp4" % (name, app.upper()))
        tmp = dst + ".part.mp4"
        if o["size"] == have:
            shutil.copyfile(out, tmp)
        else:
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", out,
                            "-vf", "scale=%s:flags=lanczos" % o["size"].replace("x", ":"), "-c:v", "libx264",
                            "-preset", "fast", "-crf", str(o.get("crf", 15)), "-pix_fmt", "yuv420p",
                            "-movflags", "+faststart", "-c:a", "copy", tmp], check=True)
        os.replace(tmp, dst)
        made.append((app, dst, o["size"]))
    return made


def checks(clip, posting, made):
    """[(ok, what was checked, what was found)]"""
    from PIL import Image
    import frame_qc
    c, res = posting["checks"], []
    out = os.path.join(clip, "out.mp4")
    p = probe(out)
    want = json.load(open(os.path.join(clip, "timings.json"), encoding="utf8"))["duration"]
    res.append((p["size"] == c["size"], "full size", "%s (want %s)" % (p["size"], c["size"])))
    drawn = {Image.open(f).size for f in glob.glob(os.path.join(clip, "segs", "*", "frames", "0001.png"))}
    if drawn:                                      # drawn small and stretched looks soft (five_elements, 2026-12-23)
        small = min(drawn)
        res.append((small[0] >= int(c["size"].split("x")[0]), "drawn at full size, not stretched", "%dx%d" % small))
    res.append((abs(p["seconds"] - want) <= c["length_off_by"], "length", "%.1f s (voice %.1f s)" % (p["seconds"], want)))
    res.append((abs(p["fps"] - c["fps"]) < 0.01, "pictures per second", "%g" % p["fps"]))
    drawn_n = len(glob.glob(os.path.join(clip, "frames", "*.png")))
    off = abs(drawn_n - p["frames"])
    res.append((off <= c["fps"] * c["length_off_by"], "no pictures missing", "%d in the video, %d drawn" % (p["frames"], drawn_n)))
    res.append((p["audio"], "has sound", "yes" if p["audio"] else "NO SOUND"))
    if p["audio"]:
        r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", out, "-vn", "-af", "ebur128=peak=true",
                            "-f", "null", "-"], capture_output=True, text=True).stderr
        r = r[r.rindex("Summary:"):]
        loud, peak = (float(re.search(k + r":\s+(-?[\d.]+|-inf)", r).group(1)) for k in ("I", "Peak"))
        lo, hi = c["loudness"]
        res.append((lo <= loud <= hi, "loudness", "%.1f LUFS (want %g to %g)" % (loud, lo, hi)))
        res.append((peak <= c["peak_max"], "no crackling", "peak %.1f dB (max %g)" % (peak, c["peak_max"])))
    mj = os.path.join(clip, "mix.json")
    if os.path.exists(mj):
        m = json.load(open(mj))
        gap = m["voice_rms_db"] - m["bed_rms_db"]
        res.append((gap >= c["voice_over_music"], "voice louder than music", "by %.1f dB (min %g)" % (gap, c["voice_over_music"])))
    runs = frame_qc.scan(clip)
    res.append((not runs, "no empty pictures", ", ".join("%.1f-%.1fs" % tuple(x) for x in runs) or "none"))
    for app, f, size in made:
        q = probe(f)
        res.append((q["size"] == size and q["audio"] and abs(q["seconds"] - p["seconds"]) < 0.2 and q["frames"] == p["frames"],
                    "%s file" % app, "%s, %.1f s, %.0f MB" % (q["size"], q["seconds"], q["mb"])))
    return res


def finish(clip):
    posting = settings.load()["posting"]
    made = export(clip, posting)
    res = checks(clip, posting, made)
    bad = sum(not r[0] for r in res)
    L = ["%-7s %-34s %s" % ("ok" if ok else "PROBLEM", what, found) for ok, what, found in res]
    L += ["", "%d problem(s)" % bad, "", "Files to post (check the size on the phone you post from; much smaller = it got squashed):"]
    L += ["  %-8s %4.0f MB  %s" % (app, os.path.getsize(f) / 1e6, f) for app, f, _ in made]
    L += ["Not checked: how it sounds (listen to it), and the contact sheets sheet_*.jpg (look at them)."]
    open(os.path.join(clip, "finish_report.txt"), "w", encoding="utf8").write("\n".join(L) + "\n")
    print("\n".join(L))
    return bad


if __name__ == "__main__":
    sys.exit(1 if finish(os.path.abspath(sys.argv[1])) else 0)
