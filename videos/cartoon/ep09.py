"""Story 12-12b "HEARTBEAT 4" — Part 2 (finale). Same world/cast. The scanner finds TWO heartbeats on Leo.
Mia calls them to the MED bay (new location). The x-ray: a tiny glowing alien curled in Leo's backpack.
Relief, laughter, they name it "Four". Twist: the computer recounts 5... 12... 40 — Cargo Bay C is full of
hatching eggs. THE END.
usage: python3 ep09.py [--preview]
"""
import sys, math
from engine import *
from engine import _halo

PREVIEW = '--preview' in sys.argv
AVA, LEO, MIA = CAST['ava'], CAST['leo'], CAST['mia']
G = (0.3, 1, 0.5)


def heart(ctx, cx, cy, sc, col):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(sc, sc)
    ctx.move_to(0, 40); ctx.curve_to(-90, -20, -40, -90, 0, -40); ctx.curve_to(40, -90, 90, -20, 0, 40)
    fill(ctx, col); ctx.restore()


def counter(ctx, x, y, w, h, t, n, red=False):
    text(ctx, 'LIFE SIGNS', x + w / 2, y + 90, 54, G)
    col = (1, 0.25, 0.25) if red else G
    shown = min(n, 24)
    for i in range(shown):
        cx = x + 90 + (i % 8) * 85; cy = y + 170 + (i // 8) * 80
        heart(ctx, cx, cy, 0.42 * (1 + 0.12 * max(0, math.sin(t * 7 + i))), G if i < 3 else (1, 0.25, 0.25))
    text(ctx, f'CREW: 3   HEARTBEATS: {n}', x + w / 2, y + 440, 50, col)


def shot_hook(ctx, t, T):
    ctx.save(); cam(ctx, 2.0, 640, 1020, t=t)
    cargo_bay(ctx, inside=True)
    person(ctx, 380, 1600, 1.0, style=AVA, look=(1, 0), mouth='line', t=t)
    person(ctx, 700, 1610, 0.97, style=LEO, look=(-1, 0), eyes='wide', mouth='o', tremble=0.5, t=t)
    ctx.restore()
    scanner(ctx, 250, 1330, 1.5, dots=[(0.8, -0.2), (0.8, 0.35)] if t > 1.0 else [(0.8, -0.2)], ping=t * 3, ang=0.2)
    darkness(ctx, 0.5, [(700, 1000, 450, 0.6)], tint=(0.1, 0, 0))


def title_card(ctx, t, T):
    station_corridor(ctx); darkness(ctx, 0.85, [(540, 560, 300, 0.5)])
    a = seg(t, 0.0, 0.3) * (1 - seg(t, T - 0.3, T))
    text(ctx, 'HEARTBEAT 4', W / 2, 1100, 110, (1, 1, 1), a=a)
    text(ctx, 'part 2', W / 2, 1190, 52, (0.75, 0.75, 0.8), weight=cairo.FONT_WEIGHT_NORMAL, a=a)


def shot_panic(ctx, t, T):
    ctx.save(); cam(ctx, 2.4, 620, 1030, t=t)
    cargo_bay(ctx, inside=True)
    person(ctx, 380, 1600, 1.0, style=AVA, look=(1, 0), mouth='frown', t=t)
    person(ctx, 700, 1610, 0.97, style=LEO, look=(-0.3, 0.4), eyes='wide', mouth='frown', tremble=0.6, t=t)
    ctx.restore()
    darkness(ctx, 0.45, [(620, 900, 500, 0.6)])


def shot_radio(ctx, t, T):
    u = seg(t, 0, T)
    ctx.save(); cam(ctx, 1.35, lerp(420, 640, u), 1050, t=t)
    station_corridor(ctx, alarm=0.5 + 0.4 * math.sin(t * 8))
    person(ctx, lerp(260, 600, u), 1600, 1.0, style=AVA, walk=t * 1.1, look=(1, 0), t=t)
    person(ctx, lerp(80, 400, u), 1620, 0.95, style=LEO, walk=t * 1.1 + 0.3, look=(1, 0), mouth='frown', t=t)
    ctx.restore()
    rrect(ctx, 760, 260, 260, 110, 24); fill(ctx, rgb('#1d2a24'), 0.85)
    text(ctx, 'MIA: MED BAY.', 890, 305, 34, G); text(ctx, 'NOW.', 890, 350, 34, G)


def xray(ctx, x, y, w, h, t, reveal=1.0, focus=0.0):
    a = reveal
    sk = (0.75, 0.9, 1.0)
    cx = x + 300
    ellipse(ctx, cx, y + 110, 62, 70); stroke(ctx, sk, 5, a)                 # skull (side)
    ctx.move_to(cx, y + 180); ctx.line_to(cx - 10, y + 520); stroke(ctx, sk, 7, a)   # spine
    for k in range(6):
        yy = y + 220 + k * 34
        ctx.move_to(cx - 5, yy); ctx.curve_to(cx - 90, yy + 10, cx - 95, yy + 40, cx - 60, yy + 50); stroke(ctx, sk, 4, a * 0.8)
    heart(ctx, cx - 60, y + 300, 0.5 * (1 + 0.12 * max(0, math.sin(t * 7))), (1, 0.4, 0.5))
    bx, by = cx + 70, y + 200                                                # backpack outline
    rrect(ctx, bx, by, 230, 290, 40); stroke(ctx, sk, 5, a * 0.8)
    ctx.move_to(bx, by + 40); ctx.line_to(cx + 10, by + 10); stroke(ctx, sk, 4, a * 0.6)
    if reveal > 0.5:
        k = seg(reveal, 0.5, 1.0)
        ctx.save(); ctx.translate(bx + 115, by + 175); ctx.scale(0.75, 0.75)
        _halo(ctx, 0, 0, 120, (0.4, 1, 0.85), 0.5 * k)
        ellipse(ctx, 0, 0, 70, 52); stroke(ctx, (0.6, 1, 0.9), 5, k)          # curled body
        ellipse(ctx, 40, -30, 34, 30); stroke(ctx, (0.6, 1, 0.9), 5, k)
        heart(ctx, -5, 5, 0.38 * (1 + 0.3 * max(0, math.sin(t * 12))), (1, 0.3, 0.3, ))
        ctx.restore()
    if focus > 0:
        ellipse(ctx, bx + 115, by + 175, 120, 120); stroke(ctx, (1, 0.3, 0.3), 6, focus)


def shot_medbay(ctx, t, T):
    ctx.save(); cam(ctx, 1.15, 540, 960, t=t)
    med_bay(ctx, lambda c, x, y, w, h, tt: xray(c, x, y, w, h, tt, reveal=seg(tt, 1.2, 2.6) * 0.5), t=t)
    person(ctx, 300, 1640, 0.95, style=LEO, look=(1, -0.3), mouth='frown', t=t)
    person(ctx, 800, 1650, 1.0, style=MIA, look=(-0.6, -0.3), t=t)
    ctx.restore()


def shot_xray(ctx, t, T):
    ctx.save(); cam(ctx, 1.55, 540, 600, t=t)
    med_bay(ctx, lambda c, x, y, w, h, tt: xray(c, x, y, w, h, tt, reveal=lerp(0.5, 1.0, seg(tt, 0.6, 2.6)), focus=seg(tt, 2.6, 3.0)), t=t)
    ctx.restore()


def shot_zip(ctx, t, T):
    ctx.save(); cam(ctx, 1.35, 540, 1180, t=t)
    med_bay(ctx, t=t)
    person(ctx, 280, 1640, 0.95, style=LEO, look=(0.8, 0.6), eyes='wide', mouth='line', t=t)
    person(ctx, 820, 1650, 1.0, style=MIA, look=(-0.8, 0.6), t=t)
    o = seg(t, 1.2, 2.6)
    if o > 0.4:
        alien_pup(ctx, 545, 1330 - 120 * seg(t, 2.0, T), 0.7, t=t, glow=seg(t, 1.6, 2.4), look=(0, -0.4))
    backpack(ctx, 545, 1620, 0.9, open_=o, wiggle=1 - seg(t, 1.0, 1.4), t=t)
    ctx.restore()


def shot_alien(ctx, t, T):
    ctx.set_source_rgb(*rgb('#dfe4ea')); ctx.paint()
    ctx.save(); cam(ctx, 1.0, 540, 960, t=t)
    med_bay(ctx, t=t)
    ctx.restore()
    darkness(ctx, 0.25, [(540, 1000, 500, 0.4)])
    backpack(ctx, 540, 1560, 1.8, open_=1.0)
    alien_pup(ctx, 540, 1100, 2.4, t=t, blink=(1.4 < t < 1.55) or (3.0 < t < 3.15), look=(math.sin(t * 1.5), 0), happy=seg(t, 3.3, 3.4))


def shot_laugh(ctx, t, T):
    ctx.save(); cam(ctx, 1.3, 540, 1150, t=t)
    med_bay(ctx, t=t)
    person(ctx, 250, 1640, 0.95, style=AVA, look=(0.6, 0), mouth='smile', t=t)
    person(ctx, 540, 1650, 0.97, style=LEO, look=(0, 0.4), mouth='smile', t=t)
    person(ctx, 830, 1640, 0.95, style=MIA, look=(-0.6, 0), mouth='smile', t=t)
    alien_pup(ctx, 540, 1290 + 12 * abs(math.sin(t * 4)), 0.55, t=t, happy=1.0)
    ctx.restore()
    a = seg(t, 1.8, 2.2)
    text(ctx, '"FOUR"', W / 2, 360, 120, rgb('#2a8f78'), a=a)


def shot_recount(ctx, t, T):
    steps = [(0.0, 4), (1.2, 5), (2.0, 12), (2.7, 40)]
    n = 4
    for t0, v in steps:
        if t >= t0: n = v
    al = seg(t, 1.2, 1.5) * (0.5 + 0.5 * math.sin(t * 8))
    ctx.save(); cam(ctx, 1.25, 540, 640, t=t)
    control_room(ctx, lambda c, x, y, w, h, tt: counter(c, x, y, w, h, tt, n, red=n > 4), t=t, alarm=al)
    ctx.restore()


def shot_eggs(ctx, t, T):
    u = seg(t, 0, T)
    ctx.save(); cam(ctx, lerp(1.15, 1.6, u), 540, lerp(1150, 1080, u), t=t)
    cargo_bay(ctx, inside=True)
    rows = [(120, 1330, 0.9), (330, 1300, 1.0), (560, 1340, 0.95), (790, 1300, 1.05), (980, 1330, 0.9),
            (220, 1560, 1.2), (480, 1600, 1.3), (760, 1580, 1.25), (1000, 1600, 1.1)]
    for i, (x, y, s_) in enumerate(rows):
        egg(ctx, x, y, s_, crack=seg(t, 0.8 + i * 0.25, 1.8 + i * 0.25), t=t, ph=i)
    ctx.restore()
    darkness(ctx, 0.55, [(540, 1400, 650, 0.5)], tint=(0.0, 0.05, 0.04))


def shot_end(ctx, t, T):
    a = seg(t, 0.05, 0.3)
    text(ctx, 'THE END', W / 2, 960, 110, (0.92, 0.92, 0.95), a=a)
    text(ctx, 'new story tomorrow', W / 2, 1050, 46, (0.6, 0.6, 0.66), weight=cairo.FONT_WEIGHT_NORMAL, a=seg(t, 0.6, 1.0))


SHOTS = [
    (3.0, shot_hook), (1.6, title_card), (3.0, shot_panic), (3.2, shot_radio), (3.4, shot_medbay),
    (3.4, shot_xray), (3.4, shot_zip), (3.8, shot_alien), (3.6, shot_laugh), (3.6, shot_recount),
    (4.0, shot_eggs), (3.0, shot_end),
]


def alarm(mx, t0, d):
    k = 0.0
    while k < d:
        tt = mx.tt(0.25); mx.put(t0 + k, np.sin(2 * np.pi * 880 * tt) * np.exp(-tt * 8) * 0.25); k += 0.5


def chirp(mx, t0, amp=0.22):
    tt = mx.tt(0.25); f = 900 + 1400 * tt / 0.25
    mx.put(t0, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 10) * amp)


def sound(mx, S):
    total = sum(d for d, _ in SHOTS)
    mx.drone(0, S[7], 0.10, 62)
    mx.heartbeat(S[0], 3, 110, 0.45); mx.sting(S[0] + 1.0, 0.45)
    mx.heartbeat(S[2], 3, 120, 0.4)
    alarm(mx, S[3], 3.2)
    for k in range(6): mx.beep(S[4] + 1.2 + k * 0.35, 0.15)
    mx.heartbeat(S[5] + 0.6, 4, 140, 0.4); mx.sting(S[5] + 2.6, 0.5)
    mx.creak(S[6] + 1.2, 1.2, 0.15)
    chirp(mx, S[6] + 2.4); chirp(mx, S[7] + 1.0); chirp(mx, S[7] + 3.3, 0.18)
    chirp(mx, S[8] + 0.6, 0.16); chirp(mx, S[8] + 2.0, 0.16)
    mx.drone(S[9], total - S[9] - 2.6, 0.12, 50)
    for k, tk in enumerate((1.2, 2.0, 2.7)):
        mx.beep(S[9] + tk, 0.25)
    alarm(mx, S[9] + 1.2, 2.4)
    for k in range(9): chirp(mx, S[10] + 0.8 + k * 0.25, 0.12)
    mx.riser(S[10], 3.6, 0.3); mx.sting(S[10] + 3.7, 0.85)


VO = [
    (0, 0.15, "The scanner was pointing at Leo. And it found two heartbeats."),
    (2, 0.2, "Leo swore he felt fine."),
    (3, 0.2, "Then Mia called on the radio. Bring him to the med bay. Now."),
    (4, 0.2, "Mia switched on the x-ray."),
    (5, 0.2, "One heart in his chest. And a second one... in his backpack."),
    (6, 0.2, "Leo opened the zipper. Very slowly."),
    (7, 0.2, "A tiny, scared creature. It rode up in a supply crate."),
    (8, 0.2, "They laughed for the first time in hours. They named it Four."),
    (9, 0.2, "Then the computer counted again. Five. Twelve. Forty."),
    (10, 0.2, "Cargo Bay C was full of eggs. And they were hatching."),
]

if __name__ == '__main__':
    print('duration', render(SHOTS, sound, 'out.mp4', preview=PREVIEW, vo=VO))
