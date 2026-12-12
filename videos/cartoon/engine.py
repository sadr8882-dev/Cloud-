"""Flat 2D night-mystery cartoon engine (1080x1920, 30 fps), drawn with cairo.

Style follows the owner's "Part 1" short: flat vector shapes, a moonlit room with striped
wallpaper, a girl with a pale round face, dark bob hair, black top, grey apron and a camera.
Episodes are Python scripts: a list of shots, each a function draw(ctx, t, T) for local time t
in a shot of length T, plus a list of sound events. render() writes video.mp4 + sfx.wav and muxes.
"""
import math, subprocess, wave
import numpy as np
import cairo

W, H, FPS = 1080, 1920, 30
SR = 44100
FONT = 'Inter Display'


# ---------------------------------------------------------------- easing / helpers
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(u):
    u = clamp(u); return u * u * (3 - 2 * u)


def ease_out(u):
    u = clamp(u); return 1 - (1 - u) ** 3


def lerp(a, b, u):
    return a + (b - a) * u


def seg(t, t0, t1):
    """eased 0..1 progress of t through [t0, t1]."""
    return ease((t - t0) / max(1e-6, t1 - t0))


def rgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def rrect(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def ellipse(ctx, cx, cy, rx, ry):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(rx, ry)
    ctx.new_sub_path(); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()


def fill(ctx, col, a=1.0):
    ctx.set_source_rgba(*col, a); ctx.fill()


def stroke(ctx, col, w, a=1.0):
    ctx.set_source_rgba(*col, a); ctx.set_line_width(w); ctx.stroke()


def outline(ctx, col, w=4):
    ctx.set_source_rgb(*col); ctx.set_line_width(w); ctx.stroke_preserve()


INK = rgb('#1b1a24')

# ---------------------------------------------------------------- palette (moonlit room)
P = dict(
    wall=rgb('#8f8fa6'), wall_stripe=rgb('#8586a0'), wall_dark=rgb('#3a3a4e'),
    floor=rgb('#7a5d4c'), floor_line=rgb('#6a4f40'), rug=rgb('#5e3442'), rug_line=rgb('#7a4a58'),
    sofa=rgb('#6f5a8e'), sofa_dark=rgb('#58477a'), pillow=rgb('#9b85bd'),
    door=rgb('#5b4a63'), door_dark=rgb('#45384d'), frame=rgb('#4a3d52'),
    window=rgb('#232a45'), moon=rgb('#eef0f5'), bars=rgb('#1c2033'),
    box=rgb('#c9a271'), box_dark=rgb('#a9845a'), tape=rgb('#e2c695'),
    skin=rgb('#f2ead6'), hair=rgb('#2c2f2c'), top=rgb('#2a2a30'), apron=rgb('#c9c9cf'),
    leg=rgb('#3a3640'), shoe=rgb('#e6e6ea'), cam=rgb('#26262c'), lens=rgb('#4d6fae'),
    shadow=rgb('#07070b'),
)


# ---------------------------------------------------------------- the room
def room(ctx, door_open=0.0, door_shake=0.0, lamp=False):
    """living room in world coords (1080 x 1920). floor line at y=1180."""
    FY = 1180
    # wallpaper
    ctx.rectangle(0, 0, W, FY); fill(ctx, P['wall'])
    for x in range(0, W, 46):
        ctx.rectangle(x, 0, 18, FY); fill(ctx, P['wall_stripe'])
    # skirting
    ctx.rectangle(0, FY - 24, W, 24); fill(ctx, P['wall_dark'], 0.6)
    # floor planks
    ctx.rectangle(0, FY, W, H - FY); fill(ctx, P['floor'])
    for i in range(1, 12):
        y = FY + i * i * 7 + i * 20
        ctx.move_to(0, y); ctx.line_to(W, y); stroke(ctx, P['floor_line'], 3)
    for i in range(-6, 8):
        ctx.move_to(W / 2 + i * 60, FY); ctx.line_to(W / 2 + i * 260, H); stroke(ctx, P['floor_line'], 2, 0.6)
    # window with moon and bars (top left)
    ctx.rectangle(40, 120, 250, 330); fill(ctx, P['window']); ctx.rectangle(40, 120, 250, 330); stroke(ctx, P['frame'], 10)
    ellipse(ctx, 210, 200, 26, 26); fill(ctx, P['moon'])
    for k in range(6):
        ctx.rectangle(62 + k * 38, 300 + (k % 3) * 20, 18, 150); fill(ctx, P['bars'])
    # door (right)
    dx, dy, dw, dh = 860, 560, 200, 620
    ctx.rectangle(dx - 12, dy - 12, dw + 24, dh + 12); fill(ctx, P['frame'])
    ctx.rectangle(dx, dy, dw, dh); fill(ctx, P['shadow'])                 # darkness behind
    sh = math.sin(door_shake * 40) * 6 * door_shake
    ow = dw * (1 - 0.85 * door_open)
    ctx.save(); ctx.translate(sh, 0)
    ctx.rectangle(dx, dy, ow, dh); fill(ctx, P['door'])
    ctx.rectangle(dx + 22, dy + 40, max(0, ow - 44), 230); stroke(ctx, P['door_dark'], 5)
    ctx.rectangle(dx + 22, dy + 330, max(0, ow - 44), 230); stroke(ctx, P['door_dark'], 5)
    ellipse(ctx, dx + 18, dy + 330, 9, 9); fill(ctx, P['moon'], 0.8)
    ctx.restore()
    # sofa
    ctx.save(); ctx.translate(470, 820)
    rrect(ctx, 0, 120, 300, 200, 30); fill(ctx, P['sofa'])
    rrect(ctx, 20, 30, 260, 150, 40); fill(ctx, P['sofa_dark'])
    rrect(ctx, -30, 90, 70, 240, 30); fill(ctx, P['sofa'])
    rrect(ctx, 260, 90, 70, 240, 30); fill(ctx, P['sofa'])
    rrect(ctx, 170, 110, 110, 60, 20); fill(ctx, P['pillow'])
    ctx.restore()
    # rug
    ellipse(ctx, 540, 1420, 470, 150); fill(ctx, P['rug'])
    ellipse(ctx, 540, 1420, 380, 110); stroke(ctx, P['rug_line'], 5)
    # boxes (bottom left)
    for (x, y, w, h) in [(0, 1240, 200, 170), (40, 1100, 170, 150), (210, 1300, 170, 130)]:
        ctx.rectangle(x, y, w, h); fill(ctx, P['box'])
        ctx.rectangle(x, y, w, 22); fill(ctx, P['box_dark'])
        ctx.rectangle(x + w / 2 - 14, y, 28, h); fill(ctx, P['tape'], 0.7)
    return FY


# ---------------------------------------------------------------- the girl
def girl(ctx, x, y, s=1.0, walk=None, eyes='dot', look=(0, 0), mouth='line', blink=False,
         camera='side', torch=False, tremble=0.0, t=0.0, back=False):
    """feet at (x, y). s = scale (1.0 ~ 640 px tall). camera: 'side' | 'up' (filming) | None."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    tr = math.sin(t * 55) * 3 * tremble
    bob = 0.0
    la, ra = 0.0, 0.0
    if walk is not None:
        ph = walk * 2 * math.pi
        bob = -abs(math.sin(ph)) * 10
        la, ra = math.sin(ph) * 0.35, -math.sin(ph) * 0.35
    # legs
    for side, ang in ((-1, la), (1, ra)):
        ctx.save(); ctx.translate(side * 26, -250 + bob); ctx.rotate(ang)
        ctx.move_to(0, 0); ctx.line_to(0, 240); stroke(ctx, P['leg'], 9)
        ellipse(ctx, side * 8, 246, 26, 12); fill(ctx, P['shoe'])
        ctx.restore()
    ctx.translate(tr, bob)
    # body: black top + grey apron/skirt
    rrect(ctx, -70, -450, 140, 140, 18); fill(ctx, P['top'])
    ctx.move_to(-66, -330); ctx.line_to(66, -330); ctx.line_to(84, -240); ctx.line_to(-84, -240); ctx.close_path()
    fill(ctx, P['apron'])
    ctx.rectangle(-84, -262, 168, 22); fill(ctx, rgb('#5a5a66'))
    # camera
    if camera == 'side':
        rrect(ctx, 58, -400, 58, 52, 10); fill(ctx, P['cam'])
        ellipse(ctx, 104, -374, 18, 22); fill(ctx, P['lens']); ellipse(ctx, 104, -374, 18, 22); stroke(ctx, INK, 4)
        ctx.rectangle(40, -392, 30, 14); fill(ctx, P['top'])
    # head
    hy = -560
    ellipse(ctx, 0, hy - 8, 104, 100); fill(ctx, P['hair'])                 # back hair
    ellipse(ctx, 0, hy + 10, 86, 80); fill(ctx, P['skin'])
    ctx.move_to(-98, hy - 4); ctx.curve_to(-90, hy - 120, 90, hy - 120, 98, hy - 4)  # fringe
    ctx.curve_to(60, hy - 50, -60, hy - 50, -98, hy - 4); fill(ctx, P['hair'])
    if back:                                   # seen from behind: all hair, no face
        ellipse(ctx, 0, hy + 4, 100, 96); fill(ctx, P['hair'])
    elif camera == 'up':                       # filming: camera held in front of the face
        rrect(ctx, -60, -470, 30, 60, 12); fill(ctx, P['top']); rrect(ctx, 30, -470, 30, 60, 12); fill(ctx, P['top'])
        rrect(ctx, -56, hy - 34, 112, 80, 14); fill(ctx, P['cam'])
        ellipse(ctx, 0, hy + 6, 26, 26); fill(ctx, P['lens']); ellipse(ctx, 0, hy + 6, 26, 26); stroke(ctx, INK, 4)
        ellipse(ctx, 34, hy - 18, 6, 6); fill(ctx, (0.95, 0.15, 0.15))
    if not back and camera != 'up':
        ex, ey = look
        if blink:
            for sx in (-1, 1):
                ctx.move_to(sx * 30 - 12, hy + 8); ctx.line_to(sx * 30 + 12, hy + 8); stroke(ctx, INK, 5)
        elif eyes == 'wide':
            for sx in (-1, 1):
                ellipse(ctx, sx * 30, hy + 4, 20, 22); fill(ctx, (1, 1, 1)); ellipse(ctx, sx * 30, hy + 4, 20, 22); stroke(ctx, INK, 4)
                ellipse(ctx, sx * 30 + ex * 8, hy + 6 + ey * 8, 7, 7); fill(ctx, INK)
        else:
            for sx in (-1, 1):
                ellipse(ctx, sx * 30 + ex * 6, hy + 6 + ey * 6, 8, 8); fill(ctx, INK)
        if mouth == 'o':
            ellipse(ctx, 0, hy + 50, 10, 14); fill(ctx, INK)
        elif mouth == 'frown':
            ctx.move_to(-14, hy + 52); ctx.curve_to(-6, hy + 44, 6, hy + 44, 14, hy + 52); stroke(ctx, INK, 4)
        else:
            ctx.move_to(-10, hy + 48); ctx.line_to(10, hy + 48); stroke(ctx, INK, 4)
    ctx.restore()
    if torch:
        return (x + (104 if camera == 'side' else 0) * s, y + (-374 if camera == 'side' else -527) * s)


# ---------------------------------------------------------------- the shadow figure
def figure(ctx, x, y, s=1.0, alpha=1.0, eyes=1.0, t=0.0, reach=0.0):
    """tall thin silhouette, feet at (x, y), white dot eyes."""
    if s <= 0.01 or alpha <= 0.0:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    sway = math.sin(t * 1.3) * 6
    ctx.translate(sway, 0)
    ctx.move_to(-60, 0); ctx.curve_to(-70, -400, -90, -700, -60, -860)
    ctx.curve_to(-40, -960, 40, -960, 60, -860)
    ctx.curve_to(90, -700, 70, -400, 60, 0); ctx.close_path(); fill(ctx, P['shadow'], alpha)
    # arms
    for sx in (-1, 1):
        a = 0.15 + (0.9 * reach if sx == 1 else 0)
        ctx.save(); ctx.translate(sx * 55, -760); ctx.rotate(-sx * a)
        ctx.move_to(0, 0); ctx.curve_to(sx * 20, 200, sx * 10, 380, sx * 18, 520); stroke(ctx, P['shadow'], 22, alpha)
        ctx.restore()
    if eyes > 0:
        for sx in (-1, 1):
            ellipse(ctx, sx * 20, -840, 9, 6 * eyes); fill(ctx, (0.95, 0.95, 0.92), alpha)
    ctx.restore()


# ---------------------------------------------------------------- the doll (story 12-11)
def doll(ctx, x, y, s=1.0, tilt=0.0, smile=0.0, eyes=1.0, sit=False, wink=0.0, look=0.0):
    """old rag doll, feet (or seat) at (x, y). ~240 px tall at s=1. tilt = head angle (rad)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    leg = 40 if sit else 70
    for sx in (-1, 1):                                   # legs
        if sit:
            ctx.move_to(sx * 18, -10); ctx.line_to(sx * 26, 0); ctx.line_to(sx * 30 + 30, 4)
        else:
            ctx.move_to(sx * 16, -leg); ctx.line_to(sx * 18, 0)
        stroke(ctx, rgb('#d8c9b4'), 10)
        ellipse(ctx, sx * (30 + 30 if sit else 20), 2, 12, 7); fill(ctx, rgb('#5a2a2a'))
    base = -leg if not sit else -12
    # dress
    ctx.move_to(-22, base - 90); ctx.line_to(22, base - 90); ctx.line_to(48, base); ctx.line_to(-48, base)
    ctx.close_path(); fill(ctx, rgb('#5b6f9a'))
    ctx.rectangle(-48, base - 10, 96, 10); fill(ctx, rgb('#e8e2d6'), 0.8)
    for sx in (-1, 1):                                   # arms
        ctx.move_to(sx * 20, base - 80); ctx.line_to(sx * 42, base - 30); stroke(ctx, rgb('#d8c9b4'), 9)
    # head
    hy = base - 130
    ctx.save(); ctx.translate(0, hy + 30); ctx.rotate(tilt); ctx.translate(0, -30)
    for k in range(7):                                   # red yarn hair
        a = math.pi * (0.1 + 0.8 * k / 6)
        ctx.move_to(0, -10); ctx.line_to(-math.cos(a) * 52, -10 - math.sin(a) * 46 + 50)
        stroke(ctx, rgb('#9a3b2f'), 12)
    ellipse(ctx, 0, 0, 40, 42); fill(ctx, rgb('#ece3d3'))
    ctx.move_to(-38, -12); ctx.curve_to(-30, -50, 30, -50, 38, -12); ctx.curve_to(20, -28, -20, -28, -38, -12)
    fill(ctx, rgb('#9a3b2f'))
    if eyes > 0:                                         # black button eyes
        for sx in (-1, 1):
            e = eyes * (1 - wink if sx == 1 else 1)
            if e < 0.15:
                ctx.move_to(sx * 14 - 9, 3); ctx.line_to(sx * 14 + 9, 3); stroke(ctx, INK, 3); continue
            ellipse(ctx, sx * 14 + 4 * look, 2, 8, 8 * e); fill(ctx, INK)
            ellipse(ctx, sx * 14 - 2 + 4 * look, 0, 2.5, 2.5 * e); fill(ctx, (1, 1, 1), 0.8)
    ellipse(ctx, -24, 16, 7, 4); fill(ctx, rgb('#d98c8c'), 0.6); ellipse(ctx, 24, 16, 7, 4); fill(ctx, rgb('#d98c8c'), 0.6)
    if smile > 0:                                        # stitched smile that grows
        w_ = 10 + 14 * smile
        ctx.move_to(-w_, 20); ctx.curve_to(-w_ / 2, 20 + 12 * smile, w_ / 2, 20 + 12 * smile, w_, 20)
        stroke(ctx, INK, 3)
        for k in range(5):
            xx = -w_ + 2 * w_ * k / 4
            ctx.move_to(xx, 18 + 6 * smile * (1 - abs(k - 2) / 2)); ctx.line_to(xx, 26 + 6 * smile * (1 - abs(k - 2) / 2))
            stroke(ctx, INK, 2)
    else:
        ctx.move_to(-6, 22); ctx.line_to(6, 22); stroke(ctx, INK, 3)
    ctx.restore()
    ctx.restore()


def open_box(ctx, x, y, w=220, h=170, flaps=1.0):
    """an opened moving box, bottom-left corner at (x, y+h)."""
    ctx.rectangle(x, y, w, h); fill(ctx, P['box'])
    ctx.rectangle(x + 8, y, w - 16, 26); fill(ctx, P['box_dark'])
    for sx, px in ((-1, x), (1, x + w)):
        ctx.save(); ctx.translate(px, y); ctx.rotate(sx * (0.15 + 0.9 * flaps))
        ctx.rectangle(0 if sx > 0 else -w / 2, -14, w / 2, 14); fill(ctx, P['box'])
        ctx.restore()


def playback(ctx, t, clock='03:12 AM', frame=0):
    """camcorder playback overlay: like the viewfinder but PLAY > instead of REC."""
    ctx.set_source_rgba(0.1, 0.35, 0.15, 0.28); ctx.paint()
    for y in range(0, H, 6):
        ctx.rectangle(0, y, W, 2); ctx.set_source_rgba(0, 0, 0, 0.12); ctx.fill()
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.25, W / 2, H / 2, H * 0.62)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.75)
    ctx.set_source(g); ctx.paint()
    m = 70
    ctx.move_to(m + 24, m + 160); ctx.line_to(m + 58, m + 180); ctx.line_to(m + 24, m + 200); ctx.close_path()
    fill(ctx, (1, 1, 1))
    text(ctx, 'PLAY', m + 72, m + 196, 46, (1, 1, 1), align='left')
    text(ctx, f'FRAME {frame:04d}', W - m - 30, m + 196, 36, (1, 1, 1), align='right')
    text(ctx, clock, W - m - 30, H - m - 190, 36, (1, 1, 1), align='right')


# ---------------------------------------------------------------- the crawler (story 12-12)
def crawler(ctx, x, y, s=1.0, t=0.0, eyes=1.0, crawl=None, alpha=1.0):
    """low black creature on all fours with long thin limbs. (x, y) = floor under its belly."""
    if s <= 0.01 or alpha <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ph = (crawl or 0.0) * 2 * math.pi
    col = P['shadow']
    for i, (sx, fwd) in enumerate([(-1, 1), (1, 1), (-1, -1), (1, -1)]):   # limbs: knee up high
        sw = math.sin(ph + i * math.pi / 2) * 18 if crawl is not None else 0
        hx, hy = sx * 70, -60 - 20 * fwd
        kx, ky = sx * (150 + sw), -170 - 30 * fwd
        fx, fy = sx * (210 + sw * 1.5), 0
        ctx.move_to(hx, hy); ctx.line_to(kx, ky); ctx.line_to(fx, fy); stroke(ctx, col, 16, alpha)
        for k in (-1, 0, 1):                                                  # fingers
            ctx.move_to(fx, fy); ctx.line_to(fx + sx * 22 + k * 10, fy + 4); stroke(ctx, col, 5, alpha)
    ellipse(ctx, 0, -95, 110, 55); fill(ctx, col, alpha)                      # body
    ellipse(ctx, 0, -150, 62, 58); fill(ctx, col, alpha)                      # head, low and forward
    if eyes > 0:
        for sx in (-1, 1):
            ellipse(ctx, sx * 22, -158, 11, 8 * eyes); fill(ctx, (0.95, 0.95, 0.92), alpha)
    ctx.restore()


# ---------------------------------------------------------------- lighting & camera
def darkness(ctx, level, lights=(), tint=(0.02, 0.02, 0.06)):
    """darken the frame; lights = [(x, y, radius, strength)] cut soft holes."""
    if level <= 0: return
    d = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(d)
    c.set_source_rgba(*tint, level); c.paint()
    c.set_operator(cairo.OPERATOR_DEST_OUT)
    for (x, y, r, k) in lights:
        g = cairo.RadialGradient(x, y, 0, x, y, r)
        g.add_color_stop_rgba(0, 0, 0, 0, k); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    ctx.set_source_surface(d, 0, 0); ctx.paint()


def cone(ctx, x, y, ang, length, spread, a=0.18):
    """flashlight cone, drawn additive-looking (pale yellow, low alpha)."""
    g = cairo.RadialGradient(x, y, 0, x, y, length)
    g.add_color_stop_rgba(0, 1, 0.97, 0.8, a); g.add_color_stop_rgba(1, 1, 0.97, 0.8, 0)
    ctx.move_to(x, y)
    ctx.arc(x, y, length, ang - spread, ang + spread); ctx.close_path()
    ctx.set_source(g); ctx.fill()


def viewfinder(ctx, t, rec_t=0.0, battery=None):
    """camcorder overlay: night-vision tint, scanlines, REC, timer, corner brackets."""
    ctx.set_source_rgba(0.1, 0.35, 0.15, 0.28); ctx.paint()
    for y in range(0, H, 6):
        ctx.rectangle(0, y, W, 2); ctx.set_source_rgba(0, 0, 0, 0.12); ctx.fill()
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.25, W / 2, H / 2, H * 0.62)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.75)
    ctx.set_source(g); ctx.paint()
    m, L = 70, 90
    ctx.set_source_rgba(1, 1, 1, 0.85); ctx.set_line_width(6)
    for (x, y, dx, dy) in [(m, m + 120, 1, 1), (W - m, m + 120, -1, 1), (m, H - m - 160, 1, -1), (W - m, H - m - 160, -1, -1)]:
        ctx.move_to(x, y + dy * L); ctx.line_to(x, y); ctx.line_to(x + dx * L, y); ctx.stroke()
    if int(t * 2) % 2 == 0:
        ellipse(ctx, m + 40, m + 180, 16, 16); fill(ctx, (0.95, 0.15, 0.15))
    text(ctx, 'REC', m + 70, m + 196, 46, (1, 1, 1), align='left')
    sec = int(rec_t + t)
    text(ctx, f'00:{sec // 60:02d}:{sec % 60:02d}', W - m - 30, m + 196, 40, (1, 1, 1), align='right')
    text(ctx, '03:12 AM', W - m - 30, H - m - 190, 36, (1, 1, 1), align='right')
    if battery is not None:                    # battery icon (blinks red when low)
        low = battery <= 1
        on = (not low) or int(t * 3) % 2 == 0
        bx, by = m + 30, m + 240
        col = (0.95, 0.2, 0.2) if low else (1, 1, 1)
        ctx.rectangle(bx, by, 90, 44); stroke(ctx, col, 5)
        ctx.rectangle(bx + 90, by + 12, 10, 20); fill(ctx, col)
        if on:
            ctx.rectangle(bx + 6, by + 6, max(4, 78 * battery / 10), 32); fill(ctx, col)
        text(ctx, f'{battery}%', bx + 120, by + 38, 40, col, align='left')
        if low and on:
            text(ctx, 'LOW BATTERY', W / 2, H / 2 - 420, 54, (0.95, 0.2, 0.2))


def text(ctx, s, x, y, size, col, align='center', weight=cairo.FONT_WEIGHT_BOLD, a=1.0):
    ctx.new_path()
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, weight)
    ctx.set_font_size(size)
    xb, yb, tw, th, _, _ = ctx.text_extents(s)
    if align == 'center': x = x - tw / 2 - xb
    elif align == 'right': x = x - tw - xb
    ctx.move_to(x, y); ctx.set_source_rgba(*col, a); ctx.show_text(s); ctx.new_path()


def cam(ctx, zoom=1.0, cx=W / 2, cy=H / 2, shake=0.0, t=0.0):
    """world->screen: zoom about (cx, cy) placed at screen centre."""
    sx = math.sin(t * 37) * shake * 6; sy = math.cos(t * 29) * shake * 6
    hw, hh = W / (2 * zoom), H / (2 * zoom)          # never show past the edge of the world
    cx = min(max(cx, hw), W - hw) if hw < W / 2 else W / 2
    cy = min(max(cy, hh), H - hh) if hh < H / 2 else H / 2
    ctx.translate(W / 2 + sx, H / 2 + sy); ctx.scale(zoom, zoom); ctx.translate(-cx, -cy)


# ---------------------------------------------------------------- sound design
class Mixer:
    def __init__(self, dur, seed=0):
        self.out = np.zeros(int(SR * (dur + 2)))
        self.dur = dur
        self.rng = np.random.default_rng(seed)

    def put(self, t, sig, amp=1.0):
        i = max(0, int(t * SR)); n = min(len(sig), len(self.out) - i)
        if n > 0: self.out[i:i + n] += sig[:n] * amp

    def tt(self, d):
        return np.arange(int(d * SR)) / SR

    def drone(self, t0, d, amp=0.12, base=55):
        tt = self.tt(d)
        env = np.minimum(1, tt / 1.5) * np.minimum(1, (d - tt) / 1.5)
        sig = np.sin(2 * np.pi * base * tt) + 0.7 * np.sin(2 * np.pi * base * 1.007 * tt + 1) \
            + 0.35 * np.sin(2 * np.pi * base * 1.5 * tt) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.11 * tt))
        nz = np.convolve(self.rng.standard_normal(len(tt)), np.ones(60) / 60, 'same') * 0.6
        self.put(t0, (sig + nz) * env, amp)

    def step(self, t, amp=0.25):
        tt = self.tt(0.18)
        nz = np.convolve(self.rng.standard_normal(len(tt)), np.ones(25) / 25, 'same')
        self.put(t, (nz * 3 + np.sin(2 * np.pi * 90 * tt)) * np.exp(-tt * 30), amp)

    def knock(self, t, amp=0.6):
        tt = self.tt(0.3)
        sig = np.sin(2 * np.pi * 110 * tt) * np.exp(-tt * 25) + 0.4 * np.sin(2 * np.pi * 240 * tt) * np.exp(-tt * 40)
        nz = np.convolve(self.rng.standard_normal(len(tt)), np.ones(8) / 8, 'same') * np.exp(-tt * 60)
        self.put(t, sig + nz, amp)

    def creak(self, t, d=1.2, amp=0.18):
        tt = self.tt(d)
        f = 260 + 120 * np.sin(2 * np.pi * 0.7 * tt) + 40 * self.rng.standard_normal(len(tt)).cumsum() / SR * 30
        ph = 2 * np.pi * np.cumsum(f) / SR
        saw = 2 * ((ph / (2 * np.pi)) % 1) - 1
        env = np.minimum(1, tt / 0.1) * np.minimum(1, (d - tt) / 0.3) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * tt))
        self.put(t, saw * env, amp)

    def heartbeat(self, t0, n, bpm=90, amp=0.5):
        for k in range(n):
            for off, a in ((0, 1.0), (0.22, 0.7)):
                tt = self.tt(0.25)
                self.put(t0 + k * 60 / bpm + off, np.sin(2 * np.pi * 52 * tt) * np.exp(-tt * 18) * a, amp)

    def sting(self, t, amp=0.55):
        tt = self.tt(2.2)
        fs = [233, 247, 349, 370, 523]
        sig = sum(np.sin(2 * np.pi * f * tt + i) for i, f in enumerate(fs)) / len(fs)
        nz = self.rng.standard_normal(len(tt)) * 0.5
        env = np.exp(-tt * 1.6) * np.minimum(1, tt / 0.01)
        self.put(t, (sig + nz * np.exp(-tt * 6)) * env, amp)

    def riser(self, t, d=2.0, amp=0.25):
        tt = self.tt(d)
        f = 200 + 1400 * (tt / d) ** 2
        sig = np.sin(2 * np.pi * np.cumsum(f) / SR)
        nz = self.rng.standard_normal(len(tt)) * (tt / d)
        self.put(t, (sig * 0.5 + nz * 0.5) * (tt / d) ** 1.5, amp)

    def beep(self, t, amp=0.15):
        tt = self.tt(0.12)
        self.put(t, np.sin(2 * np.pi * 1800 * tt) * np.minimum(1, (0.12 - tt) / 0.02), amp)

    def flicker(self, t, d=0.6, amp=0.2):
        tt = self.tt(d)
        buzz = np.sign(np.sin(2 * np.pi * 120 * tt)) * (self.rng.random(len(tt)) > 0.5)
        self.put(t, buzz * 0.3, amp)

    def write(self, path):
        o = self.out[:int(SR * self.dur)]
        o = np.tanh(o * 1.2) / np.tanh(1.2)
        o *= 0.9 / (np.abs(o).max() + 1e-9)
        with wave.open(path, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((o * 32767).astype('<i2').tobytes())


# ---------------------------------------------------------------- voiceover (always on)
KOKORO_DIR = __import__('os').path.join(__import__('os').path.dirname(__file__), '..', '.kokoro')
VOICE = 'am_liam'          # the male voice the owner picked


def make_vo(lines, speed=0.98):
    """lines: [(shot_index, offset_s, text)] -> list of (shot_index, offset, text, samples)"""
    from kokoro_onnx import Kokoro
    k = Kokoro(f"{KOKORO_DIR}/kokoro-v1.0.onnx", f"{KOKORO_DIR}/voices-v1.0.bin")
    out = []
    for si, off, txt in lines:
        smp, sr = k.create(txt, voice=VOICE, speed=speed, lang='en-us')
        if sr != SR:
            idx = np.linspace(0, len(smp) - 1, int(len(smp) * SR / sr))
            smp = np.interp(idx, np.arange(len(smp)), smp)
        out.append((si, off, txt, np.asarray(smp, float)))
    return out


def subtitle(ctx, s):
    """two-line max caption, bottom third, white on a soft dark band."""
    words, lines_, cur = s.split(), [], ''
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(54)
    for w_ in words:
        test = (cur + ' ' + w_).strip()
        if ctx.text_extents(test)[2] > 900 and cur:
            lines_.append(cur); cur = w_
        else:
            cur = test
    lines_.append(cur)
    y0 = 1560
    h = 74 * len(lines_) + 30
    rrect(ctx, 60, y0 - 70, W - 120, h, 24); fill(ctx, (0, 0, 0), 0.45)
    for i, l in enumerate(lines_):
        text(ctx, l, W / 2, y0 + i * 74, 54, (1, 1, 1))


# ---------------------------------------------------------------- render
def render(shots, sound, out='out.mp4', preview=False, vo=None):
    """shots: list of (duration, fn(ctx, t, T)). sound: fn(mixer, starts) adds events.
    vo: narration [(shot_index, offset, text)]; shots stretch so every line fits; subtitles drawn."""
    shots = list(shots)
    vol = make_vo(vo) if vo else []
    for si, off, txt, smp in vol:                      # make room for each line
        need = off + len(smp) / SR + 0.45
        if shots[si][0] < need:
            shots[si] = (need, shots[si][1])
    starts, acc = [], 0.0
    for d, _ in shots:
        starts.append(acc); acc += d
    dur = acc
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    proc = None
    if not preview:
        proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}',
                                 '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19',
                                 '-pix_fmt', 'yuv420p', 'video.mp4'], stdin=subprocess.PIPE)
    nf = int(round(dur * FPS))
    si = 0
    for f in range(nf):
        t = f / FPS
        while si + 1 < len(shots) and t >= starts[si + 1]:
            si += 1
        d, fn = shots[si]
        ctx.save(); ctx.set_source_rgb(0, 0, 0); ctx.paint()
        fn(ctx, t - starts[si], d)
        ctx.restore()
        for vi, off, txt, smp in vol:
            t0 = starts[vi] + off
            if t0 <= t < t0 + len(smp) / SR + 0.15:
                subtitle(ctx, txt)
        if proc: proc.stdin.write(surf.get_data())
        if preview and (f % FPS == FPS // 2):
            surf.write_to_png(f'preview_{f // FPS:02d}.png')
    if proc:
        proc.stdin.close(); proc.wait()
    mx = Mixer(dur)
    sound(mx, starts)
    if vol:                                            # duck effects under the narrator, then add the voice
        o = mx.out
        o /= (np.abs(o).max() + 1e-9)
        duck = np.ones(len(o))
        voice = np.zeros(len(o))
        for vi, off, txt, smp in vol:
            i0 = int((starts[vi] + off) * SR); i1 = min(len(o), i0 + len(smp))
            voice[i0:i1] += smp[:i1 - i0]
            a = max(0, i0 - int(0.15 * SR)); b = min(len(o), i1 + int(0.3 * SR))
            duck[a:b] = 0.35
        k = int(0.12 * SR)
        duck = np.convolve(duck, np.ones(k) / k, 'same')
        voice /= (np.abs(voice).max() + 1e-9)
        mx.out = o * duck * 0.55 + voice * 0.95
    mx.write('sfx.wav')
    if not preview:
        subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', 'video.mp4', '-i', 'sfx.wav', '-c:v', 'copy',
                               '-c:a', 'aac', '-b:a', '192k', '-shortest', out])
    return dur
