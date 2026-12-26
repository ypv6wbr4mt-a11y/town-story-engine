# The Price of Crime: how this film is made

This film does not use Blender. A small web page draws it (`bounce/render/web/`), about 2 seconds a frame.

Run these in order, from the main folder (once first: `cd bounce/render/web && npm install`):

1. `python examples/price_of_crime/make_cast.py` and `make_faces.py`: characters and extra faces
2. `TEMPO=1.08 python examples/price_of_crime/make_lines.py`: records the voices (needs the ElevenLabs key)
3. `python examples/price_of_crime/film.py`: works out the acting and the camera (all scenes, times and shots are in this file)
4. `bash examples/price_of_crime/look.sh 12 324x576 s01`: a quick look at a part (every 12th frame)
5. `bash examples/price_of_crime/final.sh`: draws every frame at full size (about 45 minutes)
6. `python examples/price_of_crime/sound.py`: music, storm, effects and voices
7. `python examples/price_of_crime/assemble.py`: `out.mp4` plus 12 clips in `scenes/`

Everything lands in `bounce/clips/price_of_crime/`. The places are in `bounce/render/web/gotham.js`.
