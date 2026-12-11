"""Story 12-11 "The Doll" — Part 2 (finale).
The doll is back on the sofa. Through the camera its eyes follow her. She tapes it in a box and puts
the box outside. Morning playback: the door opens and SHE, asleep, carries the doll back in.
Final: on the sofa the doll winks.
usage: python3 ep05.py [--preview]
"""
import sys, math
from engine import *
from ep04 import camcorder, SOFA

PREVIEW = '--preview' in sys.argv
GX, GY = 700, 1600


def carrying(ctx, x, y, t, walk=True, s=1.0):
    girl(ctx, x, y, s, walk=t * 0.7 if walk else None, blink=True, mouth='line', camera=None, t=t)
    doll(ctx, x + 70 * s, y - 300 * s, 0.55 * s)


def title_card(ctx, t, T):
    room(ctx); darkness(ctx, 0.82, [(210, 200, 260, 0.6)])
    a = seg(t, 0.0, 0.3) * (1 - seg(t, T - 0.3, T))
    text(ctx, 'THE DOLL', W / 2, 860, 120, (1, 1, 1), a=a)
    text(ctx, 'part 2', W / 2, 950, 52, (0.75, 0.75, 0.8), weight=cairo.FONT_WEIGHT_NORMAL, a=a)


def play_room(ctx, t, inner, clock, frame, zoom=1.3, cx=600, cy=1150):
    ctx.save(); cam(ctx, zoom, cx, cy, t=t)
    inner()
    ctx.restore()
    darkness(ctx, 0.5, [(W / 2, H / 2, 900, 0.7)], tint=(0.0, 0.05, 0.0))
    playback(ctx, t, clock=clock, frame=frame)


def shot_hook(ctx, t, T):
    u = seg(t, 0, T)
    def inner():
        room(ctx, door_open=0.6)
        carrying(ctx, lerp(900, 700, u), 1350, t, s=0.85)
    play_room(ctx, t, inner, '04:51 AM', 7302)


def shot_search(ctx, t, T):
    u = seg(t, 0.2, T - 0.2)
    x = lerp(250, 520, u)
    ctx.save(); cam(ctx, 1.5, lerp(380, 560, u), 1150, t=t)
    room(ctx)
    tx, ty = girl(ctx, x, GY, 1.0, walk=t * 0.8, eyes='wide', look=(1, -0.2), camera='side', torch=True, t=t)
    cone(ctx, tx, ty, -0.45 + 0.25 * math.sin(t * 1.3), 760, 0.33, a=0.24)
    ctx.restore()
    darkness(ctx, 0.86, [(x, 1050, 360, 0.45), (tx + 380, ty - 180, 380, 0.45)])


def shot_sofa(ctx, t, T):
    ctx.save(); cam(ctx, 2.2 + 0.4 * seg(t, 0, T), SOFA[0], 880, t=t)
    room(ctx)
    doll(ctx, *SOFA, 0.9, sit=True)
    ctx.restore()
    darkness(ctx, 0.6, [(W / 2, 900, 600, 0.6)])


def shot_eyes_follow(ctx, t, T):
    lk = math.sin(t * 1.6)
    ctx.save(); cam(ctx, 2.4, SOFA[0], 860, shake=0.3, t=t)
    room(ctx)
    doll(ctx, *SOFA, 0.9, sit=True, look=lk, tilt=0.12 * lk)
    ctx.restore()
    darkness(ctx, 0.5, [(W / 2, H / 2, 900, 0.7)], tint=(0.0, 0.05, 0.0))
    viewfinder(ctx, t, rec_t=5)


def taped_box(ctx, x, y, w=240, h=200):
    ctx.rectangle(x, y, w, h); fill(ctx, P['box'])
    ctx.rectangle(x, y, w, 22); fill(ctx, P['box_dark'])
    ctx.rectangle(x + w / 2 - 16, y, 32, h); fill(ctx, P['tape'], 0.9)
    ctx.rectangle(x, y + h / 2 - 16, w, 32); fill(ctx, P['tape'], 0.9)


def shot_tape(ctx, t, T):
    ctx.save(); cam(ctx, 1.7, 560, 1300, t=t)
    room(ctx)
    girl(ctx, GX, GY, 1.0, eyes='dot', look=(-1, 0.5), mouth='frown', camera='side', t=t)
    if t < 1.2:
        doll(ctx, 420, 1460, 0.8); open_box(ctx, 300, 1400, 240, 200, flaps=1 - seg(t, 0.6, 1.2))
    else:
        taped_box(ctx, 300, 1400)
    ctx.restore()
    darkness(ctx, 0.7, [(520, 1250, 480, 0.55)])


def shot_outside(ctx, t, T):
    op = 0.6 * (seg(t, 0.2, 0.8) - seg(t, 2.4, 3.0))
    bx = lerp(700, 880, seg(t, 0.8, 1.9))
    ctx.save(); cam(ctx, 1.6, 820, 1050, t=t)
    room(ctx, door_open=op)
    girl(ctx, bx - 160, 1480, 0.95, walk=t * 0.8 if t < 2.0 else None, eyes='dot', look=(1, 0),
         mouth='line', camera='side', t=t)
    if t < 2.2:
        taped_box(ctx, bx, 1010, 160, 140)
    ctx.restore()
    darkness(ctx, 0.75, [(820, 1000, 500, 0.5)])


def shot_night(ctx, t, T):
    ctx.save(); cam(ctx, 1.4, 600, 1150, t=t)
    room(ctx)
    rrect(ctx, 330, 1460, 220, 170, 8); fill(ctx, P['box'])
    camcorder(ctx, 440, 1428, 1.1, rec=True, t=t)
    ctx.restore()
    darkness(ctx, 0.8 + 0.12 * seg(t, 0, T), [(440, 1300, 260, 0.4)])
    text(ctx, '3:12 AM', W / 2, 400, 64, (0.85, 0.85, 0.9), a=seg(t, 0.3, 0.8))


def shot_playback(ctx, t, T):
    k = min(3, int(t / (T / 4)))
    def inner():
        if k == 0:
            room(ctx)
        elif k == 1:
            room(ctx, door_open=0.6)
            taped_box(ctx, 900, 1040, 140, 120)
        elif k == 2:
            room(ctx, door_open=0.6)
            carrying(ctx, 820, 1300, t, s=0.8)
        else:
            room(ctx)
            doll(ctx, *SOFA, 0.9, sit=True)
            girl(ctx, 840, 1330, 0.8, blink=True, camera=None, t=t)
    play_room(ctx, t, inner, ['03:12 AM', '04:40 AM', '04:51 AM', '04:55 AM'][k], [10, 5280, 5910, 6150][k])


def shot_reveal(ctx, t, T):
    def inner():
        room(ctx)
        girl(ctx, 840, 1330, 0.8, blink=True, camera=None, t=t)
        doll(ctx, *SOFA, 0.9, sit=True)
    play_room(ctx, t, inner, '04:55 AM', 6150, zoom=1.9 + 0.3 * seg(t, 0, T), cx=720, cy=1000)


def shot_hands(ctx, t, T):
    ctx.save(); cam(ctx, 2.4 + 0.3 * seg(t, 0, T), GX - 260, 1000, t=t)
    room(ctx)
    girl(ctx, GX - 260, GY, 1.0, eyes='wide', look=(0, 1), mouth='frown', camera=None, tremble=0.5, t=t)
    ctx.restore()
    darkness(ctx, 0.45, [(W / 2, 820, 600, 0.6)])


def shot_wink(ctx, t, T):
    ctx.save(); cam(ctx, 3.2, SOFA[0], 800, t=t)
    room(ctx)
    w_ = seg(t, 1.2, 1.4) * (1 - seg(t, 1.9, 2.1))
    doll(ctx, *SOFA, 0.9, sit=True, smile=seg(t, 0.4, 1.2), wink=w_)
    ctx.restore()
    darkness(ctx, 0.55, [(W / 2, 900, 520, 0.65)])


def shot_end(ctx, t, T):
    a = seg(t, 0.15, 0.5)
    text(ctx, 'THE END', W / 2, 960, 110, (0.92, 0.92, 0.95), a=a)
    text(ctx, 'new story tomorrow', W / 2, 1050, 46, (0.6, 0.6, 0.66), weight=cairo.FONT_WEIGHT_NORMAL, a=seg(t, 0.8, 1.2))


SHOTS = [
    (2.6, shot_hook),
    (1.6, title_card),
    (3.6, shot_search),
    (3.2, shot_sofa),
    (3.4, shot_eyes_follow),
    (3.4, shot_tape),
    (3.6, shot_outside),
    (2.4, shot_night),
    (6.4, shot_playback),
    (3.0, shot_reveal),
    (3.4, shot_hands),
    (3.0, shot_wink),
    (3.0, shot_end),
]


def sound(mx, S):
    total = sum(d for d, _ in SHOTS)
    mx.drone(0, total - 2.6, 0.12)
    mx.beep(S[0] + 0.05)
    for k in range(5):
        mx.step(S[2] + 0.3 + k * 0.62, 0.2)
    mx.heartbeat(S[3], 3, 70, 0.3)
    mx.beep(S[4] + 0.05); mx.sting(S[4] + 1.2, 0.4)
    mx.creak(S[5] + 0.6, 0.6, 0.12)
    mx.creak(S[6] + 0.2, 1.2, 0.18); mx.knock(S[6] + 2.9, 0.6)
    mx.beep(S[7] + 0.5)
    for k in range(4):
        mx.beep(S[8] + k * 1.6, 0.22)
    mx.creak(S[8] + 1.7, 1.2, 0.16)
    mx.riser(S[9] - 1.2, 1.4, 0.25); mx.sting(S[9] + 0.2, 0.7)
    mx.heartbeat(S[10], 4, 115, 0.45)
    mx.sting(S[11] + 1.25, 0.75)
    mx.heartbeat(S[12] + 0.4, 3, 70, 0.3)


VO = [
    (0, 0.15, "The doll came back every night. Tonight she found out how."),
    (2, 0.3, "She searched the whole house with a flashlight."),
    (3, 0.2, "The doll was back on the sofa. Perfectly still."),
    (4, 0.2, "But through the camera, its button eyes followed her."),
    (5, 0.3, "So she taped it inside a box."),
    (6, 0.2, "She left the box outside, and locked the door."),
    (7, 0.3, "The camera recorded all night."),
    (8, 0.2, "In the morning, she pressed play."),
    (8, 3.3, "The door opened. Someone carried the doll back inside."),
    (9, 0.2, "It was her. Asleep."),
    (10, 0.2, "She had been bringing it back herself. Every night."),
    (11, 0.2, "Or had she?"),
]

if __name__ == '__main__':
    print('duration', render(SHOTS, sound, 'out.mp4', preview=PREVIEW, vo=VO))
