"""Records every line of "The Price of Crime" (ElevenLabs), one file per line: audio/lines/<id>.wav (48 kHz mono,
trimmed). Narrator = the saved Adam voice (settings.json: pitch, tempo, breaths). Every character has their own voice.
Run: python examples/price_of_crime/make_lines.py [id ...]"""
import json, os, subprocess, sys, urllib.request
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, "audio_tools"), ROOT]
import make_voice as MV
OUT = os.path.join(ROOT, "bounce", "clips", "price_of_crime", "audio", "lines")
os.makedirs(OUT, exist_ok=True)
CFG = json.load(open(os.path.join(ROOT, "settings.json")))["voice"]
# who -> (voice id, stability, style, speed, extra audio filter)
PHONE = "highpass=f=350,lowpass=f=3000,aecho=0.8:0.5:38:0.25,volume=1.5"
SCREEN = "highpass=f=180,lowpass=f=5200,aecho=0.8:0.4:60:0.2"
WHO = {
    "victor": ("N2lVS1w4EtoT3dr4eOWO", 0.45, 0.35, 1.05, "rubberband=pitch=0.92"),
    "jay": ("bIHbv24MWmeRgasZH58o", 0.4, 0.4, 1.08, "rubberband=pitch=1.06"),
    "ryan": ("cjVigY5qzO86Huf0OWal", 0.42, 0.4, 1.12, None),
    "lena": ("EXAVITQu4vr4xnSDxMaL", 0.45, 0.3, 1.1, None),
    "mayor": ("pqHfZKP75CvOlQylNhV4", 0.45, 0.35, 1.1, None),
    "mayor_screen": ("pqHfZKP75CvOlQylNhV4", 0.45, 0.35, 1.1, SCREEN),
    "aide": ("onwK4e9ZLuTAKqWW03F9", 0.5, 0.2, 1.12, None),
    "unknown": ("nPczCjzI2devNBz1zQrb", 0.3, 0.5, 1.0, "rubberband=pitch=0.88," + PHONE),
}
LINES = [
    ("n1a", "narrator", "In this town, committing a crime makes you money."),
    ("n1b", "narrator", "And the more dangerous the crime… the bigger the reward."),
    ("n2a", "narrator", "Every crime had a price."),
    ("n2b", "narrator", "And the richest criminals were treated like celebrities."),
    ("v3", "victor", "Whoever is challenging my position… find out who they are."),
    ("j4", "jay", "One day, I'm going to be richer than everyone in this town."),
    ("r5", "ryan", "We've arrested hundreds of criminals, but the people controlling this system are still walking free."),
    ("l5", "lena", "Detective… we found something."),
    ("r6", "ryan", "The mayor knows him?"),
    ("n6", "narrator", "But the truth was much worse than anyone imagined."),
    ("m7", "mayor_screen", "The system is getting out of control."),
    ("v7", "victor", "Then we need a new target."),
    ("n8", "narrator", "For the first time in history, a reward of one hundred million dollars had been announced."),
    ("a9", "aide", "Sir, the reward has been published."),
    ("m9", "mayor", "Good. Now nobody will be able to stop us."),
    ("r10", "ryan", "They created everything…"),
    ("j11", "jay", "Why is everyone looking for me?"),
    ("u12a", "unknown", "Jay… your father didn't create the system."),
    ("j12", "jay", "Then who did?"),
    ("u12b", "unknown", "Your father tried to destroy it."),
]


def ff(src, dst, af):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", af, "-ar", "48000", "-ac", "1", dst], check=True)


def tts(text, voice, stab, style, speed, dst):
    req = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/" + voice, headers={
        "Content-Type": "application/json", "Accept": "audio/mpeg"}, data=json.dumps(dict(
            text=text, model_id="eleven_multilingual_v2", voice_settings=dict(
                stability=stab, similarity_boost=0.8, style=style, use_speaker_boost=True, speed=min(1.2, speed)))).encode())
    open(dst, "wb").write(urllib.request.urlopen(req, timeout=120).read())


TRIM = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"


def make(lid, who, text):
    raw = os.path.join(OUT, lid + "_raw.mp3")
    dst = os.path.join(OUT, lid + ".wav")
    if who == "narrator":
        d = os.path.join(OUT, "_" + lid)
        os.makedirs(d, exist_ok=True)
        p = MV.elevenlabs(text, CFG["elevenlabs_voice"], CFG["speed"], d)       # pitch + breaths handled there
        ff(p, dst, "atempo=%.3f,%s,loudnorm=I=-18:TP=-2" % (float(os.environ.get("TEMPO", CFG["tempo"])), TRIM))
    else:
        v, stab, style, speed, fx = WHO[who]
        # quiet lines are asked for as a whisper by the text itself, not by tags (this model reads tags aloud)
        tts(text, v, stab, style, speed, raw)
        ff(raw, dst, ",".join(x for x in (TRIM, fx, "loudnorm=I=-18:TP=-2") if x))
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", dst]))
    print("%-5s %-12s %5.2fs  %s" % (lid, who, dur, text), flush=True)


if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor
    want = set(sys.argv[1:])
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(lambda l: make(*l), [l for l in LINES if not want or l[0] in want]))
