# Daily story Short: playbook

Every day: one original English story Short goes to the YouTube channel (Composio `youtube` connection).
It is public, **not made for kids** and 40-60 s long, with English captions burned in.
First episode: https://youtube.com/shorts/wH5wMz0tucw ("My Reflection Started Blinking Late").

All Composio calls use the Composio MCP tools. The Composio workbench is weak: 1 CPU, 1 GB RAM, and each MCP call must finish in under 60 s.
So never start background jobs there. Run each step as one short synchronous call.

## 1. Pick today's story (no repeats)
- List the channel's recent uploads (search Composio tools for "list my YouTube channel videos") so the new story does not repeat an earlier title or premise.
- Write an ORIGINAL story: horror, sci-fi, fantasy, mystery or a twist tale. Never retell or use existing books, films, games or their characters.
- Audience: teens and adults. It may be eerie, but nothing graphic and no gore.
- Length: 140-170 words, 13-17 short sentences, 7-8 scenes. The first sentence is the hook (absurd or creepy in one line); the last line is a twist.
- Main character: describe them once (age, hair, clothes) and repeat that description in every image prompt so they look the same in each scene.

## 2. Generate assets (workbench, `run_composio_tool`, ~$0.35 per video)
Save the files in `/home/user/w` on the workbench. Clear that folder first.
- `story.json`: `{"title": ..., "scenes": [{"img": "<scene prompt>", "lines": ["sentence", ...]}, ...]}`
- Narration: `ELEVENLABS_TEXT_TO_SPEECH` once per sentence.
  - `voice_id` `JBFqnCBsd6RMkjVDRZzb`
  - `voice_settings` `{"stability":0.55,"similarity_boost":0.8,"style":0.15}`
  - Download `data.file.s3url` to `v_<scene>_<line>.mp3`.
- Pictures: `GEMINI_GENERATE_IMAGE` with `aspect_ratio` "1:1" (the only ratio the instant account allows).
  - Prompt = style prefix + character description + scene.
  - Download `data.image.s3url` to `img_<scene>.png`.
  - Style prefix: "Cinematic dark digital painting, moody teal and amber lighting, film grain, highly detailed, eerie atmosphere, no text, no letters, no watermark." Change the palette to suit the story.
- Run them in parallel with a ThreadPoolExecutor (6 workers). Retry any item that fails.
- Make a 4x2 contact sheet of the pictures, `upload_local_file` it, and look at it. Regenerate any picture that is off-model, contains text, or is unclear.

## 3. Render (workbench, `shorts/render.py` from this repo)
- Write `render.py` to `/home/user/render.py` on the workbench by sending its exact text. Compare the md5 with the repo copy.
- `pip install -q imageio-ffmpeg` if `import imageio_ffmpeg` fails (the sandbox may have been reset).
- `python3 /home/user/render.py prep /home/user/w`: prints the frame count.
- `python3 /home/user/render.py chunk /home/user/w <a> <a+360>`: run this for a = 0, 360, 720, ... in separate calls. Each call takes about 40 s.
- `python3 /home/user/render.py mux /home/user/w` writes `final.mp4`. Check its duration and that it has 1080x1920 video and an audio stream.
- Optional QA: extract 4-6 frames into a tile, upload it, look at it.

## 4. Upload
- `upload_local_file('/home/user/w/final.mp4')` gives the s3key.
- Call `YOUTUBE_MULTIPART_UPLOAD_VIDEO` with:
  - `title`: "<Title> <one emoji> #shorts"
  - `description`: hook line + "A short original story. Follow for a new story every day." + hashtags
  - `categoryId` "24", `privacyStatus` "public", 8-10 tags
  - `videoFile` `{name, mimetype: "video/mp4", s3key}`
- Mark it not made for kids in the workbench:
  `proxy_execute('PUT','https://www.googleapis.com/youtube/v3/videos','youtube',query_params={'part':'status'},body={'id':VID,'status':{'privacyStatus':'public','selfDeclaredMadeForKids':False,'embeddable':True,'license':'youtube','publicStatsViewable':True}})`
  Confirm the response shows `selfDeclaredMadeForKids: false`.

## 5. Report
End with the video link, the title, and what the run cost (the sum of `instant_charge` amounts).
If any step failed and could not be fixed, say what failed. Never upload a broken video.
