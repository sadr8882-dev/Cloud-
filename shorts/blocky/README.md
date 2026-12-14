# Blocky 3D story Shorts ("In this town...")

The format the user asked for: blocky 3D characters and a toy-like town in the style of block-building games, rendered in Blender.
Each Short is a crazy "In this town, ..." story in English, with English captions, a playful score and sound effects.
Everything is original: our own characters and town, no game logos, names or assets.

**Never upload without the user's explicit OK for that specific video.** Send them the mp4 first. Upload only after they approve it, then make it public and set it as not made for kids.

## Owner decisions (2026-12-10)
- **Recurring narrator: yes.** Every episode uses the same narrator voice: ElevenLabs `bIHbv24MWmeRgasZH58o`, settings `{"stability":0.42,"similarity_boost":0.8,"style":0.35}` (first used in episode 3).
  Only the narrator stays the same. The location, creature, cast, outfits and props are new in every video.
- **Episode 2 (gravity on Tuesdays) keeps its script as it is.** It is not rewritten in the horror style.
- **Composio (2026-12-14):** the owner allowed Composio calls without asking first (paid tool runs, lookups, generation, settings). Uploading also needs no "yes" any more (owner, 2026-12-14): upload public, not made for kids, right after the double check, then send the link.

## Pipeline (episode 2 as the example: `gravity_town.py`)
1. **Story.** 12-16 short sentences, 35-50 s.
   - Line 1 is the premise: "In this town, <absurd rule>."
   - Then: how people cope, the moment it happens, the chaos, a funny consequence, something goes wrong, and a twist ending.
   - Write it as `story.json`: `{"title", "music": "playful", "scenes": [{"lines": [...]}, ...]}`. One scene = one shot group.
2. **Voice.** Make one `ELEVENLABS_TEXT_TO_SPEECH` call per line through the Composio workbench.
   - Voice `TX3LPaxmHKxFdv7VOQHJ`, stability 0.45, style 0.3.
   - Zip the files, `upload_local_file`, then `curl -L` them here.
3. **Timeline.** Run `python ../render.py prep <dir>`. It writes `timeline.json` (scene and line start times) and `mix.raw`.
4. **Scene script.** Copy `gravity_town.py` and rewrite the world, cast, events and `camera(t)` for the new story.
   - All motion is a function of time `t` in the `update()` handler.
   - Key event times come from `LT(scene, line)` / `LE(...)`, so every beat lands on its words.
   - Keep the look settings: EEVEE, AgX Punchy, sun 3.6, camera-only bright sky with dim sky light, bevelled boxes.
5. **Stills first.** Render about 8 key frames at 50 % and look at a contact sheet. Check for cameras inside houses, characters blocking the lens, black frames, and props or characters missing from the shot:
   `TL=<dir>/timeline.json OUT=<dir>/test/ SAMPLES=6 blender -b -P scene.py -- <f> <f> 50`
6. **Full render.** Run 3 background processes over thirds of the frame range at 75 % with `SAMPLES=6` (about 75 min for 40 s on 4 cores):
   `TL=... OUT=<dir>/frames/ SAMPLES=6 blender -b -P scene.py -- <a> <b> 75`
7. **Sound effects.** Write `<dir>/sfx.json`: `[[time, "bell"|"whoosh"|"thud"|"boing"|"rumble"], ...]`, computed from the same event times. Then re-run `prep`.
8. **Composite.** Run `python ../render.py chunk <dir> 0 <frames>` and then `mux`. This upscales the frames to 1080x1920, burns in captions and adds the mix → `final.mp4`.
9. **QA.** Build a frame tile, check loudness, and watch the start and the end. Then send the mp4 to the user for approval.
10. **Upload (after approval only).** The mp4 has to reach Composio storage (`upload_local_file` in the workbench gives the s3key). Then:
    - `YOUTUBE_MULTIPART_UPLOAD_VIDEO` (public, category 24, `#shorts` in the title)
    - `proxy_execute` PUT `videos?part=status` with `selfDeclaredMadeForKids: false` (see `../PLAYBOOK.md`)

## Speed notes (this container: 4 cores, software GL)
- EEVEE runs at about 10 s per frame per process at 75 %, so 3 processes give about 3.3 s per frame.
- Workbench is about 1.5 s per frame but looks flat and dark. Use it only for quick animation previews.
- More than about 4 parallel Blender processes run out of memory.
