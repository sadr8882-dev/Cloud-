"""Story 12-11 "The Doll" — Part 1.
In the last moving box she finds a doll she has never seen. She sits it on the sofa and leaves the
camera recording all night. In the morning, frame by frame, the doll moves closer to the camera.
She looks up: the sofa is empty. On the screen, the doll turns its head and smiles at her.
usage: python3 ep04.py [--preview]
"""
import sys, math
from engine import *

PREVIEW = '--preview' in sys.argv
GX, GY = 700, 1600
SOFA = (600, 948)


def camcorder(ctx, x, y, s=1.0, ang=0.0, rec=False, t=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    rrect(ctx, -60, -30, 120, 60, 12); fill(ctx, P['cam'])
    ellipse(ctx, 62, 0, 20, 24); fill(ctx, P['lens']); ellipse(ctx, 62, 0, 20, 24); stroke(ctx, INK, 4)
    if rec and int(t * 2) % 2 == 0:
        ellipse(ctx, -40, -14, 6, 6); fill(ctx, (0.95, 0.15, 0.15))
    ctx.restore()


FRAMES = [  # where the doll is in each playback frame (x, y, scale, sitting)
    (SOFA[0], SOFA[1], 0.9, True),
    (640, 1240, 1.0, False),
    (560, 1430, 1.3, False),
    (560, 1560, 1.75, False),
    (540, 1700, 2.6, False),
]


def pov_play(ctx, t, i, tilt=0.0, smile=0.0, sofa_doll=None):
    ctx.save(); cam(ctx, 1.3, 600, 1150, t=t)
    room(ctx)
    x, y, s, sit = FRAMES[i]
    doll(ctx, x, y, s, tilt=tilt, smile=smile, sit=sit)
    ctx.restore()
    darkness(ctx, 0.5, [(W / 2, H / 2, 900, 0.7)], tint=(0.0, 0.05, 0.0))
    playback(ctx, t, clock=['03:12 AM', '03:31 AM', '03:58 AM', '04:20 AM', '04:44 AM'][i], frame=[12, 1903, 3611, 4980, 6220][i])


def shot_hook(ctx, t, T):
    pov_play(ctx, t, 4, tilt=-0.5 * seg(t, 0.6, 1.6), smile=seg(t, 1.2, 2.2))


def title_card(ctx, t, T):
    room(ctx); darkness(ctx, 0.82, [(210, 200, 260, 0.6)])
    a = seg(t, 0.0, 0.3) * (1 - seg(t, T - 0.3, T))
    text(ctx, 'THE DOLL', W / 2, 860, 120, (1, 1, 1), a=a)
    text(ctx, 'part 1', W / 2, 950, 52, (0.75, 0.75, 0.8), weight=cairo.FONT_WEIGHT_NORMAL, a=a)


def shot_box(ctx, t, T):
    ctx.save(); cam(ctx, 1.55, 560, 1250, t=t)
    room(ctx)
    girl(ctx, GX, GY, 1.0, eyes='wide' if t > 1.6 else 'dot', look=(-1, 0.4), mouth='o' if t > 1.6 else 'line', camera='side', t=t)
    rise = seg(t, 0.8, 2.0)
    doll(ctx, 420, 1520 - 120 * rise, 0.95)
    open_box(ctx, 300, 1400, 240, 200, flaps=seg(t, 0.2, 0.8))
    ctx.restore()
    darkness(ctx, 0.72, [(210, 200, 280, 0.6), (520, 1250, 460, 0.55)])


def shot_sofa(ctx, t, T):
    ctx.save(); cam(ctx, 1.4, 560, 1150, t=t)
    room(ctx)
    doll(ctx, *SOFA, 0.9, sit=True)
    girl(ctx, 250, GY, 1.0, eyes='dot', look=(1, 0), camera=None, t=t)
    rrect(ctx, 330, 1460, 220, 170, 8); fill(ctx, P['box'])          # box as a tripod
    camcorder(ctx, 440, 1428, 1.1, rec=t > 1.5, t=t)
    ctx.restore()
    darkness(ctx, 0.74, [(210, 200, 280, 0.6), (500, 1150, 500, 0.5)])


def shot_night(ctx, t, T):
    ctx.save(); cam(ctx, 1.3, 600, 1150, t=t)
    room(ctx)
    doll(ctx, *SOFA, 0.9, sit=True)
    ctx.restore()
    darkness(ctx, 0.75 + 0.2 * seg(t, 0, T), [(210, 200, 280, 0.6)])
    text(ctx, '3:12 AM', W / 2, 400, 64, (0.85, 0.85, 0.9), a=seg(t, 0.3, 0.8))


def shot_morning(ctx, t, T):
    ctx.save(); cam(ctx, 2.3, GX - 260, 1060, t=t)
    room(ctx)
    girl(ctx, GX - 260, GY, 1.0, eyes='dot', look=(0.6, 0.8), mouth='line', camera='side', t=t)
    ctx.restore()
    darkness(ctx, 0.4, [(W / 2, 900, 700, 0.6)])


def shot_frames(ctx, t, T):
    i = min(3, int(t / (T / 4)))
    pov_play(ctx, t, i)


def shot_react(ctx, t, T):
    ctx.save(); cam(ctx, 2.5 + 0.3 * seg(t, 0, T), GX - 260, 1000, t=t)
    room(ctx)
    girl(ctx, GX - 260, GY, 1.0, eyes='wide', look=(0.6, 0.8), mouth='frown', camera='side', tremble=0.4, t=t)
    ctx.restore()
    darkness(ctx, 0.45, [(W / 2, 820, 600, 0.6)])


def shot_empty_sofa(ctx, t, T):
    ctx.save(); cam(ctx, 1.6 - 0.15 * seg(t, 0, T), 620, 1000, t=t)
    room(ctx)
    ctx.restore()
    darkness(ctx, 0.45, [(620, 950, 600, 0.5)])


def shot_cliff(ctx, t, T):
    pov_play(ctx, t, 4, tilt=0.55 * seg(t, 0.8, 1.8), smile=0.4 + 0.6 * seg(t, 1.6, 2.6))


def shot_end(ctx, t, T):
    a = seg(t, 0.15, 0.5)
    text(ctx, 'TO BE CONTINUED...', W / 2, 960, 86, (0.92, 0.92, 0.95), a=a)
    text(ctx, 'Part 2 tonight', W / 2, 1050, 46, (0.6, 0.6, 0.66), weight=cairo.FONT_WEIGHT_NORMAL, a=seg(t, 0.8, 1.2))


SHOTS = [
    (2.6, shot_hook),
    (1.6, title_card),
    (4.0, shot_box),
    (3.6, shot_sofa),
    (2.4, shot_night),
    (3.0, shot_morning),
    (6.0, shot_frames),
    (2.6, shot_react),
    (3.6, shot_empty_sofa),
    (3.6, shot_cliff),
    (3.4, shot_end),
]


def sound(mx, S):
    total = sum(d for d, _ in SHOTS)
    mx.drone(0, total - 3.0, 0.12)
    mx.beep(S[0] + 0.05)
    mx.sting(S[0] + 1.3, 0.45)
    mx.creak(S[2] + 0.2, 0.8, 0.14)
    mx.beep(S[3] + 1.5)
    mx.heartbeat(S[4], 3, 60, 0.25)
    mx.beep(S[5] + 1.0)
    for k in range(4):
        mx.beep(S[6] + k * 1.5, 0.22)
        mx.knock(S[6] + k * 1.5 + 0.02, 0.18 + 0.12 * k)
    mx.heartbeat(S[7], 4, 110, 0.45)
    mx.riser(S[8] + 1.2, 2.2, 0.25)
    mx.sting(S[9] + 0.9, 0.8)
    mx.heartbeat(S[10] + 0.4, 3, 70, 0.35)


VO = [
    (0, 0.15, "Every time she pressed play, the doll had moved."),
    (2, 0.3, "In the last moving box, she found a doll she had never seen before."),
    (3, 0.2, "She sat it on the sofa, and left the camera recording all night."),
    (4, 0.3, "Just to be sure."),
    (5, 0.2, "In the morning, she pressed play."),
    (6, 0.2, "Frame by frame, the doll was moving."),
    (6, 3.4, "Closer to the camera."),
    (7, 0.2, "Closer to her."),
    (8, 0.4, "She looked up. The sofa was empty."),
    (9, 0.3, "And on the screen, the doll turned its head."),
]

if __name__ == '__main__':
    print('duration', render(SHOTS, sound, 'out.mp4', preview=PREVIEW, vo=VO))
