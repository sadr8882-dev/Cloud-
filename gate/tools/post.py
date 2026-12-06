# frames (render/frames) + audio/mix.wav -> the_gate.mp4 : upscale 1080x1920, bloom, grade, vignette, grain, flashes, captions, title card
import numpy as np, subprocess, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
W, H, FPS, NF, TOTAL = 1080, 1920, 30, 1680, 60.0
FR = f'{R}/render/frames'; OUT = sys.argv[1] if len(sys.argv) > 1 else f'{R}/the_gate.mp4'
ONLY = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else None    # test: write stills at these times
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'; SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
CAP = [(.6, 5.4, 'Every hundred years... the sky above Elden Rock breaks open.'), (9.6, 11.2, 'And something comes through.'),
       (16.6, 20.6, 'Kai was just a boy. But someone had to pick up the sword.'), (40.8, 43.4, 'The knight fell. And under the helmet...'),
       (43.8, 46.4, '...was his own face. Older.'), (46.6, 49.0, '"Now... it\'s your turn."'), (51.0, 54.8, "The gate doesn't keep monsters out... It makes them.")]
FLASH = [(14.0, .35, (1, .45, .35)), (22.4, .4, (.7, .85, 1)), (35.2, .3, (.85, .9, 1)), (37.4, .5, (1, 1, 1)), (52.2, .3, (1, .35, .3)), (55.0, .6, (1, .95, 1))]
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
VIG = np.clip(1 - .5 * np.clip(r - .5, 0, 1) ** 1.5, 0, 1)[..., None].astype(np.float32)
rng = np.random.default_rng(3); GR = [rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]
fcap = ImageFont.truetype(SANS, 44)

def wrap(d, txt, font, maxw):
    words, lines, cur = txt.split(), [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if d.textlength(t, font=font) > maxw and cur: lines.append(cur); cur = w_
        else: cur = t
    return lines + [cur]
def caption(im, t):
    for a, b, txt in CAP:
        if a <= t < b:
            al = min(1, (t - a) / .2, (b - t) / .25); d = ImageDraw.Draw(im, 'RGBA')
            lines = wrap(d, txt, fcap, W * .84)
            for i, ln in enumerate(lines):
                w = d.textlength(ln, font=fcap); x = (W - w) / 2; y = H * .74 + i * 58
                d.text((x, y), ln, font=fcap, fill=(255, 255, 255, int(255 * al)), stroke_width=5, stroke_fill=(0, 0, 0, int(220 * al)))
    return im
def bloom(a):
    """a: float HxWx3 at render resolution -> adds a soft glow around bright areas"""
    lum = a.max(2, keepdims=True); m = np.clip((lum - .62) / .38, 0, 1) * a
    im = Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8))
    g1 = np.asarray(im.filter(ImageFilter.GaussianBlur(6))).astype(np.float32) / 255
    g2 = np.asarray(im.resize((im.width // 4, im.height // 4)).filter(ImageFilter.GaussianBlur(6)).resize(im.size, Image.BILINEAR)).astype(np.float32) / 255
    return a + .55 * g1 + .7 * g2
def grade(a):
    a = np.clip(a, 0, None); a = a / (1 + .15 * a)                    # gentle shoulder
    lift = np.array([.006, .004, .018], np.float32); a = a * .97 + lift  # cool blacks
    m = a.mean(2, keepdims=True); a = m + (a - m) * 1.12                 # saturation
    return np.clip((a - .5) * 1.06 + .5, 0, 1)
def title(t):
    k = t - 56.0; im = Image.new('RGB', (W, H), (4, 2, 8)); a = np.clip(k / .8, 0, 1)
    f = ImageFont.truetype(BOLD, 150); txt = 'THE GATE'
    lay = Image.new('RGBA', (W, 400)); d = ImageDraw.Draw(lay); w = d.textlength(txt, font=f)
    d.text(((W - w) / 2, 110), txt, font=f, fill=(255, 235, 245, 255))
    glow = lay.filter(ImageFilter.GaussianBlur(18)); ga = np.array(glow).astype(np.float32)
    ga[..., 0] = 255; ga[..., 1] = 40; ga[..., 2] = 120; ga[..., 3] *= 1.6 * (.8 + .2 * np.sin(k * 6))
    base = im.convert('RGBA'); y0 = int(H * .36)
    base.alpha_composite(Image.fromarray(np.clip(ga, 0, 255).astype(np.uint8)), (0, y0)); base.alpha_composite(lay, (0, y0))
    fs = ImageFont.truetype(SANS, 40); d2 = ImageDraw.Draw(base); s2 = 'every hundred years...'; w2 = d2.textlength(s2, font=fs)
    d2.text(((W - w2) / 2, y0 + 330), s2, font=fs, fill=(180, 160, 200, int(255 * np.clip((k - 1.2) / .8, 0, 1))))
    arr = np.asarray(base.convert('RGB')).astype(np.float32) * a * (1 - np.clip((k - 3.4) / .6, 0, 1))
    return Image.fromarray(arr.astype(np.uint8))

def frame(i):
    t = i / FPS
    if i < NF:
        src = Image.open(f'{FR}/f_{i:05d}.jpg').convert('RGB')
        a = np.asarray(src).astype(np.float32) / 255
        a = grade(bloom(a))
        im = Image.fromarray((a * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)
        a = np.asarray(im).astype(np.float32) / 255 * VIG
        g = np.asarray(Image.fromarray(GR[i % 6]).resize((W, H), Image.BILINEAR))[..., None]; a = a + g * .022
        for t0, d, col in FLASH:
            if t0 <= t < t0 + d: k = 1 - (t - t0) / d; a = a + (np.array(col, np.float32) - a) * (k ** 2) * .85
        if t < .6: a *= t / .6
        if t > 55.4: a *= max(0, 1 - (t - 55.4) / .6)
        im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    else:
        im = title(t)
    return caption(im, t)

if ONLY:
    for t in ONLY: frame(int(t * FPS)).save(OUT.replace('#', f'{t:05.2f}'))
    sys.exit()
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-i', f'{R}/audio/mix.wav', '-c:v', 'libx264', '-preset', 'slow', '-crf', '22', '-maxrate', '10M', '-bufsize', '20M', '-pix_fmt', 'yuv420p',
                       '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(int(TOTAL * FPS)): ff.stdin.write(frame(i).tobytes())
ff.stdin.close(); ff.wait(); print('->', OUT, os.path.getsize(OUT) // 1e6, 'MB')
