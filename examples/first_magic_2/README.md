# The First Magic, Part 2: how this film is made

A small web page draws it (`bounce/render/web/`), not Blender: about 2 seconds a frame. Run in order from the main folder
(once first: `cd bounce/render/web && npm install`, `pip install fonttools brotli`):

1. `python examples/first_magic_2/make_cast.py`: the characters
2. `python examples/first_magic_2/make_lines.py`: records the voices (needs the ElevenLabs key)
3. `python examples/first_magic_2/film.py`: acting and camera (all scenes, times and shots are in this file)
4. `bash examples/first_magic_2/look.sh 2 324x576 s2`: a quick look, 2 pictures per shot; `sheets.py` joins them
5. `bash examples/first_magic_2/people.sh`: is anybody standing inside anybody else?
6. `bash examples/first_magic_2/final.sh`: draws every frame at full size (safe to run again)
7. `python examples/first_magic_2/sound.py`: music, effects, voices, caption times
8. `python examples/first_magic_2/assemble.py`: `out.mp4` plus 6 clips in `scenes/`

Places are in `bounce/render/web/eldoria.js` (part 1) and `eldoria2.js` (part 2), the spell effects in `bounce/render/web/magic.js`.
Part 2 borrows the places, camera tools and instruments of part 1 (`examples/first_magic/`), so keep both folders.
Everything lands in `bounce/clips/first_magic_2/`.
