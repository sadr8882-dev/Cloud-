"""Explainer short: the Kola Superdeep Borehole. Flat outlined illustration style, chapter badges,
word-by-word captions with the spoken word highlighted, depth ruler, cross-sections.
usage: python3 kola.py [--preview]   (run from this folder)
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cartoon'))
from engine import *
from engine import _halo

PREVIEW = '--preview' in sys.argv
INKC = rgb('#141826')
YEL = rgb('#ffd23f')
WHITE = (1, 1, 1)
SKY = rgb('#9fd3f0')


def fs(ctx, col, w=6, a=1.0):
    """fill + dark outline (the house style)."""
    ctx.set_source_rgba(*col, a); ctx.fill_preserve()
    ctx.set_source_rgba(*INKC, a); ctx.set_line_width(w); ctx.stroke()


def otext(ctx, s, x, y, size, col, a=1.0, ow=10):
    """bold text with a dark outline."""
    ctx.new_path(); ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
    xb, yb, tw, th, _, _ = ctx.text_extents(s)
    ctx.move_to(x - tw / 2 - xb, y); ctx.text_path(s)
    ctx.set_source_rgba(*INKC, a); ctx.set_line_width(ow); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve()
    ctx.set_source_rgba(*col, a); ctx.fill(); ctx.new_path()


def label(ctx, s, x, y, size=40, bg=YEL, fg=None, a=1.0):
    """yellow tag with outline, centred on (x, y)."""
    if a <= 0: return
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
    tw = ctx.text_extents(s)[2]
    rrect(ctx, x - tw / 2 - 22, y - size * 0.95, tw + 44, size * 1.4, 12); fs(ctx, bg, 5, a)
    text(ctx, s, x, y, size, fg or INKC, a=a)


def chapter(ctx, n, title, a=1.0):
    if a <= 0: return
    rrect(ctx, 300, 120, 480, 150, 22); fs(ctx, INKC, 6, a)
    text(ctx, f'CHAPTER {n}', 540, 175, 34, YEL, a=a)
    text(ctx, title, 540, 240, 52, WHITE, a=a)


def topbar(ctx, s):
    rrect(ctx, 40, 40, 330, 52, 12); ctx.set_source_rgba(*INKC, 0.75); ctx.fill()
    text(ctx, s, 205, 76, 28, WHITE)


def caption(ctx, s, p):
    """3-4 words at a time, the spoken word in yellow, outlined white text."""
    words = s.split()
    wts = [len(w_) + 2 for w_ in words]
    tot = sum(wts); acc = 0; cur = len(words) - 1
    for i, w_ in enumerate(wts):
        acc += w_
        if p * tot < acc: cur = i; break
    chunks, c = [], []
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(64)
    for i, w_ in enumerate(words):
        if c and (len(c) >= 4 or ctx.text_extents(' '.join(words[j] for j in c + [i]))[2] > 900):
            chunks.append(c); c = []
        c.append(i)
    chunks.append(c)
    ch = next(c for c in chunks if cur in c)
    sp = ctx.text_extents(' ')[4] + 6
    ws = [ctx.text_extents(words[i])[4] for i in ch]
    x = W / 2 - (sum(ws) + sp * (len(ch) - 1)) / 2
    for i, wd in zip(ch, ws):
        col = YEL if i == cur else WHITE
        ctx.new_path(); ctx.move_to(x, 1640); ctx.text_path(words[i])
        ctx.set_source_rgb(*INKC); ctx.set_line_width(12); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve()
        ctx.set_source_rgb(*col); ctx.fill(); ctx.new_path()
        x += wd + sp


# ---------------------------------------------------------------- props
STRATA = [('#c9a36b', 0), ('#b07a4f', 0.18), ('#d58b8b', 0.36), ('#9b8a7a', 0.56), ('#6f6470', 0.78)]


def strata(ctx, y0, y1, wobble=0.0, t=0.0):
    for i, (c, f) in enumerate(STRATA):
        ya = y0 + (y1 - y0) * f
        ctx.move_to(0, ya)
        for x in range(0, W + 60, 60):
            ctx.line_to(x, ya + math.sin(x * 0.01 + i * 1.7) * 14)
        ctx.line_to(W, y1); ctx.line_to(0, y1); ctx.close_path(); fs(ctx, rgb(c), 5)
    rnd = np.random.default_rng(7)
    for _ in range(40):
        x, y = rnd.random() * W, y0 + 40 + rnd.random() * (y1 - y0 - 60)
        ellipse(ctx, x, y, 10 + rnd.random() * 14, 7 + rnd.random() * 8); fs(ctx, (0, 0, 0), 3, 0.12)


def surface(ctx, gy=560, rig=True):
    ctx.rectangle(0, 0, W, gy); ctx.set_source_rgb(*SKY); ctx.fill()
    for (x, y, s) in [(180, 180, 1.0), (760, 120, 0.8), (920, 300, 0.6)]:
        for dx, r in [(-50, 40), (0, 58), (55, 42)]:
            ellipse(ctx, x + dx * s, y, r * s, r * s * 0.8); fs(ctx, WHITE, 5)
    ctx.move_to(0, gy - 10)
    for x in range(0, W + 90, 90):
        ctx.line_to(x, gy - 18 + math.sin(x * 0.03) * 8)
    ctx.line_to(W, gy + 20); ctx.line_to(0, gy + 20); ctx.close_path(); fs(ctx, rgb('#f2f6fa'), 5)
    if rig:
        ctx.move_to(490, gy - 10); ctx.line_to(525, gy - 330); ctx.line_to(555, gy - 330); ctx.line_to(590, gy - 10); ctx.close_path()
        fs(ctx, rgb('#d9483b'), 6)
        for k in range(5):
            y = gy - 40 - k * 60
            ctx.move_to(500 + k * 5, y); ctx.line_to(580 - k * 5, y - 40); stroke(ctx, INKC, 4)
        rrect(ctx, 420, gy - 90, 70, 80, 8); fs(ctx, rgb('#7a8796'), 5)


def hole(ctx, x, y0, y1, w=10):
    if y1 <= y0: return
    ctx.rectangle(x - w / 2, y0, w, y1 - y0); fs(ctx, rgb('#0c0e16'), 3)


def globe(ctx, cx, cy, r, t=0.0):
    ellipse(ctx, cx, cy, r, r); fs(ctx, rgb('#3a8fd9'), 8)
    ctx.save(); ellipse(ctx, cx, cy, r, r); ctx.clip()
    for (dx, dy, rx, ry, a) in [(-0.2, -0.55, 0.75, 0.32, 0.2), (0.35, -0.1, 0.35, 0.45, -0.3), (-0.45, 0.25, 0.28, 0.4, 0.4),
                                (0.0, -0.92, 0.9, 0.18, 0)]:
        ctx.save(); ctx.translate(cx + dx * r, cy + dy * r); ctx.rotate(a); ellipse(ctx, 0, 0, rx * r, ry * r); ctx.restore()
        fs(ctx, rgb('#6cc072') if dy > -0.9 else rgb('#f2f6fa'), 6)
    ctx.restore()
    ellipse(ctx, cx, cy, r, r); stroke(ctx, INKC, 8)


def pin(ctx, x, y, s=1.0, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(0, 0); ctx.curve_to(-50, -60, -50, -120, 0, -120); ctx.curve_to(50, -120, 50, -60, 0, 0); fs(ctx, rgb('#e84a3c'), 6, a)
    ellipse(ctx, 0, -78, 16, 16); fs(ctx, WHITE, 4, a)
    ctx.restore()


def ruler(ctx, x, y0, y1, km, ticks=(0, 2, 4, 6, 8, 10, 12)):
    ctx.move_to(x, y0); ctx.line_to(x, y1); stroke(ctx, WHITE, 6)
    for k in ticks:
        y = y0 + (y1 - y0) * k / km
        ctx.move_to(x - 18, y); ctx.line_to(x + 18, y); stroke(ctx, WHITE, 5)
        text(ctx, f'{k} km', x + 34, y + 12, 30, WHITE, align='left')


def year_badge(ctx, yr):
    rrect(ctx, 760, 120, 280, 110, 18); fs(ctx, WHITE, 6)
    text(ctx, str(int(yr)), 900, 200, 70, INKC)


def fossil(ctx, x, y, r, kind, glow=0.0):
    if glow > 0: _halo(ctx, x, y, r * 2.4, (1, 0.9, 0.4), 0.55 * glow)
    if kind == 0:
        ctx.new_path()
        for k in range(60):
            a = k * 0.32; rr = r * (0.15 + k / 70)
            ctx.line_to(x + math.cos(a) * rr, y + math.sin(a) * rr)
        stroke(ctx, rgb('#f3e3c0'), 6)
    elif kind == 1:
        ellipse(ctx, x, y, r, r * 0.7); fs(ctx, rgb('#f3e3c0'), 5)
        for k in range(6):
            a = k * math.pi / 3; ctx.move_to(x, y); ctx.line_to(x + math.cos(a) * r, y + math.sin(a) * r * 0.7); stroke(ctx, INKC, 3)
    else:
        for k in range(4):
            ellipse(ctx, x - r * 0.6 + k * r * 0.4, y, r * 0.3, r * 0.3); fs(ctx, rgb('#f3e3c0'), 4)


def thermo(ctx, x, val, maxv, col, lab, a=1.0):
    y0, y1 = 520, 1320
    rrect(ctx, x - 45, y0, 90, y1 - y0, 45); fs(ctx, WHITE, 7)
    h = (y1 - y0 - 40) * val / maxv
    rrect(ctx, x - 25, y1 - 20 - h, 50, h, 25); ctx.set_source_rgb(*col); ctx.fill()
    ellipse(ctx, x, y1 + 40, 85, 85); fs(ctx, col, 7)
    text(ctx, f'{int(val)}°C', x, y0 - 40, 66, col)
    label(ctx, lab, x, y1 + 200, 38)


def earth_section(ctx, cx, cy, r):
    ellipse(ctx, cx, cy, r, r); fs(ctx, rgb('#7a5a46'), 6)
    ellipse(ctx, cx, cy, r * 0.985, r * 0.985); fs(ctx, rgb('#e2703a'), 4)
    ellipse(ctx, cx, cy, r * 0.55, r * 0.55); fs(ctx, rgb('#f2a33a'), 5)
    ellipse(ctx, cx, cy, r * 0.19, r * 0.19); fs(ctx, rgb('#ffd23f'), 5)


# ---------------------------------------------------------------- shots
GY = 560


def shot_hook(ctx, t, T):
    surface(ctx, GY)
    strata(ctx, GY + 15, H)
    d = seg(t, 0.4, T - 0.6)
    hole(ctx, 540, GY - 10, lerp(GY, 1880, d), 12)
    label(ctx, 'THE DEEPEST HOLE ON EARTH', 540, 1450, 48, a=seg(t, 0.2, 0.5))
    if t > 2.8:
        a = seg(t, 2.8, 3.2)
        ctx.move_to(470, 900); ctx.line_to(528, 900); stroke(ctx, INKC, 6, a); ctx.move_to(552, 900); ctx.line_to(610, 900); stroke(ctx, INKC, 6, a)
        label(ctx, '23 cm wide', 760, 920, 40, bg=WHITE, a=a)
    topbar(ctx, 'KOLA SUPERDEEP')


def shot_title(ctx, t, T):
    ctx.set_source_rgb(*rgb('#16294a')); ctx.paint()
    stars(ctx, 0, 0, W, H, seed=5, n=90)
    s = lerp(0.8, 1.0, seg(t, 0, 1.2))
    globe(ctx, 540, 900, 380 * s, t)
    pin(ctx, 600, 900 - 380 * s * 0.78, 1.0, a=seg(t, 1.0, 1.3))
    label(ctx, 'KOLA PENINSULA · RUSSIA', 540, 1440, 44, a=seg(t, 1.3, 1.6))
    year_badge(ctx, 1970) if t > 2.0 else None
    otext(ctx, 'KOLA', 540, 330, 120, YEL, a=seg(t, 0.1, 0.4))
    otext(ctx, 'SUPERDEEP BOREHOLE', 540, 420, 66, WHITE, a=seg(t, 0.2, 0.5))


def shot_depth(ctx, t, T):
    ctx.set_source_rgb(*rgb('#1d3b66')); ctx.paint()
    y0, y1, km = 380, 1460, 13.0
    ruler(ctx, 110, y0, y1, km)
    d = 12.262 * seg(t, 0.6, T - 1.2)
    ctx.rectangle(330, y0, 420, y1 - y0); ctx.set_source_rgba(1, 1, 1, 0.05); ctx.fill()
    hole(ctx, 540, y0, y0 + (y1 - y0) * d / km, 14)
    ym = y0 + (y1 - y0) * 10.99 / km
    a = seg(t, 1.6, 2.0)
    ctx.set_dash([18, 14]); ctx.move_to(200, ym); ctx.line_to(1040, ym); stroke(ctx, rgb('#7ec8ff'), 5, a); ctx.set_dash([])
    label(ctx, 'MARIANA TRENCH · 11 km', 820, ym - 30, 32, bg=rgb('#7ec8ff'), a=a)
    if d > 12.2:
        label(ctx, '12,262 m', 540, y1 + 90, 56)
    year_badge(ctx, lerp(1970, 1989, seg(t, 0.6, T - 1.2)))
    chapter(ctx, 1, 'HOW DEEP', a=seg(t, 0, 0.3))


def shot_fossils(ctx, t, T):
    ctx.set_source_rgb(*rgb('#9b8a7a')); ctx.paint()
    rnd = np.random.default_rng(3)
    for _ in range(70):
        x, y = rnd.random() * W, rnd.random() * H
        ellipse(ctx, x, y, 14 + rnd.random() * 40, 10 + rnd.random() * 24); fs(ctx, rgb('#8a7a6b'), 4)
    pts = [(300, 700, 70, 0), (720, 640, 60, 1), (520, 980, 80, 0), (250, 1150, 50, 2), (820, 1080, 65, 1), (600, 1320, 55, 2)]
    for i, (x, y, r, k) in enumerate(pts):
        g = seg(t, 0.8 + i * 0.35, 1.2 + i * 0.35)
        if g > 0: fossil(ctx, x, y, r * (0.6 + 0.4 * g), k, glow=g)
    label(ctx, '6 km DOWN', 540, 470, 48, a=seg(t, 0.3, 0.6))
    label(ctx, '24 ancient species', 540, 1490, 44, bg=WHITE, a=seg(t, 3.0, 3.4))
    chapter(ctx, 2, 'WHAT THEY FOUND', a=seg(t, 0, 0.3))


def shot_water(ctx, t, T):
    ctx.set_source_rgb(*rgb('#6f6470')); ctx.paint()
    for k in range(9):
        x0 = 80 + k * 115
        ctx.move_to(x0, 300)
        for j in range(12):
            ctx.line_to(x0 + math.sin(j * 1.9 + k) * 40, 300 + j * 100)
        stroke(ctx, rgb('#4d4552'), 8)
    for k in range(14):
        ph = (t * 0.5 + k * 0.37) % 1
        x = 100 + (k * 151) % 880; y = 380 + ((k * 97) % 900) + ph * 120
        ctx.move_to(x, y - 34); ctx.curve_to(x + 26, y, x + 22, y + 24, x, y + 24); ctx.curve_to(x - 22, y + 24, x - 26, y, x, y - 34)
        fs(ctx, rgb('#5ec2ff'), 4, seg(t, 0.5 + k * 0.1, 0.8 + k * 0.1) * (1 - ph * 0.6))
    for k in range(5):                                         # pressure arrows
        y = 520 + k * 200
        ctx.move_to(20, y); ctx.line_to(90, y); stroke(ctx, YEL, 10); ctx.move_to(1060, y); ctx.line_to(990, y); stroke(ctx, YEL, 10)
    label(ctx, 'WATER, 7+ km DOWN', 540, 300, 46, bg=rgb('#5ec2ff'), a=seg(t, 0.3, 0.6))
    topbar(ctx, 'CH.2 · WHAT THEY FOUND')


def shot_basalt(ctx, t, T):
    ctx.set_source_rgb(*rgb('#1d3b66')); ctx.paint()
    ctx.rectangle(140, 420, 800, 520); fs(ctx, rgb('#d58b8b'), 6)
    text(ctx, 'GRANITE', 540, 700, 64, INKC)
    a = seg(t, 0.8, 1.2)
    ctx.set_dash([22, 14]); ctx.rectangle(140, 940, 800, 420); stroke(ctx, WHITE, 6, a); ctx.set_dash([])
    text(ctx, 'BASALT?', 540, 1180, 64, WHITE, a=a * 0.7)
    label(ctx, 'EXPECTED AT 7 km', 540, 1020, 40, a=a)
    x = seg(t, 2.6, 3.0)
    if x > 0:
        ctx.move_to(220, 980); ctx.line_to(220 + 640 * x, 980 + 340 * x); stroke(ctx, rgb('#e84a3c'), 22)
        ctx.move_to(860, 980); ctx.line_to(860 - 640 * x, 980 + 340 * x); stroke(ctx, rgb('#e84a3c'), 22)
    label(ctx, 'NEVER FOUND', 540, 1470, 52, bg=rgb('#e84a3c'), fg=WHITE, a=seg(t, 3.0, 3.3))
    topbar(ctx, 'CH.2 · WHAT THEY FOUND')


def shot_heat(ctx, t, T):
    ctx.set_source_rgb(*rgb('#3a1f2a')); ctx.paint()
    thermo(ctx, 330, 100 * seg(t, 0.6, 1.6), 200, rgb('#5ec2ff'), 'EXPECTED')
    thermo(ctx, 750, 180 * seg(t, 2.0, 3.4), 200, rgb('#e84a3c'), 'REAL')
    chapter(ctx, 3, 'WHY THEY STOPPED', a=seg(t, 0, 0.3))


def shot_plastic(ctx, t, T):
    ctx.set_source_rgb(*rgb('#6f6470')); ctx.paint()
    close = seg(t, 1.0, T - 0.5)
    for side in (-1, 1):
        ctx.move_to(540 + side * 600, 300); ctx.line_to(540 + side * 140, 300)
        for y in range(300, 1500, 40):
            bulge = math.sin((y - 300) / 1200 * math.pi) * 110 * close + math.sin(y * 0.03 + t * 3) * 6 * close
            ctx.line_to(540 + side * (140 - bulge), y)
        ctx.line_to(540 + side * 600, 1500); ctx.close_path(); fs(ctx, rgb('#c98a5a'), 6)
    ctx.rectangle(520, 300, 40, 1050 - 300 * close); fs(ctx, rgb('#9aa6b3'), 5)        # drill string
    y = 1350 - 300 * close
    ctx.move_to(490, y); ctx.line_to(590, y); ctx.line_to(540, y + 90); ctx.close_path(); fs(ctx, rgb('#ffd23f'), 5)
    label(ctx, 'ROCK FLOWS LIKE PLASTIC', 380, 220, 38, a=seg(t, 0.4, 0.7))
    if t > T - 1.2: year_badge(ctx, 1992)
    topbar(ctx, 'CH.3 · WHY THEY STOPPED')


def shot_scale(ctx, t, T):
    ctx.set_source_rgb(*rgb('#0e1a33')); ctx.paint()
    stars(ctx, 0, 0, W, H, seed=8, n=80)
    z = lerp(14.0, 1.0, seg(t, 0.3, 3.0) ** 0.5)
    ctx.save(); ctx.translate(540, 700); ctx.scale(z, z); ctx.translate(-540, -585)
    earth_section(ctx, 540, 1000, 420)
    ctx.move_to(540, 580); ctx.line_to(540, 581); stroke(ctx, YEL, 8 / z)
    ctx.restore()
    a = seg(t, 2.6, 3.0)
    ctx.set_dash([16, 12]); ctx.move_to(540, 700); ctx.line_to(540, 1115); stroke(ctx, WHITE, 5, a); ctx.set_dash([])
    label(ctx, '6,371 km', 720, 930, 44, bg=WHITE, a=a)
    label(ctx, 'THE HOLE: 0.2%', 540, 480, 50, a=seg(t, 3.4, 3.8))
    topbar(ctx, 'SCALE')


def shot_cap(ctx, t, T):
    ctx.rectangle(0, 0, W, 900); ctx.set_source_rgb(*rgb('#c7d6e2')); ctx.fill()
    ctx.rectangle(0, 900, W, H - 900); fs(ctx, rgb('#f2f6fa'), 6)
    ctx.move_to(0, 880)
    for x in range(0, W + 120, 120):
        ctx.line_to(x, 880 - 60 - math.sin(x * 0.01) * 40)
    ctx.line_to(W, 900); ctx.line_to(0, 900); ctx.close_path(); fs(ctx, rgb('#8f9ba8'), 5)
    ellipse(ctx, 540, 1250, 330, 110); fs(ctx, rgb('#a8a49c'), 6)          # concrete
    ellipse(ctx, 540, 1230, 160, 56); fs(ctx, rgb('#8a4b2a'), 6)           # rusty cap
    for k in range(10):
        a = k * 0.63
        ellipse(ctx, 540 + math.cos(a) * 125, 1230 + math.sin(a) * 42, 9, 6); fs(ctx, rgb('#5a3018'), 2)
    ellipse(ctx, 500, 1215, 50, 14); ctx.set_source_rgba(1, 1, 1, 0.2); ctx.fill()
    for k in range(40):                                                    # snow
        x = (k * 173 + t * 40) % W; y = (k * 311 + t * 160) % 1600
        ellipse(ctx, x, y, 6, 6); ctx.set_source_rgba(1, 1, 1, 0.85); ctx.fill()
    label(ctx, 'TODAY', 540, 1040, 48, a=seg(t, 0.3, 0.6))


def shot_end(ctx, t, T):
    ctx.set_source_rgb(*rgb('#16294a')); ctx.paint()
    otext(ctx, 'FOLLOW', 540, 880, 130, YEL, a=seg(t, 0, 0.3))
    otext(ctx, 'for more deep facts', 540, 990, 60, WHITE, a=seg(t, 0.3, 0.6))


SHOTS = [
    (4.0, shot_hook), (3.6, shot_title), (5.4, shot_depth), (4.6, shot_fossils), (4.0, shot_water),
    (4.2, shot_basalt), (4.2, shot_heat), (4.6, shot_plastic), (4.6, shot_scale), (3.6, shot_cap), (2.2, shot_end),
]


def whoosh(mx, t0, amp=0.18):
    n = mx.rng.standard_normal(int(0.5 * SR)); tt = mx.tt(0.5)
    env = np.sin(np.pi * tt / 0.5) ** 2
    k = 40; n = np.convolve(n, np.ones(k) / k, 'same')
    mx.put(t0 - 0.25, n * env * amp * 6)


def pop(mx, t0, f=880, amp=0.18):
    tt = mx.tt(0.15); mx.put(t0, np.sin(2 * np.pi * f * tt) * np.exp(-tt * 30) * amp)


def music(mx, total):
    """calm pulsing pad: Am - F - C - G, plus a soft pluck on each beat (100 bpm)."""
    prog = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (261.6, 329.6, 392.0), (196.0, 246.9, 293.7)]
    bar = 2.4; t0 = 0.0; i = 0
    while t0 < total:
        tt = mx.tt(bar)
        ch = sum(np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.005 * tt) for f in prog[i % 4])
        env = np.minimum(1, tt / 0.4) * np.minimum(1, (bar - tt) / 0.4)
        mx.put(t0, ch * env * 0.03)
        for b in range(4):
            pt = mx.tt(0.3); f = prog[i % 4][b % 3] * 2
            mx.put(t0 + b * 0.6, np.sin(2 * np.pi * f * pt) * np.exp(-pt * 14) * 0.05)
        t0 += bar; i += 1


def sound(mx, S):
    total = sum(d for d, _ in SHOTS)
    music(mx, total)
    for s in S[1:]: whoosh(mx, s)
    mx.drone(S[0] + 0.4, 3.0, 0.06, 45)
    for k in range(6): pop(mx, S[3] + 0.8 + k * 0.35, 700 + k * 90)
    mx.sting(S[5] + 2.6, 0.35)
    mx.riser(S[6] + 2.0, 1.5, 0.2)
    mx.creak(S[7] + 1.0, 2.5, 0.12)


VO = [
    (0, 0.2, "The deepest hole humans ever dug is twelve kilometres deep. And only twenty-three centimetres wide."),
    (1, 0.2, "In 1970, Soviet scientists started drilling here, on the Kola Peninsula, near the Arctic."),
    (2, 0.3, "It took nineteen years to reach twelve thousand two hundred and sixty-two metres. Deeper than the deepest point of the ocean."),
    (3, 0.3, "Six kilometres down, inside solid rock, they found fossils of tiny ocean plankton. Twenty-four ancient species."),
    (4, 0.2, "Even deeper, there was water. Squeezed out of the rock by crushing pressure."),
    (5, 0.2, "They expected to hit basalt at seven kilometres. It was never there."),
    (6, 0.3, "And the heat. They expected one hundred degrees at the bottom. They got one hundred and eighty."),
    (7, 0.2, "At that heat, rock flows almost like plastic. The hole kept closing. In 1992, they stopped."),
    (8, 0.2, "The centre of the Earth is six thousand three hundred and seventy-one kilometres down. They scratched zero point two percent."),
    (9, 0.2, "Today, the deepest hole on Earth is sealed with a small, rusty metal cap."),
]

if __name__ == '__main__':
    print('duration', render(SHOTS, sound, 'out.mp4', preview=PREVIEW, vo=VO, caption=caption, speed=1.05))
