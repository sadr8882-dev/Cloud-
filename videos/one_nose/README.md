# One Nose (YouTube, 16:9, about 8.5 min)

An original second-chance story: 2D characters (illustrated billboards with drawn lip-sync and blinks) in a 3D world (ready-made Sketchfab models), English voices, word-timed captions.

- `script.txt`: the script, one line per speaker with pauses and voice directions
- `src/tts.py`, `src/timeline.py`: voice lines and word timings (`timeline.json`)
- `src/sets.js`, `src/props.js`: 3D sets and props; `src/faces.js`: eye and mouth positions of the characters
- `src/shots.js`: the shot list, anchored to spoken words; `src/engine.js`: renderer (three.js)
- `src/chk.mjs`: checks shot timing; `src/still.mjs`: still frames; `src/rend.mjs`: segment renderer (run several in parallel)
- `src/sfx.py`, `src/mix.py`: sound effects and final mix (-14 LUFS, with the owner's background track)
- `src/det.py`: finds black, white and frozen stretches; `src/thumb.py`: thumbnail (`thumbnail.jpg`)
- `CREDITS.md`: model authors and licenses; `DESCRIPTION.md`: title and description for upload

Models (`glb/`), character cut-outs (`ch/`), voices and the finished video are not in the repository because of their size.
