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
CAP_Y_LOW = 1290  # used inside timeline["cap_low"] spans (e.g. a letter close-up whose text sits behind the band)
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
            text = text["text"] if isinstance(text, dict) else text   # {"voice": ..., "text": ...} lines
            a = decode(f"{W}/v_{i}_{j}.mp3")
            idx = np.where(np.abs(a) > 0.01)[0]
            if len(idx):
                a = a[max(0, idx[0] - 400): idx[-1] + 2000]
            clips.append((t, a))
            lines.append(dict(t=t, d=len(a) / SR, text=text, scene=i))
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

    if story.get("music") == "playful":
        music = playful_score(tt, dur)
    else:
        music = dark_score(tt, dur)
    sfx = np.zeros_like(voice)
    sfx_list = story.get("sfx") or (json.load(open(f"{W}/sfx.json")) if os.path.exists(f"{W}/sfx.json") else [])
    amb_mute, beds = [], []
    if isinstance(sfx_list, dict):           # {"events": [[t, kind], ...], "amb_mute": [[t0, t1], ...], "beds": [...]}
        amb_mute, beds, sfx_list = sfx_list.get("amb_mute", []), sfx_list.get("beds", []), sfx_list["events"]
    rec = np.zeros_like(voice)               # recorded (CC0) sound effects, already at their final gain
    for ev in sfx_list:
        t0, kind = ev[0], ev[1]
        if kind == "file":                   # [t, "file", gain, path, start, dur, rate, lowpass_hz]
            a = file_clip(*ev[3:]) * ev[2]
            s0 = int(t0 * SR)
            if 0 <= s0 < len(rec):
                m = min(len(a), len(rec) - s0)
                rec[s0:s0 + m] += a[:m]
            continue
        a = SFX[kind]() * (ev[2] if len(ev) > 2 else 1.0)
        s0 = int(t0 * SR)
        if 0 <= s0 < len(sfx):
            m = min(len(a), len(sfx) - s0)
            sfx[s0:s0 + m] += a[:m]
    level = np.convolve(np.abs(voice), np.ones(4410) / 4410, mode="same")
    duck = 1 - 0.5 * np.clip(level * 20, 0, 1)
    fade = np.clip(tt / 1.0, 0, 1) * np.clip((dur - tt) / 1.2, 0, 1)
    amb = np.zeros_like(voice)
    if story.get("ambience") == "sea":
        amb = sea_bed(tt)
        for a0, a1 in amb_mute:            # e.g. underwater shots: the surf drops away
            amb *= 1 - np.clip((tt - a0) / 0.25, 0, 1) * np.clip((a1 - tt) / 0.25, 0, 1)
    bed = np.zeros_like(voice)
    for b in beds:                           # [path, t0, t1, gain, start, lowpass_hz, fade]
        path, b0, b1, g = b[:4]
        st_, lp, fd = (b[4] if len(b) > 4 else 0.0), (b[5] if len(b) > 5 else 0), (b[6] if len(b) > 6 else 0.6)
        a = file_clip(path, st_, b1 - b0 + 0.1, 1.0, lp)
        s0 = int(b0 * SR)
        m = min(len(a), len(bed) - s0)
        x = np.arange(m) / SR
        env = np.clip(x / fd, 0, 1) * np.clip((b1 - b0 - x) / fd, 0, 1)
        bed[s0:s0 + m] += a[:m] * env * g
    duck2 = 1 - 0.35 * np.clip(level * 20, 0, 1)
    mix = (voice + music * duck + sfx * 0.22 + amb * duck * 0.10 + rec + bed * duck2) * fade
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
    tl = dict(dur=dur, frames=int(dur * FPS), scenes=scenes, caps=caps, lines=lines)
    for k in ("cap_low", "cap_y"):                 # caption placement overrides from story.json
        if k in story:
            tl[k] = story[k]
    json.dump(tl, open(f"{W}/timeline.json", "w"), indent=1)
    print(f"duration {dur:.2f}s, {tl['frames']} frames")
    return tl


# ---------------------------------------------------------------- score & sound effects (all synthesized)
def dark_score(tt, dur):
    """Slow minor pads + a soft low heartbeat (horror / mystery)."""
    chords = [[55, 110, 130.8, 164.8], [43.65, 87.3, 130.8, 174.6],
              [49, 98, 146.8, 196], [41.2, 82.4, 123.5, 164.8]]
    music, seg = np.zeros_like(tt), 8.0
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
    beat = np.zeros_like(tt)
    for b in np.arange(1.0, dur, 1.1):
        s0, m = int(b * SR), int(0.25 * SR)
        x = np.arange(m) / SR
        if s0 + m < len(beat):
            beat[s0:s0 + m] += np.sin(2 * np.pi * 50 * x) * np.exp(-x * 18)
    return music * 0.05 + beat * 0.12


def _note(f, d, kind="pluck"):
    x = np.arange(int(d * SR)) / SR
    if kind == "pluck":
        w = np.sin(2 * np.pi * f * x) + 0.35 * np.sin(4 * np.pi * f * x) + 0.15 * np.sin(6 * np.pi * f * x)
        return w * np.exp(-x * 6) * np.clip(x / 0.005, 0, 1)
    if kind == "bass":
        return (np.sin(2 * np.pi * f * x) + 0.2 * np.sin(4 * np.pi * f * x)) * np.exp(-x * 3) * np.clip(x / 0.01, 0, 1)
    return np.sin(2 * np.pi * f * x) * np.exp(-x * 30)


def playful_score(tt, dur):
    """Bouncy major-key pluck arpeggios, walking bass and a light kick/shaker (comedy)."""
    bpm = 112
    beat = 60 / bpm
    out = np.zeros_like(tt)
    prog = [(261.6, [0, 4, 7, 12]), (196.0, [0, 4, 7, 11]), (220.0, [0, 3, 7, 12]), (174.6, [0, 4, 7, 9])]
    rng = np.random.default_rng(3)
    n_beats = int(dur / beat) + 1
    for b in range(n_beats):
        root, iv = prog[(b // 4) % 4]
        t0 = b * beat
        def put(a, t):
            s0 = int(t * SR)
            if s0 < len(out):
                m = min(len(a), len(out) - s0)
                out[s0:s0 + m] += a[:m]
        put(_note(root / 2, beat * 0.9, "bass") * 0.5, t0)
        for k in range(2):                                    # eighth-note arpeggio
            f = root * 2 ** (iv[(b * 2 + k) % 4] / 12)
            put(_note(f * 2, beat * 0.6) * 0.18, t0 + k * beat / 2)
        x = np.arange(int(0.18 * SR)) / SR
        if b % 2 == 0:
            put(np.sin(2 * np.pi * (110 * np.exp(-x * 25) + 45) * x) * np.exp(-x * 20) * 0.5, t0)
        put(rng.normal(0, 1, len(x)) * np.exp(-x * 60) * 0.05, t0 + beat / 2)
    return out * 0.13


_FCACHE = {}


def file_clip(path, start=0.0, dur=None, rate=1.0, lowpass=0):
    """A slice of a recorded sound: optional resample (pitch/speed) and low-pass (muffled, behind a door)."""
    key = (path, rate, lowpass)
    if key not in _FCACHE:
        af = []
        if rate != 1.0:
            af.append(f"asetrate={int(SR * rate)},aresample={SR}")
        if lowpass:
            af += [f"lowpass=f={lowpass}", f"lowpass=f={lowpass}"]
        cmd = [FF, "-v", "error", "-i", path] + (["-af", ",".join(af)] if af else []) + ["-f", "s16le", "-ac", "1", "-ar", str(SR), "-"]
        _FCACHE[key] = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.int16).astype(np.float32) / 32768
    a = _FCACHE[key]
    s0 = int(start / rate * SR)
    a = a[s0: s0 + int(dur * SR)] if dur else a[s0:]
    if len(a) > 400:                          # no clicks at the cut points
        r = min(len(a) // 4, int(0.012 * SR))
        a = a.copy()
        a[:r] *= np.linspace(0, 1, r)
        a[-r:] *= np.linspace(1, 0, r)
    return a


def _sfx_bell():
    x = np.arange(int(2.5 * SR)) / SR
    return sum(a * np.sin(2 * np.pi * f * x) * np.exp(-x * d) for f, a, d in
               [(392, 1, 1.3), (784, 0.5, 2), (1010, 0.35, 3), (1490, 0.2, 4), (196, 0.4, 1.0)]) * 0.5


def _sfx_whoosh():
    n = int(1.4 * SR)
    x = np.arange(n) / SR
    noise = np.random.default_rng(1).normal(0, 1, n)
    k = np.exp(-np.linspace(0, 1, 400) ** 2 * 8)
    sm = np.convolve(noise, k / k.sum(), mode="same")
    return sm * np.sin(np.pi * x / x[-1]) ** 2 * 6 + np.sin(2 * np.pi * (300 + 500 * x) * x) * 0.08 * np.sin(np.pi * x / x[-1])


def _sfx_thud():
    x = np.arange(int(0.9 * SR)) / SR
    noise = np.random.default_rng(2).normal(0, 1, len(x))
    return (np.sin(2 * np.pi * (70 * np.exp(-x * 6) + 35) * x) * np.exp(-x * 5) * 1.2
            + noise * np.exp(-x * 25) * 0.35)


def _sfx_boing():
    x = np.arange(int(0.6 * SR)) / SR
    f = 180 + 260 * np.exp(-x * 4) * (1 + 0.25 * np.sin(2 * np.pi * 14 * x))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 4.5) * 0.6


def _sfx_rumble():
    n = int(4.0 * SR)
    x = np.arange(n) / SR
    noise = np.random.default_rng(4).normal(0, 1, n)
    k = np.ones(900) / 900
    lo = np.convolve(noise, k, mode="same") * 18
    return (lo + np.sin(2 * np.pi * 38 * x) * 0.4) * np.clip(x / 1.0, 0, 1) * np.clip((4.0 - x) / 0.8, 0, 1) * 0.7


def sea_bed(tt):
    """Night surf: low-passed noise in slow, irregular swells, plus a soft wash."""
    n = len(tt)
    rng = np.random.default_rng(7)
    w = rng.normal(0, 1, n)
    k = np.exp(-np.linspace(-3, 3, 301) ** 2)
    lo = np.convolve(w, k / k.sum(), mode="same")
    hi = w - lo
    sw = 0.55 + 0.45 * np.sin(2 * np.pi * tt / 7.3) * np.sin(2 * np.pi * tt / 11.9 + 1) + 0.15 * np.sin(2 * np.pi * tt / 3.1)
    sw = np.clip(sw, 0.1, 1.2)
    out = lo * 9 * sw + hi * 0.06 * sw ** 3
    return out / max(1e-6, np.abs(out).max())


def _sfx_bigbell():
    """A heavy cast bell: inharmonic partials (hum, prime, minor tierce, quint, nominal) with slow beating."""
    x = np.arange(int(5.5 * SR)) / SR
    f0 = 196.0
    parts = [(0.5, 0.9, 0.35), (1.0, 1.0, 0.6), (1.2, 0.55, 0.9), (1.5, 0.35, 1.2), (2.0, 0.5, 1.4), (2.51, 0.22, 2.2), (3.0, 0.15, 2.8)]
    out = sum(a * np.sin(2 * np.pi * f0 * r * x + 0.4 * np.sin(2 * np.pi * 1.3 * x * r)) * np.exp(-x * d) for r, a, d in parts)
    strike = np.random.default_rng(5).normal(0, 1, len(x)) * np.exp(-x * 90) * 0.4
    return (out + strike) * np.clip(x / 0.004, 0, 1) * 0.55


def _sfx_boom():
    x = np.arange(int(3.0 * SR)) / SR
    noise = np.random.default_rng(6).normal(0, 1, len(x))
    lo = np.convolve(noise, np.ones(600) / 600, mode="same") * 14
    return (np.sin(2 * np.pi * (48 * np.exp(-x * 1.5) + 26) * x) * 1.3 + lo) * np.exp(-x * 1.4) * np.clip(x / 0.01, 0, 1) * 0.8


def _sfx_drip():
    x = np.arange(int(0.25 * SR)) / SR
    f = 900 + 1400 * np.clip(x / 0.03, 0, 1)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 40) * 0.45


def _sfx_under():
    """Underwater: muffled pressure + slow bubbles."""
    n = int(3.0 * SR)
    x = np.arange(n) / SR
    rng = np.random.default_rng(8)
    lo = np.convolve(rng.normal(0, 1, n), np.ones(1500) / 1500, mode="same") * 30
    b = np.zeros(n)
    for t0 in rng.uniform(0.1, 2.7, 14):
        s0 = int(t0 * SR); m = int(0.08 * SR)
        xx = np.arange(m) / SR
        b[s0:s0 + m] += np.sin(2 * np.pi * np.cumsum(500 + 3000 * xx) / SR) * np.exp(-xx * 50) * 0.25
    return (lo + b) * np.clip(x / 0.2, 0, 1) * np.clip((3.0 - x) / 0.4, 0, 1)


SFX = dict(bigbell=_sfx_bigbell, boom=_sfx_boom, drip=_sfx_drip, under=_sfx_under, bell=_sfx_bell, whoosh=_sfx_whoosh, thud=_sfx_thud, boing=_sfx_boing, rumble=_sfx_rumble)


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
        self.frames_dir = f"{W}/frames" if os.path.isdir(f"{W}/frames") else None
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
        if self.frames_dir:                                     # pre-rendered 3D frames (Blender)
            n = min(int(round(t * FPS)), self.tl["frames"] - 1)
            return Image.open(f"{self.frames_dir}/f_{n:04d}.png").convert("RGB").resize((OW, OH), Image.LANCZOS)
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
        if self.frames_dir:
            pass
        elif i + 1 < len(sc) and t > sc[i]["en"] - XF:
            a = (t - (sc[i]["en"] - XF)) / XF
            fr = Image.blend(fr, self.scene_frame(i + 1, t), min(1, a))
        if not self.frames_dir:
            fr = Image.composite(self.black, fr, self.vig)
        if t < 0.15:
            fr = Image.blend(fr, self.black, 1 - t / 0.15)
        for a, b, c in self.tl["caps"]:
            if a <= t < b:
                cap = self.caption(c, 1.12 if t - a < 0.07 else 1.0)
                y = CAP_Y_LOW if any(lo <= t < hi for lo, hi in self.tl.get("cap_low", [])) else CAP_Y
                for lo, hi, yy in self.tl.get("cap_y", []):   # [from, to, y]: move the band off important text
                    if lo <= t < hi:
                        y = yy
                fr.paste(cap, (0, y), cap)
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
                    "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                    "-ar", "44100", "-c:a", "aac", "-b:a", "192k",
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
