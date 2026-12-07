"""Render Instagram posts (1080x1350 JPEG) and Reels (1080x1920 MP4) for @qu1tebanana.

Runs inside the Composio remote workbench (or locally for testing).
Usage in the workbench:
    exec(open_source_of_this_file)
    path = render_post(spec)   /   path = render_reel(spec)

Post spec:  {"headline": ["Just $1 can", "change my life"], "highlight": "$1",
             "emoji": "1f34c", "footer": "link in bio", "theme": "yellow"}
Reel spec:  {"slides": [{"text": "I'm just a banana", "emoji": "1f34c"}, ...],
             "theme": "yellow", "seconds_per_slide": 2.6, "music_seed": 3}
Emoji are Unicode code points in lowercase hex, joined by "_" for sequences.
"""
import io, os, math, glob, subprocess, wave, random
import requests
import numpy as np
from PIL import Image, ImageDraw, ImageFont

THEMES = {
    "yellow": ((255, 232, 115), (255, 210, 31), (245, 183, 0), (58, 42, 0)),
    "pink":   ((255, 214, 230), (255, 158, 196), (240, 98, 146), (70, 10, 40)),
    "mint":   ((210, 255, 236), (130, 230, 190), (40, 190, 140), (5, 60, 40)),
    "sky":    ((215, 238, 255), (140, 200, 255), (60, 140, 230), (10, 35, 80)),
    "peach":  ((255, 230, 210), (255, 185, 140), (245, 130, 80), (80, 30, 5)),
}
_emoji_cache = {}


def _font(bold, size):
    names = ["DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"]
    for n in names:
        hits = glob.glob(f"/usr/share/fonts/**/{n}", recursive=True)
        if hits:
            return ImageFont.truetype(hits[0], size)
    return ImageFont.load_default()


def emoji(code, size):
    if code not in _emoji_cache:
        r = requests.get(f"https://fonts.gstatic.com/s/e/notoemoji/latest/{code}/512.png", timeout=30)
        r.raise_for_status()
        _emoji_cache[code] = Image.open(io.BytesIO(r.content)).convert("RGBA")
    return _emoji_cache[code].resize((size, size), Image.LANCZOS)


def background(w, h, theme):
    top, mid, edge, _ = THEMES.get(theme, THEMES["yellow"])
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = np.hypot(xx - w / 2, yy - h * 0.4) / math.hypot(w / 2, h * 0.6)
    a1 = np.clip(t / 0.6, 0, 1)[..., None]
    a2 = np.clip((t - 0.6) / 0.4, 0, 1)[..., None]
    top, mid, edge = (np.array(c, np.float32) for c in (top, mid, edge))
    img = np.where((t < 0.6)[..., None], top + (mid - top) * a1, mid + (edge - mid) * a2)
    return Image.fromarray(img.astype(np.uint8), "RGB")


def _wrap(draw, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        test = (cur + " " + wd).strip()
        if draw.textlength(test, font=font) <= max_w or not cur:
            cur = test
        else:
            lines.append(cur); cur = wd
    if cur:
        lines.append(cur)
    return lines


def _draw_lines(img, lines, y, font, color, highlight=None, hl_text_color=None, line_h=None):
    d = ImageDraw.Draw(img)
    W = img.width
    line_h = line_h or int(font.size * 1.18)
    for line in lines:
        if highlight and highlight in line:
            pre, post = line.split(highlight, 1)
            segs = [(pre, False), (highlight, True), (post, False)]
        else:
            segs = [(line, False)]
        total = sum(d.textlength(s, font=font) for s, _ in segs)
        x = (W - total) / 2
        for s, hl in segs:
            sw = d.textlength(s, font=font)
            if hl:
                d.rounded_rectangle((x - 8, y + font.size * 0.08, x + sw + 8, y + font.size * 1.15),
                                    radius=16, fill=color)
                d.text((x, y), s, font=font, fill=hl_text_color)
            else:
                d.text((x, y), s, font=font, fill=color)
            x += sw
        y += line_h
    return y


def render_post(spec, out="/home/user/post.jpg"):
    W, H = 1080, 1350
    theme = spec.get("theme", "yellow")
    top, _, _, dark = THEMES.get(theme, THEMES["yellow"])
    img = background(W, H, theme)
    em = emoji(spec.get("emoji", "1f34c"), 460)
    img.paste(em, (W // 2 - 230, 230), em)
    fb = _font(True, 96)
    d = ImageDraw.Draw(img)
    lines = []
    for l in spec["headline"]:
        lines += _wrap(d, l, fb, W - 120)
    y = _draw_lines(img, lines, 750, fb, dark, spec.get("highlight"), top)
    if spec.get("footer"):
        fr = _font(False, 44)
        _draw_lines(img, [spec["footer"]], y + 30, fr, dark)
    img.save(out, quality=92)
    return out


def _music(path, seconds, seed=0, sr=44100):
    """Cheerful royalty-free synth loop generated from scratch."""
    rnd = random.Random(seed)
    scale = [0, 2, 4, 7, 9, 12, 14, 16]
    root = rnd.choice([57, 60, 62, 64, 65])
    bpm = rnd.choice([100, 110, 120])
    beat = 60 / bpm
    n = int(seconds * sr)
    out = np.zeros(n, np.float32)
    pattern = [rnd.choice(scale) for _ in range(8)]
    chords = [[0, 4, 7], [9, 12, 16], [5, 9, 12], [7, 11, 14]]

    def tone(freq, dur, vol, kind="pluck"):
        t = np.arange(int(dur * sr)) / sr
        wave_ = np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(4 * np.pi * freq * t)
        env = np.exp(-t * (6 if kind == "pluck" else 1.5))
        return (wave_ * env * vol).astype(np.float32)

    t0, i = 0.0, 0
    while t0 < seconds:
        s = int(t0 * sr)
        note = tone(440 * 2 ** ((root + 12 + pattern[i % 8] - 69) / 12), beat / 2 * 1.8, 0.18)
        out[s:s + len(note)] += note[: max(0, n - s)]
        if i % 4 == 0:
            for c in chords[(i // 4) % 4]:
                ch = tone(440 * 2 ** ((root + c - 69) / 12), beat * 2, 0.07, "pad")
                out[s:s + len(ch)] += ch[: max(0, n - s)]
        if i % 2 == 0:
            k = tone(60, 0.15, 0.35)
            out[s:s + len(k)] += k[: max(0, n - s)]
        t0 += beat / 2; i += 1
    fade = int(sr * 0.6)
    out[-fade:] *= np.linspace(1, 0, fade)
    out = np.clip(out / max(1e-6, np.abs(out).max()) * 0.8, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((out * 32767).astype(np.int16).tobytes())


def _ffmpeg():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        import shutil
        exe = shutil.which("ffmpeg")
        if exe:
            return exe
        import sys
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "imageio-ffmpeg"], check=True)
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()


def render_reel(spec, out="/home/user/reel.mp4"):
    W, H, FPS = 1080, 1920, 30
    theme = spec.get("theme", "yellow")
    top, _, _, dark = THEMES.get(theme, THEMES["yellow"])
    slides = spec["slides"]
    sps = float(spec.get("seconds_per_slide", 2.6))
    total = sps * len(slides)
    bg = background(W, H, theme)
    fb = _font(True, 92)
    d0 = ImageDraw.Draw(bg)
    prepared = []
    for s in slides:
        lines = _wrap(d0, s["text"], fb, W - 140)
        prepared.append((lines, emoji(s.get("emoji", "1f34c"), 520), s.get("highlight")))
    wav = out + ".wav"
    _music(wav, total, spec.get("music_seed", 0))
    cmd = [_ffmpeg(), "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast",
           "-crf", "23", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    frames = int(total * FPS)
    for f in range(frames):
        t = f / FPS
        idx = min(int(t // sps), len(prepared) - 1)
        lt = t - idx * sps
        lines, em, hl = prepared[idx]
        frame = bg.copy()
        pop = min(1.0, lt / 0.25)
        scale = 0.6 + 0.4 * (1 - (1 - pop) ** 3) + 0.03 * math.sin(lt * 6)
        size = int(520 * scale)
        e = em.resize((size, size), Image.BILINEAR)
        bounce = int(18 * math.sin(lt * 5))
        frame.paste(e, (W // 2 - size // 2, 420 - size // 2 + 260 + bounce), e)
        slide_in = min(1.0, max(0.0, (lt - 0.15) / 0.3))
        offset = int((1 - slide_in) * 80)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        _draw_lines(layer, lines, 1180 + offset, fb, dark + (255,), hl, top + (255,))
        if slide_in < 1:
            alpha = layer.split()[3].point(lambda v: int(v * slide_in))
            layer.putalpha(alpha)
        frame.paste(layer, (0, 0), layer)
        p.stdin.write(frame.tobytes())
    p.stdin.close(); p.wait()
    os.remove(wav)
    if p.returncode != 0:
        raise RuntimeError("ffmpeg failed")
    return out
