"""Cliffhanger Reel: real (public-domain / free-licensed) footage builds suspense,
then the video "breaks" at the climax (glitch + record stop) and cuts to a sad
rainy screen asking for $1.

Needs the helpers from render.py (THEMES incl. "sad", background, emoji, _font,
_wrap, _draw_lines, _tone, _mix, _sad, _record_stop, _ffmpeg) to be defined first.

spec = {
  "source": "/home/user/clip.webm",          # licensed footage, any size
  "countdown": {"src_t": 0.0, "seconds": 4.0, "numbers": ["3","2","1"]},  # optional freeze + countdown
  "play": {"from": 0.45, "to": 2.7, "speed": 0.5},     # part of the source to play
  "top_text": "Rocket launch at night 🚀",            # hook caption (emoji stripped for drawing)
  "beats": [{"at": 4.0, "text": "LIFTOFF!"}, {"at": 7.4, "text": "Wait... what is that??"}],
  "ask": [{"text": ..., "emoji": ..., "highlight": ...}, ...],
  "music_seed": 5, "credit": "Footage: NASA (public domain)"
}
"""
import math, random, subprocess, wave, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, FPS, SR = 1080, 1920, 30, 44100


def _read_frames(path, t0, t1):
    """Decode [t0, t1] of the source as a list of RGB PIL images at FPS."""
    probe = subprocess.run([_ffmpeg(), "-i", path], capture_output=True, text=True).stderr
    import re
    m = re.search(r"(\d{2,5})x(\d{2,5})", probe.split("Video:")[1])
    sw, sh = int(m.group(1)), int(m.group(2))
    tw = W
    th = int(sh * tw / sw) // 2 * 2
    cmd = [_ffmpeg(), "-loglevel", "error", "-ss", str(t0), "-t", str(max(0.05, t1 - t0)), "-i", path,
           "-vf", f"fps={FPS},scale={tw}:{th}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    n = len(raw) // (tw * th * 3)
    arr = np.frombuffer(raw[: n * tw * th * 3], np.uint8).reshape(n, th, tw, 3)
    return [Image.fromarray(a) for a in arr]


ZOOM, FOCUS_X = 1.6, 0.5  # set from spec in render_cliffhanger


def _compose(src):
    """Vertical frame: blurred backdrop + source zoomed in and cropped around FOCUS_X."""
    bg = src.resize((W // 6, H // 6)).filter(ImageFilter.GaussianBlur(4))
    bg = bg.resize((W, H)).point(lambda v: int(v * 0.55))
    fw, fh = int(src.width * ZOOM), int(src.height * ZOOM)
    fg = src.resize((fw, fh), Image.BILINEAR)
    left = int(min(max(0, FOCUS_X * fw - W / 2), fw - W))
    fg = fg.crop((left, 0, left + W, fh))
    bg.paste(fg, (0, (H - fh) // 2))
    return bg


def _outlined(draw, xy, text, font, fill=(255, 255, 255), stroke=(0, 0, 0)):
    draw.text(xy, text, font=font, fill=fill, stroke_width=max(4, font.size // 12), stroke_fill=stroke)


def _center_text(img, text, y, size, fill=(255, 255, 255)):
    d = ImageDraw.Draw(img)
    f = _font(True, size)
    lines = _wrap(d, text, f, W - 120)
    for ln in lines:
        w = d.textlength(ln, font=f)
        _outlined(d, ((W - w) / 2, y), ln, f, fill)
        y += int(size * 1.15)


def _glitch(img, k, rng):
    a = np.asarray(img).copy()
    shift = int(25 + 60 * k)
    a[..., 0] = np.roll(a[..., 0], shift, axis=1)
    a[..., 2] = np.roll(a[..., 2], -shift, axis=1)
    for _ in range(int(10 + 25 * k)):
        y = rng.randrange(0, H - 40); h = rng.randrange(8, 90)
        a[y:y + h] = np.roll(a[y:y + h], rng.randrange(-250, 250), axis=1)
    noise = np.random.default_rng(rng.randrange(1 << 30)).integers(0, 255, (H // 4, W // 4, 1), dtype=np.uint8)
    noise = np.asarray(Image.fromarray(noise[..., 0]).resize((W, H)))[..., None]
    a = (a * (1 - 0.45 * k) + noise * 0.45 * k).astype(np.uint8)
    return Image.fromarray(a)


def _suspense_audio(countdown_s, play_s, n_ticks_at, seed):
    """Tense drone + ticking + heartbeat during countdown, rumble during play."""
    rnd = random.Random(seed)
    total = countdown_s + play_s
    n = int(total * SR)
    out = np.zeros(n, np.float32)
    t = np.arange(n) / SR
    base = rnd.choice([49, 55, 58])
    f = base * (1 + 0.5 * t / total)
    phase = 2 * np.pi * np.cumsum(f) / SR
    out += (0.10 * np.sign(np.sin(phase)) + 0.08 * np.sin(phase * 2)) * np.clip(t / 1.0, 0, 1)
    for at in n_ticks_at:
        _mix(out, int(at * SR), _tone(1800, 0.05, 0.25, 60, SR))
    hb = 0.0
    while hb < countdown_s:
        _mix(out, int(hb * SR), _tone(55, 0.18, 0.6, 18, SR))
        _mix(out, int((hb + 0.22) * SR), _tone(50, 0.15, 0.45, 18, SR))
        hb += 0.85 - 0.25 * hb / max(countdown_s, 1)
    s = int(countdown_s * SR)
    m = n - s
    if m > 0:
        noise = np.random.default_rng(seed).normal(0, 1, m).astype(np.float32)
        brown = np.cumsum(noise); brown -= np.convolve(brown, np.ones(2000) / 2000, "same")
        brown /= max(1e-6, np.abs(brown).max())
        env = np.minimum(1, np.arange(m) / (0.15 * SR)) * (0.6 + 0.4 * np.arange(m) / m)
        out[s:] += brown * env * 0.9
        _mix(out, s, _tone(40, 1.2, 0.8, 2.5, SR))  # ignition boom
    return out


def render_cliffhanger(spec, out="/home/user/cliff.mp4"):
    global ZOOM, FOCUS_X
    ZOOM, FOCUS_X = float(spec.get("zoom", 1.6)), float(spec.get("focus_x", 0.5))
    rng = random.Random(spec.get("music_seed", 0))
    cd = spec.get("countdown")
    play = spec["play"]
    frames_play = _read_frames(spec["source"], play["from"], play["to"])
    speed = float(play.get("speed", 1.0))
    play_s = len(frames_play) / FPS / speed
    cd_s = float(cd["seconds"]) if cd else 0.0
    freeze = _read_frames(spec["source"], cd["src_t"], cd["src_t"] + 0.1)[0] if cd else None
    glitch_s = 0.7
    ask = spec["ask"]
    ask_s = 2.8
    total = cd_s + play_s + glitch_s + ask_s * len(ask)
    sad_bg = background(W, H, "sad")
    top, _, _, dark = THEMES["sad"]
    fb = _font(True, 92)
    d0 = ImageDraw.Draw(sad_bg)
    ask_prep = [(_wrap(d0, a["text"], fb, W - 140), emoji(a.get("emoji", "1f97a"), 520), a.get("highlight")) for a in ask]
    drops = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(900, 1500), rng.uniform(40, 80)) for _ in range(70)]
    top_text = "".join(ch for ch in spec.get("top_text", "") if ord(ch) < 0x2190).strip()

    # audio
    ticks = [i * cd_s / max(1, len(cd["numbers"])) for i in range(len(cd["numbers"]))] if cd else []
    sus = _suspense_audio(cd_s, play_s, ticks, spec.get("music_seed", 0))
    sad = _sad(ask_s * len(ask) + 0.3, spec.get("music_seed", 0), SR)
    rise = int(0.5 * SR); sad[:rise] *= np.linspace(0, 1, rise)
    audio = np.zeros(int(total * SR) + SR, np.float32)
    audio[: len(sus)] += sus
    g0 = int((cd_s + play_s) * SR)
    _mix(audio, g0, _record_stop(SR, glitch_s) * 2.0)
    gl_noise = np.random.default_rng(3).normal(0, 0.25, int(glitch_s * SR)).astype(np.float32)
    _mix(audio, g0, gl_noise * np.linspace(1, 0, len(gl_noise)))
    _mix(audio, int((cd_s + play_s + glitch_s) * SR), sad)
    audio = audio[: int(total * SR)]
    fade = int(0.6 * SR); audio[-fade:] *= np.linspace(1, 0, fade)
    audio = np.clip(audio / max(1e-6, np.abs(audio).max()) * 0.85, -1, 1)
    wav = out + ".wav"
    with wave.open(wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((audio * 32767).astype(np.int16).tobytes())

    cmd = [_ffmpeg(), "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast",
           "-crf", "22", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    beats = spec.get("beats", [])
    last_video = None
    for fi in range(int(total * FPS)):
        t = fi / FPS
        if t < cd_s:
            z = 1 + 0.08 * t / cd_s
            src = freeze.resize((int(freeze.width * z), int(freeze.height * z)))
            l = (src.width - freeze.width) // 2; tp = (src.height - freeze.height) // 2
            frame = _compose(src.crop((l, tp, l + freeze.width, tp + freeze.height)))
            idx = min(int(t / (cd_s / len(cd["numbers"]))), len(cd["numbers"]) - 1)
            lt = t - idx * cd_s / len(cd["numbers"])
            size = int(330 * (1.25 - 0.25 * min(1, lt / 0.25)))
            _center_text(frame, cd["numbers"][idx], H // 2 - size // 2 - 20, size, (255, 230, 80))
            if top_text:
                _center_text(frame, top_text, 230, 78)
            _center_text(frame, "Wait for it...", 1450, 64)
            last_video = frame
        elif t < cd_s + play_s:
            k = int((t - cd_s) * speed * FPS)
            frame = _compose(frames_play[min(k, len(frames_play) - 1)])
            if top_text:
                _center_text(frame, top_text, 230, 78)
            for b in beats:
                if b["at"] <= t < b["at"] + b.get("dur", 1.4):
                    sc = 1.15 - 0.15 * min(1, (t - b["at"]) / 0.2)
                    _center_text(frame, b["text"], 1430, int(88 * sc), (255, 230, 80))
            if t > cd_s + play_s - 0.6:  # shake right before the break
                dx, dy = rng.randint(-14, 14), rng.randint(-14, 14)
                frame = frame.transform(frame.size, Image.AFFINE, (1, 0, dx, 0, 1, dy))
            last_video = frame
        elif t < cd_s + play_s + glitch_s:
            k = (t - cd_s - play_s) / glitch_s
            frame = _glitch(last_video, min(1, 0.4 + k), rng)
            if k > 0.55:
                frame = Image.blend(frame, Image.new("RGB", (W, H), (0, 0, 0)), (k - 0.55) / 0.45)
        else:
            ta = t - cd_s - play_s - glitch_s
            i = min(int(ta // ask_s), len(ask_prep) - 1)
            lt = ta - i * ask_s
            lines, em, hl = ask_prep[i]
            frame = sad_bg.copy()
            dd = ImageDraw.Draw(frame)
            for x, y, sp, ln in drops:
                yy = (y + sp * ta) % (H + 100) - 100
                dd.line((x, yy, x - 8, yy + ln), fill=(235, 240, 250), width=3)
            pop = min(1.0, lt / 0.6)
            size = int(520 * (0.85 + 0.15 * pop))
            e = em.resize((size, size), Image.BILINEAR)
            frame.paste(e, (W // 2 - size // 2 + int(8 * math.sin(lt * 1.6)), 680 - size // 2), e)
            si = min(1.0, max(0.0, (lt - 0.12) / 0.45))
            layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            _draw_lines(layer, lines, 1180 + int((1 - si) * 80), fb, dark + (255,), hl, top + (255,))
            if si < 1:
                layer.putalpha(layer.split()[3].point(lambda v: int(v * si)))
            frame.paste(layer, (0, 0), layer)
            if ta < 0.25:
                frame = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), frame, ta / 0.25)
        if spec.get("credit"):
            dc = ImageDraw.Draw(frame)
            dc.text((30, H - 60), spec["credit"], font=_font(False, 28), fill=(255, 255, 255))
        p.stdin.write(frame.tobytes())
    p.stdin.close(); p.wait()
    os.remove(wav)
    if p.returncode != 0:
        raise RuntimeError("ffmpeg failed")
    return out
