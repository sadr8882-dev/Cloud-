import math, random, subprocess, sys, wave, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1280, 720, 30
OUT = sys.argv[1]
WORK = os.path.dirname(os.path.abspath(__file__))
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FM = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FMB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
_fc = {}
def font(p, s):
    k = (p, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(p, s)
    return _fc[k]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def lerp(a, b, t): return a + (b - a) * t
def lerpc(a, b, t): return tuple(int(lerp(a[i], b[i], t)) for i in range(3))

def ctext(d, xy, s, f, fill, anchor="mm", **kw):
    d.text(xy, s, font=f, fill=fill, anchor=anchor, **kw)

def badge(img, num, title):
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle((24, 24, 24 + 60 + d.textlength(title, font=font(FB, 22)) + 20, 70), 12, fill=(0, 0, 0, 140))
    d.text((40, 47), f"#{num}", font=font(FB, 22), fill=(255, 210, 80), anchor="lm")
    d.text((92, 47), title, font=font(FB, 22), fill=(255, 255, 255), anchor="lm")

def silent_wav(path, secs, sr=44100):
    write_wav(path, np.zeros(int(secs * sr)), sr)

def write_wav(path, x, sr=44100):
    x = np.clip(x, -1, 1)
    st = np.stack([x, x], 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((st * 32767).astype(np.int16).tobytes())

def render(name, frame_fn, secs, num, title, audio=None):
    n = int(secs * FPS)
    wav = audio or os.path.join(WORK, f"sil_{name}.wav")
    if not audio: silent_wav(wav, secs)
    path = os.path.join(OUT, f"{name}.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                          "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", path],
                         stdin=subprocess.PIPE)
    for i in range(n):
        img = frame_fn(i / FPS, i)
        if img.mode != "RGB": img = img.convert("RGB")
        badge(img, num, title)
        # fade in/out
        t = i / FPS
        f = min(clamp(t / 0.3), clamp((secs - t) / 0.3))
        if f < 1:
            img = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), img, f)
        p.stdin.write(img.tobytes())
    p.stdin.close(); p.wait()
    print("done", path, flush=True)

def vgrad(c1, c2, w=W, h=H):
    t = np.linspace(0, 1, h)[:, None, None]
    a = np.array(c1)[None, None, :] * (1 - t) + np.array(c2)[None, None, :] * t
    return Image.fromarray(np.repeat(a, w, 1).astype(np.uint8))

# ---------------------------------------------------------------- 1 cartoon
def s1():
    rnd = random.Random(1)
    drops = [(rnd.uniform(0, W), rnd.uniform(-H, H), rnd.uniform(9, 15)) for _ in range(90)]
    sky = vgrad((120, 170, 230), (200, 225, 250))
    INK = (30, 25, 40)
    def fr(t, i):
        img = sky.copy(); d = ImageDraw.Draw(img)
        hor = 430
        # ground with perspective grid
        d.polygon([(0, hor), (W, hor), (W, H), (0, H)], fill=(120, 200, 110))
        off = (t * 120) % 80
        for k in range(14):
            z = (k * 80 + off)
            y = hor + (z / 1120) ** 2 * (H - hor)
            d.line([(0, y), (W, y)], fill=(95, 170, 90), width=2)
        for k in range(-12, 13):
            d.line([(W / 2 + k * 18, hor), (W / 2 + k * 260, H)], fill=(95, 170, 90), width=2)
        d.line([(0, hor), (W, hor)], fill=INK, width=4)
        # hills
        for cx, r, c in [(200, 160, (90, 170, 95)), (1050, 200, (80, 160, 90))]:
            d.pieslice((cx - r, hor - r * 0.8, cx + r, hor + r * 0.8), 180, 360, fill=c, outline=INK, width=4)
        # clouds
        for cx, cy, s in [(300, 140, 1.0), (900, 110, 1.3)]:
            cx2 = cx + math.sin(t * 0.8 + cx) * 20
            for dx, dy, r in [(-60, 10, 45), (0, -15, 60), (65, 8, 45)]:
                rr = r * s
                d.ellipse((cx2 + dx * s - rr, cy + dy * s - rr, cx2 + dx * s + rr, cy + dy * s + rr), fill=(140, 150, 170), outline=INK, width=4)
            for dx, dy, r in [(-60, 10, 41), (0, -15, 56), (65, 8, 41)]:
                rr = r * s
                d.ellipse((cx2 + dx * s - rr, cy + dy * s - rr, cx2 + dx * s + rr, cy + dy * s + rr), fill=(160, 170, 190))
        # rain (starts at 1.5s)
        if t > 1.5:
            for x, y0, v in drops:
                y = (y0 + t * v * 60) % (H + 200) - 100
                if 160 < y < H: d.line([(x, y), (x - 4, y + 18)], fill=(60, 110, 200), width=3)
        # fox character
        hop = abs(math.sin(t * 4)) * 40
        cx, cy = 640, 560 - hop
        sq = 1 + (0.12 if hop < 6 else 0)
        d.ellipse((cx - 70 * sq, 610 - 12, cx + 70 * sq, 610 + 12), fill=(80, 140, 75))
        # tail
        d.polygon([(cx + 50, cy + 20), (cx + 140, cy - 30 + math.sin(t * 6) * 10), (cx + 110, cy + 40)], fill=(240, 130, 40), outline=INK, width=4)
        d.ellipse((cx - 65 * sq, cy - 55 / sq, cx + 65 * sq, cy + 55 / sq), fill=(245, 140, 45), outline=INK, width=5)
        d.ellipse((cx - 35, cy + 5, cx + 35, cy + 50), fill=(255, 240, 220))
        # head
        hx, hy = cx, cy - 85
        for s_ in (-1, 1):
            d.polygon([(hx + s_ * 25, hy - 35), (hx + s_ * 55, hy - 90), (hx + s_ * 60, hy - 25)], fill=(245, 140, 45), outline=INK, width=5)
        d.ellipse((hx - 60, hy - 50, hx + 60, hy + 50), fill=(245, 140, 45), outline=INK, width=5)
        blink = (t % 2.2) > 2.05
        for s_ in (-1, 1):
            ex = hx + s_ * 24
            if blink: d.line([(ex - 10, hy - 5), (ex + 10, hy - 5)], fill=INK, width=4)
            else:
                d.ellipse((ex - 11, hy - 18, ex + 11, hy + 8), fill="white", outline=INK, width=3)
                d.ellipse((ex - 5, hy - 10, ex + 5, hy + 2), fill=INK)
        d.ellipse((hx - 8, hy + 12, hx + 8, hy + 24), fill=INK)
        d.arc((hx - 20, hy + 10, hx + 20, hy + 38), 20, 160, fill=INK, width=4)
        # umbrella appears with rain
        if t > 1.8:
            k = ease_back((t - 1.8) / 0.5)
            ux, uy = hx - 20, hy - 110
            d.line([(ux, uy), (ux, uy + 120 * k)], fill=INK, width=5)
            r = 110 * k
            d.pieslice((ux - r, uy - r * 0.7, ux + r, uy + r * 0.7), 180, 360, fill=(220, 60, 90), outline=INK, width=5)
        # speech bubble
        if t > 0.4:
            k = ease_back((t - 0.4) / 0.5)
            bx, by = 880, 330
            txt = "Откуда берётся дождь?" if t < 3.3 else "Сейчас расскажу!"
            f = font(FB, int(28 * k) or 1)
            tw = d.textlength(txt, font=f)
            d.rounded_rectangle((bx - tw / 2 - 22, by - 34 * k, bx + tw / 2 + 22, by + 34 * k), 24, fill="white", outline=INK, width=4)
            d.polygon([(bx - 120, by + 30 * k), (bx - 160, by + 75 * k), (bx - 80, by + 30 * k)], fill="white")
            d.line([(bx - 120, by + 32 * k), (bx - 160, by + 75 * k), (bx - 80, by + 32 * k)], fill=INK, width=4)
            ctext(d, (bx, by), txt, f, INK)
        return img
    render("01_cartoon", fr, 6, 1, "Мультяшный шорт")

# ---------------------------------------------------------------- 2 kinetic type
def s2():
    words = [("ДИСЦИПЛИНА", (255, 220, 60), 0.2), ("ВАЖНЕЕ", (255, 255, 255), 1.4), ("МОТИВАЦИИ", (255, 90, 110), 2.4)]
    bg = vgrad((20, 18, 40), (50, 20, 70))
    def fr(t, i):
        img = bg.copy(); d = ImageDraw.Draw(img)
        # moving stripes
        for k in range(12):
            x = (k * 140 + t * 200) % (W + 300) - 150
            d.line([(x, 0), (x - 300, H)], fill=(60, 40, 90), width=30)
        if t < 4.4:
            for idx, (w, c, st) in enumerate(words):
                if t < st: continue
                k = ease_back((t - st) / 0.5)
                size = int(lerp(220, 110, ease((t - st) / 0.5))) if idx != 1 else 90
                y = 220 + idx * 140
                x = W / 2 + (1 - ease((t - st) / 0.4)) * (900 if idx % 2 else -900)
                f = font(FB, size)
                ctext(d, (x + 6, y + 6), w, f, (0, 0, 0))
                ctext(d, (x, y), w, f, c)
        else:
            k = ease_back((t - 4.4) / 0.6)
            f = font(FB, max(1, int(150 * k)))
            ctext(d, (W / 2, H / 2 - 40), "КАЖДЫЙ", f, (255, 255, 255))
            ctext(d, (W / 2, H / 2 + 110), "ДЕНЬ.", f, (255, 220, 60))
        return img
    render("02_kinetic_typography", fr, 6, 2, "Kinetic typography")

# ---------------------------------------------------------------- 3 explainer
def s3():
    nodes = [(220, "Ты", "💻", (90, 160, 255)), (640, "DNS / Роутер", "🌐", (255, 170, 60)), (1060, "Сервер сайта", "🗄", (90, 210, 140))]
    def icon(d, kind, x, y, c, s):
        if kind == 0:
            d.rounded_rectangle((x - 60 * s, y - 45 * s, x + 60 * s, y + 30 * s), 10, fill=c, outline="white", width=4)
            d.rectangle((x - 48 * s, y - 34 * s, x + 48 * s, y + 18 * s), fill=(20, 30, 50))
            d.rectangle((x - 75 * s, y + 30 * s, x + 75 * s, y + 42 * s), fill="white")
        elif kind == 1:
            d.ellipse((x - 55 * s, y - 55 * s, x + 55 * s, y + 55 * s), fill=c, outline="white", width=4)
            d.ellipse((x - 25 * s, y - 55 * s, x + 25 * s, y + 55 * s), outline="white", width=3)
            d.line([(x - 55 * s, y), (x + 55 * s, y)], fill="white", width=3)
        else:
            for k in range(3):
                yy = y - 50 * s + k * 36 * s
                d.rounded_rectangle((x - 55 * s, yy, x + 55 * s, yy + 30 * s), 6, fill=c, outline="white", width=3)
                d.ellipse((x + 30 * s, yy + 10 * s, x + 40 * s, yy + 20 * s), fill="white")
    def fr(t, i):
        img = Image.new("RGB", (W, H), (245, 247, 252)); d = ImageDraw.Draw(img)
        ctext(d, (W / 2, 130), "Как открывается сайт?", font(FB, 52), (30, 40, 70))
        y = 360
        for k, (x, label, _, c) in enumerate(nodes):
            s = ease_back((t - 0.3 - k * 0.4) / 0.5)
            if s <= 0: continue
            d.ellipse((x - 100 * s, y - 100 * s, x + 100 * s, y + 100 * s), fill=(230, 235, 245))
            icon(d, k, x, y, c, s)
            ctext(d, (x, y + 140), label, font(FB, 28), (30, 40, 70))
        # arrows
        for k in range(2):
            st = 1.6 + k * 0.4
            p = ease((t - st) / 0.4)
            if p <= 0: continue
            x1, x2 = nodes[k][0] + 110, nodes[k + 1][0] - 110
            xe = lerp(x1, x2, p)
            d.line([(x1, y - 20), (xe, y - 20)], fill=(150, 160, 190), width=5)
            d.line([(x2, y + 20), (lerp(x2, x1, p), y + 20)], fill=(150, 160, 190), width=5)
            if p >= 1:
                d.polygon([(x2, y - 20), (x2 - 18, y - 32), (x2 - 18, y - 8)], fill=(150, 160, 190))
                d.polygon([(x1, y + 20), (x1 + 18, y + 8), (x1 + 18, y + 32)], fill=(150, 160, 190))
        # packets
        if t > 2.6:
            for j in range(3):
                ph = ((t - 2.6) * 0.5 + j / 3) % 1
                if ph < 0.5:
                    x = lerp(nodes[0][0] + 110, nodes[2][0] - 110, ph * 2); yy = y - 20; col = (90, 160, 255)
                else:
                    x = lerp(nodes[2][0] - 110, nodes[0][0] + 110, (ph - 0.5) * 2); yy = y + 20; col = (90, 210, 140)
                d.rounded_rectangle((x - 16, yy - 11, x + 16, yy + 11), 5, fill=col, outline=(30, 40, 70), width=2)
        steps = [(2.7, "1. Запрос: «дай страницу»"), (3.7, "2. Сервер отправляет данные"), (4.7, "3. Браузер рисует сайт")]
        cur = None
        for st, s in steps:
            if t > st: cur = (st, s)
        if cur:
            k = ease((t - cur[0]) / 0.3)
            d.rounded_rectangle((W / 2 - 330, 600, W / 2 + 330, 670), 20, fill=(30, 40, 70))
            ctext(d, (W / 2, 635 + (1 - k) * 15), cur[1], font(FB, 30), (255, 255, 255))
        return img
    render("03_explainer", fr, 6, 3, "Explainer / инфографика")

# ---------------------------------------------------------------- 4 bar race
def s4():
    data = {"США": (10.3, 30.3, (70, 120, 220)), "Китай": (1.2, 19.5, (220, 60, 60)), "Япония": (4.9, 4.1, (240, 160, 170)),
            "Германия": (1.9, 4.7, (240, 190, 40)), "Индия": (0.47, 4.2, (250, 140, 50)), "Великобр.": (1.66, 3.8, (100, 70, 160)),
            "Франция": (1.36, 3.2, (60, 160, 200)), "Бразилия": (0.65, 2.3, (60, 170, 90))}
    # nonlinear growth curves
    def val(name, p):
        a, b, _ = data[name]
        shape = {"Китай": 2.0, "Индия": 2.2, "Япония": 0.6}.get(name, 1.0)
        bump = 1.3 * math.sin(p * math.pi) if name == "Япония" else 0
        return a + (b - a) * (p ** shape) + bump
    def fr(t, i):
        img = Image.new("RGB", (W, H), (18, 20, 28)); d = ImageDraw.Draw(img)
        p = clamp((t - 0.3) / 5.0)
        year = 2000 + p * 25
        vals = {n: val(n, p) for n in data}
        order = sorted(vals, key=lambda n: -vals[n])
        mx = max(vals.values())
        ctext(d, (W / 2, 105), "ВВП крупнейших экономик, трлн $", font(FB, 38), (240, 240, 245))
        ctext(d, (W - 150, 620), f"{int(year)}", font(FB, 110), (70, 75, 95))
        # smooth rank positions
        for n in data:
            r = order.index(n)
            # fractional rank: interpolate using neighbours to avoid jumps
            prev = getattr(fr, "pos", {}).get(n, r)
            pos = lerp(prev, r, 0.2)
            fr.__dict__.setdefault("pos", {})[n] = pos
            y = 170 + pos * 62
            bw = 820 * vals[n] / mx
            c = data[n][2]
            d.rounded_rectangle((200, y, 200 + max(bw, 6), y + 48), 8, fill=c)
            d.text((185, y + 24), n, font=font(FB, 24), fill=(230, 230, 235), anchor="rm")
            d.text((210 + bw, y + 24), f"{vals[n]:.1f}", font=font(FB, 22), fill=(230, 230, 235), anchor="lm")
        d.text((40, 690), "Данные округлены (по оценкам МВФ), для демонстрации стиля", font=font(FR, 16), fill=(110, 115, 130), anchor="lm")
        return img
    render("04_bar_chart_race", fr, 6, 4, "Анимация данных")

# ---------------------------------------------------------------- 5 Ken Burns
def make_photo(kind, w=1600, h=900):
    rnd = random.Random(kind)
    if kind == 0:  # sunset mountains
        img = vgrad((40, 30, 90), (250, 150, 90), w, h); d = ImageDraw.Draw(img)
        d.ellipse((w * 0.55, h * 0.38, w * 0.55 + 160, h * 0.38 + 160), fill=(255, 220, 140))
        for layer, col in enumerate([(110, 60, 110), (70, 40, 90), (35, 25, 60)]):
            pts = [(0, h)]; y0 = h * (0.55 + layer * 0.1)
            for x in range(0, w + 80, 80): pts.append((x, y0 - rnd.uniform(0, 160 - layer * 30)))
            pts.append((w, h)); d.polygon(pts, fill=col)
    elif kind == 1:  # sea & sky
        img = vgrad((90, 170, 230), (220, 240, 255), w, h); d = ImageDraw.Draw(img)
        sea = vgrad((40, 140, 190), (10, 60, 110), w, h // 2)
        img.paste(sea, (0, h // 2))
        for _ in range(140):
            x, y = rnd.uniform(0, w), rnd.uniform(h / 2, h)
            d.line([(x, y), (x + rnd.uniform(20, 60), y)], fill=(180, 225, 245), width=2)
        d.polygon([(w * 0.2, h / 2), (w * 0.25, h * 0.47), (w * 0.3, h / 2)], fill=(250, 250, 250))
        for cx in (300, 900, 1300):
            for dx in (-50, 0, 50): d.ellipse((cx + dx - 60, 120 - 30, cx + dx + 60, 120 + 40), fill=(255, 255, 255))
    else:  # night city
        img = vgrad((10, 10, 35), (50, 30, 80), w, h); d = ImageDraw.Draw(img)
        for _ in range(150): x, y = rnd.uniform(0, w), rnd.uniform(0, h * 0.5); d.point((x, y), fill=(255, 255, 230))
        d.ellipse((w * 0.8, 80, w * 0.8 + 90, 170), fill=(240, 240, 210))
        x = 0
        while x < w:
            bw, bh = rnd.uniform(60, 140), rnd.uniform(200, 600)
            d.rectangle((x, h - bh, x + bw, h), fill=(20, 22, 40))
            for wy in range(int(h - bh + 15), h - 10, 26):
                for wx in range(int(x + 10), int(x + bw - 10), 22):
                    if rnd.random() < 0.45: d.rectangle((wx, wy, wx + 10, wy + 14), fill=(255, 210, 110))
            x += bw + 6
    return img.filter(ImageFilter.GaussianBlur(0.8))

def s5():
    photos = [make_photo(k) for k in range(3)]
    caps = ["Горы на закате", "Утро у моря", "Огни большого города"]
    seg = 2.0
    def kb(k, local):
        ph = photos[k]; pw, phh = ph.size
        z = lerp(1.02, 1.2, local / (seg + 0.6)) if k % 2 == 0 else lerp(1.2, 1.02, local / (seg + 0.6))
        cw, ch = pw / z * (W / pw) * (pw / W), 0
        z = min(max(z, 1.02), 1.2); cw = 1600 / z; ch = cw * H / W
        cx = lerp(pw * 0.45, pw * 0.55, local / seg) if k != 1 else pw / 2
        cy = phh / 2
        cx = min(max(cx, cw / 2), pw - cw / 2); cy = min(max(cy, ch / 2), phh - ch / 2)
        box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
        return ph.resize((W, H), Image.BILINEAR, box=box)
    def fr(t, i):
        k = min(int(t / seg), 2); local = t - k * seg
        img = kb(k, local)
        a = 0
        if local > seg - 0.5 and k < 2:
            a = (local - (seg - 0.5)) / 0.5
            img = Image.blend(img, kb(k + 1, local - seg), a)
        d = ImageDraw.Draw(img, "RGBA")
        ca = ease((local - 0.3) / 0.5) * (1 - min(1, a * 2))
        d.rectangle((0, H - 120, W, H), fill=(0, 0, 0, int(110 * ca)))
        d.text((60, H - 60), caps[k], font=font(FB, 40), fill=(255, 255, 255, int(255 * ca)), anchor="lm")
        d.text((W - 60, H - 60), f"{k + 1}/3", font=font(FR, 28), fill=(255, 255, 255, int(200 * ca)), anchor="rm")
        return img
    render("05_photo_slideshow", fr, 6, 5, "Слайд-шоу Ken Burns")

# ---------------------------------------------------------------- 6 captions
def s6():
    text = "Знаешь ли ты, что день на Венере длиннее, чем год? Она вращается очень медленно!"
    words = text.split()
    per = 5.4 / len(words)
    lines = [words[i:i + 3] for i in range(0, len(words), 3)]
    def fr(t, i):
        img = vgrad((15, 15, 25), (35, 25, 50)); d = ImageDraw.Draw(img)
        # speaker avatar with talking pulse
        wi = int((t - 0.3) / per)
        talking = 0 <= wi < len(words)
        amp = (abs(math.sin(t * 17)) * 0.6 + abs(math.sin(t * 7.3)) * 0.4) if talking else 0
        cx, cy = W / 2, 220
        for r in range(3):
            rr = 95 + r * 18 + amp * 25 * (r + 1) / 3
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(160, 90, 255, 0), width=3)
        d.ellipse((cx - 90, cy - 90, cx + 90, cy + 90), fill=(230, 160, 70))
        d.ellipse((cx - 50, cy - 85, cx + 50, cy - 10), fill=(250, 220, 190))
        d.pieslice((cx - 75, cy - 10, cx + 75, cy + 140), 180, 360, fill=(250, 220, 190))
        # find current line
        idx = 0; cnt = 0
        for li, ln in enumerate(lines):
            if wi >= cnt: idx = li
            cnt += len(ln)
        start = sum(len(l) for l in lines[:idx])
        ln = lines[idx]
        f = font(FB, 60)
        widths = [d.textlength(w + " ", font=f) for w in ln]
        x = W / 2 - sum(widths) / 2
        for j, w in enumerate(ln):
            gi = start + j
            y = 500
            col = (255, 255, 255)
            if gi == wi:
                k = ease_back(((t - 0.3) - gi * per) / 0.15)
                bw = d.textlength(w, font=f)
                d.rounded_rectangle((x - 10, y - 45, x + bw + 10, y + 40), 14, fill=(255, 210, 50))
                col = (20, 20, 30)
            elif gi > wi: col = (150, 150, 165)
            d.text((x + 3, y + 3), w, font=f, fill=(0, 0, 0), anchor="lm")
            d.text((x, y), w, font=f, fill=col, anchor="lm")
            x += widths[j]
        d.text((W / 2, 640), "Субтитры синхронизируются с озвучкой пословно", font=font(FR, 22), fill=(130, 130, 150), anchor="mm")
        return img
    render("06_captions_reels", fr, 6, 6, "Субтитры для Reels")

# ---------------------------------------------------------------- 7 promo
def s7():
    screens = [((90, 120, 255), "Задачи", ["Купить продукты", "Позвонить маме", "Спорт 18:00"]),
               ((255, 110, 90), "Статистика", None), ((60, 190, 130), "Готово! 🎉", None)]
    def phone_screen(k, sw, sh):
        c, title, items = screens[k]
        s = Image.new("RGB", (sw, sh), (250, 250, 255)); d = ImageDraw.Draw(s)
        d.rectangle((0, 0, sw, 110), fill=c)
        d.text((24, 70), title.replace(" 🎉", ""), font=font(FB, 30), fill="white", anchor="lm")
        if k == 0:
            for j, it in enumerate(items):
                y = 140 + j * 80
                d.rounded_rectangle((18, y, sw - 18, y + 64), 14, fill="white", outline=(225, 225, 235), width=2)
                d.ellipse((34, y + 20, 58, y + 44), outline=c, width=3)
                d.text((72, y + 32), it, font=font(FR, 20), fill=(40, 40, 60), anchor="lm")
        elif k == 1:
            for j, v in enumerate([0.4, 0.7, 0.5, 0.9, 0.65, 1.0]):
                x = 30 + j * 44; hh = 260 * v
                d.rounded_rectangle((x, 440 - hh, x + 30, 440), 6, fill=c)
            d.text((sw / 2, 500), "+42% за неделю", font=font(FB, 26), fill=(40, 40, 60), anchor="mm")
        else:
            d.ellipse((sw / 2 - 80, 180, sw / 2 + 80, 340), fill=c)
            d.line([(sw / 2 - 40, 260), (sw / 2 - 10, 295), (sw / 2 + 45, 225)], fill="white", width=12)
            d.text((sw / 2, 400), "Все задачи", font=font(FB, 28), fill=(40, 40, 60), anchor="mm")
            d.text((sw / 2, 440), "выполнены", font=font(FB, 28), fill=(40, 40, 60), anchor="mm")
        return s
    scr = [phone_screen(k, 300, 600) for k in range(3)]
    def fr(t, i):
        if t < 4.3:
            hue = clamp(t / 4.3)
            img = vgrad(lerpc((30, 30, 80), (20, 60, 60), hue), (10, 10, 25)); d = ImageDraw.Draw(img)
            # phone
            px = 760 - (1 - ease((t - 0.1) / 0.6)) * 600
            py = 70
            d.rounded_rectangle((px - 10, py - 10, px + 330, py + 640), 46, fill=(15, 15, 20), outline=(90, 90, 110), width=3)
            k = min(int(t / 1.4), 2); local = t - k * 1.4
            sc = scr[k].copy()
            if local > 1.15 and k < 2:
                a = ease((local - 1.15) / 0.25)
                off = int(300 * a)
                sc = Image.new("RGB", (300, 600)); sc.paste(scr[k], (-off, 0)); sc.paste(scr[k + 1], (300 - off, 0))
            m = Image.new("L", (300, 600), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 300, 600), 36, fill=255)
            img.paste(sc, (int(px + 10), py + 10), m)
            d.rounded_rectangle((px + 115, py + 20, px + 215, py + 40), 10, fill=(15, 15, 20))
            heads = ["Планируй.", "Анализируй.", "Успевай всё."]
            a = ease((local) / 0.4)
            d.text((120 - (1 - a) * 80, 300), heads[k], font=font(FB, 64), fill=(255, 255, 255), anchor="lm")
            d.text((120, 380), "Приложение FocusDo", font=font(FR, 30), fill=(190, 200, 230), anchor="lm")
        else:
            img = Image.new("RGB", (W, H), (20, 20, 35)); d = ImageDraw.Draw(img)
            k = ease_back((t - 4.3) / 0.5)
            r = 70 * k
            d.rounded_rectangle((W / 2 - r, 230 - r, W / 2 + r, 230 + r), int(30 * k) + 1, fill=(90, 120, 255))
            if k > 0.5: d.line([(W / 2 - 30, 230), (W / 2 - 5, 258), (W / 2 + 35, 200)], fill="white", width=10)
            ctext(d, (W / 2, 380), "FocusDo", font(FB, 72), (255, 255, 255))
            b = ease((t - 4.8) / 0.4)
            if b > 0:
                d.rounded_rectangle((W / 2 - 190, 470, W / 2 + 190, 550), 40, fill=lerpc((20, 20, 35), (60, 190, 130), b))
                ctext(d, (W / 2, 510), "Скачать бесплатно", font(FB, 30), (255, 255, 255))
        return img
    render("07_product_promo", fr, 6, 7, "Промо продукта")

# ---------------------------------------------------------------- 8 3D
def s8():
    rnd = np.random.default_rng(3)
    n = 2600
    gold = math.pi * (3 - math.sqrt(5))
    idx = np.arange(n); y = 1 - 2 * idx / (n - 1); r = np.sqrt(1 - y * y); th = gold * idx
    sph = np.stack([np.cos(th) * r, y, np.sin(th) * r], 1)
    # "continents" via noise-ish function
    land = (np.sin(sph[:, 0] * 4) + np.sin(sph[:, 1] * 5 + 1) + np.sin(sph[:, 2] * 3 + 2)) > 0.6
    stars = rnd.uniform(-1, 1, (500, 3)) * [W, H, 1]
    def fr(t, i):
        img = Image.new("RGB", (W, H), (4, 4, 14)); d = ImageDraw.Draw(img)
        for sx, sy, sz in stars:
            x = (sx + t * 30 * (sz + 1.2)) % W; yv = (sy + H) % H
            b = int(120 + 120 * (sz + 1) / 2)
            d.point((x, yv), fill=(b, b, b))
        a = t * 0.6; tilt = 0.4
        ca, sa = math.cos(a), math.sin(a)
        p = sph.copy()
        x = p[:, 0] * ca + p[:, 2] * sa; z = -p[:, 0] * sa + p[:, 2] * ca; yy = p[:, 1]
        y2 = yy * math.cos(tilt) - z * math.sin(tilt); z2 = yy * math.sin(tilt) + z * math.cos(tilt)
        R = 220; cx, cy = W / 2, H / 2 + 20
        # glow
        glow = Image.new("RGB", (W, H)); gd = ImageDraw.Draw(glow)
        gd.ellipse((cx - R - 40, cy - R - 40, cx + R + 40, cy + R + 40), fill=(30, 60, 140))
        img = Image.blend(img, Image.composite(glow, img, glow.convert("L").point(lambda v: 255 if v else 0)).filter(ImageFilter.GaussianBlur(40)), 0.7)
        d = ImageDraw.Draw(img)
        # orbits (back halves first)
        def orbit(rad, speed, col, phase, front):
            pts = []
            for k in range(121):
                ang = k / 120 * 2 * math.pi
                ox, oz = math.cos(ang) * rad, math.sin(ang) * rad
                oy2 = -oz * math.sin(tilt + 0.25); oz2 = oz * math.cos(tilt + 0.25)
                pts.append((cx + ox * R, cy + oy2 * R, oz2))
            for k in range(120):
                if (pts[k][2] > 0) == front:
                    d.line([pts[k][:2], pts[k + 1][:2]], fill=col, width=2)
            ang = t * speed + phase
            ox, oz = math.cos(ang) * rad, math.sin(ang) * rad
            oy2 = -oz * math.sin(tilt + 0.25); oz2 = oz * math.cos(tilt + 0.25)
            if (oz2 > 0) == front:
                mr = 14
                d.ellipse((cx + ox * R - mr, cy + oy2 * R - mr, cx + ox * R + mr, cy + oy2 * R + mr), fill=col)
        orbs = [(1.5, 1.2, (255, 80, 200), 0), (1.9, -0.8, (80, 255, 220), 2)]
        for o in orbs: orbit(*o, front=False)
        order = np.argsort(-z2)
        for k in order:
            if z2[k] > 0.15: continue  # back side hidden (z positive = away)
            depth = clamp((-z2[k] + 0.15) / 1.15)
            if land[k]: c = (int(60 + 160 * depth), int(200 * depth + 40), int(120 * depth + 40)); s = 2.6
            else: c = (int(30 * depth + 10), int(110 * depth + 20), int(230 * depth + 25)); s = 1.8
            px, py = cx + x[k] * R, cy + y2[k] * R
            d.ellipse((px - s, py - s, px + s, py + s), fill=c)
        for o in orbs: orbit(*o, front=True)
        ctext(d, (W / 2, 80), "ИНТРО КАНАЛА", font(FB, 40), (200, 220, 255))
        return img
    render("08_3d_scene", fr, 6, 8, "3D-сцена")

# ---------------------------------------------------------------- 9 code typing
def s9():
    code = [
        [("def ", "kw"), ("greet", "fn"), ("(name):", "tx")],
        [("    return ", "kw"), ("f\"Привет, {name}!\"", "st")],
        [("", "tx")],
        [("for ", "kw"), ("n ", "tx"), ("in ", "kw"), ("[", "tx"), ("\"Аня\"", "st"), (", ", "tx"), ("\"Тимур\"", "st"), ("]:", "tx")],
        [("    print", "fn"), ("(greet(n))", "tx")],
    ]
    colors = {"kw": (198, 120, 221), "fn": (97, 175, 239), "st": (152, 195, 121), "tx": (220, 223, 228)}
    total = sum(len(s) for ln in code for s, _ in ln) + len(code)
    def fr(t, i):
        img = vgrad((40, 44, 60), (25, 27, 38)); d = ImageDraw.Draw(img)
        x0, y0, x1, y1 = 140, 110, 1140, 640
        d.rounded_rectangle((x0 + 8, y0 + 12, x1 + 8, y1 + 12), 18, fill=(15, 16, 22))
        d.rounded_rectangle((x0, y0, x1, y1), 18, fill=(30, 33, 40))
        d.rounded_rectangle((x0, y0, x1, y0 + 46), 18, fill=(45, 48, 58)); d.rectangle((x0, y0 + 30, x1, y0 + 46), fill=(45, 48, 58))
        for k, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
            d.ellipse((x0 + 20 + k * 26, y0 + 15, x0 + 36 + k * 26, y0 + 31), fill=c)
        d.text(((x0 + x1) / 2, y0 + 23), "hello.py", font=font(FM, 18), fill=(170, 175, 190), anchor="mm")
        typed = int(clamp((t - 0.3) / 3.2) * total)
        f = font(FM, 30); lh = 46
        cnt = 0; cur = (x0 + 80, y0 + 90)
        for li, ln in enumerate(code):
            y = y0 + 90 + li * lh
            d.text((x0 + 50, y), str(li + 1), font=font(FM, 22), fill=(90, 95, 110), anchor="rm")
            x = x0 + 80
            for s, kind in ln:
                take = max(0, min(len(s), typed - cnt))
                if take: d.text((x, y), s[:take], font=f, fill=colors[kind], anchor="lm")
                if take: cur = (x + d.textlength(s[:take], font=f), y)
                x += d.textlength(s, font=f); cnt += len(s)
                if take < len(s): break
            if typed <= cnt: break
            cnt += 1
            if typed > cnt: cur = (x0 + 80, y0 + 90 + (li + 1) * lh)
        if t < 3.8 and int(t * 2.5) % 2 == 0:
            d.rectangle((cur[0] + 2, cur[1] - 17, cur[0] + 16, cur[1] + 17), fill=(220, 223, 228))
        if t > 3.8:
            ty = y0 + 90 + 5 * lh + 20
            d.line([(x0 + 20, ty), (x1 - 20, ty)], fill=(60, 64, 75), width=2)
            d.text((x0 + 40, ty + 35), "$ python hello.py", font=font(FM, 24), fill=(140, 145, 160), anchor="lm")
            if t > 4.3: d.text((x0 + 40, ty + 75), "Привет, Аня!", font=font(FMB, 26), fill=(152, 195, 121), anchor="lm")
            if t > 4.7: d.text((x0 + 40, ty + 112), "Привет, Тимур!", font=font(FMB, 26), fill=(152, 195, 121), anchor="lm")
        return img
    render("09_code_typing", fr, 6, 9, "Анимация кода")

# ---------------------------------------------------------------- 10 visualizer
def s10():
    sr = 44100; secs = 6; tt = np.arange(int(sr * secs)) / sr
    bpm = 120; beat = 60 / bpm
    x = np.zeros_like(tt)
    # kick
    for b in np.arange(0, secs, beat):
        m = (tt >= b) & (tt < b + 0.35); lt = tt[m] - b
        x[m] += 0.9 * np.sin(2 * np.pi * (50 + 120 * np.exp(-lt * 25)) * lt) * np.exp(-lt * 9)
    # hats
    rng = np.random.default_rng(0)
    for b in np.arange(beat / 2, secs, beat):
        m = (tt >= b) & (tt < b + 0.06); lt = tt[m] - b
        x[m] += 0.15 * rng.standard_normal(m.sum()) * np.exp(-lt * 60)
    # chords + bass
    prog = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]
    for k, ch in enumerate(prog * 2):
        st = k * beat * 2 * 0.75
        m = (tt >= st) & (tt < st + beat * 1.5); lt = tt[m] - st
        env = np.minimum(1, lt * 20) * np.exp(-lt * 1.2)
        for note in ch:
            fq = 440 * 2 ** ((note - 69) / 12)
            x[m] += 0.09 * env * (np.sin(2 * np.pi * fq * lt) + 0.3 * np.sin(4 * np.pi * fq * lt))
        fb = 440 * 2 ** ((ch[0] - 24 - 69) / 12)
        x[m] += 0.3 * env * np.sign(np.sin(2 * np.pi * fb * lt)) * 0.5
    fade = np.minimum(1, np.minimum(tt / 0.3, (secs - tt) / 0.5))
    x = x * fade * 0.8
    wav = os.path.join(WORK, "music.wav"); write_wav(wav, x, sr)
    NB = 96
    smooth = np.zeros(NB)
    def fr(t, i):
        nonlocal smooth
        img = Image.new("RGB", (W, H), (8, 6, 18)); d = ImageDraw.Draw(img)
        c = int(t * sr); win = x[max(0, c - 2048):c + 2048]
        if len(win) < 4096: win = np.pad(win, (0, 4096 - len(win)))
        sp = np.abs(np.fft.rfft(win * np.hanning(4096)))[:2000]
        bands = np.array([sp[int(4 * 1.06 ** k):int(4 * 1.06 ** (k + 1)) + 1].mean() for k in range(NB)])
        bands = np.log1p(bands) / 4
        smooth = np.maximum(bands, smooth * 0.82)
        energy = float(np.sqrt(np.mean(win[1800:2300] ** 2)))
        cx, cy = W / 2, H / 2
        base = 140 + energy * 90
        for k in range(NB):
            for side in (1, -1):
                ang = -math.pi / 2 + side * (k + 0.5) / NB * math.pi
                L = 12 + min(smooth[k], 1.6) * 150
                col = lerpc((80, 200, 255), (255, 60, 180), k / NB)
                x1, y1 = cx + math.cos(ang) * base, cy + math.sin(ang) * base
                x2, y2 = cx + math.cos(ang) * (base + L), cy + math.sin(ang) * (base + L)
                d.line([(x1, y1), (x2, y2)], fill=col, width=6)
        r = base - 12
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(40, 20, 70))
        rr = r - 10
        cover = vgrad((255, 90, 150), (90, 60, 255), int(rr * 2), int(rr * 2))
        m = Image.new("L", cover.size, 0); ImageDraw.Draw(m).ellipse((0, 0, rr * 2, rr * 2), fill=255)
        img.paste(cover, (int(cx - rr), int(cy - rr)), m)
        d = ImageDraw.Draw(img)
        ctext(d, (cx, cy - 12), "NIGHT", font(FB, 34), (255, 255, 255))
        ctext(d, (cx, cy + 26), "DRIVE", font(FB, 34), (255, 255, 255))
        d.text((60, H - 60), "Artist — Night Drive", font=font(FB, 26), fill=(230, 230, 240), anchor="lm")
        pw = 300; d.rounded_rectangle((W - 60 - pw, H - 64, W - 60, H - 56), 4, fill=(60, 50, 80))
        d.rounded_rectangle((W - 60 - pw, H - 64, W - 60 - pw + pw * t / secs, H - 56), 4, fill=(255, 90, 170))
        return img
    render("10_audio_visualizer", fr, 6, 10, "Аудиовизуализатор", audio=wav)

if __name__ == "__main__":
    which = sys.argv[2:] or [str(k) for k in range(1, 11)]
    for k in which: globals()[f"s{k}"]()
