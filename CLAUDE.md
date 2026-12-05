# Project notes

## Video shorts — standing rules from the user
- **Language: ENGLISH ONLY** for every voice-over, dialogue and on-screen text, even when the user writes in Russian. Never make a Russian voice-over unless the user explicitly asks for Russian in that request.
- **Style (from the video after "Twenty-One" onward): REALISTIC 3D graphics with REALISTIC people**, no Roblox/blocky characters. Reference the user sent: a photoreal Blender night alley — modelled shapes, real textures (dirt, cracks, stains), wet/shiny materials with puddle reflections, a street lamp plus a cool blue window light, volumetric fog, rain (drops, splashes, ripples), post-processing (glow, contrast, film grain). Aim for that look: PBR textures, proper lighting, fog, reflections, cinematic grade. Use ready rigged realistic human models (Sketchfab CC BY etc.) for characters; Blender (Cycles/EEVEE) is preferred over three.js if it can be installed.
- Old style (Roblox blocky, three.js) is only for finishing "Twenty-One" (`twentyone3d/`); its kit lives on branch `ccr-5d531f25-6fzt6c` (`film/film7.html`) — rain, particles, portal shader, bloom/grade ideas can still be reused.
- Lots of animation and VFX: sparks, smoke, flashes, shockwaves, lightning, portals, camera shake, bloom.
- Narrator voice: **ElevenLabs "Adam"** (voice_id `pNInz6obpgDQGcFmaJgB`), model `eleven_v3`, with emotion tags like `[softly]`, `[whispers]`, `[ominous, slow]`. Female character used so far: "Sarah" (`EXAVITQu4vr4xnSDxMaL`).
- ElevenLabs key is a network secret injected by the proxy for `api.elevenlabs.io` (header `xi-api-key: proxy-injected`). Free tier: premade voices only, 10k chars/month, Music API not available (use sound-generation for music cues).
- Narration style the user liked: third person, intriguing, emotional, short lines with pauses.
- Format: vertical 1080x1920, 30 fps, plot twist ending, not for kids.
- Pipeline used so far (three.js; replace with Blender for realistic films if available): `film.html` (frame-deterministic `window.frame(t)`) + `render.js` (Playwright, 4 parallel workers → JPEG frames → ffmpeg) + `audio/mix.py` (numpy mix of voice, SFX, music).
- Credit CC BY models in the video description (see `CREDITS.md` next to each film).
