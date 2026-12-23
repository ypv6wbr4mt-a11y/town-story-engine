"""Narration for "In This Academy": Adam (natural deep pitch) tells the story, the principal whispers the last line.
Run: python examples/academy/make_audio.py       -> bounce/clips/academy/audio/vo_raw.mp3 (then make_video.py voice academy --target 0)"""
import json, os, subprocess, sys, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, "audio_tools"), ROOT]
import make_voice as MV
HERE = os.path.join(ROOT, "examples", "academy", "voice")
OUT = os.path.join(ROOT, "bounce", "clips", "academy", "audio")
NARR = open(os.path.join(ROOT, "examples", "academy", "script.txt"), encoding="utf8").read().strip()
LAST = "He's the one we've been waiting for."
assert NARR.endswith(LAST)


def tts(text, voice, path, **vs):
    if os.path.exists(path):
        return path
    auth = {} if MV.settings.key("ELEVENLABS_API_KEY") == "proxy-injected" else {"xi-api-key": MV.settings.key("ELEVENLABS_API_KEY")}
    r = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/" + voice, headers={**auth, "Content-Type": "application/json"},
                               data=json.dumps(dict(text=text, model_id="eleven_multilingual_v2", voice_settings=dict(similarity_boost=.8, use_speaker_boost=True, **vs))).encode())
    open(path, "wb").write(urllib.request.urlopen(r, timeout=200).read())
    MV.remove_breaths(path)
    return path


a = tts(NARR[:-len(LAST)].strip(), "pNInz6obpgDQGcFmaJgB", os.path.join(HERE, "narrator.mp3"), stability=.35, style=.45, speed=1.08)
b = tts(LAST, "nPczCjzI2devNBz1zQrb", os.path.join(HERE, "principal.mp3"), stability=.3, style=.6, speed=.86)
os.makedirs(OUT, exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-i", b, "-filter_complex",
                "[0]aresample=44100,apad=pad_dur=0.3[x];[1]aresample=44100,volume=0.9,highpass=f=90,aecho=0.8:0.6:45|80:0.18|0.1[y];[x][y]concat=n=2:v=0:a=1",
                "-b:a", "192k", os.path.join(OUT, "vo_raw.mp3")], check=True)
