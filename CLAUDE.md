# Project notes for Claude

## Voice-over

- Default voice for every voice-over: **Kelados `am_adam` (Adam, American male)**.
  Use it unless the user asks for a different voice.
- Kelados runs locally (Kokoro-82M): `npm install kelados`, then
  `createKelados()` / `tts.speak(text, { voice: "am_adam" })`, or
  `npx kelados speak "text" -v am_adam -o out.wav`.
- Kelados voices are English only.
- Do not set `KELADOS_API_KEY` for synthesis: the SDK sends it as `x-api-key`,
  while the saved key is injected as `Authorization` for `kelados.vercel.app`,
  so the sync fails with 401. Synthesis does not need the key.
