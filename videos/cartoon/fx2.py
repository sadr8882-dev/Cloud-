"""Engine v2 (2026-12-13): richer drawing, lighting, particles, post-processing and sound.
Import after engine:  from fx2 import *
- person2(): shaded character with face, brows, lip-sync (talk=voice_level()), arms, walk cycle
- hall2 / storeroom / street2 / car: detailed sets with gradients, spot cones, glowing lasers
- dust / sparks / ring / flash: particles and screen effects (additive blending)
- make_post(): bloom + vignette + grade + film grain on every frame (pass render(post=...))
- sound: foley (steps, shutter, glass, zap), sirens, riser, tense music score, reverb (render(finish=...))
"""
import math
import numpy as np
import cairo
from PIL import Image, ImageFilter
from engine import *
import engine as E


# ---------------------------------------------------------------- colour helpers
def mix(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))
def shade(c, k): return mix(c, (0, 0, 0), k)
def tint(c, k): return mix(c, (1, 1, 1), k)
def col(c): return rgb(c) if isinstance(c, str) else c


def vol(ctx, c, w=5, lt=0.22, dk=0.30, a=1.0, ol=None, vert=False):
    """fill the current path with a light->dark gradient (soft volume) and an inked outline."""
    x0, y0, x1, y1 = ctx.path_extents()
    if x1 - x0 < 1: x1 = x0 + 1
    if y1 - y0 < 1: y1 = y0 + 1
    g = cairo.LinearGradient(x0, y0, x0, y1) if vert else cairo.LinearGradient(x0, y0, x1, y1)
    g.add_color_stop_rgba(0, *tint(c, lt), a); g.add_color_stop_rgba(0.55, *c, a); g.add_color_stop_rgba(1, *shade(c, dk), a)
    ctx.set_source(g); ctx.fill_preserve()
    if w > 0:
        ctx.set_source_rgba(*(ol or shade(c, 0.62)), a); ctx.set_line_width(w); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
    else:
        ctx.new_path()


def capsule(ctx, x0, y0, x1, y1, w, c):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x0, y0); ctx.line_to(x1, y1)
    ctx.set_source_rgb(*shade(c, 0.62)); ctx.set_line_width(w + 8); ctx.stroke_preserve()
    ctx.set_source_rgb(*c); ctx.set_line_width(w); ctx.stroke_preserve()
    ctx.save(); ctx.translate(-w * 0.2, 0); ctx.set_source_rgba(*tint(c, 0.35), 0.55); ctx.set_line_width(w * 0.25); ctx.stroke(); ctx.restore()
    ctx.set_line_cap(cairo.LINE_CAP_BUTT)


def glow(ctx, x, y, r, c, a):
    ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD)
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *c, a); g.add_color_stop_rgba(1, *c, 0)
    ctx.set_source(g); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill(); ctx.restore()


# ---------------------------------------------------------------- characters
DEFAULT2 = dict(skin='#ecc7a5', hair='#3a2a20', top='#3a4a6a', top2='#c9a24a', pants='#2a2d36', shoe='#15151a',
                hairstyle='short', iris='#4a6a8a', glasses=False, mustache=None, cap='#1b1c22')
REX2 = dict(skin='#d9b08c', hair='#6f6f6f', top='#2b2e38', top2='#4a4f60', pants='#1d1f26', shoe='#0f0f12',
            hairstyle='cap', cap='#1b1c22', iris='#3a6b8f')
ZOE2 = dict(skin='#f0cfb2', hair='#8a4ad9', top='#2f8f6a', top2='#e8f7f0', pants='#2a2d36', shoe='#e8eaf0',
            hairstyle='short', glasses=True, iris='#5b3b2a')
HALE2 = dict(skin='#e0b79a', hair='#c8c8c8', top='#3b4a63', top2='#c9a24a', pants='#242b3a', shoe='#16161a',
             hairstyle='hat', cap='#2b3550', mustache='#c8c8c8', iris='#4a3a2a')


def person2(ctx, x, y, s=1.0, st=None, t=0.0, face=1, walk=None, look=(0, 0), brow=0.0, browy=0.0, mouth='line',
            talk=0.0, blink=False, armL=None, armR=None, eyes=1.0, tremble=0.0, dk=0.0, shadow=True):
    """feet at (x, y); ~665 px tall at s=1. brow>0 angry / <0 worried; talk 0..1 opens the mouth (lip-sync)."""
    S = dict(DEFAULT2); S.update(st or {})
    C = lambda h: shade(col(h), dk)
    skin, hair, top, top2, pants, shoe = (C(S[k]) for k in ('skin', 'hair', 'top', 'top2', 'pants', 'shoe'))
    INK = shade(skin, 0.72)
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    if shadow:
        ellipse(ctx, 0, 4, 100, 16); fill(ctx, (0, 0, 0), 0.38)
    ctx.scale(face, 1)
    br = math.sin(t * 2.2) * 3
    bob = 0.0; la = ra = 0.0; ph = 0.0
    if walk is not None:
        ph = walk * 2 * math.pi; bob = -abs(math.sin(ph)) * 12; la = math.sin(ph) * 0.4; ra = -la
    ctx.translate(math.sin(t * 55) * 3 * tremble, bob)
    for side, ang in ((-1, la), (1, ra)):                                  # legs + shoes
        ctx.save(); ctx.translate(side * 27, -255); ctx.rotate(ang)
        rrect(ctx, -20, 0, 40, 236, 17); vol(ctx, pants, 5)
        ellipse(ctx, 7, 244, 36, 17); vol(ctx, shoe, 4)
        ellipse(ctx, 0, 236, 18, 6); fill(ctx, (1, 1, 1), 0.10)
        ctx.restore()
    rrect(ctx, -74, -492 + br * 0.3, 148, 246, 38); vol(ctx, top, 5)         # torso
    ctx.move_to(-26, -492); ctx.line_to(26, -492); ctx.line_to(0, -438); ctx.close_path(); vol(ctx, top2, 3)
    ctx.move_to(0, -438); ctx.line_to(0, -262); stroke(ctx, shade(top, 0.5), 3, 0.8)
    ctx.rectangle(-72, -274, 144, 20); fill(ctx, shade(pants, 0.3))
    rrect(ctx, -12, -276, 24, 24, 4); vol(ctx, C('#c9a24a'), 3)
    for side in (-1, 1):                                                   # chest shading folds
        ctx.move_to(side * 44, -400); ctx.curve_to(side * 52, -350, side * 38, -310, side * 46, -280); stroke(ctx, shade(top, 0.45), 4, 0.5)
    for side, arm in ((-1, armL), (1, armR)):                              # arms (angles: outward positive)
        a1, a2 = arm if arm else (0.10 + 0.04 * math.sin(t * 2 + side), 0.06)
        if walk is not None and arm is None: a1 = 0.18 + 0.12 * math.sin(ph + (math.pi if side < 0 else 0))
        ctx.save(); ctx.translate(side * 78, -464 + br * 0.4); ctx.rotate(-side * a1)
        capsule(ctx, 0, 0, 0, 104, 34, top)
        ctx.translate(0, 104); ctx.rotate(-side * a2)
        capsule(ctx, 0, 0, 0, 92, 30, top)
        ellipse(ctx, 0, 108, 20, 23); vol(ctx, skin, 4)
        ctx.restore()
    rrect(ctx, -21, -516, 42, 46, 12); vol(ctx, shade(skin, 0.12), 4)         # neck
    ctx.save(); ctx.translate(0, -580 + br * 0.4)                           # head
    for side in (-1, 1):
        ellipse(ctx, side * 82, 6, 14, 21); vol(ctx, skin, 4)
    if S['hairstyle'] == 'short':
        ellipse(ctx, 0, -6, 88, 92); fill(ctx, hair)
    elif S['hairstyle'] in ('long', 'bun'):
        rrect(ctx, -98, -76, 196, 150 if S['hairstyle'] == 'long' else 120, 70); vol(ctx, hair, 5)
    ellipse(ctx, 0, 0, 82, 88); vol(ctx, skin, 5, lt=0.14, dk=0.20)
    for side in (-1, 1):
        ellipse(ctx, side * 50, 34, 19, 11); fill(ctx, (1, 0.42, 0.42), 0.22)
    for side in (-1, 1):                                                    # eyes
        ex, ey = side * 32, -4
        o = 0.0 if blink else eyes
        if o > 0.08:
            ctx.save(); ellipse(ctx, ex, ey, 21, 25 * o); ctx.clip_preserve(); ctx.set_source_rgb(1, 1, 1); ctx.fill()
            ix, iy = ex + look[0] * 8, ey + look[1] * 8
            ellipse(ctx, ix, iy, 13, 14 * min(1, o + 0.2)); fill(ctx, C(S['iris']))
            ellipse(ctx, ix, iy, 6.5, 7); fill(ctx, (0.03, 0.03, 0.05))
            ellipse(ctx, ix - 4, iy - 5, 4.2, 4.2); fill(ctx, (1, 1, 1))
            ellipse(ctx, ix + 4, iy + 5, 2, 2); fill(ctx, (1, 1, 1), 0.8)
            ctx.restore()
            ctx.move_to(ex - 23, ey); ctx.curve_to(ex - 18, ey - 27 * o, ex + 18, ey - 27 * o, ex + 23, ey); stroke(ctx, INK, 6)
            ctx.move_to(ex - 19, ey + 6 * o); ctx.curve_to(ex - 8, ey + 25 * o, ex + 8, ey + 25 * o, ex + 19, ey + 6 * o); stroke(ctx, INK, 2, 0.5)
        else:
            ctx.move_to(ex - 21, ey + 2); ctx.curve_to(ex - 8, ey + 9, ex + 8, ey + 9, ex + 21, ey + 2); stroke(ctx, INK, 6)
        iy_ = -46 + brow * 12 - browy * 12; oy_ = -50 - brow * 6 - browy * 12     # brows
        ctx.move_to(side * 12, iy_); ctx.curve_to(side * 26, min(iy_, oy_) - 6, side * 42, oy_ - 3, side * 56, oy_ + 3)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); stroke(ctx, shade(hair, 0.2) if S['hairstyle'] != 'cap' else shade(hair, 0.3), 9); ctx.set_line_cap(cairo.LINE_CAP_BUTT)
    ctx.move_to(-5, 20); ctx.curve_to(-1, 30, 7, 30, 10, 21); stroke(ctx, shade(skin, 0.38), 4, 0.9)   # nose
    ellipse(ctx, -2, 12, 5, 3); fill(ctx, tint(skin, 0.5), 0.5)
    if talk > 0.06:                                                          # mouth
        rx, ry = 14 + talk * 9, 4 + talk * 22
        ellipse(ctx, 0, 52, rx, ry); ctx.save(); ctx.clip_preserve()
        ctx.set_source_rgb(0.32, 0.06, 0.09); ctx.paint()
        ctx.rectangle(-rx, 52 - ry, rx * 2, min(ry * 0.55, 9)); ctx.set_source_rgb(1, 1, 1); ctx.fill()
        ellipse(ctx, 0, 52 + ry * 0.75, rx * 0.6, ry * 0.5); fill(ctx, (0.9, 0.35, 0.4))
        ctx.restore(); ellipse(ctx, 0, 52, rx, ry); stroke(ctx, shade(skin, 0.7), 4)
    elif mouth == 'smile':
        ctx.move_to(-22, 46); ctx.curve_to(-10, 66, 10, 66, 22, 46); stroke(ctx, shade(skin, 0.7), 5)
    elif mouth == 'smirk':
        ctx.move_to(-16, 54); ctx.curve_to(0, 58, 12, 52, 24, 40); stroke(ctx, shade(skin, 0.7), 5)
    elif mouth == 'frown':
        ctx.move_to(-18, 62); ctx.curve_to(-8, 48, 8, 48, 18, 62); stroke(ctx, shade(skin, 0.7), 5)
    elif mouth == 'o':
        ellipse(ctx, 0, 56, 10, 14); fill(ctx, (0.3, 0.06, 0.08)); ellipse(ctx, 0, 56, 10, 14); stroke(ctx, shade(skin, 0.7), 4)
    else:
        ctx.move_to(-13, 54); ctx.line_to(13, 54); stroke(ctx, shade(skin, 0.7), 5)
    if S.get('mustache'):
        mc = C(S['mustache'])
        for side in (-1, 1):
            ctx.move_to(0, 38); ctx.curve_to(side * 16, 28, side * 44, 32, side * 54, 48)
            ctx.curve_to(side * 34, 52, side * 12, 46, 0, 46); ctx.close_path(); vol(ctx, mc, 3)
    if S['glasses']:
        for side in (-1, 1):
            rrect(ctx, side * 32 - 29, -4 - 27, 58, 54, 18); fill(ctx, (0.8, 0.92, 1), 0.12)
            rrect(ctx, side * 32 - 29, -4 - 27, 58, 54, 18); stroke(ctx, shade(C('#3a3a44'), 0.2), 5)
            ctx.move_to(side * 32 - 18, -20); ctx.line_to(side * 32 - 6, -26); stroke(ctx, (1, 1, 1), 4, 0.7)
        ctx.move_to(-3, -6); ctx.line_to(3, -6); stroke(ctx, C('#3a3a44'), 4)
    hs = S['hairstyle']
    if hs == 'cap':
        cc = C(S['cap'])
        for side in (-1, 1):
            ellipse(ctx, side * 76, -8, 13, 24); fill(ctx, hair)
        ctx.move_to(-88, -12); ctx.curve_to(-92, -128, 92, -128, 88, -12); ctx.curve_to(60, -38, -60, -38, -88, -12); vol(ctx, cc, 5)
        rrect(ctx, -98, -34, 196, 26, 13); vol(ctx, shade(cc, 0.25), 5)
        ellipse(ctx, 0, -108, 8, 6); fill(ctx, shade(cc, 0.3))
    elif hs == 'short':
        ctx.move_to(-90, -10)
        for k in range(9):
            a = math.pi * (1 - k / 8)
            ctx.line_to(math.cos(a) * (104 if k % 2 else 78), -26 - math.sin(a) * (116 if k % 2 else 78))
        ctx.line_to(90, -10); ctx.curve_to(50, -48, -50, -48, -90, -10); ctx.close_path(); vol(ctx, hair, 5)
        for k in range(3):
            ctx.move_to(-40 + k * 40, -82); ctx.line_to(-30 + k * 40, -58); stroke(ctx, tint(hair, 0.4), 4, 0.6)
    elif hs in ('long', 'bun'):
        if hs == 'bun':
            ellipse(ctx, 0, -112, 34, 30); vol(ctx, hair, 4)
        ctx.move_to(-92, -8); ctx.curve_to(-96, -122, 96, -122, 92, -8); ctx.curve_to(52, -54, -10, -48, -92, -8); vol(ctx, hair, 5)
    elif hs == 'bald':
        for side in (-1, 1):
            ellipse(ctx, side * 80, -6, 13, 28); vol(ctx, hair, 3)
        ellipse(ctx, -18, -74, 26, 9); fill(ctx, (1, 1, 1), 0.22)
    elif hs == 'hat':
        cc = C(S['cap'])
        for side in (-1, 1):
            ellipse(ctx, side * 79, 0, 10, 22); fill(ctx, hair)
        rrect(ctx, -82, -112, 164, 90, 30); vol(ctx, cc, 5)
        rrect(ctx, -86, -52, 172, 26, 8); vol(ctx, shade(cc, 0.35), 4)
        ellipse(ctx, 0, -22, 104, 16); vol(ctx, shade(cc, 0.5), 4)
        ellipse(ctx, 0, -84, 13, 15); vol(ctx, C('#d9b24a'), 3)
    ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- sets
def art(ctx, x, y, w, h, kind=0):
    pals = [('#f6c26b', '#e0724f', '#3b6b8f', '#2b4a3a'), ('#9ad1f0', '#e8f4fb', '#5b8f6b', '#2f5a46'),
            ('#2a2d6a', '#e86a8a', '#1a1a3a', '#0e0e22'), ('#f2d99b', '#d98a4a', '#7a5236', '#3e2a1c')]
    a, b, h1, h2 = (col(c) for c in pals[kind % 4])
    ctx.save(); ctx.rectangle(x, y, w, h); ctx.clip()
    g = cairo.LinearGradient(0, y, 0, y + h * 0.7); g.add_color_stop_rgb(0, *a); g.add_color_stop_rgb(1, *b)
    ctx.set_source(g); ctx.paint()
    ellipse(ctx, x + w * 0.68, y + h * 0.36, w * 0.11, w * 0.11); fill(ctx, (1, 0.96, 0.75), 0.9)
    for i, hc in enumerate((h1, h2)):
        ctx.move_to(x, y + h * (0.62 + 0.14 * i))
        for k in range(0, 9):
            ctx.line_to(x + w * k / 8, y + h * (0.55 + 0.14 * i) + math.sin(k * 1.3 + kind + i) * h * 0.07)
        ctx.line_to(x + w, y + h); ctx.line_to(x, y + h); ctx.close_path(); fill(ctx, hc)
    ctx.restore()
    ctx.rectangle(x - 9, y - 9, w + 18, h + 18)
    ctx.set_source_rgb(*col('#c9a24a')); ctx.set_line_width(18); ctx.stroke_preserve()
    ctx.set_source_rgb(*col('#7a5a1e')); ctx.set_line_width(3); ctx.stroke()


def hall2(ctx, t=0.0, lasers=0.0, spots=1.0, painting_door=0.0):
    """grand gallery: damask wall, gilded frames, marble floor, spot cones, glowing lasers. floor line y=1180."""
    FY = 1180
    g = cairo.LinearGradient(0, 0, 0, FY); g.add_color_stop_rgb(0, *col('#2b1523')); g.add_color_stop_rgb(0.6, *col('#5c2e40')); g.add_color_stop_rgb(1, *col('#7a3d52'))
    ctx.rectangle(0, 0, W, FY); ctx.set_source(g); ctx.fill()
    for xx in range(0, W, 90):
        ctx.rectangle(xx, 60, 34, FY - 60); ctx.set_source_rgba(1, 1, 1, 0.045); ctx.fill()
    g = cairo.LinearGradient(0, 0, 0, 74); g.add_color_stop_rgb(0, *col('#8a6a2a')); g.add_color_stop_rgb(1, *col('#c9a24a'))
    ctx.rectangle(0, 0, W, 74); ctx.set_source(g); ctx.fill()
    ctx.rectangle(0, 74, W, 8); fill(ctx, col('#4a3512'))
    ctx.rectangle(0, 896, W, FY - 896); fill(ctx, col('#3a1a2a'))
    for xx in range(30, W, 180):
        rrect(ctx, xx, 940, 150, 200, 6); stroke(ctx, col('#c9a24a'), 3, 0.35)
    ctx.rectangle(0, 884, W, 16); fill(ctx, col('#c9a24a')); ctx.rectangle(0, 884, W, 4); fill(ctx, col('#f2d68a'))
    art(ctx, 70, 330, 220, 280, 0); art(ctx, 790, 310, 220, 300, 1); art(ctx, 420, 390, 240, 190, 3)
    for px in (180, 900, 540):                                              # picture lights
        py = 300 if px != 540 else 360
        rrect(ctx, px - 40, py - 12, 80, 12, 5); fill(ctx, col('#c9a24a'))
    g = cairo.LinearGradient(0, FY, 0, H); g.add_color_stop_rgb(0, *col('#d4ccbf')); g.add_color_stop_rgb(1, *col('#625c52'))
    ctx.rectangle(0, FY, W, H - FY); ctx.set_source(g); ctx.fill()
    for i in range(1, 11):
        y = FY + i * i * 8 + i * 18
        ctx.move_to(0, y); ctx.line_to(W, y); stroke(ctx, (0, 0, 0), 3, 0.16)
    for xx in range(-700, W + 700, 170):
        ctx.move_to(W / 2 + (xx - W / 2) * 0.35, FY); ctx.line_to(xx, H); stroke(ctx, (0, 0, 0), 3, 0.14)
    ctx.rectangle(0, FY, W, 14); fill(ctx, (0, 0, 0), 0.25)
    if spots > 0:
        for sx in (270, 810):
            ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD)
            g = cairo.LinearGradient(0, 0, 0, FY + 300); g.add_color_stop_rgba(0, 1, 0.92, 0.7, 0.30 * spots); g.add_color_stop_rgba(1, 1, 0.92, 0.7, 0.03 * spots)
            ctx.move_to(sx - 14, 74); ctx.line_to(sx + 14, 74); ctx.line_to(sx + 250, FY + 300); ctx.line_to(sx - 250, FY + 300); ctx.close_path()
            ctx.set_source(g); ctx.fill(); ctx.restore()
            glow(ctx, sx, FY + 220, 280, (1, 0.9, 0.7), 0.22 * spots)
    if lasers > 0:
        ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD)
        for k in range(7):
            y0 = 1230 + k * 95; dr = math.sin(t * 1.5 + k) * 40
            y1 = y0 - 120 + (k % 2) * 240 - dr
            for wd, al, cc in ((22, 0.10, (1, 0.1, 0.12)), (8, 0.28, (1, 0.15, 0.18)), (3, 0.95 * lasers, (1, 0.7, 0.7))):
                ctx.move_to(0, y0 + dr); ctx.line_to(W, y1); ctx.set_source_rgba(*cc, al * min(1, lasers)); ctx.set_line_width(wd); ctx.stroke()
        ctx.restore()


def storeroom(ctx, t=0.0, swing=1.0):
    """secret storeroom: concrete, steel racks stacked with real masterpieces, swinging bare bulb."""
    FY = 1180
    g = cairo.LinearGradient(0, 0, 0, FY); g.add_color_stop_rgb(0, *col('#1d1f26')); g.add_color_stop_rgb(1, *col('#3f434d'))
    ctx.rectangle(0, 0, W, FY); ctx.set_source(g); ctx.fill()
    for yy in range(80, FY, 70):
        ctx.move_to(0, yy); ctx.line_to(W, yy); stroke(ctx, (0, 0, 0), 3, 0.22)
    for rx, kinds in ((40, (0, 2, 1)), (640, (3, 1, 2))):
        for lv in range(3):
            y = 360 + lv * 250
            ctx.rectangle(rx, y + 190, 400, 14); vol(ctx, col('#7a8796'), 3)
            for j in range(3):
                art(ctx, rx + 24 + j * 124, y + 10 + (j % 2) * 18, 100, 160 - (j % 2) * 30, kinds[(lv + j) % 3] + j)
        for px in (rx, rx + 392):
            ctx.rectangle(px, 330, 12, 700); vol(ctx, col('#7a8796'), 3)
    for (cx_, cy_, cw_, ch_) in ((470, 900, 130, 140), (470, 770, 110, 130)):
        rrect(ctx, cx_, cy_, cw_, ch_, 4); vol(ctx, col('#8a6a46'), 4)
    g = cairo.LinearGradient(0, FY, 0, H); g.add_color_stop_rgb(0, *col('#34363e')); g.add_color_stop_rgb(1, *col('#15161b'))
    ctx.rectangle(0, FY, W, H - FY); ctx.set_source(g); ctx.fill()
    bx = 540 + math.sin(t * 1.6) * 40 * swing; by = 330
    ctx.move_to(540, 0); ctx.line_to(bx, by); stroke(ctx, (0, 0, 0), 4)
    ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD)
    g = cairo.RadialGradient(bx, by, 10, bx, by + 300, 800); g.add_color_stop_rgba(0, 1, 0.85, 0.5, 0.26); g.add_color_stop_rgba(1, 1, 0.85, 0.5, 0)
    ctx.set_source(g); ctx.arc(bx, by + 300, 800, 0, 2 * math.pi); ctx.fill(); ctx.restore()
    ellipse(ctx, bx, by + 14, 18, 24); fill(ctx, (1, 0.95, 0.7)); glow(ctx, bx, by + 14, 140, (1, 0.9, 0.6), 0.30)


def car(ctx, x, y, s, t, ph=0.0):
    """police car, bottom-centre; light bar flashes red/blue."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ellipse(ctx, 0, 6, 200, 22); fill(ctx, (0, 0, 0), 0.4)
    rrect(ctx, -190, -92, 380, 84, 28); vol(ctx, col('#eef0f4'), 5)
    rrect(ctx, -190, -48, 380, 40, 18); vol(ctx, col('#1b2540'), 4)
    ctx.move_to(-110, -92); ctx.line_to(-72, -150); ctx.line_to(78, -150); ctx.line_to(118, -92); ctx.close_path(); vol(ctx, col('#eef0f4'), 5)
    ctx.move_to(-92, -96); ctx.line_to(-62, -140); ctx.line_to(-6, -140); ctx.line_to(-6, -96); ctx.close_path(); fill(ctx, col('#2a3a55'))
    ctx.move_to(6, -96); ctx.line_to(6, -140); ctx.line_to(68, -140); ctx.line_to(100, -96); ctx.close_path(); fill(ctx, col('#2a3a55'))
    f = (math.sin((t + ph) * 14) > 0)
    rrect(ctx, -52, -172, 52, 22, 6); fill(ctx, (1, 0.12, 0.12) if f else shade((1, 0.12, 0.12), 0.6))
    rrect(ctx, 0, -172, 52, 22, 6); fill(ctx, (0.2, 0.4, 1) if not f else shade((0.2, 0.4, 1), 0.6))
    text(ctx, 'POLICE', 0, -22, 30, col('#eef0f4'))
    for wx in (-120, 120):
        ellipse(ctx, wx, -6, 34, 34); fill(ctx, col('#15161b')); ellipse(ctx, wx, -6, 16, 16); fill(ctx, col('#8a909c'))
    ctx.restore()
    glow(ctx, x - 26 * s, y - 160 * s, 260 * s, (1, 0.1, 0.1), 0.55 if f else 0.0)
    glow(ctx, x + 26 * s, y - 160 * s, 260 * s, (0.2, 0.4, 1), 0.55 if not f else 0.0)


def street2(ctx, t=0.0, police=1.0):
    museum_facade(ctx, t, lit=0.5)
    g = cairo.LinearGradient(0, 1330, 0, H); g.add_color_stop_rgb(0, *col('#232a3d')); g.add_color_stop_rgb(1, *col('#0c0f18'))
    ctx.rectangle(0, 1330, W, H - 1330); ctx.set_source(g); ctx.fill()
    for k in range(5):
        ctx.rectangle(80 + k * 220, 1560, 110, 14); fill(ctx, (1, 1, 1), 0.12)
    if police > 0:
        car(ctx, 300, 1420, 0.95, t, 0.0); car(ctx, 800, 1470, 1.05, t, 0.5)


# ---------------------------------------------------------------- particles / screen fx
def dust(ctx, t, x0, y0, x1, y1, n=50, a=0.5, seed=1):
    rng = np.random.default_rng(seed)
    ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD)
    for i in range(n):
        px = x0 + ((rng.random() * (x1 - x0)) + math.sin(t * 0.6 + i) * 20 + t * (6 + rng.random() * 10)) % (x1 - x0)
        py = y0 + ((rng.random() * (y1 - y0)) - t * (10 + rng.random() * 14)) % (y1 - y0)
        r = 1.5 + rng.random() * 3
        ctx.arc(px, py, r, 0, 2 * math.pi); ctx.set_source_rgba(1, 0.95, 0.8, a * (0.4 + 0.6 * abs(math.sin(t * 1.5 + i))))
        ctx.fill()
    ctx.restore()


def sparks(ctx, x, y, ts, seed=0, n=34, power=700, g=1500, up=True):
    if ts < 0 or ts > 1.0: return
    rng = np.random.default_rng(seed)
    ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        ang = rng.uniform(-math.pi, 0) if up else rng.uniform(0, math.pi)
        sp = power * (0.3 + rng.random() * 0.9)
        vx, vy = math.cos(ang) * sp, math.sin(ang) * sp
        px, py = x + vx * ts, y + vy * ts + 0.5 * g * ts * ts
        pt = max(0, ts - 0.04); qx, qy = x + vx * pt, y + vy * pt + 0.5 * g * pt * pt
        al = max(0.0, 1 - ts / (0.5 + rng.random() * 0.5))
        ctx.move_to(qx, qy); ctx.line_to(px, py); ctx.set_source_rgba(1, 0.75 + 0.25 * rng.random(), 0.3, al); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()


def ring(ctx, x, y, ts, r=520, w=18, c=(1, 1, 1)):
    if ts < 0 or ts > 0.6: return
    u = ts / 0.6
    ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD)
    ctx.arc(x, y, r * (1 - (1 - u) ** 3), 0, 2 * math.pi); ctx.set_source_rgba(*c, 0.7 * (1 - u)); ctx.set_line_width(w * (1 - u) + 2); ctx.stroke()
    ctx.restore()


def flash(ctx, a, c=(1, 1, 1)):
    if a <= 0.01: return
    ctx.save(); ctx.set_source_rgba(*c, min(1, a)); ctx.paint(); ctx.restore()


def hand_open(ctx, x, y, s=1.0, skin='#d9b08c'):
    """open palm, fingers up, centred on the palm."""
    sk = col(skin)
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -90, 40, 180, 200, 60); vol(ctx, shade(sk, 0.1), 5)
    for i, (fx, fl, ang) in enumerate(((-72, 150, -0.22), (-26, 190, -0.07), (24, 190, 0.07), (70, 150, 0.22))):
        ctx.save(); ctx.translate(fx, 50); ctx.rotate(ang)
        rrect(ctx, -22, -fl, 44, fl + 20, 22); vol(ctx, sk, 5); ctx.restore()
    ctx.save(); ctx.translate(-90, 120); ctx.rotate(-0.9); rrect(ctx, -22, -130, 44, 150, 22); vol(ctx, sk, 5); ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- post-processing
_rng = np.random.default_rng(1)
_R2 = None


def make_post(cfg=None):
    """bloom + grade + vignette + grain. cfg: {shot_index: {bloom, thr, vig, grain, tint, warm}}."""
    global _R2
    if _R2 is None:
        xs = np.linspace(-1, 1, W, dtype=np.float32)[None, :]; ys = np.linspace(-1, 1, H, dtype=np.float32)[:, None]
        _R2 = np.clip((xs * xs * 0.9 + ys * ys * 0.5) / 1.4, 0, 1)
    base = dict(bloom=0.55, thr=0.58, vig=0.55, grain=0.028, tint=(0.00, 0.025, 0.05), warm=(0.05, 0.02, 0.0))
    cfg = cfg or {}

    def post(surf, t, si, ts):
        c = dict(base); c.update(cfg.get(si, {}))
        buf = np.frombuffer(surf.get_data(), np.uint8).reshape(H, W, 4)
        img = buf[:, :, 2::-1].astype(np.float32) / 255.0                       # BGR -> RGB
        small = img.reshape(H // 4, 4, W // 4, 4, 3).mean((1, 3))
        im = Image.fromarray((np.clip((small - c['thr']) * 2.6, 0, 1) * 255).astype(np.uint8))
        b1 = np.asarray(im.filter(ImageFilter.GaussianBlur(3)), dtype=np.float32) / 255
        b2 = np.asarray(im.filter(ImageFilter.GaussianBlur(12)), dtype=np.float32) / 255
        bl = np.asarray(Image.fromarray((np.clip(b1 * 0.55 + b2 * 0.95, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), dtype=np.float32) / 255
        img += bl * c['bloom']
        np.clip(img, 0, 1, out=img)
        lum = img.mean(2, keepdims=True)
        img += (1 - lum) * np.array(c['tint'], np.float32) + lum * np.array(c['warm'], np.float32)
        img = img * 0.62 + img * img * (3 - 2 * img) * 0.38                       # gentle S-curve
        img *= (1 - c['vig'] * _R2)[:, :, None]
        n = _rng.standard_normal((H // 2, W // 2)).astype(np.float32) * c['grain']
        img += np.repeat(np.repeat(n, 2, 0), 2, 1)[:, :, None]
        out = np.empty((H, W, 4), np.uint8)
        out[:, :, 0] = np.clip(img[:, :, 2] * 255, 0, 255); out[:, :, 1] = np.clip(img[:, :, 1] * 255, 0, 255)
        out[:, :, 2] = np.clip(img[:, :, 0] * 255, 0, 255); out[:, :, 3] = 255
        return out.tobytes()
    return post


# ---------------------------------------------------------------- sound v2
def _lp(x, k): return np.convolve(x, np.ones(k) / k, 'same')
def _hp(x, k): return x - _lp(x, k)


def foot(mx, t, amp=0.2):
    tt = mx.tt(0.16); nz = _lp(mx.rng.standard_normal(len(tt)), 18)
    mx.put(t, np.sin(2 * np.pi * (75 - 60 * tt) * tt) * np.exp(-tt * 38) * 1.2 + nz * np.exp(-tt * 55) * 2.2, amp)


def steps(mx, t0, n, gap=0.46, amp=0.18):
    for i in range(n): foot(mx, t0 + i * gap, amp * (0.85 + 0.3 * mx.rng.random()))


def roomtone(mx, t0, d, amp=0.03):
    tt = mx.tt(d); env = np.minimum(1, tt / 1.0) * np.minimum(1, (d - tt) / 1.0)
    mx.put(t0, (_lp(mx.rng.standard_normal(len(tt)), 150) * 4 + np.sin(2 * np.pi * 58 * tt) * 0.4) * env, amp)


def laserhum(mx, t0, d, amp=0.04):
    tt = mx.tt(d); saw = ((tt * 110) % 1) * 2 - 1; trem = 0.7 + 0.3 * np.sin(2 * np.pi * 7 * tt)
    env = np.minimum(1, tt / 0.5) * np.minimum(1, (d - tt) / 0.5)
    mx.put(t0, (saw * trem + np.sin(2 * np.pi * 880 * tt) * 0.12) * env, amp)


def zap2(mx, t, amp=0.3):
    tt = mx.tt(0.6); f = 3000 * np.exp(-tt * 7) + 150; ph = np.cumsum(f) / SR * 2 * np.pi
    mx.put(t, np.sin(ph) * np.exp(-tt * 6) + _lp(mx.rng.standard_normal(len(tt)), 4) * np.exp(-tt * 20), amp)


def siren(mx, t0, d, amp=0.14, lo=700, hi=1200, rate=1.2):
    tt = mx.tt(d); f = (lo + hi) / 2 + (hi - lo) / 2 * np.sin(2 * np.pi * rate * tt); ph = np.cumsum(f) / SR * 2 * np.pi
    env = np.minimum(1, tt / 0.15) * np.minimum(1, (d - tt) / 0.3)
    mx.put(t0, (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)) * env, amp)


def shutter(mx, t, amp=0.7):
    tt = mx.tt(1.6)
    sig = _lp(mx.rng.standard_normal(len(tt)), 5) * np.exp(-tt * 10) * 1.5 + np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 7) * 1.4
    for f, r, a in ((311, 4, .35), (517, 5, .3), (733, 6, .25), (1180, 8, .2), (1630, 9, .15)):
        sig += np.sin(2 * np.pi * f * tt) * np.exp(-tt * r) * a
    mx.put(t, sig, amp)


def impact(mx, t, amp=0.6):
    tt = mx.tt(1.2); f = 110 * np.exp(-tt * 5) + 30; ph = np.cumsum(f) / SR * 2 * np.pi
    mx.put(t, np.sin(ph) * np.exp(-tt * 4) + _lp(mx.rng.standard_normal(len(tt)), 30) * np.exp(-tt * 14) * 1.5, amp)


def glass(mx, t, amp=0.25):
    tt = mx.tt(0.7); sig = sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * r) for f, r in ((2600, 9), (3300, 11), (4100, 14), (5200, 18)))
    mx.put(t, sig + _hp(mx.rng.standard_normal(len(tt)), 6) * np.exp(-tt * 30), amp)


def whoosh2(mx, t, d=0.7, amp=0.25):
    tt = mx.tt(d); nz = mx.rng.standard_normal(len(tt)); env = np.sin(np.pi * tt / d) ** 2
    mx.put(t - d * 0.4, (_hp(nz, 40) * 0.6 + _lp(nz, 6) * 0.8) * env, amp)


def radio(mx, t, d=0.5, amp=0.1):
    tt = mx.tt(d); gate = (np.sin(2 * np.pi * 23 * tt) > -0.2).astype(float)
    mx.put(t, _lp(mx.rng.standard_normal(len(tt)), 3) * gate * np.exp(-tt * 3) + np.sin(2 * np.pi * 1800 * tt) * (tt < 0.05), amp)


def riser2(mx, t, d=2.5, amp=0.3):
    tt = mx.tt(d); env = (tt / d) ** 2; f = 200 + 2200 * (tt / d) ** 2; ph = np.cumsum(f) / SR * 2 * np.pi
    mx.put(t, np.sin(ph) * env * 0.5 + _hp(mx.rng.standard_normal(len(tt)), 30) * env * 0.5, amp)


def stab(mx, t, notes=(220, 261.6, 329.6), amp=0.2):
    tt = mx.tt(1.4); sig = sum(np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(4 * np.pi * f * tt) + 0.25 * np.sin(6 * np.pi * f * tt) for f in notes)
    mx.put(t, sig * np.exp(-tt * 3.2), amp * 0.4)


def music(mx, start, stop, bpm=120, amp=1.0, kick=True):
    """tense heist score in A minor: pad, pulsing bass, soft kick, hats, plucked arpeggio. bar = 4 beats."""
    beat = 60 / bpm; bar = 4 * beat
    prog = [(110.0, (220, 261.6, 329.6)), (87.3, (174.6, 220, 261.6)), (130.8, (261.6, 329.6, 392)), (82.4, (164.8, 207.7, 246.9))]
    pat = [0, 1, 2, 1, 0, 2, 1, 2, 0, 1, 2, 1, 2, 1, 0, 1]
    nb = int((stop - start) / bar) + 1
    for bi in range(nb):
        t0 = start + bi * bar; root, ch = prog[bi % 4]
        if t0 > stop: break
        tt = mx.tt(bar); env = np.minimum(1, tt / 0.6) * np.minimum(1, (bar - tt) / 0.6)
        pad = sum(np.sin(2 * np.pi * f * tt) + 0.6 * np.sin(2 * np.pi * f * 1.004 * tt) for f in ch)
        mx.put(t0, pad * env, 0.016 * amp)
        for k in range(8):                                                   # bass eighths
            bt = mx.tt(beat / 2); f = root * (2 if k in (3, 7) else 1)
            mx.put(t0 + k * beat / 2, (np.sin(2 * np.pi * f * bt) + 0.45 * np.sin(4 * np.pi * f * bt)) * np.exp(-bt * 7), 0.13 * amp)
        for k in range(4):
            if kick:
                kt = mx.tt(0.22); mx.put(t0 + k * beat, np.sin(2 * np.pi * (46 + 70 * np.exp(-kt * 28)) * kt) * np.exp(-kt * 14), 0.24 * amp)
            ht = mx.tt(0.05); mx.put(t0 + k * beat + beat / 2, _hp(mx.rng.standard_normal(len(ht)), 4) * np.exp(-ht * 90), 0.035 * amp)
        for k in range(16):                                                   # arp pluck
            pt = mx.tt(0.28); f = ch[pat[k] % 3] * (2 if k % 4 == 3 else 1)
            mx.put(t0 + k * beat / 4, np.sin(2 * np.pi * f * pt) * np.exp(-pt * 15), 0.045 * amp * (0.6 + 0.4 * (k % 4 == 0)))


def reverb(mx, wet=0.2, rt=1.1):
    from scipy.signal import fftconvolve
    n = int(rt * SR); tt = np.arange(n) / SR
    ir = _lp(np.random.default_rng(3).standard_normal(n) * np.exp(-tt * 5.2), 6); ir[:int(0.012 * SR)] = 0
    w = fftconvolve(mx.out, ir)[:len(mx.out)]
    w *= (np.sqrt(np.mean(mx.out ** 2)) + 1e-9) / (np.sqrt(np.mean(w ** 2)) + 1e-9) * wet
    mx.out = mx.out + w


# ---------------------------------------------------------------- elevator set (story 12-14 "FLOOR 13")
def elevator_back(ctx, t=0.0, light=1.0, red=0.0, flood=0.0):
    """inside an elevator, camera at the doors looking at the back wall. floor line y=1500."""
    FY = 1500
    g = cairo.LinearGradient(0, 0, 0, FY); g.add_color_stop_rgb(0, *col('#9aa0aa')); g.add_color_stop_rgb(1, *col('#5d636e'))
    ctx.rectangle(0, 0, W, FY); ctx.set_source(g); ctx.fill()
    for x in range(0, W, 180):
        ctx.rectangle(x, 150, 6, FY - 150); fill(ctx, (0, 0, 0), 0.25); ctx.rectangle(x + 6, 150, 3, FY - 150); fill(ctx, (1, 1, 1), 0.10)
    g = cairo.LinearGradient(0, 0, 0, 150); g.add_color_stop_rgb(0, *col('#23262d')); g.add_color_stop_rgb(1, *col('#3a3e47'))
    ctx.rectangle(0, 0, W, 150); ctx.set_source(g); ctx.fill()
    rrect(ctx, 200, 40, 680, 70, 14); fill(ctx, mix(col('#2a2c30'), (1, 0.97, 0.88), light))
    ctx.rectangle(60, 1020, W - 120, 26); vol(ctx, col('#c9ced8'), 4)
    for bx in (140, 900):
        ctx.rectangle(bx, 1040, 22, 40); fill(ctx, col('#7a8090'))
    ctx.rectangle(0, 1380, W, FY - 1380); fill(ctx, col('#3d424b')); ctx.rectangle(0, 1380, W, 6); fill(ctx, (1, 1, 1), 0.18)
    ctx.move_to(0, 0); ctx.line_to(90, 150); ctx.line_to(90, FY); ctx.line_to(0, FY + 80); ctx.close_path(); fill(ctx, (0, 0, 0), 0.50)
    ctx.move_to(W, 0); ctx.line_to(W - 90, 150); ctx.line_to(W - 90, FY); ctx.line_to(W, FY + 80); ctx.close_path(); fill(ctx, (0, 0, 0), 0.50)
    g = cairo.LinearGradient(0, FY, 0, H); g.add_color_stop_rgb(0, *col('#30333b')); g.add_color_stop_rgb(1, *col('#101116'))
    ctx.rectangle(0, FY, W, H - FY); ctx.set_source(g); ctx.fill()
    for i in range(1, 9):
        y = FY + i * i * 7 + i * 14
        ctx.move_to(0, y); ctx.line_to(W, y); stroke(ctx, (0, 0, 0), 3, 0.3)
    for xx in range(-500, W + 500, 150):
        ctx.move_to(W / 2 + (xx - W / 2) * 0.4, FY); ctx.line_to(xx, H); stroke(ctx, (0, 0, 0), 3, 0.25)
    glow(ctx, 540, 120, 560, (1, 0.96, 0.85), 0.35 * light); glow(ctx, 540, FY + 120, 420, (1, 0.96, 0.85), 0.13 * light)
    if light < 1:
        ctx.set_source_rgba(0, 0, 0.03, (1 - light) * 0.86); ctx.paint()
    if red > 0:
        ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD); ctx.set_source_rgba(0.9, 0.04, 0.04, red * (0.22 + 0.1 * math.sin(t * 5))); ctx.paint(); ctx.restore()
        glow(ctx, 540, 80, 460, (1, 0.1, 0.1), 0.5 * red * (0.6 + 0.4 * math.sin(t * 5)))
    if flood > 0:
        figure(ctx, 540, FY, 0.95, alpha=min(1, flood * 1.2), eyes=1.0, t=t)
        ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD)
        g = cairo.RadialGradient(540, H + 120, 40, 540, H + 120, 1500); g.add_color_stop_rgba(0, 1, 0.96, 0.85, 0.70 * flood); g.add_color_stop_rgba(1, 1, 0.96, 0.85, 0.0)
        ctx.set_source(g); ctx.paint()
        ctx.move_to(230, H); ctx.line_to(850, H); ctx.line_to(740, FY); ctx.line_to(340, FY); ctx.close_path(); ctx.set_source_rgba(1, 0.96, 0.85, 0.35 * flood); ctx.fill()
        ctx.restore()


def digits(ctx, s, x, y, size, c, a=1.0):
    glow(ctx, x, y - size * 0.35, size * 1.3, c, 0.45 * a)
    text(ctx, s, x, y, size, c, a=a)


def panel(ctx, t, floor='9', show13=0.0, red=0.0, shake=0.0):
    """close-up of the elevator panel: floor display and a 2x7 button grid (no 13 ... until it appears)."""
    ctx.set_source_rgb(*col('#101218')); ctx.paint()
    rrect(ctx, 170, 230, 740, 1340, 44); vol(ctx, col('#a8aebb'), 6, lt=0.12, dk=0.3)
    rrect(ctx, 230, 300, 620, 300, 24); fill(ctx, col('#160a06')); rrect(ctx, 230, 300, 620, 300, 24); stroke(ctx, (0, 0, 0), 6)
    dc = mix((1, 0.55, 0.12), (1, 0.12, 0.1), red)
    digits(ctx, floor, 540, 540, 230, dc)
    cells = list(range(1, 13)) + [None, 14]
    for i, n in enumerate(cells):
        c_, r_ = i % 2, i // 2
        bx = 400 + c_ * 280; by = 1440 - r_ * 124 - 0
        if n is None:
            if show13 > 0:
                glow(ctx, bx, by, 130, (1, 0.1, 0.1), 0.8 * show13 * (0.7 + 0.3 * math.sin(t * 9)))
                ellipse(ctx, bx, by, 46, 46); fs_ = (1, 0.15, 0.15)
                ctx.set_source_rgba(*fs_, show13); ctx.fill_preserve(); ctx.set_source_rgba(0.2, 0, 0, show13); ctx.set_line_width(6); ctx.stroke()
                text(ctx, '13', bx, by + 15, 42, (1, 1, 1), a=show13)
            else:
                ellipse(ctx, bx, by, 46, 46); fill(ctx, (0, 0, 0), 0.25)
            continue
        ellipse(ctx, bx, by, 46, 46); vol(ctx, col('#d9dde6'), 5)
        text(ctx, str(n), bx, by + 15, 42, col('#23262d'))
        if n == int(floor if floor.isdigit() else 0):
            glow(ctx, bx, by, 90, (1, 0.7, 0.3), 0.5)


def phone(ctx, x, y, s, t, lines, buzz=0.0, a=1.0):
    ctx.save(); ctx.translate(x + math.sin(t * 90) * 6 * buzz, y + math.cos(t * 77) * 4 * buzz); ctx.scale(s, s)
    glow(ctx, 0, 0, 560, (0.4, 0.7, 1), 0.28 * a)
    rrect(ctx, -230, -420, 460, 840, 54); vol(ctx, col('#1b1d24'), 6)
    rrect(ctx, -208, -396, 416, 792, 38); fill(ctx, (0.04, 0.06, 0.1), a)
    text(ctx, 'NO SIGNAL', -190, -352, 24, (1, 0.35, 0.3), align='left', a=a)
    text(ctx, 'Unknown', 0, -300, 38, (1, 1, 1), a=a)
    rrect(ctx, -180, -150, 360, 70 + 62 * len(lines), 30); fill(ctx, (0.22, 0.27, 0.38), a)
    for i, ln in enumerate(lines):
        text(ctx, ln, 0, -85 + i * 62, 46, (1, 0.9, 0.9), a=a)
    ctx.restore()


def tag(ctx, s, x, y, a=1.0, size=34):
    if a <= 0: return
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
    tw = ctx.text_extents(s)[2]
    rrect(ctx, x - tw / 2 - 18, y - size * 0.95, tw + 36, size * 1.45, 12); ctx.set_source_rgba(0.98, 0.82, 0.25, a); ctx.fill_preserve()
    ctx.set_source_rgba(0.08, 0.08, 0.12, a); ctx.set_line_width(4); ctx.stroke()
    text(ctx, s, x, y, size, (0.1, 0.1, 0.15), a=a)


def pizza(ctx, x, y, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -92, -26, 184, 44, 8); vol(ctx, col('#d9a066'), 4)
    rrect(ctx, -92, -40, 184, 20, 6); vol(ctx, col('#e8b878'), 4)
    ellipse(ctx, 0, -30, 26, 8); fill(ctx, (0.85, 0.2, 0.2), 0.8)
    ctx.restore()


def ding(mx, t, amp=0.25):
    tt = mx.tt(1.2); mx.put(t, (np.sin(2 * np.pi * 880 * tt) + 0.6 * np.sin(2 * np.pi * 1318.5 * tt)) * np.exp(-tt * 4.5), amp)


def powerdown(mx, t, amp=0.5):
    tt = mx.tt(1.3); f = 400 * np.exp(-tt * 3.0) + 30; ph = np.cumsum(f) / SR * 2 * np.pi
    mx.put(t, np.sin(ph) * np.exp(-tt * 2.4) + _hp(mx.rng.standard_normal(len(tt)), 20) * np.exp(-tt * 9) * 0.5, amp)


def buzz(mx, t, amp=0.25):
    tt = mx.tt(0.5); gate = (np.sin(2 * np.pi * 12 * tt) > -0.3).astype(float)
    mx.put(t, (np.sin(2 * np.pi * 160 * tt) + 0.5 * np.sin(2 * np.pi * 320 * tt)) * gate * np.exp(-tt * 1.5), amp)


def knock_metal(mx, t, amp=0.7):
    tt = mx.tt(0.9); sig = np.sin(2 * np.pi * 95 * tt) * np.exp(-tt * 12) * 1.3 + _lp(mx.rng.standard_normal(len(tt)), 6) * np.exp(-tt * 60) * 1.5
    for f, r, a in ((410, 9, .3), (860, 12, .22), (1320, 14, .15)): sig += np.sin(2 * np.pi * f * tt) * np.exp(-tt * r) * a
    mx.put(t, sig, amp)


def elevator_hum(mx, t0, d, amp=0.06):
    tt = mx.tt(d); env = np.minimum(1, tt / 0.6) * np.minimum(1, (d - tt) / 0.6)
    mx.put(t0, (np.sin(2 * np.pi * 52 * tt) + 0.5 * np.sin(2 * np.pi * 104 * tt) + _lp(mx.rng.standard_normal(len(tt)), 60) * 1.5) * env, amp)


# ---------------------------------------------------------------- story 12-14 part 2 sets
CLEANER2 = dict(DEFAULT2, hair='#c9c9c9', hairstyle='bun', top='#3f8fa8', top2='#f4fbff', pants='#3a3a4a', shoe='#2b2b33',
                glasses=True, skin='#d9a77f', iris='#3a2a1a')


def office13(ctx, t=0.0, exit_glow=1.0, people=True):
    """the floor that does not exist: dark open-plan office in one-point perspective, frozen silhouettes, red EXIT sign."""
    vx, vy = 540, 820
    ctx.rectangle(0, 0, W, H); ctx.set_source_rgb(*col('#14161e')); ctx.paint()
    g = cairo.LinearGradient(0, 0, 0, vy); g.add_color_stop_rgb(0, *col('#0b0c12')); g.add_color_stop_rgb(1, *col('#242836'))
    ctx.move_to(0, 0); ctx.line_to(W, 0); ctx.line_to(vx + 220, vy - 120); ctx.line_to(vx - 220, vy - 120); ctx.close_path(); ctx.set_source(g); ctx.fill()
    g = cairo.LinearGradient(0, H, 0, vy); g.add_color_stop_rgb(0, *col('#0d0e14')); g.add_color_stop_rgb(1, *col('#2c3040'))
    ctx.move_to(0, H); ctx.line_to(W, H); ctx.line_to(vx + 220, vy + 120); ctx.line_to(vx - 220, vy + 120); ctx.close_path(); ctx.set_source(g); ctx.fill()
    for k in range(1, 12):                                       # floor tiles
        u = k / 12; y = lerp(H, vy + 120, u ** 0.8)
        ctx.move_to(lerp(0, vx - 220, u ** 0.8), y); ctx.line_to(lerp(W, vx + 220, u ** 0.8), y)
    for k in range(-6, 7):
        ctx.move_to(vx + k * 40, vy + 120); ctx.line_to(vx + k * 190, H)
    ctx.set_source_rgba(1, 1, 1, 0.05); ctx.set_line_width(2); ctx.stroke()
    for side in (-1, 1):                                         # side walls + windows
        ctx.move_to(540 + side * 540, 0); ctx.line_to(540 + side * 220, vy - 120); ctx.line_to(540 + side * 220, vy + 120); ctx.line_to(540 + side * 540, H); ctx.close_path()
        ctx.set_source_rgba(0.04, 0.05, 0.09, 0.9); ctx.fill()
    ctx.rectangle(vx - 220, vy - 120, 440, 240); ctx.set_source_rgb(*col('#0a0b10')); ctx.fill()
    # desks: dark slabs with monitors, shrinking toward the vanishing point
    for k in range(5):
        u = 1 - k / 5.5; sc = 0.25 + 0.75 * u ** 1.6; y = lerp(vy + 130, 1560, u ** 1.6)
        for side in (-1, 1):
            x = vx + side * lerp(260, 640, u ** 1.2)
            ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc)
            rrect(ctx, -200, -40, 400, 60, 8); ctx.set_source_rgb(*col('#262a38')); ctx.fill_preserve(); ctx.set_source_rgb(*INK) if 'INK' in globals() else ctx.set_source_rgb(0.05, 0.05, 0.09); ctx.set_line_width(5); ctx.stroke()
            rrect(ctx, -80, -190, 160, 120, 10); ctx.set_source_rgb(*col('#1a2230')); ctx.fill_preserve(); ctx.set_source_rgba(0.45, 0.75, 1, 0.45 * (0.6 + 0.4 * math.sin(t * 2 + k + side))); ctx.set_line_width(5); ctx.stroke()
            ctx.restore()
    if people:                                                    # frozen silhouettes with glinting eyes, all facing the elevator
        pts = [(-300, 1380, 0.52), (300, 1380, 0.52), (-190, 1170, 0.36), (200, 1170, 0.36), (-120, 1040, 0.25), (130, 1040, 0.25),
               (-70, 960, 0.17), (80, 960, 0.17), (0, 900, 0.14)]
        for (dx, y, s_) in pts:
            x = vx + dx
            ctx.save(); ctx.translate(x, y); ctx.scale(s_, s_)
            ctx.move_to(-55, 0); ctx.curve_to(-70, -300, -70, -460, -40, -520); ctx.curve_to(-30, -640, 30, -640, 40, -520); ctx.curve_to(70, -460, 70, -300, 55, 0); ctx.close_path()
            ctx.set_source_rgba(0.02, 0.02, 0.05, 0.98); ctx.fill_preserve(); ctx.set_source_rgba(0.55, 0.68, 1, 0.5); ctx.set_line_width(6); ctx.stroke()
            for sx in (-1, 1): ellipse(ctx, sx * 14, -560, 9, 7); ctx.set_source_rgba(0.92, 0.95, 1, 0.9); ctx.fill()
            ctx.restore()
    for k in range(4):                                           # dead ceiling lights, one flickering
        u = (k + 1) / 5; y = lerp(0, vy - 130, u ** 0.9)
        on = 1.0 if (k == 2 and math.sin(t * 17) > 0.2) else 0.0
        w_ = 280 * (1 - u) + 40
        ctx.rectangle(vx - w_ / 2, y, w_, 14 * (1 - u) + 4); ctx.set_source_rgba(0.9, 0.95, 1, 0.1 + 0.6 * on); ctx.fill()
    ctx.rectangle(vx - 80, vy - 150, 160, 52); ctx.set_source_rgb(*col('#2a0a0a')); ctx.fill()
    text(ctx, 'EXIT', vx, vy - 108, 40, (1, 0.18, 0.15), a=0.6 + 0.4 * exit_glow)
    glow(ctx, vx, vy - 125, 360, (1, 0.1, 0.1), 0.5 * exit_glow)


def lobby(ctx, t=0.0, doors_open=0.0):
    """bright morning lobby: glass wall with sun, reception desk, plant, elevator doors on the left (doors_open 0..1)."""
    g = cairo.LinearGradient(0, 0, 0, 1380); g.add_color_stop_rgb(0, *col('#dfe9f0')); g.add_color_stop_rgb(1, *col('#c4d3de'))
    ctx.rectangle(0, 0, W, 1380); ctx.set_source(g); ctx.fill()
    for k in range(5):                                           # glass wall + mullions + sky
        x = 540 + k * 110
        ctx.rectangle(x, 160, 100, 1060); ctx.set_source_rgba(0.75, 0.9, 1, 0.55); ctx.fill_preserve(); ctx.set_source_rgba(0.35, 0.45, 0.55, 1); ctx.set_line_width(7); ctx.stroke()
    glow(ctx, 880, 220, 620, (1, 0.93, 0.7), 0.5)
    ctx.rectangle(0, 1380, W, H - 1380); g = cairo.LinearGradient(0, 1380, 0, H); g.add_color_stop_rgb(0, *col('#b9a98e')); g.add_color_stop_rgb(1, *col('#8a7a5e')); ctx.set_source(g); ctx.fill()
    for k in range(-4, 12):
        ctx.move_to(540 + (k - 3.5) * 60, 1380); ctx.line_to(540 + (k - 3.5) * 220, H)
    for k in range(1, 6): ctx.move_to(0, 1380 + k * k * 12); ctx.line_to(W, 1380 + k * k * 12)
    ctx.set_source_rgba(0, 0, 0, 0.15); ctx.set_line_width(3); ctx.stroke()
    ctx.rectangle(60, 160, 420, 1220); ctx.set_source_rgb(*col('#5a5f6a')); ctx.fill_preserve(); ctx.set_source_rgba(0.05, 0.05, 0.09, 1); ctx.set_line_width(8); ctx.stroke()
    w_ = 190 * (1 - doors_open)
    ctx.rectangle(110, 230, 320, 1100); ctx.set_source_rgb(*col('#0a0a10' if doors_open > 0.01 else '#8a909c')); ctx.fill()
    for sd in (0, 1):
        x0 = 110 if sd == 0 else 430 - w_
        ctx.rectangle(x0, 230, w_ if sd == 0 else w_, 1100); ctx.set_source_rgb(*col('#9aa1ae')); ctx.fill_preserve(); ctx.set_source_rgba(0.05, 0.05, 0.09, 1); ctx.set_line_width(6); ctx.stroke()
    if doors_open > 0.02:
        for sx in (-1, 1): ellipse(ctx, 270 + sx * 34, 760, 11, 8); ctx.set_source_rgba(0.95, 0.97, 1, doors_open); ctx.fill()
    rrect(ctx, 150, 140, 240, 76, 14); ctx.set_source_rgb(*col('#101218')); ctx.fill()
    text(ctx, '12', 270, 198, 54, (1, 0.55, 0.15))
    rrect(ctx, 560, 1180, 460, 220, 18); ctx.set_source_rgb(*col('#7a5a3a')); ctx.fill_preserve(); ctx.set_source_rgb(0.1, 0.07, 0.05); ctx.set_line_width(6); ctx.stroke()   # desk
    rrect(ctx, 585, 1150, 410, 44, 10); ctx.set_source_rgb(*col('#a9784a')); ctx.fill_preserve(); ctx.set_source_rgb(0.1, 0.07, 0.05); ctx.set_line_width(5); ctx.stroke()
    ellipse(ctx, 1000, 1290, 52, 20); ctx.set_source_rgb(*col('#6a4a2a')); ctx.fill()
    for k in range(7):                                           # plant
        a_ = -2.4 + k * 0.5; ctx.move_to(1000, 1270); ctx.curve_to(1000 + math.cos(a_) * 60, 1220 + math.sin(a_) * 50, 1000 + math.cos(a_) * 90, 1150 + math.sin(a_) * 90, 1000 + math.cos(a_) * 120, 1130 + math.sin(a_) * 130)
        ctx.set_source_rgb(*col('#2f7a3f')); ctx.set_line_width(14); ctx.stroke()
    dust(ctx, t, 560, 200, 1040, 1200, n=30, a=0.5, seed=7)
