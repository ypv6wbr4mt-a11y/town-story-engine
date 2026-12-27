"""Records every line of "The First Magic" (ElevenLabs), one file per line: audio/lines/<id>.wav (48 kHz mono, trimmed).
The narrator is Adam at his natural deep pitch (the story asks for a deep narrator with dramatic pauses).
Run: python examples/first_magic/make_lines.py [id ...]"""
import json, os, subprocess, sys, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "bounce", "clips", "first_magic", "audio", "lines"); os.makedirs(OUT, exist_ok=True)
V2, V3 = "eleven_multilingual_v2", "eleven_v3"
HALL = "aecho=0.8:0.55:70|130:0.22|0.12"
# who -> (voice id, model, stability, style, speed, extra audio filter)
WHO = {
    "narrator": ("pNInz6obpgDQGcFmaJgB", V2, .38, .45, 1.0, None),
    "head": ("JBFqnCBsd6RMkjVDRZzb", V3, .0, .6, 1.0, "rubberband=pitch=0.93," + HALL),
    "crystal": ("pFZP5JQG7iQjIQuC4Bku", V2, .7, .1, 1.0, "rubberband=pitch=0.95,chorus=0.6:0.8:45|60:0.35|0.3:0.25|0.4:2|1.3," + HALL),
    "student": ("TX3LPaxmHKxFdv7VOQHJ", V3, .0, .6, 1.0, "rubberband=pitch=1.12"),
    "book": ("N2lVS1w4EtoT3dr4eOWO", V3, .5, .4, 1.0, "rubberband=pitch=0.88,aecho=0.8:0.6:95|210:0.4|0.25"),
    "servant": ("bIHbv24MWmeRgasZH58o", V3, .0, .6, 1.0, "rubberband=pitch=1.03"),
    "ancient": ("nPczCjzI2devNBz1zQrb", V3, .5, .5, 1.0, "rubberband=pitch=0.84,aecho=0.8:0.5:60|110:0.2|0.12"),
    "l1": ("TX3LPaxmHKxFdv7VOQHJ", V3, .0, .6, 1.0, "rubberband=pitch=1.18"), "l2": ("EXAVITQu4vr4xnSDxMaL", V3, .0, .6, 1.0, "rubberband=pitch=1.15"),
    "l3": ("bIHbv24MWmeRgasZH58o", V3, .0, .6, 1.0, "rubberband=pitch=1.12"),
}
# (id, who, the words, how it is asked for when that differs)
LINES = [
    ("n1a", "narrator", "In this world, magic isn't something you learn… it's something you're born with.", None),
    ("n1b", "narrator", "And depending on the magic inside you, you could become the most powerful wizard alive… or be forbidden from entering a magical academy.", None),
    ("n1c", "narrator", "Every child receives their magical bloodline at birth.", None),
    ("n1d", "narrator", "But every thirteen years, something extraordinary happens…", None),
    ("h2", "head", "Let the Awakening begin!", "[shouting, grand] LET THE AWAKENING BEGIN!"),
    ("c2a", "crystal", "Pyromancer. Rank A.", None), ("c2b", "crystal", "Stormcaller. Rank S.", None), ("c2c", "crystal", "Cryomancer. Rank S S.", None),
    ("c3a", "crystal", "Magical affinity: none.", None), ("c3b", "crystal", "Rank F.", None),
    ("s3", "student", "He's not even a wizard!", "[laughing] He's not even a wizard!"),
    ("b4", "book", "Finally… the last bloodline has returned.", "[whispers] Finally… the last bloodline has returned."),
    ("c5a", "crystal", "Warning. Unknown bloodline detected.", None), ("c5b", "crystal", "First Magic awakened.", None),
    ("n5a", "narrator", "Everyone thought there were only seven types of magic…", None),
    ("n5b", "narrator", "but the most powerful magic was erased from history.", None),
    ("v6", "servant", "The First Magic has returned!", "[panicked, out of breath] The First Magic has returned!"),
    ("a6a", "ancient", "After all these centuries…", "[whispers] After all these centuries…"),
    ("a6b", "ancient", "Kill the boy before he learns the final spell.", "[whispers, menacing] Kill the boy… before he learns the final spell."),
    # background voices, not captioned
    ("x1", "l1", "", "[laughs hard] Hahaha! Ha ha ha ha! [laughs]"), ("x2", "l2", "", "[giggles] Hahaha! [laughs] Ha ha ha!"), ("x3", "l3", "", "[laughs] Ha ha ha! Hahaha! [laughs]"),
    ("y1", "l1", "", "[cheering] Woooo! Yeah! Yeeeah!"), ("y2", "l2", "", "[cheering excitedly] Woooo! Yaaay!"), ("y3", "l3", "", "[cheering] Yeeeah! Woohoo!"),
]
TRIM = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"


def make(lid, who, text, ask):
    v, model, stab, style, speed, fx = WHO[who]; raw = os.path.join(OUT, lid + "_raw.mp3"); dst = os.path.join(OUT, lid + ".wav")
    vs = dict(stability=stab) if model == V3 else dict(stability=stab, similarity_boost=.8, style=style, use_speaker_boost=True, speed=speed)
    if not os.path.exists(raw) or lid in sys.argv[1:]:
        q = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/" + v, headers={"Content-Type": "application/json", "Accept": "audio/mpeg"}, data=json.dumps(dict(text=ask or text, model_id=model, voice_settings=vs)).encode())
        open(raw, "wb").write(urllib.request.urlopen(q, timeout=120).read())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", ",".join(x for x in (TRIM, fx, "loudnorm=I=-18:TP=-2") if x), "-ar", "48000", "-ac", "1", dst], check=True)
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", dst])); print("%-4s %-9s %5.2fs  %s" % (lid, who, d, text), flush=True)


if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor
    want = set(sys.argv[1:])
    with ThreadPoolExecutor(3) as ex: list(ex.map(lambda l: make(*l), [l for l in LINES if not want or l[0] in want]))
