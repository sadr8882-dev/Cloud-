"""Story 12-12 "1%" — Part 1.
3:12 a.m., the power goes out. The camera's night vision is the only light. Battery 3%: something
in the corner. 2%: it crawls closer. 1%: right at the lens. The screen goes black... and something
breathes next to her ear.
usage: python3 ep06.py [--preview]
"""
import sys, math
from engine import *

PREVIEW = '--preview' in sys.argv
GX, GY = 700, 1600


def pov(ctx, t, battery, cx_=600, zoom=1.3, crawl_xy=None, cs=1.0, crawl=None, eyes=1.0, rec_t=20):
    ctx.save(); cam(ctx, zoom, cx_, 1150, shake=0.3, t=t)
    room(ctx)
    if crawl_xy:
        crawler(ctx, *crawl_xy, cs, t=t, crawl=crawl, eyes=eyes)
    ctx.restore()
    darkness(ctx, 0.5, [(W / 2, H / 2, 900, 0.7)], tint=(0.0, 0.05, 0.0))
    viewfinder(ctx, t, rec_t=rec_t, battery=battery)


def shot_hook(ctx, t, T):
    pov(ctx, t, 1, crawl_xy=(560, 1700), cs=2.2, eyes=0 if 1.3 < t < 1.42 else 1)


def title_card(ctx, t, T):
    room(ctx); darkness(ctx, 0.9, [(210, 200, 260, 0.6)])
    a = seg(t, 0.0, 0.3) * (1 - seg(t, T - 0.3, T))
    text(ctx, '1%', W / 2, 870, 150, (0.95, 0.2, 0.2), a=a)
    text(ctx, 'part 1', W / 2, 960, 52, (0.75, 0.75, 0.8), weight=cairo.FONT_WEIGHT_NORMAL, a=a)


def shot_power(ctx, t, T):
    off = t > 1.4 and not (1.7 < t < 1.8)
    ctx.save(); cam(ctx, 1.6, 560, 1200, t=t)
    room(ctx)
    girl(ctx, GX - 200, GY, 1.0, eyes='wide' if off else 'dot', look=(0, -0.6) if off else (0.5, 0),
         mouth='o' if off else 'line', camera='side', t=t)
    ctx.restore()
    darkness(ctx, 0.35 if not off else 0.93, [(210, 200, 280, 0.6)] if off else [(560, 900, 900, 0.6)])


def shot_raise(ctx, t, T):
    up = t > 1.0
    ctx.save(); cam(ctx, 2.0, GX - 200, 1080, t=t)
    room(ctx)
    girl(ctx, GX - 200, GY, 1.0, eyes='wide', look=(0, 0), mouth='line', camera='up' if up else 'side', t=t)
    ctx.restore()
    darkness(ctx, 0.9, [(GX - 160, 1000, 340, 0.55 if up else 0.25)])
    if up:   # faint green glow from the screen
        ctx.set_source_rgba(0.1, 0.5, 0.2, 0.08 * seg(t, 1.0, 1.6)); ctx.paint()


def shot_corner(ctx, t, T):
    pan = -320 * seg(t, 0.2, T - 1.2)
    found = t > T - 1.2
    pov(ctx, t, 3, cx_=600 + pan, crawl_xy=(250, 1240) if found else None, cs=0.8, rec_t=31)


def shot_face(ctx, t, T):
    ctx.save(); cam(ctx, 2.5 + 0.3 * seg(t, 0, T), GX - 200, 1000, t=t)
    room(ctx)
    girl(ctx, GX - 200, GY, 1.0, eyes='wide', look=(-0.8, 0), mouth='frown', camera='side', tremble=0.5,
         blink=(1.6 < t < 1.72), t=t)
    ctx.restore()
    darkness(ctx, 0.62, [(W / 2, 820, 520, 0.7)], tint=(0.0, 0.05, 0.0))


def shot_closer(ctx, t, T):
    u = seg(t, 0.2, T - 0.2)
    pov(ctx, t, 2, cx_=420, crawl_xy=(lerp(300, 460, u), lerp(1300, 1450, u)), cs=lerp(0.9, 1.15, u), crawl=t * 0.8, rec_t=36)


def shot_back(ctx, t, T):
    u = seg(t, 0.2, T - 0.2)
    x = lerp(GX - 200, GX + 120, u)
    ctx.save(); cam(ctx, 1.5, lerp(520, 740, u), 1150, t=t)
    room(ctx)
    girl(ctx, x, GY, 1.0, walk=-t * 0.6, eyes='wide', look=(-1, 0), mouth='line', camera='up', t=t)
    ctx.restore()
    darkness(ctx, 0.9, [(x, 1000, 300, 0.4)])


def shot_one(ctx, t, T):
    u = seg(t, 0.1, T - 0.3)
    pov(ctx, t, 1, cx_=560, crawl_xy=(lerp(520, 560, u), lerp(1500, 1720, u)), cs=lerp(1.4, 2.3, u), crawl=t * 0.6, rec_t=44)


def shot_black(ctx, t, T):
    if t < 0.5:
        pov(ctx, t, 0, cx_=560, crawl_xy=(560, 1720), cs=2.3, rec_t=48)
        ctx.set_source_rgba(1, 1, 1, 0.12 if int(t * 20) % 2 else 0); ctx.paint()
        return
    ctx.set_source_rgb(0, 0, 0); ctx.paint()
    if 0.5 < t < 1.4:
        text(ctx, 'NO POWER', W / 2, 980, 60, (0.9, 0.9, 0.9), a=1 - seg(t, 1.0, 1.4))
    if t > 2.6:   # two white eyes open in the black, right next to the camera
        a = seg(t, 2.6, 3.2)
        ellipse(ctx, 860, 880, 13, 9); fill(ctx, (0.95, 0.95, 0.92), a)
        ellipse(ctx, 910, 880, 13, 9); fill(ctx, (0.95, 0.95, 0.92), a)


def shot_end(ctx, t, T):
    a = seg(t, 0.15, 0.5)
    text(ctx, 'TO BE CONTINUED...', W / 2, 960, 86, (0.92, 0.92, 0.95), a=a)
    text(ctx, 'Part 2 tonight', W / 2, 1050, 46, (0.6, 0.6, 0.66), weight=cairo.FONT_WEIGHT_NORMAL, a=seg(t, 0.8, 1.2))


SHOTS = [
    (2.6, shot_hook),
    (1.6, title_card),
    (3.4, shot_power),
    (3.4, shot_raise),
    (4.4, shot_corner),
    (2.8, shot_face),
    (3.6, shot_closer),
    (3.0, shot_back),
    (2.6, shot_one),
    (4.4, shot_black),
    (3.2, shot_end),
]


def breath(mx, t0, n=3):
    for k in range(n):
        tt = mx.tt(1.1)
        env = np.sin(np.pi * np.clip(tt / 1.1, 0, 1)) ** 2
        sig = mx.rng.standard_normal(len(tt)) * env * 0.5
        sig = np.convolve(sig, np.ones(40) / 40, 'same')
        mx.put(t0 + k * 1.3, sig, 0.9)


def sound(mx, S):
    total = sum(d for d, _ in SHOTS)
    mx.drone(0, S[2] + 1.4, 0.10)
    mx.beep(S[0] + 0.05); mx.beep(S[0] + 0.6); mx.sting(S[0] + 1.3, 0.4)
    mx.flicker(S[2] + 1.2, 0.6); mx.sting(S[2] + 1.45, 0.5)
    mx.drone(S[2] + 1.4, total - S[2] - 4.6, 0.14, 48)
    mx.beep(S[3] + 1.0)
    mx.sting(S[4] + 3.3, 0.6)
    mx.heartbeat(S[5], 4, 105, 0.45)
    for k in range(5):
        mx.step(S[6] + 0.3 + k * 0.6, 0.12)
    mx.heartbeat(S[7], 5, 125, 0.45)
    for k in range(5):
        mx.beep(S[8] + k * 0.33, 0.2)
    mx.flicker(S[9] + 0.1, 0.4)
    breath(mx, S[9] + 1.6, 2)
    mx.sting(S[9] + 2.7, 0.75)


VO = [
    (0, 0.15, "When the battery dies, so does the only way to see it."),
    (2, 0.2, "At three twelve a.m., the power went out."),
    (3, 0.3, "Her camera's night vision was the only light she had."),
    (4, 0.2, "Battery: three percent. And something in the corner."),
    (5, 0.2, "It hadn't been there a second ago."),
    (6, 0.2, "Two percent. It was crawling closer."),
    (7, 0.2, "She backed away, towards the door."),
    (8, 0.1, "One percent."),
    (9, 0.6, "Then the screen went black."),
    (9, 2.5, "And something breathed, right next to her ear."),
]

if __name__ == '__main__':
    print('duration', render(SHOTS, sound, 'out.mp4', preview=PREVIEW, vo=VO))
