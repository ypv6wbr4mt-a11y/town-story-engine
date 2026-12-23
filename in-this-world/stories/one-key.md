# In This Town, Everyone Gets One Key (target 60-70 s)

The user's own script. Use it word for word. Status: AUDIO made, waiting for the user's OK. Nothing rendered yet.
Audio: narration = Adam (at 1.15x, plus silent gaps, to reach the length asked for); Nia's "You got every alien" lines = Jessica.
Theme: `assets/music/one_key_theme_song.mp3` (sung) and `one_key_theme_instrumental.mp3`; under the video:
`one_key_story_score.mp3` (no singing). Made by `audio_tools/one_key_theme.py`. Timings and voice: `examples/one_key/`.

HOOK: Close-up: a gold key shaking on Kai's chest, strange alien shadows flashing behind him. Pull back: his sister Nia in a cage.
"In this town, you're either a hero or a villain. And I was about to find out which one my sister was."

SETUP: Kids line up as glowing keys drop from the sky.
"At ten, everyone gets a key that turns them into one alien. One. Forever."
A baker becomes a giant moss bear. A postman becomes a paper-winged moth.
"But mine never stopped unlocking new ones."
Kai's key grows another tooth. Then another.
"Nia said hers was broken. I promised I'd always protect her."

RISING ACTION: The sky turns purple. The Locksmith lands, his coat covered in stolen keys.
"Then the Locksmith came to steal every key in town. Wherever I hid, he found me."

CLIMAX: Kai's front door is off its hinges. Nia's bracelet is on the floor.
"So he took Nia instead."
Kai storms the tower, switching forms: glass tiger, storm jellyfish, magnet giant. The Locksmith drops to one knee.
"I was winning. Until he said, 'Give me the key, or you'll never see her again.'"
Nia is crying.
"Nobody can take a key. You have to give it up. So I did."
Clink. The key hits the floor.

TWIST: Silence. Nia stops crying and pushes the cage door open.
"The cage was never locked."
She picks up Kai's key. Her own key glows purple.
"And her key was never broken. It was leading him to me."

ENDING: Nia: "You got every alien, Kai. I got one. And you never even asked which."
She stands beside the Locksmith. The cage door shuts, with Kai inside.
"In this town, you're either a hero or a villain. I spent so long protecting her, I never asked which one she was."
Cut to black. In the dark, a new key starts to glow.

Music choice (22 Dec 2026): the user picked the no-singing theme, first 16 s only (`assets/music/one_key_theme_16s.mp3`).
Under the video use `one_key_story_music_v2.mp3` (that opening repeated on the beat, silent after the key drops) as audio/music.wav.
The sung song and `one_key_story_score.mp3` are not used. Still waiting for the user's OK to render.

Version 3 (22 Dec 2026): the user said no looping. Two choices sent, waiting for a pick: `one_key_story_music_v3_keeps_going.mp3`
(same calm opening, new music carries on, no drums) or `..._plays_once.mp3` (stops at 16 s, voices carry on). v2 (looped) is out.

Version 4 (22 Dec 2026): the user picked "keeps going", then asked for quieter music, no gaps and a faster narrator.
Voice at the usual 1.3x with no added gaps; music `one_key_story_music_v4.mp3` mixed with MUSIC_DB=20 (was 13). Shorter than the first
60-70 s target because of this. Full mix: `one_key_story_audio_v4.mp3`. Waiting for the user's OK to render.

Version 5 (22 Dec 2026): v4 was too fast. Fresh takes at a natural pace (ElevenLabs speed 1.03, stability 0.4, style 0.3, no tempo
speed-up; Nia 0.97), short pauses at scene changes, exactly 60 s. Music `one_key_story_music_v5.mp3`, MUSIC_DB=20. Full mix:
`one_key_story_audio_v5.mp3`. Waiting for the user's OK to render.

Version 6 (22 Dec 2026): the user did not like v5. Back to the v4 take, slowed slightly (1.18x instead of 1.3x), nothing else changed:
no added gaps, MUSIC_DB=20, music `one_key_story_music_v6.mp3`. Full mix: `one_key_story_audio_v6.mp3`. **Approved.**

Video (22 Dec 2026): the user asked for a metropolitan city with skyscrapers (sets `key_city`, `key_tower`, `key_void`). Staging:
`examples/one_key/`. Drawn at 720x1280 with 6 samples, enlarged to 1080x1920; 36.5 s, about 2 h on a cloud computer with no
graphics card.
The user then asked to go through every clip and fix anything going through objects, the ground or walls, in every session from
now on: 115 overlaps found and fixed (kneeling, cage floor, keys, coat tails, creatures), `tools/clip_check.py` added to `check`.
Ending, as the user asked: the cage fades slowly into the dark (`fade_out`), then a **green** key gently lights up (`fade_in`).
Found in the last look-through: someone who appears at a cut must `show` at or after the cut, never before it, or they flash up
for one picture (the chef's arm did).
The finished video was sent to the user on 22 Dec 2026 (36.5 s, 1080x1920).
