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


# ---------------------------------------------------------------- more locations (all: floor line y=1180)
def _floor(ctx, col='#6e5546', line='#5e4739', FY=1180):
    ctx.rectangle(0, FY, W, H - FY); fill(ctx, rgb(col))
    for i in range(1, 12):
        y = FY + i * i * 7 + i * 20
        ctx.move_to(0, y); ctx.line_to(W, y); stroke(ctx, rgb(line), 3)


def hallway(ctx, bulb=False, far_door=0.0):
    """long corridor in perspective; doors on both sides, fuse box on the left wall."""
    vx, vy = 540, 760
    ctx.rectangle(0, 0, W, H); fill(ctx, rgb('#7d7a8f'))
    # ceiling and floor wedges
    ctx.move_to(0, 0); ctx.line_to(W, 0); ctx.line_to(vx + 120, vy - 170); ctx.line_to(vx - 120, vy - 170); ctx.close_path()
    fill(ctx, rgb('#5f5c70'))
    ctx.move_to(0, H); ctx.line_to(W, H); ctx.line_to(vx + 120, vy + 170); ctx.line_to(vx - 120, vy + 170); ctx.close_path()
    fill(ctx, rgb('#6e5546'))
    for k in range(1, 9):                                   # floor boards
        u = k / 9
        ctx.move_to(lerp(0, vx - 120, u), lerp(H, vy + 170, u)); ctx.line_to(lerp(W, vx + 120, u), lerp(H, vy + 170, u))
        stroke(ctx, rgb('#5e4739'), 3)
    # side walls (slightly darker)
    ctx.move_to(0, 0); ctx.line_to(vx - 120, vy - 170); ctx.line_to(vx - 120, vy + 170); ctx.line_to(0, H); ctx.close_path()
    fill(ctx, rgb('#716e84'))
    ctx.move_to(W, 0); ctx.line_to(vx + 120, vy - 170); ctx.line_to(vx + 120, vy + 170); ctx.line_to(W, H); ctx.close_path()
    fill(ctx, rgb('#6a677d'))
    # far wall with a door
    ctx.rectangle(vx - 120, vy - 170, 240, 340); fill(ctx, rgb('#7d7a8f'))
    ctx.rectangle(vx - 50, vy - 110, 100, 280); fill(ctx, P['shadow'])
    ctx.rectangle(vx - 50, vy - 110, 100 * (1 - 0.8 * far_door), 280); fill(ctx, P['door'])
    # side doors (trapezoids)
    for side in (-1, 1):
        for (u0, u1) in ((0.12, 0.32), (0.55, 0.68)):
            def pt(u, top):
                x = lerp(0 if side < 0 else W, vx + side * 120, u)
                y = lerp(260 if top else 1650, vy - 170 + (0 if top else 340), u) if True else 0
                return x, lerp(lerp(0, vy - 170, u) + 300 * (1 - u), lerp(H, vy + 170, u), 0.0 if top else 1.0)
            x0, y0t = pt(u0, True); _, y0b = pt(u0, False); x1, y1t = pt(u1, True); _, y1b = pt(u1, False)
            ctx.move_to(x0, y0t); ctx.line_to(x1, y1t); ctx.line_to(x1, y1b); ctx.line_to(x0, y0b); ctx.close_path()
            fill(ctx, P['door'])
    # fuse box on the left wall
    ctx.move_to(150, 760); ctx.line_to(280, 790); ctx.line_to(280, 960); ctx.line_to(150, 960); ctx.close_path()
    fill(ctx, rgb('#9a9aa6'))
    ctx.move_to(170, 800); ctx.line_to(260, 820); ctx.line_to(260, 930); ctx.line_to(170, 930); ctx.close_path()
    fill(ctx, rgb('#55556a'))
    # ceiling bulb
    ctx.move_to(vx, 0); ctx.line_to(vx, 330); stroke(ctx, INK, 4)
    ellipse(ctx, vx, 350, 26, 30); fill(ctx, rgb('#fff3c4') if bulb else rgb('#8a8a90'))
    return 1180


def kitchen(ctx, fridge_open=0.0, fridge_light=True):
    """kitchen: tiled wall, upper cabinets, counter with sink under a window, fridge on the right."""
    FY = 1180
    ctx.rectangle(0, 0, W, FY); fill(ctx, rgb('#8b9aa0'))
    for y in range(560, FY, 60):                           # tiles
        ctx.move_to(0, y); ctx.line_to(W, y); stroke(ctx, rgb('#7c8b91'), 3)
    for x in range(0, W, 60):
        ctx.move_to(x, 560); ctx.line_to(x, FY - 260); stroke(ctx, rgb('#7c8b91'), 3)
    _floor(ctx, '#7f7466', '#6d6357')
    for i in range(0, 12):                                 # checker floor hint
        ctx.move_to(W / 2 + (i - 6) * 70, FY); ctx.line_to(W / 2 + (i - 6) * 300, H); stroke(ctx, rgb('#6d6357'), 2)
    ctx.rectangle(0, 120, 760, 300); fill(ctx, rgb('#5d6b5a'))  # upper cabinets
    for x in (0, 190, 380, 570):
        ctx.rectangle(x + 10, 130, 170, 280); stroke(ctx, rgb('#4b5848'), 5)
        ellipse(ctx, x + 160, 380, 7, 7); fill(ctx, rgb('#c9c3b8'))
    ctx.rectangle(220, 460, 300, 200); fill(ctx, P['window']); ctx.rectangle(220, 460, 300, 200); stroke(ctx, P['frame'], 10)
    ellipse(ctx, 440, 520, 20, 20); fill(ctx, P['moon'])
    ctx.rectangle(0, 920, 780, 30); fill(ctx, rgb('#c9c3b8'))  # counter top
    ctx.rectangle(0, 950, 780, 230); fill(ctx, rgb('#5d6b5a'))
    for x in (0, 260, 520):
        ctx.rectangle(x + 12, 965, 236, 200); stroke(ctx, rgb('#4b5848'), 5)
    rrect(ctx, 290, 900, 160, 24, 8); fill(ctx, rgb('#9aa3a8'))  # sink + tap
    ctx.move_to(370, 900); ctx.line_to(370, 850); ctx.line_to(400, 850); stroke(ctx, rgb('#c9c9cf'), 8)
    # fridge
    fx, fy, fw, fh = 820, 520, 240, 660
    rrect(ctx, fx, fy, fw, fh, 18); fill(ctx, rgb('#d9dde0'))
    if fridge_open > 0:
        ctx.rectangle(fx + 10, fy + 230, fw - 20, fh - 240); fill(ctx, rgb('#fff6d8') if fridge_light else rgb('#3a3d44'))
        for y in (fy + 360, fy + 500): ctx.move_to(fx + 10, y); ctx.line_to(fx + fw - 10, y); stroke(ctx, rgb('#c9c3b8'), 5)
        ow = (fw - 20) * (1 - fridge_open)
        ctx.rectangle(fx + 10, fy + 230, ow, fh - 240); fill(ctx, rgb('#cfd3d6'))
    ctx.move_to(fx, fy + 220); ctx.line_to(fx + fw, fy + 220); stroke(ctx, rgb('#aab0b4'), 5)
    ctx.rectangle(fx + 20, fy + 60, 14, 120); fill(ctx, rgb('#aab0b4'))
    if fridge_open <= 0:
        ctx.rectangle(fx + 20, fy + 260, 14, 160); fill(ctx, rgb('#aab0b4'))
    return FY


def bedroom(ctx, wardrobe_open=0.0, lamp=False):
    """bedroom: bed on the left, nightstand lamp, curtained window, tall wardrobe on the right."""
    FY = 1180
    ctx.rectangle(0, 0, W, FY); fill(ctx, rgb('#7f7f9e'))
    for x in range(0, W, 120):                              # dotted wallpaper
        for y in range(40, FY, 120):
            ellipse(ctx, x + (60 if (y // 120) % 2 else 0), y, 8, 8); fill(ctx, rgb('#74749a'))
    _floor(ctx)
    ctx.rectangle(330, 150, 300, 360); fill(ctx, P['window'])
    ellipse(ctx, 560, 230, 24, 24); fill(ctx, P['moon'])
    for sx, x0 in ((1, 300), (-1, 660)):                    # curtains
        ctx.move_to(x0, 130); ctx.curve_to(x0 + sx * 90, 300, x0 + sx * 20, 420, x0 + sx * 70, 560)
        ctx.line_to(x0, 560); ctx.close_path(); fill(ctx, rgb('#5b4a6e'))
    # bed
    rrect(ctx, -40, 900, 520, 280, 20); fill(ctx, rgb('#4f5d86'))
    rrect(ctx, -40, 840, 70, 340, 12); fill(ctx, rgb('#4a3d52'))
    rrect(ctx, 40, 860, 170, 80, 30); fill(ctx, rgb('#e8e6ee'))
    rrect(ctx, 150, 930, 330, 160, 30); fill(ctx, rgb('#6a7bb0'))
    # nightstand + lamp
    ctx.rectangle(500, 1000, 110, 180); fill(ctx, rgb('#5a4636'))
    ctx.move_to(530, 1000); ctx.line_to(580, 1000); ctx.line_to(570, 930); ctx.line_to(540, 930); ctx.close_path()
    fill(ctx, rgb('#ffe7a8') if lamp else rgb('#b8a98a'))
    # wardrobe
    wx, wy, ww, wh = 760, 420, 300, 760
    ctx.rectangle(wx, wy, ww, wh); fill(ctx, rgb('#5a4636'))
    ctx.rectangle(wx + 150, wy + 20, 140, wh - 40); fill(ctx, P['shadow'])
    ctx.rectangle(wx + 10, wy + 20, 140, wh - 40); stroke(ctx, rgb('#4a3829'), 6)
    ow = 140 * (1 - 0.85 * wardrobe_open)
    ctx.rectangle(wx + 150, wy + 20, ow, wh - 40); fill(ctx, rgb('#634e3c'))
    ellipse(ctx, wx + 140, wy + 400, 7, 7); fill(ctx, rgb('#c9c3b8'))
    return FY


def bathroom(ctx, mirror_fn=None):
    """bathroom: tiles, sink with a mirror (mirror_fn(ctx) draws what the mirror shows), tub."""
    FY = 1180
    ctx.rectangle(0, 0, W, FY); fill(ctx, rgb('#a7b3b8'))
    for y in range(0, FY, 70):
        ctx.move_to(0, y); ctx.line_to(W, y); stroke(ctx, rgb('#97a3a8'), 3)
    for x in range(0, W, 70):
        ctx.move_to(x, 0); ctx.line_to(x, FY); stroke(ctx, rgb('#97a3a8'), 3)
    _floor(ctx, '#6f7a80', '#606a70')
    mx, my, mw, mh = 300, 330, 380, 440
    rrect(ctx, mx - 16, my - 16, mw + 32, mh + 32, 20); fill(ctx, rgb('#c9c3b8'))
    ctx.rectangle(mx, my, mw, mh); fill(ctx, rgb('#5d6c78'))
    if mirror_fn:
        ctx.save(); ctx.rectangle(mx, my, mw, mh); ctx.clip(); mirror_fn(ctx, mx, my, mw, mh); ctx.restore()
    ctx.move_to(mx + 40, my + 60); ctx.line_to(mx + 120, my + 20); stroke(ctx, (1, 1, 1), 6, 0.25)
    rrect(ctx, 330, 900, 320, 80, 20); fill(ctx, rgb('#e8e8ec'))       # sink
    ctx.rectangle(450, 980, 80, 200); fill(ctx, rgb('#d8d8de'))
    rrect(ctx, 760, 900, 340, 280, 40); fill(ctx, rgb('#e8e8ec'))       # tub
    ctx.move_to(740, 120); ctx.line_to(1080, 120); stroke(ctx, rgb('#c9c3b8'), 8)
    for k in range(6):
        ctx.move_to(750 + k * 56, 120); ctx.curve_to(770 + k * 56, 400, 740 + k * 56, 700, 760 + k * 56, 980)
        stroke(ctx, rgb('#c9b6d6'), 40, 0.9)
    return FY


def street(ctx, lamp=True, house_lights=True, own_dark=True):
    """outside at night: sky, moon, a row of houses (hers in the middle), street lamp, road."""
    FY = 1180
    g = cairo.LinearGradient(0, 0, 0, FY)
    g.add_color_stop_rgb(0, *rgb('#141a33')); g.add_color_stop_rgb(1, *rgb('#2c3557'))
    ctx.rectangle(0, 0, W, FY); ctx.set_source(g); ctx.fill()
    ellipse(ctx, 850, 220, 60, 60); fill(ctx, P['moon'])
    for i, (x, w, h) in enumerate([(-40, 330, 520), (300, 420, 640), (730, 390, 500)]):
        y = FY - h
        ctx.rectangle(x, y, w, h); fill(ctx, rgb(['#3b3550', '#463d5e', '#3a3a52'][i]))
        ctx.move_to(x - 30, y); ctx.line_to(x + w / 2, y - 170); ctx.line_to(x + w + 30, y); ctx.close_path()
        fill(ctx, rgb('#2a2538'))
        lit = house_lights and not (i == 1 and own_dark)
        for wx_ in (x + 50, x + w - 150):
            for wy_ in (y + 80, y + 300):
                if wy_ + 120 > FY - 40: continue
                ctx.rectangle(wx_, wy_, 100, 120); fill(ctx, rgb('#ffd98a') if lit else rgb('#161625'))
        if i == 1:
            ctx.rectangle(x + w / 2 - 55, FY - 240, 110, 240); fill(ctx, P['door'])
    ctx.rectangle(0, FY, W, 120); fill(ctx, rgb('#55566a'))               # sidewalk
    ctx.rectangle(0, FY + 120, W, H - FY - 120); fill(ctx, rgb('#2c2c38'))  # road
    for x in range(-40, W, 220):
        ctx.rectangle(x, FY + 380, 120, 18); fill(ctx, rgb('#c9c3b8'), 0.6)
    ctx.rectangle(120, 560, 16, FY + 60 - 560); fill(ctx, rgb('#22222c'))   # lamp post
    ctx.move_to(128, 560); ctx.line_to(220, 560); stroke(ctx, rgb('#22222c'), 12)
    ellipse(ctx, 220, 580, 34, 18); fill(ctx, rgb('#fff1b8') if lamp else rgb('#55556a'))
    if lamp:
        g2 = cairo.RadialGradient(220, 600, 0, 220, 1100, 520)
        g2.add_color_stop_rgba(0, 1, 0.95, 0.7, 0.25); g2.add_color_stop_rgba(1, 1, 0.95, 0.7, 0)
        ctx.move_to(200, 590); ctx.line_to(240, 590); ctx.line_to(480, FY + 120); ctx.line_to(-40, FY + 120); ctx.close_path()
        ctx.set_source(g2); ctx.fill()
    return FY


# ---------------------------------------------------------------- space station (story 12-12b)
def _panels(ctx, x0, y0, x1, y1, col='#c9ced8', line='#a9afbb', step=150):
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0); fill(ctx, rgb(col))
    for x in range(int(x0), int(x1), step):
        ctx.move_to(x, y0); ctx.line_to(x, y1); stroke(ctx, rgb(line), 4)
    for y in range(int(y0), int(y1), step):
        ctx.move_to(x0, y); ctx.line_to(x1, y); stroke(ctx, rgb(line), 4)


def earth(ctx, cx, cy, r):
    ellipse(ctx, cx, cy, r, r); fill(ctx, rgb('#2f6fb3'))
    ctx.save(); ellipse(ctx, cx, cy, r, r); ctx.clip()
    for (dx, dy, rx, ry) in [(-0.3, -0.2, 0.35, 0.22), (0.25, 0.15, 0.3, 0.25), (-0.1, 0.45, 0.25, 0.12)]:
        ellipse(ctx, cx + dx * r, cy + dy * r, rx * r, ry * r); fill(ctx, rgb('#4f9a5a'))
    for (dx, dy) in [(-0.5, 0.1), (0.1, -0.5), (0.45, -0.1)]:
        ellipse(ctx, cx + dx * r, cy + dy * r, 0.3 * r, 0.06 * r); fill(ctx, (1, 1, 1), 0.7)
    ctx.restore()


def stars(ctx, x0, y0, w, h, seed=3, n=60):
    rnd = np.random.default_rng(seed)
    for _ in range(n):
        ellipse(ctx, x0 + rnd.random() * w, y0 + rnd.random() * h, 2.2, 2.2); fill(ctx, (1, 1, 1), 0.4 + 0.6 * rnd.random())


def station_corridor(ctx, alarm=0.0):
    """white module corridor, big round porthole with Earth, handrails, floor grating. alarm = red wash."""
    FY = 1180
    _panels(ctx, 0, 0, W, FY)
    ctx.rectangle(0, 0, W, 90); fill(ctx, rgb('#9aa1ad'))
    for x in range(60, W, 240):                                  # ceiling lights
        rrect(ctx, x, 30, 140, 30, 12); fill(ctx, rgb('#f4f7ff') if alarm < 0.5 else rgb('#ff4a4a'))
    ellipse(ctx, 540, 560, 250, 250); fill(ctx, rgb('#8a909c'))     # porthole
    ellipse(ctx, 540, 560, 215, 215); fill(ctx, rgb('#05060d'))
    ctx.save(); ellipse(ctx, 540, 560, 215, 215); ctx.clip()
    stars(ctx, 300, 330, 480, 460); earth(ctx, 610, 760, 260)
    ctx.restore()
    for k in range(8):
        a = k * math.pi / 4
        ellipse(ctx, 540 + math.cos(a) * 232, 560 + math.sin(a) * 232, 9, 9); fill(ctx, rgb('#5d636e'))
    for y in (880, 1000):                                        # handrails
        ctx.move_to(40, y); ctx.line_to(W - 40, y); stroke(ctx, rgb('#e8b419'), 10)
    ctx.rectangle(0, FY, W, H - FY); fill(ctx, rgb('#4a4f5a'))     # grating floor
    for x in range(0, W, 40):
        ctx.move_to(x, FY); ctx.line_to(W / 2 + (x - W / 2) * 3, H); stroke(ctx, rgb('#3b3f48'), 3)
    for i in range(1, 10):
        y = FY + i * i * 8 + i * 18
        ctx.move_to(0, y); ctx.line_to(W, y); stroke(ctx, rgb('#3b3f48'), 3)
    if alarm > 0:
        ctx.set_source_rgba(0.9, 0.05, 0.05, 0.28 * alarm); ctx.paint()
    return FY


def monitor(ctx, x, y, w, h, fn=None, t=0.0):
    rrect(ctx, x - 14, y - 14, w + 28, h + 28, 16); fill(ctx, rgb('#2a2e36'))
    ctx.rectangle(x, y, w, h); fill(ctx, rgb('#071a14'))
    if fn:
        ctx.save(); ctx.rectangle(x, y, w, h); ctx.clip(); fn(ctx, x, y, w, h, t); ctx.restore()
    for yy in range(int(y), int(y + h), 6):
        ctx.rectangle(x, yy, w, 2); ctx.set_source_rgba(0, 0, 0, 0.18); ctx.fill()


def control_room(ctx, screen_fn=None, t=0.0, alarm=0.0):
    """bridge: big main screen, consoles with buttons, window strip with stars."""
    FY = 1180
    _panels(ctx, 0, 0, W, FY, '#b9bfca', '#9aa1ad')
    ctx.rectangle(0, 120, W, 160); fill(ctx, rgb('#05060d')); stars(ctx, 0, 120, W, 160, seed=9, n=40)
    monitor(ctx, 140, 360, 800, 470, screen_fn, t)
    ctx.move_to(0, 980); ctx.line_to(W, 980); ctx.line_to(W, FY); ctx.line_to(0, FY); ctx.close_path()
    fill(ctx, rgb('#3a3f4a'))                                       # console desk
    rnd = np.random.default_rng(4)
    for k in range(22):
        bx = 60 + (k % 11) * 90; by = 1020 + (k // 11) * 70
        on = int(t * 2 + k) % 3 != 0
        rrect(ctx, bx, by, 50, 28, 8); fill(ctx, rgb(['#e84a4a', '#3ad17a', '#e8b419', '#4aa8e8'][k % 4]), 0.95 if on else 0.35)
    ctx.rectangle(0, FY, W, H - FY); fill(ctx, rgb('#4a4f5a'))
    if alarm > 0:
        ctx.set_source_rgba(0.9, 0.05, 0.05, 0.25 * alarm); ctx.paint()
    return FY


def cargo_bay(ctx, hatch_open=0.0, inside=False, wheel=0.0):
    """outside: round hatch with a wheel on a bulkhead. inside=True: dim bay with crates."""
    FY = 1180
    if not inside:
        _panels(ctx, 0, 0, W, FY, '#a9afbb', '#8f96a3')
        ctx.set_source_rgba(0.9, 0.1, 0.1, 0.25); ctx.rectangle(0, 0, W, FY); ctx.fill()
        for k in range(10):                                        # hazard stripes
            ctx.move_to(k * 120, 180); ctx.line_to(k * 120 + 60, 180); ctx.line_to(k * 120 + 20, 240); ctx.line_to(k * 120 - 40, 240)
            ctx.close_path(); fill(ctx, rgb('#e8b419'))
        ellipse(ctx, 540, 720, 330, 330); fill(ctx, rgb('#6b717d'))
        ellipse(ctx, 540, 720, 280, 280); fill(ctx, P['shadow'])
        ctx.save(); ctx.translate(540 - 560 * hatch_open, 720)
        ellipse(ctx, 0, 0, 280, 280); fill(ctx, rgb('#8a909c'))
        ctx.rotate(wheel * 2 * math.pi)
        ellipse(ctx, 0, 0, 120, 120); stroke(ctx, rgb('#e84a4a'), 22)
        for k in range(4):
            ctx.save(); ctx.rotate(k * math.pi / 2); ctx.move_to(0, 0); ctx.line_to(120, 0); stroke(ctx, rgb('#e84a4a'), 16); ctx.restore()
        ctx.restore()
        text(ctx, 'CARGO BAY C', 540, 330, 60, rgb('#1b1a24'))
        text(ctx, 'SEALED', 540, 1110, 48, rgb('#e84a4a'))
    else:
        ctx.rectangle(0, 0, W, FY); fill(ctx, rgb('#3a3e48'))
        for x in range(0, W, 180):
            ctx.move_to(x, 0); ctx.line_to(x, FY); stroke(ctx, rgb('#30343c'), 6)
        for (x, y, w, h, c) in [(40, 760, 300, 420, '#7a6a4e'), (360, 900, 260, 280, '#5a6b7a'), (640, 680, 380, 500, '#7a6a4e'),
                                (120, 560, 200, 200, '#5a6b7a')]:
            ctx.rectangle(x, y, w, h); fill(ctx, rgb(c))
            ctx.rectangle(x + 10, y + 10, w - 20, h - 20); stroke(ctx, (0, 0, 0), 4, 0.25)
            text(ctx, 'SUPPLY', x + w / 2, y + h / 2 + 14, 36, (0, 0, 0), a=0.35)
    ctx.rectangle(0, FY, W, H - FY); fill(ctx, rgb('#33373f'))
    for i in range(1, 10):
        y = FY + i * i * 8 + i * 18
        ctx.move_to(0, y); ctx.line_to(W, y); stroke(ctx, rgb('#2a2d34'), 3)
    return FY


def scanner(ctx, x, y, s=1.0, dots=(), ping=0.0, ang=0.0):
    """handheld life scanner: screen with a radar sweep and red dots [(dx, dy) in -1..1]."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    rrect(ctx, -70, -110, 140, 220, 22); fill(ctx, rgb('#3a3f4a'))
    ctx.rectangle(-55, -95, 110, 120); fill(ctx, rgb('#071a14'))
    ctx.save(); ctx.rectangle(-55, -95, 110, 120); ctx.clip()
    for r_ in (20, 40, 60):
        ellipse(ctx, 0, -35, r_, r_); stroke(ctx, (0.2, 0.9, 0.4), 2, 0.5)
    ctx.move_to(0, -35); ctx.line_to(math.cos(ping * 6.28) * 70, -35 + math.sin(ping * 6.28) * 70); stroke(ctx, (0.3, 1, 0.5), 3)
    for (dx, dy) in dots:
        ellipse(ctx, dx * 45, -35 + dy * 45, 7, 7); fill(ctx, (1, 0.2, 0.2))
    ctx.restore()
    for k in range(3):
        ellipse(ctx, -35 + k * 35, 70, 12, 12); fill(ctx, rgb(['#e84a4a', '#e8b419', '#3ad17a'][k]))
    ctx.restore()




# ---------------------------------------------------------------- the girl
# Character styles: pass style=CAST['...'] (or your own dict) to girl()/person(). Keys: skin, hair, top,
# apron (skirt/shorts), leg, shoe, hairstyle ('bob' | 'long' | 'bun' | 'short' | 'spiky' | 'cap' | 'bald'),
# cap (colour), glasses (bool). Invent new characters per story: new colours + hairstyle + props.
STYLE_DEFAULT = dict(hairstyle='bob')
CAST = dict(
    camgirl=dict(),                                                       # the camcorder girl (12-09..12-12)
    boy_cap=dict(skin='#e6c8a6', hair='#3b2a1e', top='#2f6db5', apron='#30343b', hairstyle='cap', cap='#d64532'),
    scientist=dict(skin='#f0dcc4', hair='#d9d9d9', top='#f2f2f2', apron='#4a5568', hairstyle='spiky', glasses=True),
    grandma=dict(skin='#efd9c3', hair='#e8e8ee', top='#7a4e7e', apron='#5d4a68', hairstyle='bun', glasses=True),
    athlete=dict(skin='#8d5a3b', hair='#1a1414', top='#e8b419', apron='#1d1d24', hairstyle='short', shoe='#e84a4a'),
    princess=dict(skin='#f4e2cf', hair='#d4a017', top='#b9467a', apron='#e07aa5', hairstyle='long'),
    astronaut=dict(skin='#e8d2bc', hair='#f2f2f5', top='#e6e8ee', apron='#c9ccd6', hairstyle='bald', leg='#c9ccd6', shoe='#9aa0ad'),
)


def person(ctx, x, y, s=1.0, style=None, **kw):
    """any human character: girl() with a style. camera defaults to None."""
    kw.setdefault('camera', None)
    return girl(ctx, x, y, s, style=style, **kw)


def girl(ctx, x, y, s=1.0, walk=None, eyes='dot', look=(0, 0), mouth='line', blink=False,
         camera='side', torch=False, tremble=0.0, t=0.0, back=False, style=None):
    """feet at (x, y). s = scale (1.0 ~ 640 px tall). camera: 'side' | 'up' (filming) | None."""
    st = dict(STYLE_DEFAULT); st.update(style or {})
    saved = {k: P[k] for k in ('skin', 'hair', 'top', 'apron', 'leg', 'shoe')}
    for k in saved:
        if k in st: P[k] = rgb(st[k]) if isinstance(st[k], str) else st[k]
    hair = st.get('hairstyle', 'bob')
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
    if hair in ('bob', 'long'):
        ellipse(ctx, 0, hy - 8, 104, 100); fill(ctx, P['hair'])             # back hair
        if hair == 'long':
            rrect(ctx, -104, hy - 10, 208, 230, 60); fill(ctx, P['hair'])
    elif hair == 'bun':
        ellipse(ctx, 0, hy - 110, 42, 40); fill(ctx, P['hair'])
    ellipse(ctx, 0, hy + 10, 86, 80); fill(ctx, P['skin'])
    if hair in ('bob', 'long'):
        ctx.move_to(-98, hy - 4); ctx.curve_to(-90, hy - 120, 90, hy - 120, 98, hy - 4)  # fringe
        ctx.curve_to(60, hy - 50, -60, hy - 50, -98, hy - 4); fill(ctx, P['hair'])
    elif hair in ('short', 'bun'):
        ctx.move_to(-88, hy); ctx.curve_to(-86, hy - 100, 86, hy - 100, 88, hy)
        ctx.curve_to(40, hy - 40, -40, hy - 40, -88, hy); fill(ctx, P['hair'])
    elif hair == 'spiky':
        ctx.move_to(-88, hy)
        for k in range(9):
            a = math.pi * (1 - k / 8)
            ctx.line_to(math.cos(a) * (100 if k % 2 else 70), hy - 20 - math.sin(a) * (110 if k % 2 else 70))
        ctx.line_to(88, hy); ctx.curve_to(40, hy - 40, -40, hy - 40, -88, hy); fill(ctx, P['hair'])
    elif hair == 'cap':
        ctx.move_to(-90, hy - 10); ctx.curve_to(-88, hy - 110, 88, hy - 110, 90, hy - 10); ctx.close_path()
        fill(ctx, rgb(st.get('cap', '#c0392b')))
        rrect(ctx, 20, hy - 26, 120, 22, 10); fill(ctx, rgb(st.get('cap', '#c0392b')))
    if st.get('glasses'):
        for sx in (-1, 1):
            ellipse(ctx, sx * 30, hy + 4, 26, 24); stroke(ctx, INK, 5)
        ctx.move_to(-4, hy + 2); ctx.line_to(4, hy + 2); stroke(ctx, INK, 4)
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
        elif mouth == 'smile':
            ctx.move_to(-16, hy + 44); ctx.curve_to(-8, hy + 56, 8, hy + 56, 16, hy + 44); stroke(ctx, INK, 4)
        elif mouth == 'frown':
            ctx.move_to(-14, hy + 52); ctx.curve_to(-6, hy + 44, 6, hy + 44, 14, hy + 52); stroke(ctx, INK, 4)
        else:
            ctx.move_to(-10, hy + 48); ctx.line_to(10, hy + 48); stroke(ctx, INK, 4)
    ctx.restore()
    P.update(saved)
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
    for item in lines:                                  # (shot, offset, text[, voice[, speed]])
        si, off, txt = item[:3]
        vc = item[3] if len(item) > 3 and item[3] else VOICE
        sp_ = item[4] if len(item) > 4 else speed
        smp, sr = k.create(txt, voice=vc, speed=sp_, lang='en-gb' if vc.startswith('b') else 'en-us')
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
VOICE_LEVEL = 0.0                                  # current narrator loudness 0..1 (for lip-sync), set per frame


def voice_level():
    return VOICE_LEVEL


def render(shots, sound, out='out.mp4', preview=False, vo=None, caption=None, speed=0.98, post=None, finish=None):
    """shots: list of (duration, fn(ctx, t, T)). sound: fn(mixer, starts) adds events.
    vo: narration [(shot_index, offset, text)]; shots stretch so every line fits; subtitles drawn."""
    shots = list(shots)
    vol = make_vo(vo, speed) if vo else []
    fixed, last = [], {}                               # lines in one shot never overlap
    for si, off, txt, smp in sorted(vol, key=lambda v: (v[0], v[1])):
        off = max(off, last.get(si, -1.0) + 0.25)
        last[si] = off + len(smp) / SR
        fixed.append((si, off, txt, smp))
    vol = fixed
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
    global VOICE_LEVEL
    vmix = np.zeros(int((dur + 2) * SR))               # voice track for lip-sync
    for vi, off, txt, smp in vol:
        i0 = int((starts[vi] + off) * SR); vmix[i0:i0 + len(smp)] += smp[:len(vmix) - i0]
    vpk = np.abs(vmix).max() + 1e-9
    si = 0
    for f in range(nf):
        t = f / FPS
        while si + 1 < len(shots) and t >= starts[si + 1]:
            si += 1
        d, fn = shots[si]
        if preview and (f % FPS != FPS // 2): continue            # previews: only the stills we save
        ctx.save(); ctx.set_source_rgb(0, 0, 0); ctx.paint()
        i0 = int(t * SR); seg_ = vmix[i0:i0 + 1100]
        VOICE_LEVEL = float(min(1.0, (np.sqrt(np.mean(seg_ ** 2)) / vpk) * 3.2)) if len(seg_) else 0.0
        fn(ctx, t - starts[si], d)
        ctx.restore()
        cur = None                                     # only the newest active line
        for vi, off, txt, smp in vol:
            t0 = starts[vi] + off
            if t0 <= t < t0 + len(smp) / SR + 0.15:
                cur = (txt, (t - t0) / (len(smp) / SR))
        if cur:
            if caption: caption(ctx, cur[0], min(1.0, cur[1]))
            else: subtitle(ctx, cur[0])
        if post:
            data = post(surf, t, si, t - starts[si])
        else:
            data = surf.get_data()
        if proc: proc.stdin.write(data)
        if preview and (f % FPS == FPS // 2):
            if post:
                from PIL import Image
                Image.frombuffer('RGBA', (W, H), bytes(data), 'raw', 'BGRA', 0, 1).convert('RGB').save(f'preview_{f // FPS:02d}.png')
            else:
                surf.write_to_png(f'preview_{f // FPS:02d}.png')
    if proc:
        proc.stdin.close(); proc.wait()
    mx = Mixer(dur)
    sound(mx, starts)
    if finish: finish(mx)                              # e.g. reverb on the effects bus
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


CAST.update(
    ava=dict(skin='#c98f6a', hair='#2a1c14', top='#e8eaf0', apron='#3a6fb0', leg='#3a6fb0', shoe='#e8eaf0', hairstyle='bun'),
    leo=dict(skin='#f0d7bd', hair='#c76b2a', top='#e07b2a', apron='#e07b2a', leg='#b86420', shoe='#2a2a30', hairstyle='spiky'),
    mia=dict(skin='#e8c9a8', hair='#1a1a1a', top='#5a9a7a', apron='#3e6e57', leg='#3e6e57', hairstyle='long', glasses=True),
)


# ---------------------------------------------------------------- station med bay + alien (story 12-12b)
def med_bay(ctx, xray_fn=None, t=0.0, alarm=0.0):
    """white medical module: big x-ray lightbox on the wall (x 160..920, y 300..860), bed, green cross, cabinet."""
    FY = 1180
    _panels(ctx, 0, 0, W, FY, '#dfe4ea', '#c4cad3')
    ctx.rectangle(0, 0, W, 90); fill(ctx, rgb('#aab1bc'))
    for x in range(60, W, 240):
        rrect(ctx, x, 30, 140, 30, 12); fill(ctx, rgb('#f4f7ff'))
    rrect(ctx, 140, 280, 800, 600, 20); fill(ctx, rgb('#2a2e36'))       # lightbox frame
    ctx.rectangle(160, 300, 760, 560); fill(ctx, rgb('#0a1a33'))
    if xray_fn:
        ctx.save(); ctx.rectangle(160, 300, 760, 560); ctx.clip(); xray_fn(ctx, 160, 300, 760, 560, t); ctx.restore()
    ctx.rectangle(40, 140, 70, 24); fill(ctx, rgb('#3ad17a')); ctx.rectangle(63, 117, 24, 70); fill(ctx, rgb('#3ad17a'))
    rrect(ctx, 960, 420, 100, 460, 10); fill(ctx, rgb('#c4cad3'))         # cabinet
    for y in (560, 720):
        ctx.move_to(960, y); ctx.line_to(1060, y); stroke(ctx, rgb('#9aa1ad'), 4)
    ctx.rectangle(0, 960, 120, 40); fill(ctx, rgb('#e8eaf0'))             # bed edge (left)
    ctx.rectangle(0, FY, W, H - FY); fill(ctx, rgb('#9aa3ae'))
    for i in range(1, 10):
        y = FY + i * i * 8 + i * 18
        ctx.move_to(0, y); ctx.line_to(W, y); stroke(ctx, rgb('#8a929d'), 3)
    if alarm > 0:
        ctx.set_source_rgba(0.9, 0.05, 0.05, 0.25 * alarm); ctx.paint()
    return FY


def _halo(ctx, x, y, r, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], a); g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
    ctx.set_source(g); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()


def alien_pup(ctx, x, y, s=1.0, t=0.0, blink=False, glow=1.0, look=(0, 0), happy=0.0):
    """small cute glowing stowaway, bottom-centre at (x, y); s=1 is ~200 px tall."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    breathe = 1 + 0.03 * math.sin(t * 5)
    _halo(ctx, 0, -100, 190, (0.4, 1, 0.85), 0.35 * glow)
    for side in (-1, 1):                                          # antennae
        ctx.move_to(side * 30, -170); ctx.curve_to(side * 40, -230, side * 70, -240, side * 75 + math.sin(t * 4) * 6, -262)
        stroke(ctx, rgb('#3fbfa0'), 7)
        ellipse(ctx, side * 75 + math.sin(t * 4) * 6, -262, 13, 13); fill(ctx, rgb('#c8fff0'))
    ellipse(ctx, 0, -50, 70 * breathe, 50); fill(ctx, rgb('#4fd6b4'))       # body
    ellipse(ctx, 0, -125, 95 * breathe, 80); fill(ctx, rgb('#5ee6c4'))      # head
    ellipse(ctx, 0, -40, 34, 22); fill(ctx, rgb('#a6f5e1'))               # belly
    hb = 1 + 0.25 * max(0, math.sin(t * 9))
    ellipse(ctx, 0, -48, 9 * hb, 9 * hb); fill(ctx, rgb('#ff7aa8'))         # visible fast heart
    for side in (-1, 1):
        ex, ey = side * 38, -130
        if blink:
            ctx.move_to(ex - 22, ey); ctx.line_to(ex + 22, ey); stroke(ctx, rgb('#10302a'), 6)
        else:
            ellipse(ctx, ex, ey, 26, 32); fill(ctx, rgb('#10141c'))
            ellipse(ctx, ex + look[0] * 6 - 8, ey + look[1] * 6 - 12, 9, 10); fill(ctx, (1, 1, 1))
            ellipse(ctx, ex + look[0] * 6 + 8, ey + look[1] * 6 + 8, 4, 4); fill(ctx, (1, 1, 1))
    if happy > 0:
        ctx.arc(0, -98, 16, 0.2, math.pi - 0.2); stroke(ctx, rgb('#10302a'), 5)
    else:
        ellipse(ctx, 0, -95, 7, 6); fill(ctx, rgb('#10302a'))
    for side in (-1, 1):                                          # little hands + feet
        ellipse(ctx, side * 66, -60, 16, 12); fill(ctx, rgb('#3fbfa0'))
        ellipse(ctx, side * 34, -4, 24, 10); fill(ctx, rgb('#3fbfa0'))
    ctx.restore()


def backpack(ctx, x, y, s=1.0, open_=0.0, wiggle=0.0, t=0.0):
    """orange backpack standing on the floor, bottom-centre at (x, y). open_ 0..1 opens the top zip."""
    ctx.save(); ctx.translate(x + math.sin(t * 30) * 6 * wiggle, y); ctx.scale(s, s)
    rrect(ctx, -130, -300, 260, 300, 50); fill(ctx, rgb('#c45a1c'))
    rrect(ctx, -95, -150, 190, 120, 24); fill(ctx, rgb('#a84a16'))
    ctx.move_to(-110, -250); ctx.line_to(110, -250); stroke(ctx, rgb('#3a2a20'), 6)
    if open_ > 0:
        ellipse(ctx, 0, -250, 105 * open_, 34 * open_); fill(ctx, rgb('#1a1210'))
    ctx.move_to(-60, -300); ctx.curve_to(-60, -360, 60, -360, 60, -300); stroke(ctx, rgb('#3a2a20'), 12)
    ctx.restore()


def egg(ctx, x, y, s=1.0, crack=0.0, glow=1.0, t=0.0, ph=0.0):
    """alien egg, bottom-centre at (x, y). crack 0..1: glowing cracks, then a top piece lifts."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    pulse = 0.6 + 0.4 * math.sin(t * 6 + ph)
    _halo(ctx, 0, -90, 150, (0.4, 1, 0.85), 0.25 * glow * pulse)
    ellipse(ctx, 0, -85, 62, 88); fill(ctx, rgb('#b8a6d9'))
    ellipse(ctx, -18, -110, 14, 22); fill(ctx, (1, 1, 1), 0.35)
    if crack > 0:
        ctx.move_to(-55, -120); ctx.line_to(-25, -100); ctx.line_to(-5, -130); ctx.line_to(20, -98); ctx.line_to(55, -125)
        stroke(ctx, rgb('#9fffe6'), 6, min(1, crack * 2))
    if crack > 0.6:
        lift = (crack - 0.6) * 2.5
        ctx.save(); ctx.translate(10 * lift, -60 * lift); ctx.rotate(0.4 * lift)
        ellipse(ctx, 0, -150, 48, 30); fill(ctx, rgb('#b8a6d9')); ctx.restore()
        ellipse(ctx, -14, -125, 10, 12); fill(ctx, rgb('#10141c'))
        ellipse(ctx, 14, -125, 10, 12); fill(ctx, rgb('#10141c'))
    ctx.restore()


# ---------------------------------------------------------------- museum heist (story 12-13)
def museum_facade(ctx, t=0.0, lit=0.2):
    """night: city museum front with columns, steps, a banner 'THE BLUE MOON'. moon top right."""
    ctx.set_source_rgb(*rgb('#0d1630')); ctx.paint()
    stars(ctx, 0, 0, W, 600, seed=21, n=70)
    ellipse(ctx, 870, 230, 70, 70); fill(ctx, rgb('#f2efd9'))
    ctx.move_to(90, 640); ctx.line_to(540, 420); ctx.line_to(990, 640); ctx.close_path(); fill(ctx, rgb('#c9c3b4'))
    ctx.rectangle(90, 640, 900, 60); fill(ctx, rgb('#b5ae9e'))
    ctx.rectangle(110, 700, 860, 470); fill(ctx, rgb('#a59e8f'))
    for k in range(6):
        x = 150 + k * 156
        ctx.rectangle(x, 700, 64, 470); fill(ctx, rgb('#d8d2c3'))
        ctx.rectangle(x - 10, 700, 84, 26); fill(ctx, rgb('#c9c3b4'))
    rrect(ctx, 470, 880, 140, 290, 12); fill(ctx, rgb('#2a2620'))
    ctx.rectangle(330, 760, 420, 90); fill(ctx, rgb('#1f3d8a'))
    text(ctx, 'THE BLUE MOON', 540, 818, 44, rgb('#e8eefc'))
    for i in range(4):
        ctx.rectangle(60 - i * 20, 1170 + i * 40, 960 + i * 40, 40); fill(ctx, rgb(['#8e887a', '#85806f', '#7c7766', '#73705f'][i]))
    ctx.rectangle(0, 1330, W, H - 1330); fill(ctx, rgb('#1d2333'))
    ctx.set_source_rgba(0.02, 0.03, 0.1, 0.55 - lit * 0.3); ctx.paint()


def van_interior(ctx, laptop_fn=None, t=0.0):
    """dark van: wall of gear, a laptop on a desk (screen 250..830 x 640..1000), red work light."""
    ctx.set_source_rgb(*rgb('#1a1c22')); ctx.paint()
    for x in range(0, W, 160):
        ctx.move_to(x, 0); ctx.line_to(x, 1180); stroke(ctx, rgb('#23262e'), 8)
    for k in range(5):
        rrect(ctx, 80 + k * 190, 250, 150, 110, 12); fill(ctx, rgb('#2c3038'))
        for j in range(3):
            ellipse(ctx, 110 + k * 190 + j * 40, 330, 8, 8); fill(ctx, rgb(['#3ad17a', '#e8b419', '#e84a4a'][(j + k) % 3]), 0.4 + 0.6 * (int(t * 3 + j + k) % 2))
    rrect(ctx, 230, 620, 620, 400, 18); fill(ctx, rgb('#2a2e36'))
    ctx.rectangle(250, 640, 580, 360); fill(ctx, rgb('#061016'))
    if laptop_fn:
        ctx.save(); ctx.rectangle(250, 640, 580, 360); ctx.clip(); laptop_fn(ctx, 250, 640, 580, 360, t); ctx.restore()
    ctx.move_to(180, 1020); ctx.line_to(900, 1020); ctx.line_to(960, 1080); ctx.line_to(120, 1080); ctx.close_path(); fill(ctx, rgb('#3a3e48'))
    ctx.rectangle(0, 1080, W, H - 1080); fill(ctx, rgb('#14161b'))
    ctx.set_source_rgba(0.9, 0.1, 0.1, 0.10); ctx.paint()


def museum_hall(ctx, lasers=1.0, t=0.0, lights=0.0):
    """grand gallery: framed paintings, marble floor, a pedestal spot at x=540. lasers 0..1 alpha."""
    FY = 1180
    ctx.rectangle(0, 0, W, FY); fill(ctx, rgb('#5a2e3a'))
    for x in range(0, W, 270):
        ctx.rectangle(x, 0, 24, FY); fill(ctx, rgb('#4d2632'))
    ctx.rectangle(0, 860, W, 30); fill(ctx, rgb('#c9a24a'))
    for (x, y, w, h, c) in [(60, 330, 220, 280, '#3b6b8f'), (800, 300, 230, 320, '#8f6b3b')]:
        ctx.rectangle(x - 18, y - 18, w + 36, h + 36); fill(ctx, rgb('#c9a24a'))
        ctx.rectangle(x, y, w, h); fill(ctx, rgb(c))
        ellipse(ctx, x + w / 2, y + h * 0.45, w * 0.25, h * 0.2); fill(ctx, (1, 1, 1), 0.25)
    ctx.rectangle(0, FY, W, H - FY); fill(ctx, rgb('#d9d4cb'))
    for i in range(1, 10):
        y = FY + i * i * 8 + i * 18
        ctx.move_to(0, y); ctx.line_to(W, y); stroke(ctx, rgb('#c4beb3'), 3)
    for x in range(-600, W + 600, 160):
        ctx.move_to(W / 2 + (x - W / 2) * 0.35, FY); ctx.line_to(x, H); stroke(ctx, rgb('#c4beb3'), 3)
    if lights < 1:
        ctx.set_source_rgba(0.02, 0.02, 0.08, 0.62 * (1 - lights)); ctx.paint()
    if lasers > 0:
        for k in range(7):
            y0 = 1230 + k * 95; drift = math.sin(t * 1.5 + k) * 40
            ctx.move_to(0, y0 + drift); ctx.line_to(W, y0 - 120 + (k % 2) * 240 - drift)
            stroke(ctx, (1, 0.12, 0.15), 10, 0.25 * lasers); ctx.move_to(0, y0 + drift)
            ctx.line_to(W, y0 - 120 + (k % 2) * 240 - drift); stroke(ctx, (1, 0.35, 0.35), 3, 0.95 * lasers)
    return FY


def diamond(ctx, x, y, s=1.0, t=0.0):
    """big blue gem centred at (x, y); s=1 ~ 120 px wide."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _halo(ctx, 0, 0, 140, (0.4, 0.7, 1), 0.35 + 0.1 * math.sin(t * 3))
    ctx.move_to(-60, -20); ctx.line_to(-30, -50); ctx.line_to(30, -50); ctx.line_to(60, -20); ctx.line_to(0, 60); ctx.close_path()
    fill(ctx, rgb('#3f8cff'))
    ctx.move_to(-60, -20); ctx.line_to(60, -20); stroke(ctx, rgb('#bcd8ff'), 3)
    for a, b in [((-30, -50), (-15, -20)), ((30, -50), (15, -20)), ((-15, -20), (0, 60)), ((15, -20), (0, 60))]:
        ctx.move_to(*a); ctx.line_to(*b); stroke(ctx, rgb('#bcd8ff'), 3)
    sp = 0.5 + 0.5 * math.sin(t * 5)
    ctx.move_to(-20, -40); ctx.line_to(-20 + 18 * sp, -40); stroke(ctx, (1, 1, 1), 4)
    ctx.restore()


def pedestal(ctx, x, y, glass_lift=0.0, gem=True, t=0.0, s=1.0):
    """marble pedestal, top at y-460*s, glass case above it; glass_lift 0..1 raises the case."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.rectangle(-110, -460, 220, 460); fill(ctx, rgb('#ece7dd'))
    ctx.rectangle(-130, -480, 260, 30); fill(ctx, rgb('#d9d4cb'))
    ctx.rectangle(-130, -20, 260, 20); fill(ctx, rgb('#d9d4cb'))
    if gem: diamond(ctx, 0, -560, 1.0, t)
    gy = -740 - 260 * glass_lift
    ctx.rectangle(-100, gy, 200, 260); fill(ctx, (0.8, 0.9, 1), 0.18); ctx.rectangle(-100, gy, 200, 260); stroke(ctx, (0.85, 0.95, 1), 4, 0.8)
    ctx.move_to(-70, gy + 30); ctx.line_to(-40, gy + 120); stroke(ctx, (1, 1, 1), 4, 0.6)
    ctx.restore()


def countdown(ctx, secs, warn=20):
    """timer badge top-centre: LOOP 0:SS."""
    col = (1, 0.3, 0.3) if secs <= warn else (0.3, 1, 0.5)
    rrect(ctx, 340, 150, 400, 120, 24); fill(ctx, (0, 0, 0), 0.7)
    sec = max(0, int(secs))
    text(ctx, f'{sec // 60}:{sec % 60:02d}', 540, 240, 84, col)


CAST.update(
    rex=dict(skin='#d9b89a', hair='#9a9a9a', top='#22242a', apron='#22242a', leg='#1a1b20', shoe='#111114', hairstyle='cap', cap='#1a1b20'),
    zoe=dict(skin='#f0d0b4', hair='#8a4ad9', top='#2f8f6a', apron='#2a2d36', leg='#2a2d36', shoe='#e8eaf0', hairstyle='short', glasses=True),
)
