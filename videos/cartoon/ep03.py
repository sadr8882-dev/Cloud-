"""Part 3 (finale of the owner's story) — "Don't turn around".
On the camera's little screen it is right behind her. She runs and hides.
Without the camera the room is empty: it only exists inside the camera.
She lets the camera fall. The screen cracks... but it is still recording, and the eyes are still there.
usage: python3 ep03.py [--preview]
"""
import sys, math
from engine import *

PREVIEW = '--preview' in sys.argv
GX, GY = 430, 1560


def camcorder(ctx, x, y, s=1.0, ang=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    rrect(ctx, -60, -30, 120, 60, 12); fill(ctx, P['cam'])
    ellipse(ctx, 62, 0, 20, 24); fill(ctx, P['lens']); ellipse(ctx, 62, 0, 20, 24); stroke(ctx, INK, 4)
    rrect(ctx, -70, -42, 46, 34, 6); fill(ctx, (0.15, 0.3, 0.18))
    ctx.restore()


def title_card(ctx, t, T):
    room(ctx); darkness(ctx, 0.82, [(210, 200, 260, 0.6)])
    a = seg(t, 0.0, 0.3) * (1 - seg(t, T - 0.3, T))
    text(ctx, 'PART 3', W / 2, 860, 120, (1, 1, 1), a=a)
    text(ctx, "don't turn around", W / 2, 950, 52, (0.75, 0.75, 0.8), weight=cairo.FONT_WEIGHT_NORMAL, a=a)


def selfie_view(ctx, t, T, reach=0.0, fig=True, lean=0.0):
    """the camera turned towards her face: she sees herself... and what is behind her."""
    ctx.save(); cam(ctx, 1.8, GX + 90, 1080, shake=0.3, t=t)
    room(ctx)
    if fig:
        figure(ctx, GX + 230 - 90 * lean, GY + 14, 0.86, t=t, reach=reach)
    girl(ctx, GX, GY, 1.0, eyes='wide', look=(0, 0), mouth='frown', camera=None, tremble=0.5, t=t)
    ctx.restore()
    darkness(ctx, 0.5, [(W / 2, H / 2, 900, 0.7)], tint=(0.0, 0.05, 0.0))
    viewfinder(ctx, t, rec_t=48)


def shot_hook(ctx, t, T):
    selfie_view(ctx, t, T, reach=0.3 * seg(t, 0, T))


def shot_freeze(ctx, t, T):
    ctx.save(); cam(ctx, 2.5 + 0.3 * seg(t, 0, T), GX, 1000, t=t)
    room(ctx)
    girl(ctx, GX, GY, 1.0, eyes='wide', look=(0, 0.6), mouth='line', camera='side', tremble=0.5,
         blink=(1.5 < t < 1.62), t=t)
    ctx.restore()
    darkness(ctx, 0.72, [(W / 2, 820, 520, 0.7)])


def shot_screen(ctx, t, T):
    selfie_view(ctx, t, T, reach=0.4 + 0.6 * seg(t, 0.4, T), lean=seg(t, 0.4, T))


def shot_run(ctx, t, T):
    u = seg(t, 0.1, T - 0.1)
    x = lerp(GX + 200, 140, u)
    ctx.save(); cam(ctx, 1.45, lerp(560, 380, u), 1150, shake=0.6, t=t)
    room(ctx)
    girl(ctx, x, GY, 1.0, walk=t * 1.8, eyes='wide', look=(-1, 0), mouth='o', camera='side', t=t)
    ctx.restore()
    darkness(ctx, 0.8, [(x, 1050, 380, 0.5), (210, 200, 280, 0.5)])


def shot_hide(ctx, t, T):
    ctx.save(); cam(ctx, 1.7, 420, 1250, t=t)
    room(ctx)
    girl(ctx, 330, GY + 150, 0.9, eyes='wide', look=(0.8, 0), mouth='line', camera='side',
         blink=(2.2 < t < 2.32), tremble=0.3, t=t)
    # a box in front of her: she is crouching behind it
    rrect(ctx, 150, 1330, 370, 420, 10); fill(ctx, rgb('#8a6a4a'))
    ctx.move_to(150, 1400); ctx.line_to(520, 1400); stroke(ctx, rgb('#6b5038'), 6)
    ctx.restore()
    darkness(ctx, 0.8, [(330, 1050, 420, 0.55)])


def shot_empty(ctx, t, T):
    """camera lowered: she looks with her own eyes. Nothing. Nobody."""
    pan = 300 * seg(t, 0.2, T - 0.4)
    ctx.save(); cam(ctx, 1.25, 560 + pan * 0.4, 1100, t=t)
    room(ctx)
    girl(ctx, GX + 60, GY, 1.0, eyes='wide', look=(math.sin(t * 1.2), 0), mouth='line', camera='side', t=t)
    ctx.restore()
    darkness(ctx, 0.68, [(210, 200, 300, 0.65), (700, 1100, 650, 0.45)])


def shot_only_in_camera(ctx, t, T):
    """camera up again: there it is, in the middle of the room, closer every flicker."""
    k = min(3, int(t / (T / 3.2)))
    ctx.save(); cam(ctx, 1.35 + 0.12 * k, 640, 1100 - 40 * k, shake=0.3, t=t)
    room(ctx)
    figure(ctx, 640, 1300 + 30 * k, 0.82 + 0.07 * k, t=t)
    ctx.restore()
    darkness(ctx, 0.5, [(W / 2, H / 2, 900, 0.7)], tint=(0.0, 0.05, 0.0))
    viewfinder(ctx, t, rec_t=63)


def shot_drop(ctx, t, T):
    fall = seg(t, 0.8, 1.5)
    hit = t > 1.5
    ctx.save(); cam(ctx, 1.7, GX + 60, 1250, shake=0.9 * (1 - seg(t, 1.5, 2.1)) if hit else 0, t=t)
    room(ctx)
    girl(ctx, GX, GY, 1.0, eyes='wide', look=(0.4, 0.8), mouth='frown', camera=None, t=t)
    cx = GX + 110 + 40 * fall
    cy = lerp(GY - 380, GY - 10, fall * fall)
    camcorder(ctx, cx, cy, 1.0, ang=2.4 * fall if not hit else 2.4)
    ctx.restore()
    darkness(ctx, 0.75, [(GX + 60, 1150, 480, 0.55)])


def shot_cracked(ctx, t, T):
    """close-up of the camera's little screen on the floor: cracked, still recording."""
    rrect(ctx, 60, 520, W - 120, 880, 40); fill(ctx, P['cam'])
    sx, sy, sw, sh = 120, 600, W - 240, 720
    ctx.save(); ctx.rectangle(sx, sy, sw, sh); ctx.clip()
    ctx.save(); ctx.translate(sx, sy); ctx.scale(sw / W, sh / H)
    ctx.save(); cam(ctx, 1.6, 640, 1000, t=t)
    room(ctx)
    e = 1.0 if not (1.6 < t < 1.75) else 0.0
    figure(ctx, 640, 1350, 1.0, eyes=e, t=t)
    ctx.restore()
    viewfinder(ctx, t, rec_t=71)
    ctx.restore()
    # cracks spreading from the impact point
    ix, iy = sx + sw * 0.66, sy + sh * 0.4
    grow = seg(t, 0.0, 0.5)
    ctx.set_source_rgba(1, 1, 1, 0.8); ctx.set_line_width(4)
    for i, (a, L) in enumerate([(0.2, 520), (1.3, 380), (2.2, 600), (3.0, 450), (3.9, 560), (4.8, 330), (5.6, 480)]):
        x, y = ix, iy
        ctx.move_to(x, y)
        for j in range(1, 5):
            aa = a + 0.25 * math.sin(i * 3 + j * 1.7)
            x += math.cos(aa) * L * grow / 4; y += math.sin(aa) * L * grow / 4
            ctx.line_to(x, y)
        ctx.stroke()
    ctx.restore()
    ctx.rectangle(sx, sy, sw, sh); stroke(ctx, INK, 8)


def shot_end(ctx, t, T):
    a = seg(t, 0.15, 0.5)
    text(ctx, 'THE END', W / 2, 960, 110, (0.92, 0.92, 0.95), a=a)
    text(ctx, 'new story tomorrow', W / 2, 1050, 46, (0.6, 0.6, 0.66), weight=cairo.FONT_WEIGHT_NORMAL, a=seg(t, 0.8, 1.2))
    if 1.6 < t:   # ...or is it?
        ellipse(ctx, W / 2 - 22, 1300, 9, 6); fill(ctx, (0.95, 0.95, 0.92), seg(t, 1.6, 2.2))
        ellipse(ctx, W / 2 + 22, 1300, 9, 6); fill(ctx, (0.95, 0.95, 0.92), seg(t, 1.6, 2.2))


SHOTS = [
    (2.4, shot_hook),
    (1.6, title_card),
    (3.4, shot_freeze),
    (3.2, shot_screen),
    (3.0, shot_run),
    (3.4, shot_hide),
    (4.6, shot_empty),
    (4.0, shot_only_in_camera),
    (3.0, shot_drop),
    (4.6, shot_cracked),
    (3.2, shot_end),
]


def sound(mx, S):
    total = sum(d for d, _ in SHOTS)
    mx.drone(0, total - 2.6, 0.13)
    mx.beep(S[0] + 0.05)
    mx.sting(S[0] + 0.3, 0.5)
    mx.heartbeat(S[2], 5, 100, 0.5)
    mx.riser(S[3], 2.4, 0.25)
    mx.sting(S[3] + 2.6, 0.75)
    for k in range(6):
        mx.step(S[4] + 0.15 + k * 0.42, 0.35)
    mx.heartbeat(S[5], 6, 120, 0.45)
    mx.drone(S[6], 3, 0.06, 41)
    mx.beep(S[7] + 0.05)
    for k in range(3):
        mx.sting(S[7] + (k + 1) * 1.25, 0.35 + 0.15 * k)
    mx.knock(S[8] + 1.5, 0.9); mx.sting(S[8] + 1.5, 0.6)
    mx.flicker(S[9] + 1.55, 0.3)
    mx.beep(S[9] + 2.5)
    mx.sting(S[10] + 1.6, 0.5)


VO = [
    (0, 0.15, "Don't turn around."),
    (2, 0.2, "She didn't. She looked at the little screen instead."),
    (3, 0.2, "It was right behind her."),
    (4, 0.2, "So she ran."),
    (5, 0.3, "She hid, and held her breath."),
    (6, 0.2, "But without the camera, the room was empty."),
    (6, 2.6, "It had always been empty."),
    (7, 0.3, "It only lived inside the camera."),
    (8, 0.2, "So she let it go."),
    (9, 0.2, "The screen cracked. But it was still recording."),
    (10, 1.8, "And it was still watching."),
]

if __name__ == '__main__':
    print('duration', render(SHOTS, sound, 'out.mp4', preview=PREVIEW, vo=VO))
