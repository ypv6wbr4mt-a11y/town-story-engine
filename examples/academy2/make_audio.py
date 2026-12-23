"""Narration for "In This Academy, Part 2": Adam (natural deep pitch).
Run: python examples/academy2/make_audio.py       -> bounce/clips/academy2/audio/vo_raw.mp3 (then make_video.py voice academy2 --target 0)"""
import json, os, subprocess, sys, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, "audio_tools"), ROOT]
import make_voice as MV
HERE = os.path.join(ROOT, "examples", "academy2", "voice")
OUT = os.path.join(ROOT, "bounce", "clips", "academy2", "audio")
NARR = open(os.path.join(ROOT, "examples", "academy2", "script.txt"), encoding="utf8").read().strip()


def tts(text, voice, path, **vs):
    if os.path.exists(path):
        return path
    auth = {} if MV.settings.key("ELEVENLABS_API_KEY") == "proxy-injected" else {"xi-api-key": MV.settings.key("ELEVENLABS_API_KEY")}
    r = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/" + voice, headers={**auth, "Content-Type": "application/json"},
                               data=json.dumps(dict(text=text, model_id="eleven_multilingual_v2", voice_settings=dict(similarity_boost=.8, use_speaker_boost=True, **vs))).encode())
    open(path, "wb").write(urllib.request.urlopen(r, timeout=200).read())
    MV.remove_breaths(path)
    return path


a = tts(NARR, "pNInz6obpgDQGcFmaJgB", os.path.join(HERE, "narrator.mp3"), stability=.35, style=.45, speed=1.08)
os.makedirs(OUT, exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-b:a", "192k", os.path.join(OUT, "vo_raw.mp3")], check=True)
