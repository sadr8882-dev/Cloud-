# Project notes

## Video shorts — standing rules from the user
- **Language: ENGLISH ONLY** for every voice-over, dialogue and on-screen text, even when the user writes in Russian. Never make a Russian voice-over unless the user explicitly asks for Russian in that request.
- **Style (current, after "REFLECTION"): ROBLOX-STYLE blocky characters, but MORE DETAILED and with MUCH MORE ANIMATION, made in Blender.** The user rejected the realistic-people style ("REFLECTION" was the only realistic film). Blocky Roblox-like characters (own original models, not copied Roblox assets) with richer detail: faces/expressions, clothes, accessories, hair; detailed environments with Blender lighting, fog, reflections, rain, PBR textures from Poly Haven; cinematic camera, lots of motion. Blender (Cycles CPU) is the engine; three.js only if needed.
- The old three.js Roblox kit lives on branch `ccr-5d531f25-6fzt6c` (`film/film7.html`) and `twentyone3d/` — rain, particles, portal shader, bloom/grade ideas can be reused. The Blender lighting/rain/post pipeline from `reflection/` (build.py, tools/render_all.py, tools/post.py, audio/mix.py) can be reused too.
- Lots of animation and VFX: sparks, smoke, flashes, shockwaves, lightning, portals, camera shake, bloom.
- Narrator voice: **ElevenLabs "Adam"** (voice_id `pNInz6obpgDQGcFmaJgB`), model `eleven_v3`, with emotion tags like `[softly]`, `[whispers]`, `[ominous, slow]`. Female character used so far: "Sarah" (`EXAVITQu4vr4xnSDxMaL`).
- ElevenLabs key is a network secret injected by the proxy for `api.elevenlabs.io` (header `xi-api-key: proxy-injected`). Free tier: premade voices only, 10k chars/month, Music API not available (use sound-generation for music cues).
- Narration style the user liked: third person, intriguing, emotional, short lines with pauses.
- Format: vertical 1080x1920, 30 fps, plot twist ending, not for kids.
- **Blender 4.5.9 is installed** (`blender` on PATH; the environment's setup script installs it into `/opt` with Mesa EGL). No GPU: Cycles on CPU is the practical engine (simple 540x960 frame at 32 spp ≈ 8 s); EEVEE runs on software GL but ≈ 60 s per 1080x1920 frame. Budget renders: around 720x1280, low samples + OpenImageDenoise, then upscale.
- Pipeline used so far (three.js; replace with Blender for realistic films if available): `film.html` (frame-deterministic `window.frame(t)`) + `render.js` (Playwright, 4 parallel workers → JPEG frames → ffmpeg) + `audio/mix.py` (numpy mix of voice, SFX, music).
- Credit CC BY models in the video description (see `CREDITS.md` next to each film).
