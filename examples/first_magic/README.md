# The First Magic: how this film is made

A small web page draws it (`bounce/render/web/`), not Blender: about 2 seconds a frame. Run in order from the main folder
(once first: `cd bounce/render/web && npm install`, `pip install fonttools brotli`):

1. `python examples/first_magic/make_cast.py`: the characters
2. `python examples/first_magic/make_lines.py`: records the voices (needs the ElevenLabs key)
3. `python examples/first_magic/film.py`: acting and camera (all scenes, times and shots are in this file)
4. `bash examples/first_magic/look.sh 2 324x576 s2`: a quick look, 2 pictures per shot; `sheets.py` joins them
5. `bash examples/first_magic/people.sh`: is anybody standing inside anybody else?
6. `bash examples/first_magic/final.sh`: draws every frame at full size (safe to run again)
7. `python examples/first_magic/sound.py`: music, effects, voices, caption times
8. `python examples/first_magic/assemble.py`: `out.mp4` plus 6 clips in `scenes/`

Places are in `bounce/render/web/eldoria.js`, the spell effects in `bounce/render/web/magic.js`.
Everything lands in `bounce/clips/first_magic/`.
