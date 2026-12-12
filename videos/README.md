# Explainer reels

Vertical 1080×1920 videos, drawn with code and recorded frame by frame.

| Video | Style | File |
|---|---|---|
| How does a microwave heat food? | Limited Animation (Canvas 2D, 12 fps, line boil) | `out/microwave-limited-animation.mp4` |
| Where did QR codes come from? | HD Pixel Sprite 3D (three.js voxels) | `out/qr-code-hd-pixel-3d.mp4` |

The QR code in the second video is real and opens https://sadr8882-dev.github.io/Cloud-/.

## Make one
1. Write `<dir>/script.json` (lines of narration).
2. Voice: `python tts.py <dir>` (Kokoro, local and free) → `voice.wav` + `timeline.json`.
3. Animation: `<dir>/index.html` exposing `setup(timeline)` and `renderFrame(t)` on a 1080×1920 `#stage`.
   For the QR video bundle first: `npx esbuild qr/main.js --bundle --format=iife --outfile=qr/bundle.js`.
4. Render: `node render.cjs <dir> 30 3` → `<dir>/out.mp4`. Preview stills: `node render.cjs <dir> 30 1 --preview 2,10,20`.
