"""Story 12-13 "THE BLUE MOON" — Part 1. Genre: heist thriller. NEW world: city museum at night; NEW cast:
Rex (old safecracker) and Zoe (hacker in the van). Zoe loops the cameras for 60 seconds; Rex crosses the
laser floor and lifts the glass. Then Zoe: "someone else is in the building" — a flashlight behind Rex.
(cut at the peak)
usage: python3 ep10.py [--preview]
"""
import sys, math
from engine import *
from engine import _halo

PREVIEW = '--preview' in sys.argv
REX, ZOE = CAST['rex'], CAST['zoe']
G = (0.3, 1, 0.5)


def feeds(ctx, x, y, w, h, t, loop=0.0, intruder=0.0):
    cw, ch = w / 2, h / 2
    for i in range(4):
        fx, fy = x + (i % 2) * cw, y + (i // 2) * ch
        ctx.rectangle(fx + 6, fy + 6, cw - 12, ch - 12); fill(ctx, rgb('#14232c'))
        ctx.rectangle(fx + 20, fy + ch - 60, cw - 40, 30); fill(ctx, rgb('#2a3c46'))      # floor line
        ctx.rectangle(fx + cw / 2 - 18, fy + 50, 36, 70); fill(ctx, rgb('#33505e'))      # pedestal / door
        text(ctx, f'CAM {i + 1}', fx + 60, fy + 34, 22, G, align='left')
        if i == 3 and intruder > 0:
            figure(ctx, fx + cw * 0.7, fy + ch - 40, 0.15, alpha=intruder, eyes=0)
            ctx.rectangle(fx + 6, fy + 6, cw - 12, ch - 12); stroke(ctx, (1, 0.2, 0.2), 6, intruder)
    if loop > 0:
        rrect(ctx, x + w / 2 - 150, y + h / 2 - 34, 300, 68, 14); fill(ctx, (0, 0, 0), 0.8 * loop)
        text(ctx, 'LOOP: ON', x + w / 2, y + h / 2 + 16, 40, G, a=loop)


def shot_hook(ctx, t, T):
    ctx.save(); cam(ctx, 1.5, 540, 1000, t=t)
    museum_hall(ctx, lasers=1.0, t=t)
    pedestal(ctx, 540, 1400, t=t)
    ctx.restore()
    darkness(ctx, 0.35, [(540, 700, 420, 0.7)])


def title_card(ctx, t, T):
    museum_facade(ctx, t)
    ctx.set_source_rgba(0, 0, 0, 0.6); ctx.paint()
    a = seg(t, 0.0, 0.3) * (1 - seg(t, T - 0.3, T))
    text(ctx, 'THE BLUE MOON', W / 2, 1450, 104, (1, 1, 1), a=a)
    text(ctx, 'part 1', W / 2, 1540, 52, (0.75, 0.75, 0.8), weight=cairo.FONT_WEIGHT_NORMAL, a=a)


def shot_facade(ctx, t, T):
    ctx.save(); cam(ctx, lerp(1.0, 1.15, seg(t, 0, T)), 540, 800, t=t)
    museum_facade(ctx, t)
    ctx.restore()


def shot_van(ctx, t, T):
    ctx.save(); cam(ctx, 1.15, 540, 1050, t=t)
    van_interior(ctx, lambda c, x, y, w, h, tt: feeds(c, x, y, w, h, tt), t=t)
    person(ctx, 540, 1700, 0.9, style=ZOE, look=(0, -0.6), back=True, t=t)
    ctx.restore()
    darkness(ctx, 0.25, [(540, 820, 500, 0.6)])


def shot_laptop(ctx, t, T):
    ctx.save(); cam(ctx, 1.75, 540, 820, t=t)
    van_interior(ctx, lambda c, x, y, w, h, tt: feeds(c, x, y, w, h, tt, loop=seg(tt, 1.0, 1.4)), t=t)
    ctx.restore()
    if t > 1.4: countdown(ctx, 60)


def shot_enter(ctx, t, T):
    u = seg(t, 0, T)
    ctx.save(); cam(ctx, 1.25, 540, 1100, t=t)
    museum_hall(ctx, lasers=1.0, t=t)
    pedestal(ctx, 860, 1380, t=t, s=0.8)
    person(ctx, lerp(200, 420, u), 1640, 0.95, style=REX, walk=t * 0.6, look=(1, 0), t=t)
    ctx.restore()
    darkness(ctx, 0.3, [(300, 1200, 500, 0.5)])
    countdown(ctx, lerp(55, 47, u))


def shot_lasers(ctx, t, T):
    ph = t * 1.4
    ctx.save(); cam(ctx, 1.7, 540, 1250, t=t)
    museum_hall(ctx, lasers=1.0, t=t)
    hop = abs(math.sin(ph * math.pi))
    person(ctx, lerp(320, 700, seg(t, 0, T)), 1640 - 40 * hop, 0.95, style=REX, walk=None, look=(0.2, 0.6), eyes='wide', mouth='line', t=t)
    ctx.restore()
    darkness(ctx, 0.25, [(540, 1300, 500, 0.5)])
    countdown(ctx, lerp(44, 31, seg(t, 0, T)))


def shot_case(ctx, t, T):
    ctx.save(); cam(ctx, 1.4, 600, 1050, t=t)
    museum_hall(ctx, lasers=0.6, t=t)
    pedestal(ctx, 680, 1400, glass_lift=seg(t, 1.0, 3.0), t=t)
    person(ctx, 360, 1660, 1.0, style=REX, look=(1, -0.4), t=t)
    ctx.restore()
    darkness(ctx, 0.3, [(680, 800, 500, 0.7)])
    countdown(ctx, lerp(28, 18, seg(t, 0, T)))


def shot_gem(ctx, t, T):
    ctx.set_source_rgb(*rgb('#1a0f16')); ctx.paint()
    _halo(ctx, 540, 900, 600, (0.25, 0.45, 0.9), 0.35)
    diamond(ctx, 540, 900, 3.4, t)
    u = seg(t, 0.4, 2.4)                                    # gloved hand reaching in from the left
    hx = lerp(-200, 330, u)
    ctx.save(); ctx.translate(hx, 980)
    rrect(ctx, -600, -55, 600, 110, 50); fill(ctx, rgb('#22242a'))
    ellipse(ctx, 40, 0, 90, 70); fill(ctx, rgb('#111114'))
    for k in range(4):
        rrect(ctx, 60, -60 + k * 34, 110, 30, 14); fill(ctx, rgb('#111114'))
    ctx.restore()
    countdown(ctx, lerp(15, 10, seg(t, 0, T)))


def shot_zoe(ctx, t, T):
    ctx.save(); cam(ctx, 1.35, 540, 900, t=t)
    van_interior(ctx, lambda c, x, y, w, h, tt: feeds(c, x, y, w, h, tt, loop=1.0 - seg(tt, 0.6, 0.9), intruder=seg(tt, 0.8, 1.4)), t=t)
    person(ctx, 760, 1560, 0.95, style=ZOE, look=(-0.8, 0), eyes='wide', mouth='o' if t > 1.4 else 'line', tremble=0.3 * seg(t, 1.4, 2), t=t)
    ctx.restore()
    darkness(ctx, 0.3, [(600, 820, 500, 0.6)], tint=(0.1, 0, 0))
    countdown(ctx, lerp(9, 6, seg(t, 0, T)))


def shot_cliff(ctx, t, T):
    u = seg(t, 0.2, T - 0.3)
    ctx.save(); cam(ctx, lerp(1.3, 1.6, u), lerp(520, 470, u), lerp(1080, 1060, u), t=t)
    museum_hall(ctx, lasers=0.6, t=t)
    pedestal(ctx, 760, 1400, glass_lift=1.0, gem=False, t=t)
    darkness(ctx, 0.45, [(560, 1100, 380, 0.6), (250, 1000, 300, 0.45)])
    figure(ctx, 250, 1720, 0.95, alpha=1.0, eyes=1.0, t=t, reach=seg(t, 1.6, 2.6))
    cone(ctx, 320, 1180, -0.15, 700, 0.22, a=0.4 * seg(t, 0.4, 0.8))
    person(ctx, 560, 1680, 1.0, style=REX, look=(-seg(t, 1.6, 2.0), 0), eyes='wide', mouth='line', t=t)
    diamond(ctx, 660, 1260, 0.45, t)
    ctx.restore()
    countdown(ctx, lerp(4, 1, u))


def shot_end(ctx, t, T):
    a = seg(t, 0.05, 0.3)
    text(ctx, 'TO BE CONTINUED...', W / 2, 960, 86, (0.92, 0.92, 0.95), a=a)
    text(ctx, 'Part 2 tonight', W / 2, 1050, 46, (0.6, 0.6, 0.66), weight=cairo.FONT_WEIGHT_NORMAL, a=seg(t, 0.6, 1.0))


SHOTS = [
    (2.6, shot_hook), (1.6, title_card), (3.2, shot_facade), (3.4, shot_van), (3.4, shot_laptop),
    (3.2, shot_enter), (3.4, shot_lasers), (3.4, shot_case), (3.0, shot_gem), (3.6, shot_zoe),
    (3.2, shot_cliff), (3.0, shot_end),
]


def tick(mx, t0, d, amp=0.12):
    k = 0.0
    while k < d:
        tt = mx.tt(0.04); mx.put(t0 + k, np.sin(2 * np.pi * 2200 * tt) * np.exp(-tt * 120) * amp); k += 0.5


def zap(mx, t0, amp=0.15):
    tt = mx.tt(0.5); mx.put(t0, np.sin(2 * np.pi * (300 + 40 * np.sin(2 * np.pi * 30 * tt)) * tt) * np.exp(-tt * 4) * amp)


def sound(mx, S):
    total = sum(d for d, _ in SHOTS)
    mx.drone(0, total - 3.0, 0.10, 55)
    zap(mx, S[0] + 0.2); mx.sting(S[0] + 0.1, 0.35)
    for k in range(4): mx.beep(S[4] + 0.3 + k * 0.2, 0.12)
    mx.sting(S[4] + 1.0, 0.3)
    tick(mx, S[4] + 1.4, total - S[4] - 1.4 - 3.0)
    zap(mx, S[6]); zap(mx, S[6] + 1.6)
    mx.heartbeat(S[6], 4, 100, 0.35)
    mx.creak(S[7] + 1.0, 2.0, 0.12)
    mx.heartbeat(S[8], 4, 120, 0.4)
    mx.beep(S[9] + 0.8, 0.25); mx.beep(S[9] + 1.0, 0.25)
    mx.riser(S[10] - 0.6, 3.6, 0.3); mx.sting(S[10] + 1.6, 0.85)


VO = [
    (0, 0.15, "Forty million dollars. Sixty seconds. One way in."),
    (2, 0.2, "The city museum. Midnight. And the Blue Moon diamond."),
    (3, 0.2, "Zoe can loop every camera in the building."),
    (4, 0.2, "But only for sixty seconds. The clock starts now."),
    (5, 0.2, "Rex has stolen from banks, trains, and a king."),
    (6, 0.2, "One laser touch, and every door locks."),
    (7, 0.2, "Twenty seconds left. He lifts the glass."),
    (8, 0.2, "The Blue Moon. Ten seconds to spare."),
    (9, 0.2, "Then Zoe's voice cracked in his ear. Rex. Someone else is in the building."),
    (10, 0.2, "They're standing right behind you."),
]

if __name__ == '__main__':
    print('duration', render(SHOTS, sound, 'out.mp4', preview=PREVIEW, vo=VO))
