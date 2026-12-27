"""Explainer short (HISTORY): the Antikythera mechanism. Flat outlined illustration style, chapter badges, year badges,
word-by-word captions. Detailed bronze gears (hand-cut triangular teeth), spiral dials, pin-and-slot kinematics, CT scan.
usage: python3 antikythera.py [--preview]   (run from this folder)
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cartoon'))
from engine import *
from engine import _halo
import kola as K
from kola import fs, otext, label, chapter, topbar, caption, year_badge, INKC, YEL, WHITE

PREVIEW = '--preview' in sys.argv
BR = rgb('#c98a3c'); BR_D = rgb('#7d4c1d'); BR_L = rgb('#f2c777'); PAT = rgb('#4aa58a')
SEA0 = rgb('#0f4a6e'); SEA1 = rgb('#04162a')
rnd0 = np.random.default_rng(11)


def badge(ctx, yr, x, y):
    rrect(ctx, x - 110, y - 52, 220, 80, 16); fs(ctx, WHITE, 6)
    text(ctx, str(int(yr)), x, y + 12, 56, INKC)


def lerp3(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))


# ------------------------------------------------------------------ detailed bronze gear
def gear(ctx, cx, cy, r, n, rot=0.0, spokes=4, hub=0.17, rim=0.13, a=1.0, patina=0.0, seed=1, arbor=True, col=BR):
    th = max(7.0, r * 0.075)
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot)
    ctx.new_path(); da = 2 * math.pi / n
    for i in range(n):
        a0 = i * da
        for (aa, rr) in ((a0 - da * 0.47, r - th), (a0, r), (a0 + da * 0.47, r - th)):
            ctx.line_to(math.cos(aa) * rr, math.sin(aa) * rr)
    ctx.close_path()
    ri = r - th - r * rim; rh = r * hub
    if spokes > 0:
        gap = 0.075 + 0.5 / spokes * 0.0
        for k in range(spokes):
            a0 = k * 2 * math.pi / spokes + gap; a1 = (k + 1) * 2 * math.pi / spokes - gap
            ctx.new_sub_path(); ctx.arc(0, 0, ri, a0, a1); ctx.arc_negative(0, 0, rh * 1.45, a1, a0); ctx.close_path()
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    g = cairo.RadialGradient(-r * 0.35, -r * 0.35, r * 0.05, 0, 0, r * 1.05)
    g.add_color_stop_rgba(0, *lerp3(col, (1, 1, 1), 0.35), a); g.add_color_stop_rgba(0.55, *col, a); g.add_color_stop_rgba(1, *lerp3(col, (0, 0, 0), 0.45), a)
    ctx.set_source(g); ctx.fill_preserve()
    ctx.set_source_rgba(*INKC, a); ctx.set_line_width(max(3.0, r * 0.028)); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    if patina > 0:                                                   # green corrosion blotches
        ctx.save(); ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.clip()
        rg = np.random.default_rng(seed)
        for _ in range(int(14 * patina) + 2):
            ang = rg.random() * 6.28; rr = r * (0.3 + 0.7 * rg.random())
            ellipse(ctx, math.cos(ang) * rr, math.sin(ang) * rr, r * (0.05 + 0.09 * rg.random()), r * (0.04 + 0.07 * rg.random()))
            ctx.set_source_rgba(*PAT, 0.5 * patina * a); ctx.fill()
        ctx.restore()
    ctx.arc(0, 0, ri + r * 0.015, 3.5, 4.9); ctx.set_source_rgba(*BR_L, 0.7 * a); ctx.set_line_width(max(2, r * 0.02)); ctx.stroke()   # rim highlight
    ctx.arc(0, 0, r - th - r * 0.02, 0, 2 * math.pi); ctx.set_source_rgba(*INKC, 0.35 * a); ctx.set_line_width(max(1.5, r * 0.012)); ctx.stroke()  # engraved ring
    if spokes > 0 or True:                                           # hub, rivets, square arbor
        ellipse(ctx, 0, 0, rh * 1.45, rh * 1.45); fs(ctx, lerp3(col, (0, 0, 0), 0.15), max(3, r * 0.022), a)
        for k in range(6):
            aa = k * math.pi / 3; ellipse(ctx, math.cos(aa) * rh * 1.08, math.sin(aa) * rh * 1.08, max(2.2, r * 0.016), max(2.2, r * 0.016)); fs(ctx, BR_L, 2, a)
        if arbor:
            s_ = rh * 0.52; rrect(ctx, -s_, -s_, 2 * s_, 2 * s_, 3); fs(ctx, rgb('#2b2f3a'), max(2.5, r * 0.02), a)
    ctx.restore()


def mesh(angle, n1, n2, phase=0.0):
    """angle of the meshing partner (opposite rotation, ratio n1/n2)."""
    return -angle * n1 / n2 + phase


# ------------------------------------------------------------------ corroded lump
def lump(ctx, cx, cy, s=1.0, rot=0.0, seed=5, gears=True):
    rg = np.random.default_rng(seed)
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot); ctx.scale(s, s)
    N = 26; rad = [250 + rg.random() * 70 for _ in range(N)]
    def blob(k=1.0, dx=0, dy=0):
        ctx.new_path()
        for i in range(N + 1):
            a_ = (i % N) * 2 * math.pi / N; r_ = rad[i % N] * k * (0.8 if i % 2 else 1.0)
            x, y = dx + math.cos(a_) * r_ * 1.15, dy + math.sin(a_) * r_ * 0.8
            if i == 0: ctx.move_to(x, y)
            else: ctx.line_to(x, y)
        ctx.close_path()
    blob(1.0, 0, 0); fs(ctx, rgb('#4a5a48'), 9)
    blob(0.9, -8, -10); fs(ctx, rgb('#6a7b5e'), 4)
    for k in range(28):                                              # patina + rust
        ellipse(ctx, (rg.random() - 0.5) * 520, (rg.random() - 0.5) * 340, 14 + rg.random() * 40, 10 + rg.random() * 24)
        ctx.set_source_rgba(*(PAT if k % 3 else rgb('#8a5a32')), 0.5); ctx.fill()
    if gears:                                                        # a toothed rim peeks through
        ctx.save(); blob(0.9, 0, 0); ctx.clip()
        gear(ctx, 40, 20, 205, 60, rot=0.3, spokes=0, patina=1.0, arbor=False)
        ctx.restore()
        blob(1.0, 0, 0); stroke(ctx, INKC, 9)
    for k in range(7):                                               # cracks
        x, y = (rg.random() - 0.5) * 420, (rg.random() - 0.5) * 240
        ctx.move_to(x, y)
        for j in range(5): x += (rg.random() - 0.4) * 60; y += (rg.random() - 0.5) * 50; ctx.line_to(x, y)
        stroke(ctx, INKC, 4, 0.7)
    ctx.restore()


# ------------------------------------------------------------------ sea scenery
def sea_bg(ctx, t, y0=0, y1=H, rays=True):
    g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgb(0, *SEA0); g.add_color_stop_rgb(1, *SEA1)
    ctx.rectangle(0, y0, W, y1 - y0); ctx.set_source(g); ctx.fill()
    if rays:
        for k in range(6):
            x0 = 120 + k * 170 + math.sin(t * 0.5 + k) * 30
            ctx.move_to(x0, y0); ctx.line_to(x0 + 80, y0); ctx.line_to(x0 + 300, y1); ctx.line_to(x0 + 120, y1); ctx.close_path()
            ctx.set_source_rgba(0.6, 0.9, 1, 0.045); ctx.fill()


def bubbles(ctx, t, x0, y0, y1, n=14, spread=60, seed=2):
    rg = np.random.default_rng(seed)
    for k in range(n):
        ph = (t * (0.35 + 0.25 * rg.random()) + rg.random()) % 1
        x = x0 + (rg.random() - 0.5) * spread + math.sin(ph * 9 + k) * 12; y = lerp(y0, y1, ph)
        r = 5 + 9 * rg.random() * (0.5 + ph)
        ellipse(ctx, x, y, r, r); ctx.set_source_rgba(0.85, 0.97, 1, 0.5 * (1 - ph * 0.5)); ctx.fill_preserve()
        ctx.set_source_rgba(1, 1, 1, 0.8); ctx.set_line_width(2.5); ctx.stroke()


def diver(ctx, x, y, s=1.0, t=0.0, line_to=None):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    if line_to:
        ctx.move_to(-10, -150); ctx.curve_to(-120, -250 + math.sin(t * 2) * 30, -60, line_to[1] / 2, line_to[0], line_to[1]); stroke(ctx, rgb('#d8c9a0'), 5)
    for sd in (-1, 1):                                               # boots + legs (heavy lead-soled)
        rrect(ctx, sd * 34 - 22, 160 + math.sin(t * 2 + sd) * 6, 44, 70, 8); fs(ctx, rgb('#5b4a38'), 5)
        rrect(ctx, sd * 34 - 30, 220 + math.sin(t * 2 + sd) * 6, 60, 26, 8); fs(ctx, rgb('#2d2a30'), 5)
    rrect(ctx, -62, -45, 124, 230, 40); fs(ctx, rgb('#c2ad82'), 6)     # canvas suit
    for k in range(4): ctx.move_to(-50, -10 + k * 45); ctx.line_to(50, -4 + k * 45); stroke(ctx, rgb('#9d8a62'), 3)
    for sd in (-1, 1):                                               # arms
        ctx.save(); ctx.translate(sd * 62, -20); ctx.rotate(sd * (0.5 + 0.12 * math.sin(t * 2.4)))
        rrect(ctx, -16, 0, 32, 120, 16); fs(ctx, rgb('#c2ad82'), 5)
        ellipse(ctx, 0, 128, 20, 20); fs(ctx, rgb('#5b4a38'), 4)
        ctx.restore()
    rrect(ctx, -40, -62, 80, 30, 10); fs(ctx, rgb('#b8742e'), 5)      # copper collar
    ellipse(ctx, 0, -118, 70, 66); fs(ctx, rgb('#d9893a'), 7)        # helmet
    for (wx, wy, wr) in ((0, -118, 26), (-48, -112, 16), (48, -112, 16)):
        ellipse(ctx, wx, wy, wr, wr); fs(ctx, rgb('#a8d8ee'), 5); ellipse(ctx, wx - wr * 0.25, wy - wr * 0.3, wr * 0.28, wr * 0.28); ctx.set_source_rgba(1, 1, 1, 0.8); ctx.fill()
    ellipse(ctx, 0, -182, 12, 12); fs(ctx, rgb('#7d4c1d'), 4)
    for k in range(8):
        aa = k * 0.78; ellipse(ctx, math.cos(aa) * 60, -90 + math.sin(aa) * 8, 4, 4); fs(ctx, BR_L, 2)
    ctx.restore()


def amphora(ctx, x, y, s=1.0, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    ctx.move_to(-18, -110); ctx.curve_to(-60, -60, -60, 40, -14, 100); ctx.line_to(14, 100); ctx.curve_to(60, 40, 60, -60, 18, -110); ctx.close_path()
    fs(ctx, rgb('#c97d4f'), 6)
    for k in range(3): ctx.move_to(-44 + k * 4, -30 + k * 30); ctx.curve_to(-10, -22 + k * 30, 10, -22 + k * 30, 44 - k * 4, -30 + k * 30); stroke(ctx, rgb('#8a4a2a'), 4)
    for sd in (-1, 1): ctx.move_to(sd * 18, -100); ctx.curve_to(sd * 70, -110, sd * 70, -50, sd * 28, -50); stroke(ctx, INKC, 7); ctx.move_to(sd * 18, -100); ctx.curve_to(sd * 70, -110, sd * 70, -50, sd * 28, -50); stroke(ctx, rgb('#c97d4f'), 3)
    rrect(ctx, -22, -122, 44, 20, 8); fs(ctx, rgb('#a85f36'), 5)
    ctx.restore()


def wreck(ctx, x, y, s=1.0, t=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(-420, -30); ctx.curve_to(-380, 120, -160, 170, 60, 150); ctx.curve_to(260, 130, 380, 60, 430, -60)
    ctx.line_to(330, -40); ctx.line_to(-330, -50); ctx.close_path(); fs(ctx, rgb('#5a4330'), 8)
    for k in range(9):                                               # ribs + planks
        xx = -330 + k * 85; ctx.move_to(xx, -46); ctx.curve_to(xx + 8, 40, xx - 6, 100, xx + 30, 140); stroke(ctx, rgb('#3a2a1e'), 6)
    for k in range(3): ctx.move_to(-380 + k * 20, 20 + k * 40); ctx.curve_to(-100, 70 + k * 30, 200, 70 + k * 25, 400 - k * 20, -10 + k * 30); stroke(ctx, rgb('#3a2a1e'), 4, 0.7)
    ctx.save(); ctx.translate(120, -40); ctx.rotate(0.9); rrect(ctx, -14, -290, 28, 290, 8); fs(ctx, rgb('#4a3626'), 6); ctx.restore()   # broken mast
    ellipse(ctx, -320, 150, 90, 40); fs(ctx, rgb('#7a6a50'), 5)
    amphora(ctx, -250, 40, 0.7, 0.4); amphora(ctx, 340, 60, 0.6, -0.8); amphora(ctx, -80, 150, 0.55, 1.4)
    ctx.restore()


def statue_arm(ctx, x, y, s=1.0, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    ctx.move_to(-150, -24); ctx.curve_to(-80, -40, 20, -34, 90, -20); ctx.line_to(96, 24); ctx.curve_to(20, 36, -80, 40, -150, 26); ctx.close_path(); fs(ctx, rgb('#ece6d8'), 6)
    ellipse(ctx, 130, 0, 42, 32); fs(ctx, rgb('#ece6d8'), 6)
    for k in range(4): ctx.move_to(150 + k * 6, -10 + k * 10); ctx.line_to(190 + k * 4, -14 + k * 11); stroke(ctx, rgb('#ece6d8'), 12); ctx.move_to(150 + k * 6, -10 + k * 10); ctx.line_to(190 + k * 4, -14 + k * 11); stroke(ctx, INKC, 3)
    ctx.restore()


def greek_key(ctx, y, a=0.55, col=BR):
    for k in range(-1, 14):
        x = k * 90
        ctx.move_to(x, y + 44); ctx.line_to(x, y); ctx.line_to(x + 60, y); ctx.line_to(x + 60, y + 30); ctx.line_to(x + 26, y + 30); ctx.line_to(x + 26, y + 14)
        ctx.set_source_rgba(*col, a); ctx.set_line_width(7); ctx.set_line_join(cairo.LINE_JOIN_MITER); ctx.stroke()
    ctx.move_to(0, y + 56); ctx.line_to(W, y + 56); ctx.set_source_rgba(*col, a); ctx.set_line_width(5); ctx.stroke()


def blueprint(ctx, t=0.0):
    ctx.rectangle(0, 0, W, H); g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *rgb('#12365a')); g.add_color_stop_rgb(1, *rgb('#0b2240')); ctx.set_source(g); ctx.fill()
    for x in range(0, W + 1, 60): ctx.move_to(x, 0); ctx.line_to(x, H)
    for y in range(0, H + 1, 60): ctx.move_to(0, y); ctx.line_to(W, y)
    ctx.set_source_rgba(0.5, 0.75, 1, 0.07); ctx.set_line_width(2); ctx.stroke()
    greek_key(ctx, 1768)


def plate(ctx, x, y, w, h, nails=True):
    rrect(ctx, x, y, w, h, 26); fs(ctx, rgb('#a8742f'), 9)
    rrect(ctx, x + 16, y + 16, w - 32, h - 32, 18); ctx.set_source_rgba(1, 1, 1, 0.1); ctx.fill_preserve(); ctx.set_source_rgba(*INKC, 0.5); ctx.set_line_width(4); ctx.stroke()
    if nails:
        for (nx, ny) in ((x + 30, y + 30), (x + w - 30, y + 30), (x + 30, y + h - 30), (x + w - 30, y + h - 30)):
            ellipse(ctx, nx, ny, 9, 9); fs(ctx, BR_L, 3)


# ------------------------------------------------------------------ dials
def dial_front(ctx, cx, cy, R, t, sun_a, moon_a, phase, a=1.0):
    ellipse(ctx, cx, cy, R, R); fs(ctx, rgb('#b88642'), 9, a)
    ellipse(ctx, cx, cy, R * 0.93, R * 0.93); fs(ctx, rgb('#e8d9b0'), 5, a)                       # Egyptian calendar ring
    for k in range(365):
        aa = k / 365 * 2 * math.pi; l_ = 0.045 if k % 30 == 0 else (0.022 if k % 5 == 0 else 0.012)
        ctx.move_to(cx + math.cos(aa) * R * 0.93, cy + math.sin(aa) * R * 0.93); ctx.line_to(cx + math.cos(aa) * R * (0.93 - l_), cy + math.sin(aa) * R * (0.93 - l_))
    ctx.set_source_rgba(*INKC, 0.8 * a); ctx.set_line_width(2.4); ctx.stroke()
    ellipse(ctx, cx, cy, R * 0.82, R * 0.82); fs(ctx, rgb('#243f6a'), 5, a)                         # zodiac ring
    rg = np.random.default_rng(4)
    for k in range(12):
        a0 = k / 12 * 2 * math.pi; a1 = (k + 1) / 12 * 2 * math.pi
        ctx.move_to(cx + math.cos(a0) * R * 0.82, cy + math.sin(a0) * R * 0.82); ctx.line_to(cx + math.cos(a0) * R * 0.62, cy + math.sin(a0) * R * 0.62)
        stroke(ctx, rgb('#e8d9b0'), 3, a)
        am = (a0 + a1) / 2; pts = []
        for j in range(4):
            r_ = R * (0.66 + 0.12 * rg.random()); aj = am + (rg.random() - 0.5) * 0.36
            pts.append((cx + math.cos(aj) * r_, cy + math.sin(aj) * r_))
        ctx.move_to(*pts[0])
        for p in pts[1:]: ctx.line_to(*p)
        stroke(ctx, (1, 1, 1), 2, 0.5 * a)
        for p in pts: ellipse(ctx, p[0], p[1], 6, 6); ctx.set_source_rgba(1, 0.95, 0.7, a); ctx.fill()
    ellipse(ctx, cx, cy, R * 0.6, R * 0.6); fs(ctx, rgb('#c99a52'), 5, a)
    ellipse(ctx, cx, cy, R * 0.48, R * 0.48); ctx.set_source_rgba(*INKC, 0.25 * a); ctx.set_line_width(3); ctx.stroke()
    ellipse(ctx, cx, cy, R * 0.08, R * 0.08); fs(ctx, BR_D, 5, a)
    # moon hand + phase ball
    mx_, my_ = cx + math.cos(moon_a) * R * 0.74, cy + math.sin(moon_a) * R * 0.74
    ctx.move_to(cx, cy); ctx.line_to(mx_, my_); stroke(ctx, INKC, 11, a); ctx.move_to(cx, cy); ctx.line_to(mx_, my_); stroke(ctx, rgb('#cfd6e2'), 6, a)
    ellipse(ctx, mx_, my_, R * 0.095, R * 0.095); fs(ctx, rgb('#0f1424'), 5, a)
    ctx.save(); ellipse(ctx, mx_, my_, R * 0.095, R * 0.095); ctx.clip()
    ctx.translate(mx_, my_); ctx.rotate(moon_a)
    pr = R * 0.095; k_ = math.cos(phase)
    ctx.move_to(0, -pr); ctx.arc(0, 0, pr, -math.pi / 2, math.pi / 2); ctx.curve_to(pr * k_ * 1.3, pr * 0.5, pr * k_ * 1.3, -pr * 0.5, 0, -pr); ctx.set_source_rgba(0.95, 0.95, 0.9, a); ctx.fill()
    ctx.restore(); ellipse(ctx, mx_, my_, R * 0.095, R * 0.095); stroke(ctx, INKC, 5, a)
    # sun hand
    sx, sy = cx + math.cos(sun_a) * R * 0.74, cy + math.sin(sun_a) * R * 0.74
    ctx.move_to(cx, cy); ctx.line_to(sx, sy); stroke(ctx, INKC, 13, a); ctx.move_to(cx, cy); ctx.line_to(sx, sy); stroke(ctx, BR_L, 7, a)
    for k in range(12):
        aa = k * math.pi / 6; ctx.move_to(sx + math.cos(aa) * R * 0.085, sy + math.sin(aa) * R * 0.085); ctx.line_to(sx + math.cos(aa) * R * 0.125, sy + math.sin(aa) * R * 0.125)
    stroke(ctx, INKC, 9, a)
    for k in range(12):
        aa = k * math.pi / 6; ctx.move_to(sx + math.cos(aa) * R * 0.085, sy + math.sin(aa) * R * 0.085); ctx.line_to(sx + math.cos(aa) * R * 0.125, sy + math.sin(aa) * R * 0.125)
    stroke(ctx, rgb('#ffd23f'), 4, a)
    ellipse(ctx, sx, sy, R * 0.085, R * 0.085); fs(ctx, rgb('#ffd23f'), 5, a)


def spiral_pts(cx, cy, r0, r1, turns, u):
    th = u * turns * 2 * math.pi; r = r0 + (r1 - r0) * u
    return cx + math.cos(th - math.pi / 2) * r, cy + math.sin(th - math.pi / 2) * r


def spiral_dial(ctx, cx, cy, R, turns, cells, prog, marks=(), name='', a=1.0, rim=rgb('#e8d9b0')):
    ellipse(ctx, cx, cy, R, R); fs(ctx, rim, 7, a)
    ellipse(ctx, cx, cy, R * 0.97, R * 0.97); ctx.set_source_rgba(*INKC, 0.3 * a); ctx.set_line_width(3); ctx.stroke()
    r0, r1 = R * 0.16, R * 0.9
    ctx.new_path()
    for i in range(0, 401):
        x, y = spiral_pts(cx, cy, r0, r1, turns, i / 400)
        ctx.line_to(x, y)
    stroke(ctx, INKC, 5, a)
    for k in range(cells + 1):
        u = k / cells; x, y = spiral_pts(cx, cy, r0, r1, turns, u)
        th = u * turns * 2 * math.pi - math.pi / 2; dr = (r1 - r0) / turns / 2 * 0.95
        ctx.move_to(x - math.cos(th) * dr, y - math.sin(th) * dr); ctx.line_to(x + math.cos(th) * dr, y + math.sin(th) * dr)
    ctx.set_source_rgba(*INKC, 0.6 * a); ctx.set_line_width(1.8 if cells > 200 else 2.4); ctx.stroke()
    for (u, g) in marks:
        x, y = spiral_pts(cx, cy, r0, r1, turns, u)
        if g == 'S': ellipse(ctx, x, y, 11, 11); fs(ctx, YEL, 3, a)
        else: ellipse(ctx, x, y, 11, 11); fs(ctx, rgb('#9fb4d8'), 3, a)
    ex, ey = spiral_pts(cx, cy, r0, r1, turns, prog)
    ctx.move_to(cx, cy); ctx.line_to(ex, ey); stroke(ctx, INKC, 10, a); ctx.move_to(cx, cy); ctx.line_to(ex, ey); stroke(ctx, rgb('#e84a3c'), 5, a)
    ellipse(ctx, cx, cy, R * 0.07, R * 0.07); fs(ctx, BR_D, 5, a)


def eclipse_icon(ctx, x, y, s, u, solar=True):
    """sun disc covered by the moon as u goes 0..1 (u=.5 total)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ellipse(ctx, 0, 0, 60, 60); fs(ctx, rgb('#ffd23f') if solar else rgb('#e8e0d0'), 6)
    dx = (u - 0.5) * 200
    ctx.save(); ellipse(ctx, 0, 0, 60, 60); ctx.clip()
    ellipse(ctx, dx, 0, 58, 58); ctx.set_source_rgba(0.04, 0.05, 0.1, 0.97); ctx.fill(); ctx.restore()
    ellipse(ctx, 0, 0, 60, 60); stroke(ctx, INKC, 6)
    ctx.restore()


def pin_slot(ctx, cx, cy, t, a=1.0, scale=1.0):
    """exact pin-and-slot kinematics: A turns uniformly, its pin rides in a slot of B on a different axis."""
    ax, ay = cx - 150 * scale, cy
    bx, by = cx + 110 * scale, cy
    th = t * 1.6
    pr = 118 * scale
    px, py = ax + math.cos(th) * pr, ay + math.sin(th) * pr
    phi = math.atan2(py - by, px - bx)
    gear(ctx, ax, ay, 230 * scale, 44, rot=th, spokes=5, a=a, patina=0.3, seed=3)
    ctx.save(); ctx.translate(bx, by); ctx.rotate(phi)                                        # follower with the slot
    rrect(ctx, -30, -34, 560 * scale * 0.55, 68, 30); fs(ctx, rgb('#bf8b45'), 8, a)
    rrect(ctx, 24, -13, 240 * scale, 26, 13); fs(ctx, rgb('#0b0f1a'), 4, a)
    ctx.restore()
    ellipse(ctx, bx, by, 34, 34); fs(ctx, BR_D, 6, a)
    ellipse(ctx, px, py, 19, 19); fs(ctx, rgb('#e84a3c'), 5, a)
    return phi, th


def laurel(ctx, cx, cy, r, a=1.0):
    for side in (-1, 1):
        for k in range(11):
            aa = math.pi / 2 + side * (0.25 + k * 0.23)
            x, y = cx + math.cos(aa) * r, cy + math.sin(aa) * r
            ctx.save(); ctx.translate(x, y); ctx.rotate(aa + side * 1.15); ellipse(ctx, 0, 0, 26, 11); fs(ctx, rgb('#5faa5b'), 4, a); ctx.restore()


def tower_clock(ctx, x, y, s, t, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.rectangle(-110, -420, 220, 420); fs(ctx, rgb('#b7a58a'), 7, a)
    for k in range(7): ctx.move_to(-110, -380 + k * 60); ctx.line_to(110, -380 + k * 60); stroke(ctx, rgb('#8f7d62'), 3, a)
    ctx.move_to(-140, -420); ctx.line_to(0, -560); ctx.line_to(140, -420); ctx.close_path(); fs(ctx, rgb('#a2432f'), 7, a)
    ellipse(ctx, 0, -270, 84, 84); fs(ctx, rgb('#f0e8d6'), 7, a)
    for k in range(12):
        aa = k * math.pi / 6; ctx.move_to(math.cos(aa) * 66, -270 + math.sin(aa) * 66); ctx.line_to(math.cos(aa) * 78, -270 + math.sin(aa) * 78)
    stroke(ctx, INKC, 4, a)
    for (ln, sp, w_) in ((58, 0.9, 7), (38, 0.075, 9)):
        aa = t * sp - math.pi / 2; ctx.move_to(0, -270); ctx.line_to(math.cos(aa) * ln, -270 + math.sin(aa) * ln); stroke(ctx, INKC, w_, a)
    ellipse(ctx, 0, -270, 8, 8); fs(ctx, INKC, 2, a)
    rrect(ctx, -34, -90, 68, 90, 30); fs(ctx, rgb('#5a4330'), 6, a)
    ctx.restore()


def hand_crank(ctx, x, y, ang, a=1.0):
    ctx.save(); ctx.translate(x, y)
    ellipse(ctx, 0, 0, 40, 40); fs(ctx, BR_D, 7, a)
    ctx.rotate(ang); rrect(ctx, -12, -150, 24, 160, 10); fs(ctx, rgb('#7b5a3a'), 6, a)
    ellipse(ctx, 0, -158, 28, 28); fs(ctx, rgb('#d9893a'), 6, a)
    ctx.restore()


# ------------------------------------------------------------------ shots
def shot_hook(ctx, t, T):
    sea_bg(ctx, t); bubbles(ctx, t, 540, 1500, 250, n=20, spread=700, seed=4)
    ctx.save(); ctx.translate(0, math.sin(t * 1.6) * 10)
    lump(ctx, 540, 860, 1.0 + 0.04 * math.sin(t), rot=math.sin(t * 0.8) * 0.06)
    ctx.restore()
    sx = lerp(-80, W + 80, seg(t, 2.0, 3.5))
    if 2.0 < t < 3.6:                                              # X-ray scan sweep
        ctx.save(); ctx.rectangle(0, 400, sx, 900); ctx.clip()
        ctx.set_source_rgba(0.02, 0.08, 0.2, 0.86); ctx.rectangle(0, 400, W, 900); ctx.fill()
        for (gx, gy, gr, gn, rr) in ((380, 820, 170, 60, 0.2), (690, 900, 120, 44, 0.9), (560, 700, 80, 32, 1.6)):
            gear(ctx, gx, gy, gr, gn, rot=rr + t * 0.6 * (1 if gn % 2 else -1), spokes=4, a=0.95)
        ctx.restore()
        ctx.move_to(sx, 400); ctx.line_to(sx, 1300); stroke(ctx, (0.4, 1, 0.8), 8, 0.9)
        ctx.rectangle(sx - 60, 400, 60, 900); ctx.set_source_rgba(0.4, 1, 0.8, 0.1); ctx.fill()
    if t >= 3.6:
        ctx.rectangle(0, 400, W, 900); ctx.set_source_rgba(0.02, 0.08, 0.2, 0.86); ctx.fill()
        for (gx, gy, gr, gn, rr) in ((380, 820, 170, 60, 0.2), (690, 900, 120, 44, 0.9), (560, 700, 80, 32, 1.6)):
            gear(ctx, gx, gy, gr, gn, rot=rr + t * 0.6 * (1 if gn % 2 else -1), spokes=4)
    label(ctx, 'FOUND AT SEA', 540, 330, 48, a=seg(t, 0.2, 0.5))
    label(ctx, 'A 2,000-YEAR-OLD COMPUTER', 540, 1450, 46, bg=WHITE, a=seg(t, 3.4, 3.8))
    topbar(ctx, 'ANTIKYTHERA MECHANISM')


def shot_wreck(ctx, t, T):
    # sky + sea surface
    g = cairo.LinearGradient(0, 0, 0, 560); g.add_color_stop_rgb(0, *rgb('#3b4a63')); g.add_color_stop_rgb(1, *rgb('#7d8fa8')); ctx.rectangle(0, 0, W, 560); ctx.set_source(g); ctx.fill()
    for (cx_, cy_, s) in ((200, 200, 1.2), (780, 150, 1.0), (520, 300, 0.8)):
        for dx, r in ((-60, 46), (0, 66), (62, 48)):
            ellipse(ctx, cx_ + dx * s, cy_, r * s, r * s * 0.8); fs(ctx, rgb('#5a6880'), 5)
    for k in range(40):                                              # rain
        x = (k * 97 + t * 160) % W; y = (k * 53 + t * 700) % 560
        ctx.move_to(x, y); ctx.line_to(x - 12, y + 40); ctx.set_source_rgba(0.85, 0.92, 1, 0.45); ctx.set_line_width(3); ctx.stroke()
    ctx.move_to(0, 470); ctx.curve_to(140, 400, 260, 380, 400, 470); ctx.line_to(400, 520); ctx.line_to(0, 520); ctx.close_path(); fs(ctx, rgb('#3a4638'), 7)  # island
    label(ctx, 'ANTIKYTHERA', 200, 400, 30, bg=WHITE, a=seg(t, 0.5, 0.8))
    sea_bg(ctx, t, 520, H, rays=False)
    ctx.move_to(0, 520)
    for x in range(0, W + 40, 40): ctx.line_to(x, 520 + math.sin(x * 0.03 + t * 3) * 12)
    ctx.line_to(W, 560); ctx.line_to(0, 560); ctx.close_path(); ctx.set_source_rgba(0.55, 0.78, 0.92, 0.9); ctx.fill()
    for k in range(12):                                              # foam
        x = (k * 91 + t * 40) % W; ellipse(ctx, x, 520 + math.sin(x * 0.03 + t * 3) * 12, 26, 7); ctx.set_source_rgba(1, 1, 1, 0.8); ctx.fill()
    ctx.save(); ctx.translate(780, 500 + math.sin(t * 3) * 8); ctx.rotate(math.sin(t * 2.4) * 0.05)        # sponge-boat
    ctx.move_to(-190, -10); ctx.curve_to(-160, 60, 160, 60, 200, -20); ctx.close_path(); fs(ctx, rgb('#7a4a2a'), 7)
    ctx.move_to(-10, -10); ctx.line_to(-10, -230); stroke(ctx, INKC, 8)
    ctx.move_to(0, -220); ctx.curve_to(120, -150, 110, -60, 0, -30); ctx.close_path(); fs(ctx, rgb('#e8dcc0'), 6)
    ctx.restore()
    d = seg(t, 0.8, T - 0.8)
    dy = lerp(600, 1250, d)
    bubbles(ctx, t, 560, dy - 120, 560, n=10, spread=50, seed=6)
    diver(ctx, 560, dy, 0.95, t, line_to=(300, 560 - dy))
    ctx.rectangle(0, 1330, W, H - 1330); fs(ctx, rgb('#7a6a50'), 6)                                    # seabed
    wreck(ctx, 560, 1430, 0.86, t)
    depth = int(45 * d)
    ctx.rectangle(60, 640, 36, 600); ctx.set_source_rgba(1, 1, 1, 0.12); ctx.fill()
    ctx.rectangle(60, 640, 36, 600 * d); ctx.set_source_rgba(1, 0.82, 0.25, 0.8); ctx.fill()
    label(ctx, f'{depth} m', 190, 640 + 600 * d + 10, 34, bg=WHITE)
    year_badge(ctx, 1900)
    chapter(ctx, 1, 'THE WRECK', a=seg(t, 0, 0.3))


def shot_recover(ctx, t, T):
    ctx.set_source_rgb(*rgb('#dfd2b4')); ctx.paint()
    for k in range(0, H, 90): ctx.move_to(0, k); ctx.line_to(W, k); ctx.set_source_rgba(0.5, 0.35, 0.2, 0.08); ctx.set_line_width(2); ctx.stroke()
    rrect(ctx, 60, 560, 960, 850, 30); fs(ctx, rgb('#8a5a32'), 9)
    for k in range(7): ctx.move_to(70, 640 + k * 110); ctx.line_to(1010, 640 + k * 110); stroke(ctx, rgb('#6a4424'), 4, 0.8)
    items = [(seg(t, 0.4, 0.8), 'STATUES', 230, 820), (seg(t, 1.0, 1.4), 'COINS', 820, 760), (seg(t, 1.6, 2.0), 'JEWELLERY', 830, 1180)]
    a0 = items[0][0]
    if a0 > 0: statue_arm(ctx, 250, 860, 1.0 * a0, -0.3)
    if items[1][0] > 0:
        a1 = items[1][0]
        for k in range(9): ellipse(ctx, 740 + (k % 3) * 70, 720 + (k // 3) * 52, 32 * a1, 32 * a1); fs(ctx, rgb('#e8c14a'), 5); ellipse(ctx, 740 + (k % 3) * 70, 720 + (k // 3) * 52, 17 * a1, 17 * a1); ctx.set_source_rgba(*INKC, 0.5); ctx.set_line_width(3); ctx.stroke()
    if items[2][0] > 0:
        a2 = items[2][0]
        ctx.new_path()
        for k in range(30): aa = k / 29 * math.pi; ctx.line_to(830 + math.cos(aa) * 120 * a2, 1090 + math.sin(aa) * 130 * a2)
        stroke(ctx, rgb('#e8c14a'), 8)
        for k in range(7): aa = k / 6 * math.pi; ellipse(ctx, 830 + math.cos(aa) * 120 * a2, 1090 + math.sin(aa) * 130 * a2, 15 * a2, 15 * a2); fs(ctx, rgb('#d94a5f') if k % 2 else rgb('#4aa5d9'), 4)
    for (u, lab, x, y) in items: label(ctx, lab, x, y + (150 if lab == 'STATUES' else (-70 if lab == 'COINS' else 230)), 30, bg=WHITE, a=u)
    z = seg(t, 2.6, 3.6)
    ctx.save(); ctx.translate(430, 1230); s = lerp(0.35, 0.5, z); lump(ctx, 0, 0, s, rot=-0.1, seed=5); ctx.restore()
    if z > 0:
        _halo(ctx, 430, 1230, 280, (1, 0.9, 0.4), 0.4 * z)
        label(ctx, 'ONE UGLY LUMP', 430, 1445, 34, a=z)
    if t > 4.2:                                                       # it breaks into pieces
        u = seg(t, 4.2, 5.2)
        label(ctx, '82 FRAGMENTS', 540, 480, 52, a=u)
        rg = np.random.default_rng(9)
        for k in range(20):
            px, py = 430 + (rg.random() - 0.5) * 330 * u, 1230 + (rg.random() - 0.5) * 220 * u
            ctx.save(); ctx.translate(px, py); ctx.rotate(rg.random() * 6)
            ctx.move_to(-22, -12); ctx.line_to(8, -26); ctx.line_to(26, 4); ctx.line_to(-6, 22); ctx.close_path(); fs(ctx, rgb('#5a6b52'), 4)
            ctx.restore()
    year_badge(ctx, 1901)
    chapter(ctx, 1, 'THE FIND', a=0.0)
    topbar(ctx, 'RAISED FROM THE SEA')


def shot_gears(ctx, t, T):
    blueprint(ctx, t)
    a_ = t * 0.9
    G = [(330, 760, 250, 60, 0.0), (770, 760, 170, 40, None), (590, 1130, 120, 28, None), (260, 1260, 135, 32, None), (880, 1170, 100, 24, None)]
    A0 = a_
    ang = {}
    ang[0] = A0
    ang[1] = mesh(A0, 60, 40, 0.07)
    ang[2] = mesh(ang[1], 40, 28, 0.1) if False else mesh(A0 * 0.0 + ang[1], 40, 28, 0.2)
    ang[3] = mesh(A0, 60, 32, 0.0) * 0.0 + mesh(ang[2], 28, 32, 0.15)
    ang[4] = mesh(ang[2], 28, 24, 0.0)
    for i, (x, y, r, n, _) in enumerate(G):
        gear(ctx, x, y, r, n, rot=ang[i], spokes=5 if r > 130 else 4, patina=0.35, seed=i + 1)
    # callout on a tooth + magnified inset
    u = seg(t, 1.6, 2.2)
    if u > 0:
        tx, ty = 330 + 250 * math.cos(-0.75), 760 + 250 * math.sin(-0.75)
        ctx.arc(tx, ty, 34, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 0.95 * u); ctx.set_line_width(5); ctx.stroke()
        ctx.move_to(tx + 20, ty - 26); ctx.line_to(740, 540); stroke(ctx, WHITE, 5, u)
        ctx.save(); ctx.arc(800, 450, 130 * u, 0, 2 * math.pi); ctx.clip()
        ctx.set_source_rgb(*rgb('#0b2240')); ctx.paint()
        ctx.translate(800, 450); ctx.scale(2.6, 2.6); ctx.translate(-tx, -ty)
        gear(ctx, 330, 760, 250, 60, rot=ang[0], spokes=5, patina=0.35, seed=1)
        ctx.restore()
        ctx.arc(800, 450, 130 * u, 0, 2 * math.pi); stroke(ctx, WHITE, 7, u)
        label(ctx, 'TEETH CUT BY HAND', 800, 320, 32, a=u)
    label(ctx, '30+ BRONZE GEARS', 540, 1510, 46, a=seg(t, 0.4, 0.8))
    u2 = seg(t, 3.2, 3.8)
    if u2 > 0:                                                         # shoebox for scale
        ctx.save(); ctx.translate(880, 1480); ctx.scale(0.8 * u2, 0.8 * u2)
        ctx.move_to(-110, -50); ctx.line_to(60, -50); ctx.line_to(110, -90); ctx.line_to(-60, -90); ctx.close_path(); fs(ctx, rgb('#c9a36b'), 5)
        ctx.move_to(-110, -50); ctx.line_to(60, -50); ctx.line_to(60, 30); ctx.line_to(-110, 30); ctx.close_path(); fs(ctx, rgb('#b88642'), 5)
        ctx.move_to(60, -50); ctx.line_to(110, -90); ctx.line_to(110, -10); ctx.line_to(60, 30); ctx.close_path(); fs(ctx, rgb('#9a6a34'), 5)
        ctx.restore()
        label(ctx, 'SIZE OF A SHOEBOX', 800, 1560, 28, bg=WHITE, a=u2)
    year_badge(ctx, 'c.100 BC') if False else None
    chapter(ctx, 2, 'INSIDE', a=seg(t, 0, 0.3))


def shot_front(ctx, t, T):
    blueprint(ctx, t)
    plate(ctx, 90, 330, 900, 1180)
    u = t * 0.35
    dial_front(ctx, 540, 860, 400, t, sun_a=-1.2 + u, moon_a=-0.4 + u * 13.4 / 1.0 * 0.12, phase=u * 3.0)
    hand_crank(ctx, 980, 1210, t * 2.6)
    for (lab, x, y, ua) in (('SUN', 190, 1440, 0.6), ('MOON + PHASE', 520, 1440, 1.2), ('ZODIAC', 830, 1440, 1.8)):
        label(ctx, lab, x, y, 32, a=seg(t, ua, ua + 0.3))
    label(ctx, 'EGYPTIAN CALENDAR', 540, 1520, 30, bg=WHITE, a=seg(t, 2.3, 2.6))
    chapter(ctx, 3, 'THE FRONT', a=seg(t, 0, 0.3))


def shot_back(ctx, t, T):
    blueprint(ctx, t)
    plate(ctx, 60, 330, 960, 1250)
    pm = seg(t, 0.6, 3.4); ps = seg(t, 3.0, T - 0.6)
    spiral_dial(ctx, 540, 680, 270, 5, 235, pm, name='METONIC', rim=rgb('#e8d9b0'))
    marks = [(0.1, 'S'), (0.27, 'M'), (0.43, 'S'), (0.6, 'M'), (0.78, 'S'), (0.92, 'M')]
    spiral_dial(ctx, 540, 1230, 270, 4, 223, ps, marks=marks, rim=rgb('#d8e0ee'))
    label(ctx, 'METONIC · 235 MONTHS = 19 YEARS', 540, 960, 28, a=seg(t, 1.0, 1.4))
    label(ctx, 'SAROS · 223 MONTHS', 540, 1540, 32, a=seg(t, 3.2, 3.6))
    for (u, g) in marks:                                              # eclipse pop-up when the pointer passes a mark
        if abs(ps - u) < 0.045 and ps > 0.02:
            k = 1 - abs(ps - u) / 0.045
            eclipse_icon(ctx, 880 if g == 'S' else 200, 1010, 1.0 + 0.25 * k, 0.5 + (ps - u) * 6, solar=(g == 'S'))
            label(ctx, 'ECLIPSE!', 880 if g == 'S' else 200, 1110, 30, bg=WHITE)
    chapter(ctx, 4, 'THE BACK', a=seg(t, 0, 0.3))


def shot_moon(ctx, t, T):
    blueprint(ctx, t)
    phi, th = pin_slot(ctx, 540, 760, t * 1.0)
    label(ctx, 'PIN IN A SLOT', 540, 470, 44, a=seg(t, 0.3, 0.6))
    label(ctx, 'two off-centre axes', 540, 520, 28, bg=WHITE, a=seg(t, 0.8, 1.1) * 0.0)
    # orbit panel
    ctx.save(); ctx.translate(540, 1250)
    ellipse(ctx, 0, 0, 400, 230); ctx.set_source_rgba(1, 1, 1, 0.12); ctx.fill_preserve(); ctx.set_source_rgba(1, 1, 1, 0.8); ctx.set_dash([14, 10]); ctx.set_line_width(4); ctx.stroke(); ctx.set_dash([])
    ellipse(ctx, 150, 0, 54, 54); fs(ctx, rgb('#3a8fd9'), 7)
    # kepler-ish motion: mean anomaly M uniform, solve E
    M = t * 1.0 * 1.6
    e = 0.45; E = M
    for _ in range(6): E = M + e * math.sin(E)
    mxp, myp = 150 + math.cos(E) * 400 - e * 400 * 1.0 - 0 * 0, math.sin(E) * 230
    mxp = 150 + 400 * (math.cos(E) - e) * 0.62 + 400 * 0.38 * 0 ; mxp = 150 + 400 * (math.cos(E) - e) * 0.62
    myp = 230 * math.sin(E) * 0.62
    ellipse(ctx, mxp, myp, 34, 34); fs(ctx, rgb('#e8e0d0'), 6)
    ellipse(ctx, mxp - 9, myp - 8, 8, 8); ctx.set_source_rgba(0.6, 0.6, 0.6, 0.7); ctx.fill()
    ctx.restore()
    label(ctx, 'FAST', 640, 1160, 34, bg=rgb('#e84a3c'), fg=WHITE, a=seg(t, 1.6, 1.9))
    label(ctx, 'SLOW', 230, 1450, 34, bg=rgb('#4aa5d9'), fg=WHITE, a=seg(t, 2.0, 2.3))
    label(ctx, 'THE MOON HURRIES, THEN SLOWS', 540, 1540, 34, bg=WHITE, a=seg(t, 2.6, 3.0))
    topbar(ctx, 'THE MOON ANOMALY')


def shot_games(ctx, t, T):
    blueprint(ctx, t)
    plate(ctx, 160, 420, 760, 760)
    cx, cy, R = 540, 800, 300
    ellipse(ctx, cx, cy, R, R); fs(ctx, rgb('#e8d9b0'), 8)
    for k in range(4):
        a0 = k * math.pi / 2 - math.pi / 4; ctx.move_to(cx, cy); ctx.arc(cx, cy, R, a0, a0 + math.pi / 2); ctx.close_path()
        ctx.set_source_rgba(*(rgb('#c99a52') if k % 2 else rgb('#e8d9b0')), 1); ctx.fill_preserve(); ctx.set_source_rgba(*INKC, 1); ctx.set_line_width(5); ctx.stroke()
    for k, nm in enumerate(('YEAR 1', 'YEAR 2', 'YEAR 3', 'YEAR 4')):
        aa = k * math.pi / 2 - math.pi / 2; text(ctx, nm, cx + math.cos(aa) * R * 0.62, cy + math.sin(aa) * R * 0.62 + 11, 32, INKC)
    ellipse(ctx, cx, cy, R * 0.14, R * 0.14); fs(ctx, BR_D, 6)
    aa = -math.pi / 2 + seg(t, 0.4, T - 0.4) * 2 * math.pi * 0.75
    ctx.move_to(cx, cy); ctx.line_to(cx + math.cos(aa) * R * 0.88, cy + math.sin(aa) * R * 0.88); stroke(ctx, INKC, 12); ctx.move_to(cx, cy); ctx.line_to(cx + math.cos(aa) * R * 0.88, cy + math.sin(aa) * R * 0.88); stroke(ctx, rgb('#e84a3c'), 6)
    laurel(ctx, 540, 1000, 330, a=seg(t, 0.8, 1.4))
    label(ctx, 'THE GREAT GREEK GAMES', 540, 1330, 40, a=seg(t, 0.6, 1.0))
    label(ctx, 'a 4-year cycle', 540, 1400, 32, bg=WHITE, a=seg(t, 1.2, 1.6))
    topbar(ctx, 'A SMALL DIAL')


def shot_research(ctx, t, T):
    ctx.set_source_rgb(*rgb('#16294a')); ctx.paint()
    # top half: 1974 book
    ctx.rectangle(0, 300, W, 560); ctx.set_source_rgba(1, 1, 1, 0.05); ctx.fill()
    u = seg(t, 0.2, 0.7)
    ctx.save(); ctx.translate(300, 620); ctx.rotate(-0.06)
    rrect(ctx, -170, -230, 340, 460, 12); fs(ctx, rgb('#7a2a2a'), 8)
    rrect(ctx, -140, -190, 280, 120, 8); ctx.set_source_rgba(*rgb('#e8d9b0'), 1); ctx.fill()
    text(ctx, 'GEARS FROM', 0, -128, 38, INKC); text(ctx, 'THE GREEKS', 0, -84, 38, INKC)
    gear(ctx, 0, 60, 80, 20, rot=t, spokes=4, arbor=False)
    ctx.restore()
    label(ctx, 'DEREK DE SOLLA PRICE', 760, 560, 38, a=u)
    label(ctx, 'first gear scheme', 760, 620, 30, bg=WHITE, a=u)
    badge(ctx, 1974, 790, 330)
    # bottom half: 2005 CT scanner
    yb = 1110
    ctx.rectangle(0, 900, W, 640); ctx.set_source_rgba(0, 0, 0, 0.25); ctx.fill()
    ctx.save(); ctx.translate(540, yb)
    ellipse(ctx, 0, 0, 290, 290); fs(ctx, rgb('#cfd6e2'), 9)
    ellipse(ctx, 0, 0, 195, 195); fs(ctx, rgb('#0c1424'), 8)
    ctx.save(); ctx.rotate(t * 3.0); ellipse(ctx, 245, 0, 26, 26); fs(ctx, rgb('#e84a3c'), 5); ellipse(ctx, -245, 0, 26, 26); fs(ctx, rgb('#4aa5d9'), 5); ctx.restore()
    gear(ctx, 0, 0, 110, 36, rot=0.4, spokes=4, a=0.85, patina=0.6)
    sc = seg(t, 1.4, 3.6)
    ctx.move_to(-185, -185 + 370 * sc); ctx.line_to(185, -185 + 370 * sc); stroke(ctx, (0.4, 1, 0.8), 6, 0.9)
    ctx.restore()
    badge(ctx, 2005, 790, 940) if t > 1.0 else None
    # hidden text appearing
    tl = seg(t, 3.4, 5.4)
    for k in range(7):
        w_ = 520 - (k % 3) * 70
        ctx.rectangle(270, 1550 + k * 0 , 0, 0)
    rrect(ctx, 150, 1445, 780, 110, 14); ctx.set_source_rgba(0, 0, 0, 0.45 * tl); ctx.fill()
    for r_ in range(2):
        ctx.move_to(190, 1485 + r_ * 44)
        n_ = int(tl * 28)
        for k in range(n_):
            ctx.rectangle(190 + k * 25, 1467 + r_ * 44, 14 + (k * 7) % 8, 22); ctx.set_source_rgba(0.5, 1, 0.8, 0.9); ctx.fill()
    label(ctx, 'HIDDEN INSCRIPTIONS · A USER MANUAL', 540, 1425, 28, bg=WHITE, a=tl)
    label(ctx, '3D X-RAY CT SCAN', 540, 835, 38, a=seg(t, 1.2, 1.6))
    chapter(ctx, 5, 'CRACKING IT', a=seg(t, 0, 0.3))


def shot_legacy(ctx, t, T):
    ctx.set_source_rgb(*rgb('#1b2a4a')); ctx.paint()
    stars(ctx, 0, 0, W, H, seed=13, n=70)
    y0 = 1080
    ctx.rectangle(90, y0 - 10, 900, 20); fs(ctx, rgb('#e8d9b0'), 5)
    gear(ctx, 200, 840, 140, 36, rot=t * 0.8, spokes=4, a=1.0)
    label(ctx, '2ND CENTURY BC', 200, 1290, 28, bg=WHITE)
    tower_clock(ctx, 870, 1070, 0.8, t * 4, a=1.0)
    label(ctx, '14TH CENTURY AD', 840, 1290, 28, bg=WHITE)
    u = seg(t, 0.8, 3.0)
    ctx.set_source_rgba(*YEL, 1)
    x_end = lerp(170, 170 + 650 * u, 1)
    ctx.move_to(170, y0 + 70); ctx.line_to(x_end, y0 + 70); stroke(ctx, YEL, 12)
    for k in range(int(u * 13) + 1):
        xx = 170 + k * 50
        if xx <= x_end: ctx.move_to(xx, y0 + 50); ctx.line_to(xx, y0 + 90); stroke(ctx, YEL, 4)
    ctx.move_to(170, y0 + 38); ctx.line_to(170, y0 + 100); stroke(ctx, YEL, 8)
    ctx.move_to(x_end, y0 + 38); ctx.line_to(x_end, y0 + 100); stroke(ctx, YEL, 8)
    label(ctx, 'OVER 1,000 YEARS', 540, y0 + 400, 56, a=seg(t, 2.4, 2.8))
    label(ctx, 'NOTHING LIKE IT', 540, 440, 52, a=seg(t, 0.3, 0.7))
    chapter(ctx, 6, 'LEGACY', a=seg(t, 0, 0.3))


def shot_end(ctx, t, T):
    ctx.set_source_rgb(*rgb('#12365a')); ctx.paint()
    greek_key(ctx, 300); greek_key(ctx, 1500)
    ctx.save(); ctx.translate(540, 700)
    gear(ctx, 0, 0, 230, 48, rot=t * 0.5, spokes=5, a=seg(t, 0, 0.4), patina=0.4)
    ctx.restore()
    otext(ctx, 'WHO BUILT IT?', 540, 1100, 78, YEL, a=seg(t, 0.2, 0.5))
    otext(ctx, 'NOBODY KNOWS.', 540, 1200, 78, WHITE, a=seg(t, 0.6, 0.9))
    otext(ctx, 'FOLLOW for more history', 540, 1360, 52, YEL, a=seg(t, 2.6, 3.0))


SHOTS = [
    (4.6, shot_hook), (6.2, shot_wreck), (5.8, shot_recover), (5.8, shot_gears), (4.6, shot_front), (6.4, shot_back),
    (4.6, shot_moon), (3.6, shot_games), (6.4, shot_research), (4.8, shot_legacy), (4.4, shot_end),
]


def whoosh(mx, t0, amp=0.16):
    n = mx.rng.standard_normal(int(0.5 * SR)); tt = mx.tt(0.5)
    env = np.sin(np.pi * tt / 0.5) ** 2
    k = 40; n = np.convolve(n, np.ones(k) / k, 'same')
    mx.put(t0 - 0.25, n * env * amp * 6)


def pop(mx, t0, f=880, amp=0.18):
    tt = mx.tt(0.15); mx.put(t0, np.sin(2 * np.pi * f * tt) * np.exp(-tt * 30) * amp)


def tick(mx, t0, amp=0.08, f=2400):
    tt = mx.tt(0.04); mx.put(t0, np.sin(2 * np.pi * f * tt) * np.exp(-tt * 140) * amp)


def music(mx, total):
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
    mx.drone(S[0] + 0.2, S[2] - S[0], 0.05, 48)                       # underwater hum
    for k in range(10): pop(mx, S[0] + 0.5 + k * 0.4, 500 + (k % 4) * 140, 0.08)
    mx.sting(S[0] + 3.4, 0.5)
    mx.drone(S[1] + 0.2, S[2] - S[1] - 0.2, 0.06, 40)
    for k in range(14): pop(mx, S[1] + 1.0 + k * 0.38, 300 + k * 18, 0.05)   # bubbles
    for k in range(4): mx.sting(S[2] + 0.5 + k * 0.6, 0.12)
    mx.creak(S[2] + 3.0, 1.2, 0.12)
    for k in range(int((S[4] - S[3]) * 5)): tick(mx, S[3] + 0.2 + k * 0.2, 0.07)    # gear ticking
    for k in range(int((S[5] - S[4]) * 6)): tick(mx, S[4] + 0.2 + k * 0.17, 0.06, 2000)
    for k in range(int((S[6] - S[5]) * 7)): tick(mx, S[5] + 0.2 + k * 0.14, 0.05, 2800)
    for k in range(int((S[7] - S[6]) * 6)): tick(mx, S[6] + 0.2 + k * 0.17, 0.06, 1800)
    mx.riser(S[8] + 1.4, 2.2, 0.16)
    mx.sting(S[8] + 3.4, 0.4)
    for k in range(6): pop(mx, S[8] + 4.0 + k * 0.18, 1200 + k * 120, 0.06)
    mx.sting(S[10] + 0.4, 0.5)


VO = [
    (0, 0.2, "Divers pulled a corroded lump of bronze from a shipwreck. Inside it was a computer, two thousand years old."),
    (1, 0.2, "In 1900, sponge divers found a Roman-era wreck, forty-five metres down, off the island of Antikythera."),
    (2, 0.2, "They raised statues, coins, jewellery. And one ugly lump, which fell apart into eighty-two fragments."),
    (3, 0.2, "Inside, at least thirty bronze gears, with tiny triangular teeth, cut by hand, in a case the size of a shoebox."),
    (4, 0.2, "Turn the crank, and the front dial showed the Sun, the Moon and its phase, against the zodiac."),
    (5, 0.2, "On the back, spiral dials tracked nineteen-year lunar cycles, and the Saros cycle, to predict eclipses."),
    (6, 0.2, "Even the Moon's uneven speed was copied, with a pin sliding in a slot."),
    (7, 0.2, "A small dial counted the four-year cycle of the great Greek games."),
    (8, 0.2, "In 1974, Derek de Solla Price published its gear scheme. In 2005, a three-D X-ray scan revealed hidden inscriptions."),
    (9, 0.2, "Nothing like it appears again for over a thousand years, until medieval astronomical clocks."),
    (10, 0.2, "Who built it, nobody knows. Two thousand years ago, someone put the sky in a box."),
]

if __name__ == '__main__':
    print('duration', render(SHOTS, sound, 'out.mp4', preview=PREVIEW, vo=VO, caption=caption, speed=1.1))
