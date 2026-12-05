# Project notes

## Video shorts — standing rules from the user
- **Language: ENGLISH ONLY** for every voice-over, dialogue and on-screen text, even when the user writes in Russian. Never make a Russian voice-over unless the user explicitly asks for Russian in that request.
- **Style: 3D, Roblox-style blocky characters** (three.js), not 2D. Reuse the ready-made kit and assets from branch `ccr-5d531f25-6fzt6c` (`film/film7.html`: `makePerson`, faces, rain, particles, portal shader, bloom/grade; Sketchfab CC BY assets in `locations/assets`, `film/assets`). Latest example: `twentyone3d/film.html`.
- Lots of animation and VFX: sparks, smoke, flashes, shockwaves, lightning, portals, camera shake, bloom.
- Narrator voice: **ElevenLabs "Adam"** (voice_id `pNInz6obpgDQGcFmaJgB`), model `eleven_v3`, with emotion tags like `[softly]`, `[whispers]`, `[ominous, slow]`. Female character used so far: "Sarah" (`EXAVITQu4vr4xnSDxMaL`).
- ElevenLabs key is a network secret injected by the proxy for `api.elevenlabs.io` (header `xi-api-key: proxy-injected`). Free tier: premade voices only, 10k chars/month, Music API not available (use sound-generation for music cues).
- Narration style the user liked: third person, intriguing, emotional, short lines with pauses.
- Format: vertical 1080x1920, 30 fps, plot twist ending, not for kids.
- Pipeline: `film.html` (frame-deterministic `window.frame(t)`) + `render.js` (Playwright, 4 parallel workers → JPEG frames → ffmpeg) + `audio/mix.py` (numpy mix of voice, SFX, music).
- Credit CC BY models in the video description (see `CREDITS.md` next to each film).
