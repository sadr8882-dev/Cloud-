"""Part 2 — "It's only on the camera".
She films the dark living room. On the camera screen something stands in the doorway;
without the camera, nothing. It gets closer every time she looks through the lens.
A knock. The door handle turns. Cliffhanger: it is standing right behind her.
usage: python3 ep02.py [--preview]
"""
import sys, math
from engine import *

PREVIEW = '--preview' in sys.argv
GX, GY = 430, 1560          # girl's feet in the room


def title_card(ctx, t, T):
    room(ctx); darkness(ctx, 0.82, [(210, 200, 260, 0.6)])
    a = seg(t, 0.0, 0.3) * (1 - seg(t, T - 0.3, T))
    text(ctx, 'PART 2', W / 2, 860, 120, (1, 1, 1), a=a)
    text(ctx, "it's only on the camera", W / 2, 950, 52, (0.75, 0.75, 0.8), weight=cairo.FONT_WEIGHT_NORMAL, a=a)


def pov_door(ctx, t, T, dist=0.0, eyes_on=True, pan=0.0, at_sofa=False):
    """through the camcorder: the doorway, maybe a figure."""
    ctx.save(); cam(ctx, 1.35, 700 + pan, 960, shake=0.25, t=t)
    room(ctx)
    if at_sofa:
        figure(ctx, 520, 1330, 0.95, eyes=1.0 if eyes_on else 0, t=t)
    else:
        figure(ctx, 960, 1180, 0.62 + dist, eyes=1.0 if eyes_on else 0, t=t)
    ctx.restore()
    darkness(ctx, 0.55, [(W / 2, H / 2, 900, 0.7)], tint=(0.0, 0.05, 0.0))
    viewfinder(ctx, t, rec_t=14)


def shot_hook(ctx, t, T):
    blink = 0.0 if (1.1 < t < 1.25) else 1.0
    pov_door(ctx, t, T, eyes_on=blink > 0)


def shot_girl_looks(ctx, t, T):
    ctx.save(); cam(ctx, 1.55 + 0.06 * t / T, 470, 1180, t=t)
    room(ctx)
    lowered = t > 1.2
    torch = girl(ctx, GX, GY, 1.0, eyes='wide' if lowered else 'dot', look=(1, -0.2) if lowered else (0, 0),
                 mouth='line', camera='side' if lowered else 'up', torch=True, t=t)
    ctx.restore()
    darkness(ctx, 0.78, [(210, 200, 280, 0.65), (GX, 1100, 380, 0.55), (960, 870, 200, 0.25)])


def shot_face(ctx, t, T):
    z = 2.3 + 0.35 * seg(t, 0, T)
    ctx.save(); cam(ctx, z, GX, 1000, t=t)
    room(ctx)
    girl(ctx, GX, GY, 1.0, eyes='wide', look=(math.sin(t * 1.4) * 0.8, 0), mouth='frown',
         blink=(2.0 < t < 2.12), camera='side', tremble=0.4, t=t)
    ctx.restore()
    darkness(ctx, 0.7, [(W / 2, 800, 560, 0.7)])


def shot_pov_pan(ctx, t, T):
    pan = -260 * seg(t, 0.3, T - 0.6)
    found = t > T - 1.0
    pov_door(ctx, t, T, pan=pan, eyes_on=True, at_sofa=True) if found else pov_door(ctx, t, T, pan=pan, eyes_on=False, dist=-0.62)


def shot_gasp(ctx, t, T):
    ctx.save(); cam(ctx, 1.9, 470, 1060, shake=0.5 * (1 - seg(t, 0, 0.6)), t=t)
    room(ctx)
    girl(ctx, GX, GY, 1.0, eyes='wide', look=(0.9, 0.1), mouth='o', camera='side', tremble=0.6, t=t)
    ctx.restore()
    darkness(ctx, 0.75, [(GX, 1000, 420, 0.6), (650, 1100, 300, 0.3)])


def shot_knock(ctx, t, T):
    ks = [0.5, 0.9, 1.3]
    sh = max([max(0, 1 - (t - k) / 0.25) for k in ks if t >= k] + [0])
    ctx.save(); cam(ctx, 1.5, 680, 1150, t=t)
    room(ctx, door_shake=sh)
    girl(ctx, GX, GY, 1.0, eyes='wide', look=(1, 0), mouth='line', camera='side', t=t)
    ctx.restore()
    darkness(ctx, 0.78, [(210, 200, 280, 0.6), (GX - 100, 1000, 380, 0.5), (960, 860, 260, 0.35 + 0.3 * sh)])


def shot_walk(ctx, t, T):
    u = seg(t, 0.2, T - 0.2)
    x = lerp(GX, 760, u)
    ctx.save(); cam(ctx, 1.55, lerp(520, 760, u), 1150, t=t)
    room(ctx)
    tx, ty = girl(ctx, x, GY - 20 * u, 1.0 - 0.06 * u, walk=t * 0.9, eyes='wide', look=(1, -0.2),
                  camera='side', torch=True, t=t)
    cone(ctx, tx, ty, -0.35, 700, 0.35, a=0.22)
    ctx.restore()
    darkness(ctx, 0.85, [(x - 50, 1000, 350, 0.45), (900, 800, 360, 0.4)])


def shot_handle(ctx, t, T):
    turn = seg(t, 0.6, T - 0.4)
    ctx.save(); cam(ctx, 4.2, 900, 890, t=t)
    room(ctx)
    # the handle turns by itself
    ctx.save(); ctx.translate(878, 890); ctx.rotate(0.9 * turn)
    rrect(ctx, -10, -8, 70, 16, 8); fill(ctx, rgb('#c9c3b8')); ctx.restore()
    ctx.restore()
    darkness(ctx, 0.6, [(W / 2, H / 2, 700, 0.7)])


def shot_pov_door_open(ctx, t, T):
    op = seg(t, 0.3, T - 0.2) * 0.6
    ctx.save(); cam(ctx, 1.6, 930, 880, shake=0.35, t=t)
    room(ctx, door_open=op)
    figure(ctx, 990, 1185, 0.7, alpha=0.0, t=t)       # nothing in the gap...
    ctx.restore()
    darkness(ctx, 0.55, [(W / 2, H / 2, 900, 0.7)], tint=(0.0, 0.05, 0.0))
    viewfinder(ctx, t, rec_t=31)


def shot_behind(ctx, t, T):
    fl = 1.0
    if 0.9 < t < 1.0 or 1.2 < t < 1.28 or 1.5 < t < 1.62: fl = 0.0
    ctx.save(); cam(ctx, 1.45, 680, 1160, t=t)
    room(ctx, door_open=0.6)
    figure(ctx, 560, 1480, 1.05, eyes=1.0 * fl, t=t, reach=seg(t, 1.6, T))
    girl(ctx, 760, 1540, 0.94, camera=None, back=True, t=t)
    ctx.restore()
    darkness(ctx, 0.9 if fl else 0.97, [(900, 820, 300, 0.45 * fl), (760, 1050, 260, 0.35 * fl)])


def shot_end(ctx, t, T):
    a = seg(t, 0.15, 0.5)
    text(ctx, 'TO BE CONTINUED...', W / 2, 960, 86, (0.92, 0.92, 0.95), a=a)
    text(ctx, 'Part 3 tomorrow', W / 2, 1050, 46, (0.6, 0.6, 0.66), weight=cairo.FONT_WEIGHT_NORMAL, a=seg(t, 0.8, 1.2))


SHOTS = [
    (2.4, shot_hook),
    (1.6, title_card),
    (4.0, shot_girl_looks),
    (4.4, shot_face),
    (5.0, shot_pov_pan),
    (3.0, shot_gasp),
    (3.2, shot_knock),
    (5.0, shot_walk),
    (3.2, shot_handle),
    (3.6, shot_pov_door_open),
    (3.6, shot_behind),
    (3.5, shot_end),
]


def sound(mx, S):
    total = sum(d for d, _ in SHOTS)
    mx.drone(0, total - 3.2, 0.13)
    mx.beep(S[0] + 0.05)
    mx.sting(S[0] + 1.1, 0.35)
    mx.heartbeat(S[3], 6, 84, 0.45)
    mx.sting(S[4] + 4.0, 0.6)
    mx.heartbeat(S[5], 4, 110, 0.5)
    for k in (0.5, 0.9, 1.3):
        mx.knock(S[6] + k)
    for k in range(7):
        mx.step(S[7] + 0.35 + k * 0.62)
    mx.creak(S[8] + 0.6, 2.0, 0.22)
    mx.beep(S[9] + 0.05)
    mx.creak(S[9] + 0.3, 2.6, 0.16)
    mx.riser(S[10] - 0.2, 1.9, 0.3)
    mx.flicker(S[10] + 0.9, 0.75)
    mx.sting(S[10] + 1.65, 0.8)
    mx.heartbeat(S[11] + 0.4, 3, 70, 0.35)


VO = [
    (0, 0.15, "The camera saw it first."),
    (2, 0.3, "She had only lived here for three days."),
    (3, 0.2, "Every night at three a.m., she filmed the living room. Just in case."),
    (4, 0.2, "Tonight the doorway was empty."),
    (4, 2.6, "Until she looked through the lens again."),
    (5, 0.4, "Without the camera, there was nothing there."),
    (6, 1.6, "Then someone knocked. From the other side of a door she had locked herself."),
    (7, 0.3, "She told herself it was just the wind."),
    (8, 0.3, "The wind doesn't turn door handles."),
    (9, 0.3, "The door opened. The hallway was empty."),
    (10, 0.2, "Because it wasn't in the hallway anymore."),
]

if __name__ == '__main__':
    print('duration', render(SHOTS, sound, 'out.mp4', preview=PREVIEW, vo=VO))
