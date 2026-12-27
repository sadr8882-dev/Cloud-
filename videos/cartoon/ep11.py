"""Story 12-13 "THE BLUE MOON" — Part 2 (finale), engine v2 look: shaded characters, lip-sync dialogue in
three voices, glowing lasers, sparks/shockwaves, bloom + grain, reverb, scored music.
Shadow = night guard Hale (secret room of stolen originals). Rex trips a laser on purpose -> shutters lock Hale in.
Twist 1: Rex & Zoe are hired security auditors. Twist 2: the diamond is a fake; CAM 4: masked figure waves goodbye.
usage: python3 ep11.py [--preview]
"""
import sys, math
from engine import *
from fx2 import *
from engine import _halo
from fx2 import _hp

PREVIEW = '--preview' in sys.argv
OFF2 = dict(HALE2, top='#1d2f66', hair='#333333', mustache=None, skin='#c99a78', cap='#14204a')
BL = lambda t, ph=0.0: ((t + ph) % 3.4) > 3.27


def alarm_wash(ctx, t, a=0.28):
    ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD)
    ctx.set_source_rgba(1, 0.05, 0.05, a * (0.5 + 0.5 * math.sin(t * 13))); ctx.paint(); ctx.restore()


def title_card(ctx, t, T):
    museum_facade(ctx, t, lit=0.2)
    ctx.set_source_rgba(0, 0, 0, 0.62); ctx.paint()
    a = seg(t, 0.0, 0.3) * (1 - seg(t, T - 0.3, T))
    text(ctx, 'THE BLUE MOON', W / 2, 1450, 104, (1, 1, 1), a=a)
    text(ctx, 'part 2', W / 2, 1540, 52, (0.78, 0.8, 0.86), weight=cairo.FONT_WEIGHT_NORMAL, a=a)
    diamond(ctx, W / 2, 1250, 1.6 * (0.9 + 0.1 * seg(t, 0, 1)), t)


def shot_hook(ctx, t, T):
    ctx.save(); cam(ctx, 1.0 + 0.05 * seg(t, 0, T), 540, 1000, t=t)
    hall2(ctx, t, lasers=0.45, spots=0.9)
    rv = seg(t, 1.5, 2.6)
    person2(ctx, 300, 1640, 1.0, REX2, t=t, face=1, look=(lerp(-0.9, 0.9, seg(t, 0.6, 1.4)), 0), brow=-0.6, browy=0.5,
            mouth='o' if t > 1.5 else 'line', eyes=1.12, blink=BL(t))
    diamond(ctx, 392, 1388, 0.36, t)
    person2(ctx, 800, 1640, 1.0, HALE2, t=t, face=-1, look=(-1, 0), brow=0.55, mouth='smirk', dk=lerp(0.8, 0.0, rv))
    ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD); cone(ctx, 720, 1400, math.pi, 900, 0.2, a=0.55 * seg(t, 0.2, 0.7)); ctx.restore()
    dust(ctx, t, 100, 300, 980, 1500, n=45, a=0.5)
    ctx.restore()
    darkness(ctx, 0.35, [(300, 1250, 520, 0.6), (800, 1250, 420, 0.4)])


def shot_hale(ctx, t, T):
    ctx.save(); cam(ctx, lerp(2.0, 2.3, seg(t, 0, T)), 820, 1050, t=t)
    hall2(ctx, t, lasers=0.3, spots=0.8)
    person2(ctx, 820, 1640, 1.0, HALE2, t=t, face=-1, look=(-0.8, 0.1), brow=0.4, talk=voice_level(), blink=BL(t, 1.0))
    ctx.restore()
    darkness(ctx, 0.5, [(820, 1050, 520, 0.75)])
    dust(ctx, t, 300, 200, 1000, 1700, n=40, a=0.5, seed=4)


def replay_feed(ctx, x, y, w, h, t):
    ctx.rectangle(x, y, w, h); fill(ctx, col('#0a1a22'))
    ctx.rectangle(x, y + h * 0.72, w, h * 0.28); fill(ctx, col('#13303a'))
    for k in range(5):
        ctx.rectangle(x + 40 + k * 110, y + 60, 60, 80); fill(ctx, col('#1d4a58'), 0.5)
    gx = x + ((t * 120) % (w + 200)) - 100
    ellipse(ctx, gx, y + h * 0.42, 22, 24); fill(ctx, col('#9ab0b6'))
    rrect(ctx, gx - 30, y + h * 0.5, 60, 120, 14); fill(ctx, col('#5a7078'))
    ctx.rectangle(gx + 28, y + h * 0.5, 62, 78); fill(ctx, col('#c9a24a'))
    ctx.rectangle(gx + 36, y + h * 0.5 + 8, 46, 62); fill(ctx, col('#7aa8c8'))
    text(ctx, 'REPLAY  <<  03:12 AM', x + w / 2, y + 40, 28, (0.3, 1, 0.5))
    if int(t * 2) % 2 == 0: ellipse(ctx, x + w - 40, y + 34, 9, 9); fill(ctx, (1, 0.2, 0.2))
    ctx.rectangle(x, y, w, h); stroke(ctx, (0.3, 1, 0.5), 3, 0.6)


def shot_van(ctx, t, T):
    ctx.save(); cam(ctx, 1.3, 540, 1000, t=t)
    van_interior(ctx, replay_feed, t=t)
    person2(ctx, 800, 1740, 0.95, ZOE2, t=t, face=-1, look=(-0.7, -0.4), brow=-0.3, talk=voice_level(), blink=BL(t, 2.0))
    ctx.restore()
    glow(ctx, 540, 820, 500, (0.3, 1, 0.6), 0.10)


def shot_door(ctx, t, T):
    op = seg(t, 1.3, 2.7)
    ctx.save(); cam(ctx, 1.25, 540, 1000, t=t)
    hall2(ctx, t, lasers=0.0, spots=0.9)
    rrect(ctx, 405, 375, 270, 220, 4)
    g = cairo.LinearGradient(405, 375, 405, 595); g.add_color_stop_rgb(0, *col('#12100e')); g.add_color_stop_rgb(1, *col('#3a2a1c'))
    ctx.set_source(g); ctx.fill()
    glow(ctx, 540, 520, 220, (1, 0.8, 0.4), 0.45 * op)
    ctx.save(); ctx.translate(420, 0); ctx.scale(1 - 0.86 * op, 1); art(ctx, 0, 390, 240, 190, 3); ctx.restore()
    u = seg(t, 0, 1.3)
    person2(ctx, lerp(900, 640, u), 1640, 1.0, HALE2, t=t, face=-1, walk=t * 0.9 if u < 1 else None, look=(-1, 0),
            armL=(1.5, 0.5) if u >= 1 else None, brow=0.2)
    person2(ctx, lerp(1250, 820, seg(t, 0.3, 1.8)), 1650, 0.97, REX2, t=t, face=-1, walk=t * 0.9, look=(-1, 0), brow=-0.3)
    dust(ctx, t, 300, 300, 800, 700, n=40, a=0.6, seed=7)
    ctx.restore()
    darkness(ctx, 0.35, [(540, 520, 400, 0.6)])


def shot_store(ctx, t, T):
    z = lerp(1.0, 1.25, seg(t, 0, T))
    ctx.save(); cam(ctx, z, 540, 1000, t=t)
    storeroom(ctx, t)
    person2(ctx, 540, 1700, 1.05, REX2, t=t, face=1, look=(0, -0.5), brow=-0.5, browy=0.7, mouth='o', eyes=1.15, blink=BL(t),
            armL=(0.9, 0.5), armR=(0.9, 0.5))
    dust(ctx, t, 0, 200, W, 1500, n=70, a=0.5, seed=3)
    ctx.restore()
    for k, (gx, gy) in enumerate(((180, 700), (880, 820), (300, 1000), (780, 560))):
        a = 0.5 * seg(t, 0.5 + k * 0.25, 0.9 + k * 0.25) * (0.7 + 0.3 * math.sin(t * 5 + k))
        glow(ctx, gx, gy, 90, (1, 0.9, 0.5), a)
        ctx.save(); ctx.translate(gx, gy); ctx.rotate(0.8 + k); ctx.set_operator(cairo.OPERATOR_ADD)
        ctx.move_to(-26, 0); ctx.line_to(26, 0); ctx.move_to(0, -26); ctx.line_to(0, 26)
        ctx.set_source_rgba(1, 1, 1, a * 1.4); ctx.set_line_width(4); ctx.stroke(); ctx.restore()


def shot_demand(ctx, t, T):
    ctx.save(); cam(ctx, 1.45, 560, 1240, t=t)
    hall2(ctx, t, lasers=0.5, spots=0.9)
    person2(ctx, 270, 1640, 1.0, REX2, t=t, face=1, look=(0.8, 0), brow=0.25, mouth='smirk', blink=BL(t, 0.5))
    diamond(ctx, 362, 1388, 0.36, t)
    person2(ctx, 830, 1640, 1.0, HALE2, t=t, face=-1, look=(-0.9, 0), brow=0.6, talk=voice_level(),
            armR=(1.2, 1.3), blink=BL(t, 1.5))
    ctx.restore()
    darkness(ctx, 0.32, [(300, 1250, 500, 0.55), (830, 1250, 420, 0.55)])


def shot_laser(ctx, t, T):
    hit = 1.1
    st = t - hit
    sh = 1.4 * max(0.0, 1 - max(0.0, st) / 0.6) if st > 0 else 0.0
    ctx.save(); cam(ctx, 1.4, 560, 1260, shake=sh, t=t)
    hall2(ctx, t, lasers=1.0 + 0.8 * (1 if 0 < st < 0.4 else 0), spots=0.9)
    rx = lerp(260, 380, seg(t, 0, hit))
    person2(ctx, rx, 1650, 1.0, REX2, t=t, face=1, walk=(t * 0.7 if t < hit else None), look=(0.9, 0), brow=0.3, mouth='smirk' if t < hit else 'o',
            eyes=1.0 if t < hit else 1.15)
    diamond(ctx, rx + 92, 1396, 0.36, t)
    person2(ctx, 830, 1640, 1.0, HALE2, t=t, face=-1, look=(-0.9, 0), brow=0.5 if t < hit else -0.4, mouth='smirk' if t < hit else 'o',
            eyes=1.0 if t < hit else 1.2)
    if st > 0:
        ring(ctx, rx - 30, 1400, st, 560, c=(1, 0.3, 0.3)); sparks(ctx, rx - 30, 1420, st, seed=2)
    ctx.restore()
    if st > 0:
        flash(ctx, 0.85 * max(0, 1 - st / 0.25)); alarm_wash(ctx, t, 0.35)
    darkness(ctx, 0.28, [(380, 1300, 520, 0.5)], tint=(0.1, 0, 0) if st > 0 else (0.02, 0.02, 0.06))


def shot_shutter(ctx, t, T):
    land = 1.0
    st = t - land
    sh = 1.8 * max(0.0, 1 - max(0.0, st) / 0.7) if st > 0 else 0.0
    ctx.save(); cam(ctx, 1.0, 540, 960, shake=sh, t=t)
    storeroom(ctx, t, swing=2.0)
    person2(ctx, 540, 1640, 1.05, HALE2, t=t, face=-1, look=(0, 0.2), brow=0.2, mouth='o' if t > 0.4 else 'smirk', eyes=1.2,
            armL=(1.4 + 0.3 * math.sin(t * 20), 0.8) if t > 1.1 else None, armR=(1.4 - 0.3 * math.sin(t * 20), 0.8) if t > 1.1 else None)
    ctx.restore()
    yb = lerp(-100, 1640, ease_out(seg(t, 0.35, land)) ** 1.0) if t < land else 1640
    ctx.save(); ctx.translate(0, 0)
    ctx.rectangle(0, 0, W, yb)
    g = cairo.LinearGradient(0, 0, W, 0); g.add_color_stop_rgb(0, *col('#5a6270')); g.add_color_stop_rgb(0.5, *col('#8892a2')); g.add_color_stop_rgb(1, *col('#4a5260'))
    ctx.set_source(g); ctx.fill()
    for yy in range(0, int(yb), 46):
        ctx.rectangle(0, yy, W, 5); fill(ctx, (0, 0, 0), 0.35); ctx.rectangle(0, yy + 5, W, 3); fill(ctx, (1, 1, 1), 0.10)
    ctx.rectangle(0, yb - 22, W, 22); fill(ctx, col('#c9a24a'))
    ctx.restore()
    if st > 0:
        sparks(ctx, 220, 1640, st, seed=5, n=28, power=600); sparks(ctx, 860, 1640, st, seed=6, n=28, power=600)
        ring(ctx, W / 2, 1640, st, 900, 22, (1, 0.9, 0.6)); flash(ctx, 0.6 * max(0, 1 - st / 0.2))
        alarm_wash(ctx, t, 0.3)
        text(ctx, 'LOCKED', W / 2, 900, 150, (1, 0.25, 0.25), a=seg(st, 0.3, 0.6))


def shot_police(ctx, t, T):
    ctx.save(); cam(ctx, 1.0 + 0.05 * seg(t, 0, T), 540, 1100, t=t)
    street2(ctx, t, police=1.0)
    person2(ctx, 540, 1500, 0.55, HALE2, t=t, face=-1, look=(0, 0.2), armL=(2.6, 0.2), armR=(2.6, 0.2), mouth='frown', brow=-0.5, dk=0.15)
    person2(ctx, 380, 1505, 0.55, OFF2, t=t, face=1, look=(1, 0), armR=(1.3, 0.9), brow=0.3, dk=0.2)
    person2(ctx, 700, 1505, 0.55, OFF2, t=t, face=-1, look=(-1, 0), brow=0.3, dk=0.2)
    ctx.restore()
    dust(ctx, t, 0, 600, W, 1700, n=30, a=0.25, seed=9)


def badge(ctx, x, y, w, h, a):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(0.8 + 0.2 * a, 0.8 + 0.2 * a)
    rrect(ctx, -w / 2, -h / 2, w, h, 24); vol(ctx, col('#f4f6fa'), 6, a=a)
    ctx.rectangle(-w / 2 + 3, -h / 2 + 3, w - 6, 70); fill(ctx, col('#1f3d8a'), a)
    text(ctx, 'SECURITY AUDIT', 0, -h / 2 + 54, 44, (1, 1, 1), a=a)
    text(ctx, 'REX  &  ZOE', 0, 20, 64, col('#1b2540'), a=a)
    text(ctx, 'AUTHORIZED TESTERS', 0, 80, 34, col('#4a4f60'), a=a)
    ctx.restore()


def shot_twist(ctx, t, T):
    ctx.save(); cam(ctx, 1.2, 540, 1020, t=t)
    van_interior(ctx, lambda c, x, y, w, h, tt: replay_feed(c, x, y, w, h, tt), t=t)
    person2(ctx, 300, 1740, 0.95, REX2, t=t, face=1, look=(0.5, 0), mouth='smile', brow=-0.1, blink=BL(t, 1))
    person2(ctx, 800, 1740, 0.95, ZOE2, t=t, face=-1, look=(-0.5, 0), mouth='smile', blink=BL(t, 0.2))
    ctx.restore()
    badge(ctx, 540, 640, 640, 300, ease_out(seg(t, 0.4, 0.9)))


def shot_hand(ctx, t, T):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *col('#141a2c')); g.add_color_stop_rgb(1, *col('#05070d'))
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    z = lerp(0.95, 1.08, seg(t, 0, T))
    ctx.save(); ctx.translate(540, 1000); ctx.scale(z, z); ctx.translate(-540, -1000)
    hand_open(ctx, 540, 1180, 2.0, REX2['skin'])
    k = seg(t, 1.2, 1.9)
    ctx.save(); ctx.translate(540, 1360); ctx.scale(2.0, 2.0)
    if k < 1: _halo(ctx, 0, 0, 160, (0.4, 0.7, 1), 0.55 * (1 - k))
    ctx.move_to(-60, -20); ctx.line_to(-30, -50); ctx.line_to(30, -50); ctx.line_to(60, -20); ctx.line_to(0, 60); ctx.close_path()
    c0 = mix(col('#3f8cff'), col('#9aa3b0'), k); vol(ctx, c0, 3)
    if k < 1:
        for a_, b_ in (((-30, -50), (-15, -20)), ((30, -50), (15, -20)), ((-15, -20), (0, 60)), ((15, -20), (0, 60))):
            ctx.move_to(*a_); ctx.line_to(*b_); stroke(ctx, (0.74, 0.85, 1), 2, 1 - k)
    else:
        ctx.move_to(-60, -20); ctx.line_to(60, -20); stroke(ctx, (0.45, 0.48, 0.55), 2)
        ctx.move_to(-5, -50); ctx.line_to(8, 20); ctx.line_to(-4, 60); stroke(ctx, (0.3, 0.32, 0.38), 3)
    ctx.restore()
    ctx.restore()
    st = t - 2.1
    if st > 0:
        u = ease_out(seg(st, 0, 0.25)); ctx.save(); ctx.translate(540, 560); ctx.rotate(-0.14); ctx.scale(1.6 - 0.6 * u, 1.6 - 0.6 * u)
        text(ctx, 'FAKE', 0, 0, 220, (1, 0.2, 0.2), a=u); ctx.restore()
        ring(ctx, 540, 1300, st, 700, 18, (1, 0.4, 0.4)); flash(ctx, 0.5 * max(0, 1 - st / 0.18))


def mask_feed(ctx, x, y, w, h, t):
    ctx.rectangle(x, y, w, h); fill(ctx, col('#0a1a22'))
    ctx.rectangle(x, y + h * 0.72, w, h * 0.28); fill(ctx, col('#13303a'))
    cx, cy = x + w / 2, y + h * 0.9
    ctx.save(); ctx.translate(cx, cy)
    rrect(ctx, -50, -190, 100, 190, 26); vol(ctx, col('#15171c'), 3)
    wv = math.sin(t * 7) * 0.5
    ctx.save(); ctx.translate(-48, -170); ctx.rotate(2.4 + wv); capsule(ctx, 0, 0, 0, 90, 22, col('#15171c')); ctx.restore()
    ctx.save(); ctx.translate(48, -170); ctx.rotate(-0.6); capsule(ctx, 0, 0, 0, 70, 22, col('#15171c')); ctx.restore()
    glow(ctx, 80, -110, 120, (0.3, 0.6, 1), 0.7)
    ctx.save(); ctx.translate(80, -110); ctx.scale(0.5, 0.5)
    ctx.move_to(-60, -20); ctx.line_to(-30, -50); ctx.line_to(30, -50); ctx.line_to(60, -20); ctx.line_to(0, 60); ctx.close_path(); vol(ctx, col('#3f8cff'), 3); ctx.restore()
    ellipse(ctx, 0, -228, 42, 48); vol(ctx, col('#f4f4f4'), 3)
    for sx in (-1, 1): ellipse(ctx, sx * 16, -234, 7, 10); fill(ctx, (0, 0, 0))
    ctx.move_to(-18, -208); ctx.curve_to(-8, -194, 8, -194, 18, -208); stroke(ctx, (0, 0, 0), 4)
    ctx.restore()
    text(ctx, 'CAM 4', x + 70, y + 40, 28, (0.3, 1, 0.5))
    ctx.rectangle(x, y, w, h); stroke(ctx, (1, 0.2, 0.2), 5, 0.6 + 0.4 * math.sin(t * 8))


def shot_cam4(ctx, t, T):
    ctx.save(); cam(ctx, 1.25 + 0.1 * seg(t, 0, T), 560, 980, t=t)
    van_interior(ctx, mask_feed, t=t)
    person2(ctx, 790, 1740, 0.95, ZOE2, t=t, face=-1, look=(-0.8, -0.3), brow=-0.6, browy=0.6, eyes=1.15,
            mouth='o' if t > 2.2 else 'line', talk=voice_level() if t < 2.0 else 0.0, tremble=0.2 if t > 2.2 else 0.0, blink=BL(t))
    ctx.restore()
    glow(ctx, 540, 820, 500, (0.3, 1, 0.6), 0.12)


def shot_end(ctx, t, T):
    ctx.set_source_rgb(0.02, 0.02, 0.05); ctx.paint()
    diamond(ctx, W / 2, 760, 1.1, t) if t < 0.6 else None
    a = seg(t, 0.05, 0.3)
    text(ctx, 'THE END', W / 2, 960, 110, (0.92, 0.92, 0.95), a=a)
    text(ctx, 'new story tomorrow', W / 2, 1050, 46, (0.6, 0.6, 0.66), weight=cairo.FONT_WEIGHT_NORMAL, a=seg(t, 0.6, 1.0))


SHOTS = [
    (3.4, shot_hook), (1.6, title_card), (3.6, shot_hale), (3.6, shot_van), (3.2, shot_door), (3.4, shot_store),
    (3.0, shot_demand), (3.0, shot_laser), (3.2, shot_shutter), (3.4, shot_police), (3.6, shot_twist),
    (3.6, shot_hand), (4.0, shot_cam4), (2.6, shot_end),
]

FXCFG = {0: dict(bloom=0.6), 5: dict(bloom=0.5, warm=(0.06, 0.03, 0.0)), 7: dict(bloom=0.9), 8: dict(bloom=0.8),
         9: dict(bloom=0.85), 11: dict(bloom=0.4, thr=0.78, vig=0.7), 3: dict(tint=(0.0, 0.04, 0.08)), 12: dict(tint=(0.0, 0.04, 0.08)),
         10: dict(tint=(0.0, 0.03, 0.06))}


def sound(mx, S):
    total = sum(d for d, _ in SHOTS)
    music(mx, 0.0, S[13] - 0.2, amp=1.0)
    laserhum(mx, 0, S[3] - 0.2, 0.035); laserhum(mx, S[6], S[8] - S[6], 0.04)
    roomtone(mx, 0, total, 0.05)
    for i in range(2, 13): whoosh2(mx, S[i], 0.55, 0.16)
    whoosh2(mx, S[0] + 1.4, 0.7, 0.2); stab(mx, S[0] + 2.3, (220, 261.6, 329.6), 0.9)
    impact(mx, S[1], 0.5)
    for k in range(9): mx.put(S[3] + 0.5 + k * 0.33, _hp(mx.rng.standard_normal(int(0.03 * SR)), 3) * np.exp(-mx.tt(0.03) * 120), 0.18)
    radio(mx, S[3], 0.5, 0.08)
    steps(mx, S[4] + 0.1, 5, 0.38, 0.2); mx.creak(S[4] + 1.5, 1.4, 0.16); whoosh2(mx, S[4] + 1.5, 1.0, 0.12)
    mx.sting(S[5] + 0.2, 0.6); glass(mx, S[5] + 0.3, 0.12); riser2(mx, S[5] + 0.2, 2.8, 0.12)
    mx.heartbeat(S[6] + 0.5, 4, 100, 0.35)
    h = S[7] + 1.1
    zap2(mx, h, 0.5); impact(mx, h, 0.8); siren(mx, h, S[9] - h + 0.5, 0.12, 700, 1250, 1.3)
    sh = S[8] + 1.0
    shutter(mx, sh, 0.95); glass(mx, sh + 0.05, 0.15)
    for k in range(6): mx.put(sh + 0.2 + k * 0.4, np.sin(2 * np.pi * 150 * mx.tt(0.2)) * np.exp(-mx.tt(0.2) * 20), 0.2)
    siren(mx, S[9], S[10] - S[9] - 0.3, 0.09, 600, 1500, 0.55)
    stab(mx, S[10] + 0.4, (261.6, 329.6, 392), 0.9)
    mx.heartbeat(S[11] + 0.2, 4, 70, 0.4)
    mx.put(S[11] + 1.3, np.sin(np.cumsum(900 * np.exp(-mx.tt(0.8) * 2.5)) / SR * 2 * np.pi) * np.exp(-mx.tt(0.8) * 3), 0.2)
    impact(mx, S[11] + 2.1, 0.8)
    radio(mx, S[12] + 0.1, 0.6, 0.1); riser2(mx, S[12] + 1.4, 2.4, 0.22)
    mx.sting(S[12] + 3.4, 0.9); impact(mx, S[13], 0.7)


VO = [
    (0, 0.2, "Rex turned around, very slowly. It was only the night guard."),
    (2, 0.2, "Twenty years I've guarded this place. And you're not the first thief tonight.", 'bm_george', 0.92),
    (3, 0.2, "Rex! I replayed the loop. Look at what he's been carrying out of here.", 'af_nicole', 1.02),
    (4, 0.2, "Behind one painting, a secret room."),
    (5, 0.2, "Hundreds of real masterpieces. Every painting upstairs was a fake."),
    (6, 0.2, "Now give me the diamond, son.", 'bm_george', 0.9),
    (7, 0.2, "Rex smiled, and stepped back into a laser."),
    (8, 0.2, "Every door in the museum slammed shut. With Hale inside."),
    (9, 0.2, "Ten minutes later, the police found the missing paintings. And their thief."),
    (10, 0.2, "Rex and Zoe were never thieves. They were hired to test the museum's security."),
    (11, 0.2, "But the diamond in Rex's hand was a fake. The real one was already gone."),
    (12, 0.2, "Rex... camera four.", 'af_nicole', 1.0),
    (12, 2.4, "Someone in a white mask waved goodbye."),
]

if __name__ == '__main__':
    print('duration', render(SHOTS, sound, 'out.mp4', preview=PREVIEW, vo=VO, post=make_post(FXCFG),
                             finish=lambda mx: reverb(mx, 0.22, 1.2)))
