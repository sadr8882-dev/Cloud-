# frames (render/frames) + audio/mix.wav -> reflection.mp4 : upscale 1080x1920, grain, vignette, captions, flash, title card
import numpy as np, subprocess, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
W, H, FPS, NF, TOTAL = 1080, 1920, 30, 1620, 59.0
FR = f'{R}/render/frames'; OUT = sys.argv[1] if len(sys.argv) > 1 else f'{R}/reflection.mp4'
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'; SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
CAP = [(1.0, 2.9, 'She always walked home this way.'), (13.6, 16.3, 'But tonight... her reflection was late.'),
       (27.2, 29.2, "It wasn't copying her anymore."), (45.6, 47.4, 'And it was smiling.'), (55.6, 57.3, "Don't look down.")]
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
VIG = np.clip(1 - .55 * np.clip(r - .45, 0, 1) ** 1.6, 0, 1)[..., None].astype(np.float32)
rng = np.random.default_rng(7); GR = [rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(8)]
fcap = ImageFont.truetype(SANS, 46)
# 2D rain streaks on top of the render (the 3D drops are too thin to read at this resolution)
NR = 420; DR = np.stack([rng.uniform(0, W, NR), rng.uniform(-H, H, NR), rng.uniform(55, 95, NR), rng.uniform(30, 80, NR), rng.uniform(25, 70, NR)], 1)
def rain(im, i):
    lay = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(lay)
    for x0, y0, v, ln, al in DR:
        y = (y0 + v * i) % (2 * H) - H * .5; x = (x0 + .12 * v * i) % W
        d.line([(x, y), (x + .12 * ln, y + ln)], fill=(200, 210, 225, int(al)), width=2)
    return Image.alpha_composite(im.convert('RGBA'), lay.filter(ImageFilter.GaussianBlur(.8))).convert('RGB')
def caption(im, t):
    for a, b, txt in CAP:
        if a <= t < b:
            al = min(1, (t - a) / .2, (b - t) / .25); d = ImageDraw.Draw(im, 'RGBA')
            w = d.textlength(txt, font=fcap); x = (W - w) / 2; y = H * .78
            for ox, oy in ((-2, 2), (2, 2), (0, 3), (0, -1)): d.text((x + ox, y + oy), txt, font=fcap, fill=(0, 0, 0, int(200 * al)))
            d.text((x, y), txt, font=fcap, fill=(235, 235, 230, int(255 * al)))
    return im
def title(t):
    im = Image.new('RGB', (W, H)); k = t - 54.0
    a = np.clip((k - .05) / .9, 0, 1); flick = 0 if (1.2 < k < 1.28 or 3.1 < k < 3.16) else 1
    f = ImageFont.truetype(BOLD, 80); txt = 'R E F L E C T I O N'
    layer = Image.new('RGBA', (W, 300)); d = ImageDraw.Draw(layer); w = d.textlength(txt, font=f)
    d.text(((W - w) / 2, 40), txt, font=f, fill=(225, 228, 232, 255))
    ref = layer.transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(3))
    ra = np.array(ref).astype(np.float32); ra[..., 3] *= np.linspace(.45, 0, 300)[:, None]; ref = Image.fromarray(ra.astype(np.uint8))
    y0 = int(H * .42); base = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    base.alpha_composite(layer, (0, y0)); base.alpha_composite(ref, (0, y0 + 128))
    arr = np.array(base.convert('RGB')).astype(np.float32) * a * flick
    return Image.fromarray(arr.astype(np.uint8))
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-i', f'{R}/audio/mix.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
                       '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(int(TOTAL * FPS)):
    t = i / FPS
    if i < NF:
        im = Image.open(f'{FR}/f_{i:05d}.jpg').convert('RGB').resize((W, H), Image.LANCZOS)
        a = np.asarray(im).astype(np.float32) / 255
        a = a * VIG
        g = np.asarray(Image.fromarray(GR[i % 8]).resize((W, H), Image.BILINEAR))[..., None]
        a = a + g * (.035 + .03 * (1 - a.mean()))
        if t < .8: a *= t / .8
        if 53.18 <= t < 53.4: a = a + (1 - a) * (1 - (t - 53.18) / .22) ** 2       # flash as the face rushes in
        if 52.6 <= t < 53.2 and int(t * 30) % 4 == 0: a = np.roll(a, 12, axis=1) * .9  # stutter glitch
        im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    else:
        im = title(t)
    if t < 53.95 or t > 54.5: im = rain(im, i)
    im = caption(im, t)
    ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait(); print('->', OUT, os.path.getsize(OUT) // 1e6, 'MB')
