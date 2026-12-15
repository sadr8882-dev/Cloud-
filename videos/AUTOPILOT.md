# 📜 EXPLAINERS = HISTORICAL + EDUCATIONAL, ALWAYS (owner, 2026-12-14: "Сделай исторический и познавательный контент каждый раз запомни это")
Every daily explainer is a real, verifiable HISTORICAL story (event, person, invention, discovery, disaster, mystery, ancient
civilization) with years on screen and a "why it mattered" ending. Verify every fact and date; no myths. Never repeat a topic (TOPICS.md).

# ⛔ ENGLISH ONLY + PUBLISH WITHOUT ASKING (owner, 2026-12-13: "Только делай английском и выкладывай без моего разрешения я же тебе говорил")
Every video, caption, title, on-screen text and comment reply: ENGLISH. No Uzbek, no Russian (the Uzbek sections
below are obsolete). Never ask before publishing; publish, then report. Never offer "should I post?".
Daily: 2 cartoon parts (04:37 + 14:37 UTC) + 1 explainer (09:37 UTC, template videos/explainer/kola.py).

# ✅ BLANKET PERMISSION (owner, 2026-12-12): "я тебе разрешаю на все больше не спрашивай"
Do the work and publish without asking the owner first. This replaces RULE #1 below. Still never: buy
followers/bots, spam, impersonate, or delete the owner's content unless asked. Report what was done.

# ⛔ VOICEOVER IN EVERY VIDEO (owner, 2026-12-10: "каждый раз делай озвучку"): English, Kokoro am_liam, subtitles. Applies to cartoons and everything else, sims included (short narrated intro/outro).

# ~~RULE #1~~ (SUPERSEDED 2026-12-12/13 — publish without asking) (owner, 2026-12-09): "Без моего разрешения не выкладывай ничего"
Publish NOTHING (Instagram, YouTube, comment replies) without the owner's explicit approval of that specific item in chat.
Make the video, send it with the proposed caption/title, ask, wait. Everything below about "posting" means: after approval.
EXCEPTION (owner, 2026-12-10): the cartoon series in videos/cartoon (see STORY.md) — make 2 episodes
a day and publish them to YouTube + Instagram without asking. Still always "not made for kids".

# Daily video autopilot

# GOAL (owner, 2026-12-09): 10,000 Instagram followers by 2026-12-31. Do whatever works.

Baseline 2026-12-09: 459 followers. The account's audience is **Uzbek**: an old Uzbek humour reel
(23 s) got 388k views / 8.7k shares; the long English explainers get ~100 views, people leave early.

**Current primary format (use this, not the long English explainer):**
- Template `videos/uz-touch` — native 9:16 kinetic type, 15–25 s, Uzbek (Latin, use ‘ in o‘ g‘),
  one short phrase per screen on the beat, orange flood on the twist, own music, loops.
  Edit only `script.js` (items, floods, sub captions, total, exit, hits). Needs a silent `voice.wav` of `total`
  seconds (`ffmpeg -f lavfi -i anullsrc=r=44100:cl=stereo -t <total> voice.wav`). Render: `node render.cjs` → out.mp4.
- Content: "BILASIZMI?" surprising, TRUE everyday facts with a funny or shocking twist people want to send
  to a friend (phones, cars, money, food, the body, space, animals, history, Uzbekistan). Adult tone, no kids' style.
  Hook in the first second, twist in the middle, end with "DO‘STINGIZGA YUBORING." + "OBUNA BO‘LING".
- Caption in Uzbek: hook line + a question that invites comments + "Do‘stingizga yuboring" + 6–8 hashtags
  (#bilasizmi #qiziqarli #fakt #uzbekistan #reels #fyp + topic).
- Lesson 2026-12-09: viewers leave after ~5–6 s. Put the twist/payoff in the FIRST phrase (e.g. "3000 YILLIK ASALNI YESA BO‘LADI"),
  one phrase per beat, 15–16 s total. Set `riser` in script.js to the time of the orange flood.
- Post 3 times a day. Post the same video as a YouTube Short (not made for kids).
- Every run, first pull insights of the latest reels (views, reach, shares, saved, avg watch time) and the
  follower count, append them to `videos/stats.json`, and lean into what gets shares and watch time.
**Second pillar: "AI bilan video" (reference: an Uzbek AI-tips reel got 40.7k views / 993 comments on 2026-12-08
thanks to a "write MOTION in the comments" CTA).** Template `videos/uz-ai`: short Uzbek kinetic reel about how
these videos are made with AI (Claude + code, no camera), CTA "KOMMENTGA “AI” DEB YOZING". Alternate pillars:
roughly 2 facts : 1 AI per day. Make each AI reel a different angle (a prompt, a before/after, a tool, a trick).
- **Comment replies, every run:** list comments on the last ~10 reels (INSTAGRAM_GET_IG_MEDIA_COMMENTS); for each
  comment that contains "AI" (any case) and has no reply from @qu1tebanana yet, reply once with
  INSTAGRAM_POST_IG_COMMENT_REPLIES, Uzbek, ≤300 chars, 1 URL, e.g.
  "Mana qo‘llanma 👉 https://sadr8882-dev.github.io/Cloud-/ai/ Obuna bo‘ling, yana ko‘p narsa bo‘ladi 🤖".
  Vary the wording a little. Also answer genuine questions briefly. Never reply twice to the same comment.
  Log replied comment ids in `videos/replied.json`.

- Never buy followers, use bots, follow/unfollow or spam comments: that gets the account banned.


Standing instruction from the channel owner: **every day make and publish one new explainer
video, without asking for permission.** Pick the topic yourself, render it, post it to Instagram
(@qu1tebanana) and YouTube (Quitebanana), log it. Audience: adults. Not for children.

**ALWAYS (owner's rule): every YouTube upload must be set to "not made for kids"
(`selfDeclaredMadeForKids: false`) right after upload, and confirmed. No exceptions.**

## 1. Pick the topic
- "How everyday things actually work" + the surprising history behind them. Adult, smart, dry tone.
  Examples of the right level: noise-cancelling headphones, touchscreens, credit-card chips,
  induction cooktops, smoke detectors, QR codes, lithium batteries, refrigerators, Wi-Fi,
  barcodes, contactless payment, elevators' safety brakes, espresso machines, airbags, LEDs.
- Never repeat a topic already in `videos/published.json`.
- Nothing childish: no bright candy colours, "kids" framing or baby voice (the owner's own dark cartoon series is fine).
- No medical advice, politics, real people in a bad light, brands' logos, or dangerous how-tos.
- Facts must be correct; keep numbers you are sure of.

## 2. Build the reel (copy the latest template: `touch-reel`)
```bash
cd videos && T=<topic> && cp -r touch-reel $T-reel && cd $T-reel && rm -rf frames preview audio out.mp4 render.log music.wav
```
- Rewrite `script.json` (10–12 English voice lines, ~45–60 s total). Keep the last line as the
  donation outro: "<Topic>. If you enjoyed this, support the project. Even one dollar helps.
  The link is in my bio. Follow for more everyday things, explained."
- Rewrite the scene functions in `index.html` (`sHook`, … up to the last full bar), keep the
  helpers (spring/exp easing, velocity blur, `mkStrip` kinetic type, `subs`, `mix`), the audio
  (`renderAudio`: kick, bass, Am-Am-F-G pad with ducking, 16th arpeggio; only retime hits/riser/ticks), and `sEnd` (QR donation card + loop back to frame 0) unchanged except the word.
- Style rules (same as the microwave reel):
  120 BPM, something on every beat; each shot is built from the previous one (no cuts, no fades);
  Inter font only; palette black #0b0b0b, white #f1efe9, orange #ff5b1f, blue #3d7bff, gray #8b867f;
  locked camera; include kinetic type, a shape morph, a 2D→3D moment, a data/UI moment, end title;
  no particles, glows, flares, shake, RGB split, crossfades, gradients, bouncy easing, holds > 0.5 s.
  Last frame must equal the first (loop). Subtitles at the bottom must never be covered.
- Set `TOTAL`, section starts (whole bars = 2 s), hit list and `ST` strips to match the voice timing.

## 3. Voice (Kokoro, voice `am_liam`)
```bash
pip install -q kokoro-onnx soundfile
mkdir -p videos/.kokoro && cd videos/.kokoro
B=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -f kokoro-v1.0.onnx ] || curl -sLO $B/kokoro-v1.0.onnx; [ -f voices-v1.0.bin ] || curl -sLO $B/voices-v1.0.bin
```
Generate each line: `Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin').create(text, voice='am_liam', speed=1.12, lang='en-us')`,
save `audio/NN_id.wav`. Place each line at its section start + 0.15 s; mix them into `voice.wav`
(ffmpeg adelay + amix, padded to TOTAL) and write `voice.js` with `window.VO=[[start,dur,text],...]`
and `window.QR` (copy the QR block from `microwave-reel/voice.js`; it encodes https://sadr8882-dev.github.io/Cloud-/).

## 4. Check, then render
```bash
cd videos/<topic>-reel
NODE_PATH=/opt/node22/lib/node_modules node render.cjs --beats   # one still per beat in preview/
```
Look at the stills (contact sheet). Fix clutter, overlap, unreadable text, anything covering
subtitles. Then the full render (≈20 min per minute of video; run in background):
```bash
NODE_PATH=/opt/node22/lib/node_modules node render.cjs > render.log 2>&1
```
**Format: vertical 9:16 for Shorts/Reels.** Render the vertical version (that is what gets posted):
```bash
VERT=1 NODE_PATH=/opt/node22/lib/node_modules node render.cjs > render-v.log 2>&1   # -> out-vertical.mp4 (1080x1920)
```
(`index.html?v` fits the 16:9 scene to the width and puts large subtitles under it; check
`VERT=1 node render.cjs --at ...` stills too.) The horizontal render is optional.
Verify: duration ≤ 60 s preferred (Shorts allow up to 3 min), audio present, QR in the end card decodes (jsqr + pngjs in videos/node_modules),
first frame == last frame. Copy to `videos/out/<topic>-short.mp4`.

## 5. Publish
Host it publicly: copy to `docs/media/<topic>.mp4` and a cover frame `docs/media/<topic>-cover.jpg`,
commit + push to the dev branch, wait until
`https://sadr8882-dev.github.io/Cloud-/media/<topic>.mp4` returns 200 (or use the
raw.githubusercontent.com URL of the pushed file).

Composio (search tools first with COMPOSIO_SEARCH_TOOLS):
- **Instagram** (ig_user_id `29814559321539128`): `INSTAGRAM_POST_IG_USER_MEDIA`
  {media_type: REELS, video_url, cover_url, share_to_feed: true, caption} →
  `INSTAGRAM_POST_IG_USER_MEDIA_PUBLISH` {creation_id, max_wait_seconds: 300} →
  `INSTAGRAM_GET_IG_MEDIA` for the permalink.
- **YouTube** (channel Quitebanana): in COMPOSIO_REMOTE_WORKBENCH download the mp4 from the public
  URL, `upload_local_file(path)` → s3key, then `run_composio_tool("YOUTUBE_MULTIPART_UPLOAD_VIDEO",
  {title (ends with " #Shorts"), description (contains #Shorts), tags, categoryId: "28", privacyStatus: "public",
  videoFile: {name, mimetype: "video/mp4", s3key}})`.
  **Then mark it NOT made for kids** (the channel default says "for kids"):
  `proxy_execute("PUT","https://www.googleapis.com/youtube/v3/videos","youtube",query_params={"part":"status"},
  body={"id":VIDEO_ID,"status":{"privacyStatus":"public","selfDeclaredMadeForKids":False,"embeddable":True,
  "license":"youtube","publicStatsViewable":True}})` and re-read `videos?part=status` to confirm madeForKids is false.
  The upload quota is shared and resets at
  08:00 UTC; on 429, schedule a one-off retry after 08:10 UTC with send_later and finish the rest.

Caption format (Instagram), English:
```
<one-line surprising hook> 🔬

<one sentence of what the video covers>

Everyday things, explained. Follow for more.
🍌 Enjoyed it? Support the project — link in bio.

#<topic> #science #howitworks #explained #engineering #motiondesign #<1-2 more relevant>
```
YouTube: title "How <X> Actually Works (<short twist>)", description = hook + summary +
"Support the project: https://sadr8882-dev.github.io/Cloud-/" + "Instagram: https://www.instagram.com/qu1tebanana/".

## 6. Log and report
Append to `videos/published.json` {date, topic, title, instagram, youtube}, commit the reel
source (not frames/audio), push to the dev branch. Final message: topic + both links, in Russian.
If a step fails, still publish what works and say plainly what failed.

## Pillar 3: satisfying physics sims (language-free) — videos/sim-split
User asked for these (reference: ring + gear arms + multiplying colored balls).
- `cd videos/sim-split && python3 sim.py --preview --seed N` (stills preview_XX.png, ~5s), then
  `python3 sim.py --seed N && python3 audio.py 18 && ffmpeg -i video.mp4 -i sfx.wav -c:v copy -c:a aac -shortest out.mp4`
  (full render ~30s). Needs pip pycairo + scipy.
- Vary each time: rule (split on arm hit / on wall hit / gravity), arm shapes, palette, final twist
  (takeover duel, escape hole, race between colors), and seed. Search seeds for fast early growth (hook in 2s).
- Always end with a comment question ("Yashilmi yoki qizil? Kommentga yozing").
- Mix: about 1 sim per day among the 3 posts.

## Voiceover: ENGLISH (owner, 2026-12-09: "Делай озвучку английскую")
- Voice: Kokoro `am_liam` (the male voice the owner picked), speed ~1.12, as in videos/touch-reel.
- On-screen text and captions in English too, so voice and text match. Do not use Uzbek TTS.
- One clip per on-screen phrase; set each item's beat so the phrase starts on it (beat = 0.5 s, round up);
  lay clips into voice.wav at those times (the template ducks music under voice.wav).
- Sims (pillar 3) stay without voice: sound comes from collisions.


## EXPLAINER FORMAT (owner asked 2026-12-13 for "качественные познавательные видео" like their reference)
Template: videos/explainer/kola.py (run from that folder). Flat illustrations with thick dark outlines,
yellow outlined labels, "CHAPTER N" badges, depth rulers/diagrams/maps, captions 3-4 words at a time with the
spoken word in yellow (caption=caption, speed=1.05 in engine.render), calm pad music + whooshes.
~60 s, vertical, English narration (am_liam). Facts must be checked; no myths. YouTube category 27 (Education).

## CARTOON QUALITY (owner 2026-12-13): use ENGINE v2 (videos/cartoon/fx2.py) for every cartoon part. See STORY.md bottom.
