"""Render a vertical story Short (1080x1920, 30 fps) from generated assets.

Work dir layout (made by the generation step):
  story.json             {"title", "scenes": [{"img": prompt, "lines": [sentence, ...]}]}
  img_<scene>.png        1:1 scene picture
  v_<scene>_<line>.mp3   narration for each sentence

Usage (each step is short, so it also fits a weak sandbox with a 60 s call limit):
  python render.py prep  <dir>              -> timeline.json + mix.raw (voice + ambient score)
  python render.py chunk <dir> <from> <to>  -> seg_<from>.mp4 (video frames only)
  python render.py mux   <dir>              -> final.mp4
  python render.py all   <dir>              -> everything in one go
"""
import json, math, os, shutil, subprocess, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def ffmpeg_exe():
    if os.environ.get("FFMPEG"):
        return os.environ["FFMPEG"]
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return shutil.which("ffmpeg")


FF = ffmpeg_exe()
FPS, OW, OH, SR = 30, 1080, 1920, 44100
FONT = next(p for p in [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
] if os.path.exists(p))
CAP_Y = 1180      # top of the caption band
XF = 0.35         # crossfade between scenes, seconds


def decode(path):
    out = subprocess.run([FF, "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(out, np.int16).astype(np.float32) / 32768


# ---------------------------------------------------------------- prep
def prep(W):
    story = json.load(open(f"{W}/story.json"))
    t, lines, scenes, clips = 0.2, [], [], []
    for i, s in enumerate(story["scenes"]):
        st = t
        for j, text in enumerate(s["lines"]):
            a = decode(f"{W}/v_{i}_{j}.mp3")
            idx = np.where(np.abs(a) > 0.01)[0]
            if len(idx):
                a = a[max(0, idx[0] - 400): idx[-1] + 2000]
            clips.append((t, a))
            lines.append(dict(t=t, d=len(a) / SR, text=text))
            t += len(a) / SR + 0.18
        t += 0.25
        scenes.append(dict(st=st, en=t))
    dur = t + 0.8
    scenes[-1]["en"] = dur

    n = int(dur * SR)
    voice = np.zeros(n + SR, np.float32)
    for t0, a in clips:
        s0 = int(t0 * SR)
        voice[s0:s0 + len(a)] += a
    tt = np.arange(len(voice)) / SR

    # original ambient score: slow minor pads + a soft low heartbeat
    chords = [[55, 110, 130.8, 164.8], [43.65, 87.3, 130.8, 174.6],
              [49, 98, 146.8, 196], [41.2, 82.4, 123.5, 164.8]]
    music, seg = np.zeros_like(voice), 8.0
    for k in range(int(dur / seg) + 2):
        s0 = int(k * seg * SR)
        if s0 >= len(music):
            break
        sl = slice(s0, min(len(music), int((k + 1) * seg * SR) + SR))
        x = tt[sl] - k * seg
        env = np.clip(x / 1.5, 0, 1) * np.clip((seg + 1 - x) / 1.5, 0, 1)
        music[sl] += env * sum(np.sin(2 * np.pi * f * tt[sl]) * (0.5 if f < 60 else 0.25)
                               for f in chords[k % 4])
    music *= 0.75 + 0.25 * np.sin(2 * np.pi * 0.25 * tt)
    beat = np.zeros_like(voice)
    for b in np.arange(1.0, dur, 1.1):
        s0, m = int(b * SR), int(0.25 * SR)
        x = np.arange(m) / SR
        if s0 + m < len(beat):
            beat[s0:s0 + m] += np.sin(2 * np.pi * 50 * x) * np.exp(-x * 18)
    music = music * 0.05 + beat * 0.12
    level = np.convolve(np.abs(voice), np.ones(4410) / 4410, mode="same")
    duck = 1 - 0.5 * np.clip(level * 20, 0, 1)
    fade = np.clip(tt / 1.0, 0, 1) * np.clip((dur - tt) / 1.2, 0, 1)
    mix = (voice + music * duck) * fade
    mix = mix / max(1e-6, np.abs(mix).max()) * 0.89
    (mix[:n] * 32767).astype(np.int16).tofile(f"{W}/mix.raw")

    # captions: chunks of <= 3 words, timed by length inside each sentence
    caps = []
    for L in lines:
        chunks, cur = [], []
        for w in L["text"].split():
            cur.append(w)
            if len(cur) >= 3 or w[-1] in ".,?!":
                chunks.append(" ".join(cur))
                cur = []
        if cur:
            chunks.append(" ".join(cur))
        tot, x = sum(len(c) + 3 for c in chunks), L["t"]
        for c in chunks:
            dd = L["d"] * (len(c) + 3) / tot
            caps.append([x, x + dd, c.upper()])
            x += dd
    tl = dict(dur=dur, frames=int(dur * FPS), scenes=scenes, caps=caps)
    json.dump(tl, open(f"{W}/timeline.json", "w"), indent=1)
    print(f"duration {dur:.2f}s, {tl['frames']} frames")
    return tl


# ---------------------------------------------------------------- frames
def ease(x):
    return x * x * (3 - 2 * x)


class Renderer:
    def __init__(self, W):
        self.W = W
        self.tl = json.load(open(f"{W}/timeline.json"))
        self.scenes = self.tl["scenes"]
        self.imgs = {}
        self.capcache = {}
        vig = Image.new("L", (OW, OH), 0)
        d = ImageDraw.Draw(vig)
        for k in range(40):
            d.rectangle([k * 6, k * 9, OW - k * 6, OH - k * 9], outline=int(255 * (1 - k / 40) ** 2 * 0.55))
        self.vig = vig.filter(ImageFilter.GaussianBlur(40))
        self.black = Image.new("RGB", (OW, OH), (0, 0, 0))

    def img(self, i):
        if i not in self.imgs:
            self.imgs = {k: v for k, v in self.imgs.items() if abs(k - i) <= 1}
            self.imgs[i] = Image.open(f"{self.W}/img_{i}.png").convert("RGB").resize((1024, 1024))
        return self.imgs[i]

    def scene_frame(self, i, t):
        s = self.scenes[i]
        p = min(max((t - s["st"]) / max(0.1, s["en"] - s["st"]), 0), 1)
        im = self.img(i)
        S = im.width
        z = 1.0 + 0.08 * p if i % 2 == 0 else 1.08 - 0.08 * p   # slow push-in / pull-out
        ch = S / z
        cw = ch * OW / OH
        dirn = 1 if i % 2 == 0 else -1                           # alternate pan direction
        cx = S / 2 + dirn * (ease(p) - 0.5) * (S - cw) * 0.4
        box = (cx - cw / 2, S / 2 - ch / 2, cx + cw / 2, S / 2 + ch / 2)
        return im.resize((OW, OH), Image.BICUBIC, box=box)

    def caption(self, text, pop):
        key = (text, pop)
        if key in self.capcache:
            return self.capcache[key]
        size = int(86 * pop)
        f = ImageFont.truetype(FONT, size)
        im = Image.new("RGBA", (OW, 320), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        rows = [text]
        if d.textlength(text, font=f) > OW - 120 and " " in text:
            ws = text.split()
            h = min(range(1, len(ws)), key=lambda k: max(d.textlength(" ".join(ws[:k]), font=f),
                                                         d.textlength(" ".join(ws[k:]), font=f)))
            rows = [" ".join(ws[:h]), " ".join(ws[h:])]
        y = 160 - len(rows) * size * 0.6
        for r in rows:
            w = d.textlength(r, font=f)
            d.text(((OW - w) / 2, y), r, font=f, fill=(255, 255, 255), stroke_width=9, stroke_fill=(0, 0, 0))
            y += size * 1.15
        self.capcache = {key: im} | dict(list(self.capcache.items())[-4:])
        return im

    def frame(self, n):
        t = n / FPS
        sc = self.scenes
        i = max([k for k, s in enumerate(sc) if s["st"] <= t] or [0])
        fr = self.scene_frame(i, t)
        if i + 1 < len(sc) and t > sc[i]["en"] - XF:
            a = (t - (sc[i]["en"] - XF)) / XF
            fr = Image.blend(fr, self.scene_frame(i + 1, t), min(1, a))
        fr = Image.composite(self.black, fr, self.vig)
        if t < 0.15:
            fr = Image.blend(fr, self.black, 1 - t / 0.15)
        for a, b, c in self.tl["caps"]:
            if a <= t < b:
                cap = self.caption(c, 1.12 if t - a < 0.07 else 1.0)
                fr.paste(cap, (0, CAP_Y), cap)
                break
        return fr


def chunk(W, a, b, preset="faster"):
    R = Renderer(W)
    b = min(b, R.tl["frames"])
    p = subprocess.Popen([FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", preset, "-crf", "19",
                          "-pix_fmt", "yuv420p", "-g", "60", f"{W}/seg_{a:05d}.mp4"], stdin=subprocess.PIPE)
    for n in range(a, b):
        p.stdin.write(R.frame(n).tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg failed")
    print(f"frames {a}-{b} done")


def mux(W):
    segs = sorted(f for f in os.listdir(W) if f.startswith("seg_") and f.endswith(".mp4"))
    with open(f"{W}/segs.txt", "w") as fh:
        fh.writelines(f"file '{s}'\n" for s in segs)
    subprocess.run([FF, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{W}/segs.txt",
                    "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", f"{W}/mix.raw",
                    "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", f"{W}/final.mp4"], check=True)
    print("final.mp4 written")


if __name__ == "__main__":
    cmd, W = sys.argv[1], sys.argv[2]
    if cmd == "prep":
        prep(W)
    elif cmd == "chunk":
        chunk(W, int(sys.argv[3]), int(sys.argv[4]))
    elif cmd == "mux":
        mux(W)
    elif cmd == "all":
        tl = prep(W)
        for f in os.listdir(W):
            if f.startswith("seg_"):
                os.remove(os.path.join(W, f))
        chunk(W, 0, tl["frames"], preset="medium")
        mux(W)
