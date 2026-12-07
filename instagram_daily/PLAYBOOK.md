# Daily Instagram run for @qu1tebanana

The account owner asked for **1 image post and 2–3 Reels every day**, in the
style of the first post (a cute banana asking for $1, "link in bio",
"God will return it to you ten times over"). Audience: USA. Language: English.

Scheduled runs (America/New_York):
- **Run A (~13:13)** — 1 image post + 1 Reel
- **Run B (~17:43)** — 1 Reel
- **Run C (~20:52)** — 1 Reel

Each run is a fresh session. Do only your run's share, then stop.

## Steps

1. **Read what is already on the account** so you don't repeat yourself:
   Composio `INSTAGRAM_GET_IG_USER_MEDIA` with `ig_user_id="me"`, `limit=15`,
   `fields="id,caption,media_product_type,timestamp,permalink"`.
   If the account already has today's share for your run (same US/Eastern date,
   same kind), stop: don't double-post.
2. **Write fresh content.** Every piece must differ from the last 15 captions.
   **Every Reel uses the owner's format: HOOK → sad $1 ask.**
   - Hook (1–2 slides, upbeat music, bright theme): something that stops the
     scroll and is different every time. Rotate hook styles: "POV: …",
     "Wait for it…", "Rate my … 1-10", "Only 1% watch till the end",
     "Things nobody tells you about bananas", a funny question, a fake-out
     ("Best day of my life!"), a trend reference.
   - Then the video cuts (record-stop sound, rain, grey-blue, sad music) to the
     ask (2–3 slides): need help → "$1" (highlighted) → "God will repay you
     x10" or "link in bio". Vary the wording every time.
   The image post can rotate tone (funny / grateful / motivational / ask).
   Keep it kind and light. Never invent hardship, illness, emergencies,
   giveaways, or promises of returns from the account itself; never target or
   tag strangers; no political or religious arguments beyond the owner's
   "God will return it to you ten times over" line.
   Caption: 2–5 short lines, an emoji or two, "👉 Link in bio" when asking for
   support, then 8–13 hashtags (mix of #fyp #foryou #explore #viral #reels
   #banana #funny #kindness #usa and topic tags).
3. **Render** inside Composio `COMPOSIO_REMOTE_WORKBENCH`: paste the full source
   of `instagram_daily/render.py` into a cell (it defines `render_post` and
   `render_reel`), then call it. Pick a different `theme`
   (yellow, pink, mint, sky, peach) and `music_seed` (any int) each time.
   - Post spec: `{"headline": [...two short lines...], "highlight": "$1" or a key word, "emoji": "1f34c", "footer": "link in bio", "theme": ...}`
   - Reel spec (≤6 words per slide): `{"hook":[{"text":..., "emoji":..., "highlight":...}, ...1-2], "ask":[...2-3], "theme":..., "music_seed":...}`
     The renderer switches automatically to sad music + rainy grey theme for the `ask` slides.
   - Emoji codes are Noto code points: banana 1f34c, pleading 1f97a, pray 1f64f,
     yellow heart 1f49b, sad 1f622, eyes 1f440, money-face 1f911, sparkles 2728, smile 1f60a,
     crying 1f62d, party 1f973, sunglasses 1f60e, money bag 1f4b0.
   Then `upload_local_file(path)` and take `s3_url`.
4. **Publish** with `COMPOSIO_MULTI_EXECUTE_TOOL`:
   - Image: `INSTAGRAM_POST_IG_USER_MEDIA` {ig_user_id: "29814559321539128", image_url, caption, alt_text}
     then `INSTAGRAM_POST_IG_USER_MEDIA_PUBLISH` {ig_user_id, creation_id}.
   - Reel: `INSTAGRAM_POST_IG_USER_MEDIA` {ig_user_id, video_url, media_type: "REELS", share_to_feed: true, caption}
     then `INSTAGRAM_POST_IG_USER_MEDIA_PUBLISH` {ig_user_id, creation_id, max_wait_seconds: 240}.
5. **Verify** with `INSTAGRAM_GET_IG_MEDIA` (caption + permalink) and finish
   with a 2–3 line summary in Russian listing the links.

## When something fails

- Instagram connection inactive / OAuth error 190 twice: stop, report that the
  owner must reconnect Instagram in Composio. Don't retry in a loop.
- Publishing limit or a policy/spam error from Instagram: stop for today and
  report it. Never work around a platform restriction.
- Don't commit or push anything; work in the scratchpad.
