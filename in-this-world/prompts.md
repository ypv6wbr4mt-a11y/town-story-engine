# Prompts that worked

Messages you sent Claude, saved so you can copy them for the next video.
(Sessions 2 and 4 were very long, so this list has the main messages, not every single one.)

## Start a new video (the Time Is Money prompt: a great template)

Swap in your own name, script and look. Keep the setup lines.

```
Make a new "In this town" video from the script below.

Setup:
- Run `bash tools/cloud_setup.sh` first (Blender wrapper + packages).
- Work on the time-is-money branch (it already exists, check it out).
- Name the video time_is_money. Save the script as scripts/time_is_money.md, then build plan.json and render through the usual pipeline.
- Narration: my saved "Adam" ElevenLabs voice (proxy-injected key). If ElevenLabs fails, fall back to edge-tts and tell me.
- Music: copy assets/music/dark_pop_intro.wav to the clip's audio/music.wav before mixing. Don't use the default synth bed or any other music. It loops seamlessly, so mix.py can tile it.
- Vertical 9:16 Short, about 60 seconds.
- Reuse existing characters where you can: mum, a boy for Leo, and the mayor. Make new assets only if needed: glowing wrist timers, a Time Bank with an empty vault, and the city set below.
- Keep it non-graphic. Nobody gets hurt on screen.
- Don't stop to ask me questions unless you're truly blocked. Commit and push as you go, and send me the final MP4 when it's done.

LOOK AND SETTING (applies to every scene):
- A big city at night. Tall skyscrapers with lit windows, a dark blue/purple sky.
- Neon signs and neon light strips strung across the streets (pink, cyan, purple), glowing on wet-looking roads.
- The "giant clock tower" is a skyscraper with a huge glowing digital clock on its top floors.
- The Time Bank is a sleek glass skyscraper with a neon "TIME BANK" sign.
- Mum and Leo's home is a small apartment high up, with neon light coming through the window.
- Everyone's wrist timers glow, so they stand out in the dark.
- Keep the Roblox-style characters, just lit by the neon.

SCRIPT: "In This Town, Time Is Money"
(the full script with HOOK / SETUP / RISING ACTION / TWIST 1 / CLIMAX / TWIST 2 / ENDING
is in stories/time-is-money.md)
```

Tip: new scripts now get saved in `in-this-world/stories/` instead of `scripts/`.

## Fixing a finished video

- "A couple of things I noticed in the clip, the scene where Mina creeps into the bank through the window,
  there isn't a window so place one there and fix the issue with her body being in the bank wall, also when
  she's talking to Theo she isn't facing him make sure she does and do a check and fix anything that looks
  weird, thank you"
- "Make the music louder and the sound effects quieter and why is the mayor's lies above 4000 it doesn't fit
  the narrative about banishment when you hit 100 lies"

## Getting the voice right

- "I'd like it to sound like Adam, the default Roblox in my town TikTok voice"
- "2 is better, can you make it more lively and faster"
- "I like 1 make it 10% slower"
- "Make the voice 1.3x faster and 5% higher pitched"
- "Make it slightly slower and higher pitched and I can hear a breath in the recording take it out"
- "Can you save this voice onto my GitHub account"

## Starting a new story

- "I have a new story" -> "It's a 1 to 2 minute clip" -> "Make it 1.30" (then paste the whole script)
