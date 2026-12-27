"""Records every line of "The First Magic, Part 2" (ElevenLabs): audio/lines/<id>.wav (48 kHz mono, trimmed).
The narrator is the saved "In This World" voice: Adam, high, lively and fast, breaths cut (my_settings.json).
Run: python examples/first_magic_2/make_lines.py [id ...]"""
import json, os, subprocess, sys, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "audio_tools"))
OUT = os.path.join(ROOT, "bounce", "clips", "first_magic_2", "audio", "lines"); os.makedirs(OUT, exist_ok=True)
V2, V3 = "eleven_multilingual_v2", "eleven_v3"; VS = json.load(open(os.path.join(ROOT, "my_settings.json")))["voice"]
HALL = "aecho=0.8:0.55:70|130:0.18|0.10"
NARR = "rubberband=pitch=%.4f:tempo=%.3f" % (2 ** (VS["pitch"] / 12), 1.12)
# who -> (voice id, model, stability, style, speed, extra audio filter)
WHO = {
    "narrator": (VS["elevenlabs_voice"], V2, VS["stability"], VS["style"], VS["speed"], NARR),
    "orion": ("JBFqnCBsd6RMkjVDRZzb", V3, .5, .6, 1.0, "rubberband=pitch=0.93," + HALL),
    "kael": ("IKne3meq5aSn9XLyUdCD", V3, .5, .6, 1.0, "rubberband=pitch=1.12"),
    "mordren": ("nPczCjzI2devNBz1zQrb", V3, .5, .5, 1.0, "rubberband=pitch=0.84,aecho=0.8:0.5:60|110:0.2|0.12"),
    "l1": ("TX3LPaxmHKxFdv7VOQHJ", V3, .0, .6, 1.0, "rubberband=pitch=1.18"), "l2": ("EXAVITQu4vr4xnSDxMaL", V3, .0, .6, 1.0, "rubberband=pitch=1.15"),
    "l3": ("bIHbv24MWmeRgasZH58o", V3, .0, .6, 1.0, "rubberband=pitch=1.12"),
}
# (id, who, the words, how it is asked for when that differs)
LINES = [
    ("n1a", "narrator", "In this world, magic is everything.", None),
    ("n1b", "narrator", "And after Kael accidentally awakened the First Magic, something happened that hadn’t happened in over a thousand years.", None),
    ("n1c", "narrator", "Every magical barrier in the kingdom suddenly disappeared!", None),
    ("n2a", "narrator", "But Kael wasn’t the only person who noticed.", None),
    ("n2b", "narrator", "The most powerful wizard in Eldoria had already sensed his awakening… and he was coming to find him.", None),
    ("o2a", "orion", "Do you have any idea what you’ve just awakened?", "[stern, shocked] Do you have any idea what you’ve just awakened?"),
    ("k2", "kael", "I don’t even know what I am.", "[scared, quiet] I don’t even know what I am."),
    ("o2b", "orion", "Then it’s time you learned the truth.", "[grave] Then it’s time you learned the truth."),
    ("n3a", "narrator", "Orion explained that the First Magic wasn’t another ordinary bloodline.", None),
    ("n3b", "narrator", "It was the original source of all magic.", None),
    ("n3c", "narrator", "Before the seven bloodlines existed, there was only one.", None),
    ("o3a", "orion", "Every spell has a source, every source has a limit, and every wizard has a weakness.", "[wise, serious] Every spell has a source, every source has a limit, and every wizard has a weakness."),
    ("o3b", "orion", "Impossible…", "[whispers, stunned] Impossible…"),
    ("n4a", "narrator", "But while Kael was learning about his powers, something much more dangerous was approaching the academy.", None),
    ("n4b", "narrator", "An ancient wizard had been waiting for the First Magic to return.", None),
    ("o4", "orion", "Everyone get behind me!", "[shouting] EVERYONE GET BEHIND ME!"),
    ("n5a", "narrator", "Mordren was no ordinary wizard.", None),
    ("n5b", "narrator", "He was an EX-ranked forbidden mage, and his magic was powerful enough to destroy entire kingdoms!", "He was an E. X. ranked forbidden mage, and his magic was powerful enough to destroy entire kingdoms!"),
    ("k5", "kael", "First Spell… Null.", "[whispers] First Spell… Null."),
    ("n6a", "narrator", "But what Kael didn’t know was that Mordren hadn’t come to destroy the academy.", None),
    ("n6b", "narrator", "He had come to deliver a message.", None),
    ("m6a", "mordren", "Your father wasn’t the first person to awaken the First Magic.", "[slow, menacing] Your father wasn’t the first person to awaken the First Magic."),
    ("m6b", "mordren", "He was the last person to survive it.", "[whispers, menacing] He was the last person… to survive it."),
    ("n6c", "narrator", "And whatever was coming through that portal… was even more powerful than Mordren.", None),
    # background voices, not captioned
    ("x1", "l1", "", "[screams in fear] Aaaah! Run! Ruuun!"), ("x2", "l2", "", "[screaming] Aaaaah! Help!"), ("x3", "l3", "", "[terrified] Run! Get out of here! Aaaah!"),
]
TRIM = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"


def make(lid, who, text, ask):
    v, model, stab, style, speed, fx = WHO[who]; raw = os.path.join(OUT, lid + "_raw.mp3"); dst = os.path.join(OUT, lid + ".wav"); src = raw
    vs = dict(stability=stab) if model == V3 else dict(stability=stab, similarity_boost=.8, style=style, use_speaker_boost=True, speed=speed)
    if not os.path.exists(raw) or lid in sys.argv[1:]:
        q = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/" + v, headers={"Content-Type": "application/json", "Accept": "audio/mpeg"}, data=json.dumps(dict(text=ask or text, model_id=model, voice_settings=vs)).encode())
        open(raw, "wb").write(urllib.request.urlopen(q, timeout=120).read())
    if who == "narrator":
        import make_voice, shutil
        src = raw.replace("_raw", "_nb"); shutil.copy(raw, src); make_voice.remove_breaths(src)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", ",".join(x for x in (TRIM, fx, "loudnorm=I=-18:TP=-2") if x), "-ar", "48000", "-ac", "1", dst], check=True)
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", dst])); print("%-4s %-9s %5.2fs  %s" % (lid, who, d, text), flush=True)


if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor
    want = set(sys.argv[1:])
    with ThreadPoolExecutor(3) as ex: list(ex.map(lambda l: make(*l), [l for l in LINES if not want or l[0] in want]))
