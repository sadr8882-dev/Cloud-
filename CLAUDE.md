# Project notes

## Video shorts (ghost-short/ and future shorts)
- Narrator voice preference: **ElevenLabs "Adam"** (voice_id `pNInz6obpgDQGcFmaJgB`), model `eleven_v3`, with emotion tags like `[softly]`, `[whispers]`, `[ominous, slow]`. Use it by default for every new short.
- ElevenLabs key is a network secret injected by the proxy for `api.elevenlabs.io` (header `xi-api-key`); send `xi-api-key: proxy-injected`. Free tier: premade voices only, 10k chars/month.
- Narration style the user liked: third person, intriguing, emotional, short lines with pauses.
- Format: vertical 1080x1920 rendered at 1440x2560, 30 fps, ~50 s, plot twist ending, not for kids, no on-screen captions. Pipeline: `ghost-short/scene.html` (Canvas2D, frame-deterministic) + `render.js` (Playwright → ffmpeg) + numpy-synth SFX/music.
