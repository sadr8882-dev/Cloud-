"""Story 12-12 "1%" — Part 2 (finale). Locations: living room, hallway, street, kitchen, bedroom.
She feels her way to the fuse box; light. Out the window every house had power the whole time: someone
switched hers off from inside. In the kitchen the charging camera turns on by itself: the crawler is on
her back. Twist: she wakes up in bed... the camera on the nightstand has a 3:12 recording she never made.
usage: python3 ep07.py [--preview]
"""
import sys, math
from engine import *
from ep04 import camcorder

PREVIEW = '--preview' in sys.argv


def vf(ctx, t, battery=1, rec_t=3):
    darkness(ctx, 0.45, [(W / 2, H / 2, 900, 0.7)], tint=(0.0, 0.05, 0.0))
    viewfinder(ctx, t, rec_t=rec_t, battery=battery)


def kitchen_pov(ctx, t, on_back=True, climb=1.0):
    ctx.save(); cam(ctx, 1.5, 560, 1150, t=t)
    kitchen(ctx)
    girl(ctx, 560, 1560, 1.0, eyes='dot', look=(0, 0), mouth='line', camera=None, t=t)
    if on_back:   # clinging over her shoulders: limbs wrap around, eyes peek over her head
        crawler(ctx, 560, 1040 - 60 * climb, 0.75, t=t, eyes=1.0)
    ctx.restore()
    vf(ctx, t)


def shot_hook(ctx, t, T):
    kitchen_pov(ctx, t, climb=seg(t, 0, T))


def title_card(ctx, t, T):
    hallway(ctx); darkness(ctx, 0.88, [(540, 350, 200, 0.4)])
    a = seg(t, 0.0, 0.3) * (1 - seg(t, T - 0.3, T))
    text(ctx, '1%', W / 2, 870, 150, (0.95, 0.2, 0.2), a=a)
    text(ctx, 'part 2', W / 2, 960, 52, (0.75, 0.75, 0.8), weight=cairo.FONT_WEIGHT_NORMAL, a=a)


def shot_grope(ctx, t, T):
    u = seg(t, 0.2, T - 0.2)
    x = lerp(300, 820, u)
    ctx.save(); cam(ctx, 1.5, lerp(420, 760, u), 1150, t=t)
    room(ctx)
    girl(ctx, x, 1600, 1.0, walk=t * 0.45, eyes='wide', look=(1, 0), mouth='line', camera='side', t=t)
    ctx.restore()
    darkness(ctx, 0.95, [(x, 1000, 260, 0.35)])


def shot_fuse(ctx, t, T):
    on = t > 1.6 and not (1.8 < t < 1.9 or 2.05 < t < 2.12)
    ctx.save(); cam(ctx, 1.45, 330, 1050, t=t)
    hallway(ctx, bulb=on)
    girl(ctx, 380, 1500, 0.85, eyes='wide' if not on else 'dot', look=(-1, -0.3), mouth='line', camera='side', t=t)
    if t > 1.3:   # the lever flips up
        ctx.rectangle(205, 840, 20, 40); fill(ctx, rgb('#e84a4a'))
    ctx.restore()
    darkness(ctx, 0.25 if on else 0.92, [(540, 350, 500, 0.6)] if on else [(330, 900, 260, 0.3)])


def shot_street(ctx, t, T):
    ctx.save(); cam(ctx, 1.0 + 0.12 * seg(t, 0, T), 540, 960, t=t)
    street(ctx, own_dark=True)
    ctx.restore()
    # window frame: we are looking out of her window
    ctx.set_source_rgba(0.1, 0.1, 0.14, 1)
    ctx.rectangle(0, 0, W, 120); ctx.rectangle(0, H - 160, W, 160); ctx.rectangle(0, 0, 90, H); ctx.rectangle(W - 90, 0, 90, H)
    ctx.rectangle(W / 2 - 12, 0, 24, H); ctx.fill()


def shot_plug(ctx, t, T):
    ctx.save(); cam(ctx, 1.7, 520, 1050, t=t)
    kitchen(ctx)
    girl(ctx, 640, 1560, 1.0, eyes='dot', look=(-1, 0.4), mouth='line', camera=None, t=t)
    camcorder(ctx, 420, 890, 1.0, rec=False)
    ctx.move_to(380, 900); ctx.curve_to(330, 980, 120, 960, 60, 1060); stroke(ctx, INK, 5)   # charger cable
    ctx.restore()
    darkness(ctx, 0.2, [(520, 900, 700, 0.5)])


def shot_relief(ctx, t, T):
    ctx.save(); cam(ctx, 2.5, 640, 1000, t=t)
    kitchen(ctx)
    girl(ctx, 640, 1560, 1.0, eyes='dot', look=(0, 0), mouth='line', blink=(1.2 < t < 1.5), camera=None, t=t)
    ctx.restore()
    darkness(ctx, 0.15, [(W / 2, 800, 600, 0.5)])


def shot_cam_on(ctx, t, T):
    ctx.save(); cam(ctx, 4.0 + 0.3 * seg(t, 0, T), 420, 890, t=t)
    kitchen(ctx)
    camcorder(ctx, 420, 890, 1.0, rec=t > 1.2, t=t)
    if t > 1.2:   # the little screen glows green
        rrect(ctx, 352, 852, 40, 26, 4); fill(ctx, (0.3, 0.9, 0.4), 0.8)
    ctx.restore()
    darkness(ctx, 0.3, [(W / 2, H / 2, 700, 0.6)])


def shot_back(ctx, t, T):
    kitchen_pov(ctx, t, climb=1.0)


def lying_girl(ctx, x, y, s, t):
    ctx.save(); ctx.translate(x, y); ctx.rotate(-math.pi / 2)
    girl(ctx, 0, 0, s, blink=True, camera=None, t=t)
    ctx.restore()


def shot_wake(ctx, t, T):
    ctx.save(); cam(ctx, 1.5, 420, 1050, t=t)
    bedroom(ctx, lamp=True)
    sit = seg(t, 0.3, 1.2)
    girl(ctx, 260, 1480, 0.9, eyes='dot' if t > 0.8 else 'dot', blink=t < 0.8, look=(0.5, 0), mouth='line', camera=None, t=t)
    camcorder(ctx, 555, 975, 0.7)
    ctx.restore()
    darkness(ctx, 0.08, [])


def shot_rec(ctx, t, T):
    ctx.save(); cam(ctx, 1.5, 420, 1050, t=t)
    bedroom(ctx)
    lying_girl(ctx, 470, 935, 0.55, t)
    crawler(ctx, 420, 900, 0.55, t=t, eyes=0 if 1.4 < t < 1.5 else 1)
    ctx.restore()
    darkness(ctx, 0.35, [(W / 2, H / 2, 900, 0.7)], tint=(0.0, 0.05, 0.0))
    playback(ctx, t, clock='03:12 AM', frame=1)


def shot_stare(ctx, t, T):
    ctx.save(); cam(ctx, 2.5 + 0.3 * seg(t, 0, T), 260, 920, t=t)
    bedroom(ctx, lamp=True)
    girl(ctx, 260, 1480, 0.9, eyes='wide', look=(1, 0.4), mouth='frown', camera=None, tremble=0.5, t=t)
    ctx.restore()
    darkness(ctx, 0.1, [])


def shot_end(ctx, t, T):
    a = seg(t, 0.15, 0.5)
    text(ctx, 'THE END', W / 2, 960, 110, (0.92, 0.92, 0.95), a=a)
    text(ctx, 'new story tomorrow', W / 2, 1050, 46, (0.6, 0.6, 0.66), weight=cairo.FONT_WEIGHT_NORMAL, a=seg(t, 0.8, 1.2))
    ctx.rectangle(80, 1480, 90, 44); stroke(ctx, (0.95, 0.2, 0.2), 5, seg(t, 1.4, 1.8))
    text(ctx, '1%', 200, 1518, 40, (0.95, 0.2, 0.2), align='left', a=seg(t, 1.4, 1.8))


SHOTS = [
    (2.6, shot_hook), (1.6, title_card), (3.4, shot_grope), (3.6, shot_fuse), (4.2, shot_street),
    (3.4, shot_plug), (2.6, shot_relief), (3.0, shot_cam_on), (3.4, shot_back), (3.2, shot_wake),
    (4.4, shot_rec), (3.0, shot_stare), (3.2, shot_end),
]


def sound(mx, S):
    total = sum(d for d, _ in SHOTS)
    mx.drone(0, total - 2.6, 0.12)
    mx.beep(S[0] + 0.05); mx.sting(S[0] + 1.4, 0.5)
    for k in range(5):
        mx.step(S[2] + 0.3 + k * 0.6, 0.15)
    mx.knock(S[3] + 1.3, 0.4); mx.flicker(S[3] + 1.6, 0.6)
    mx.heartbeat(S[4] + 1.0, 4, 90, 0.35)
    mx.beep(S[7] + 1.2)
    mx.sting(S[8] + 0.4, 0.8)
    mx.beep(S[10] + 0.05); mx.riser(S[10] + 0.5, 2.0, 0.22); mx.sting(S[10] + 2.6, 0.6)
    mx.heartbeat(S[11], 4, 115, 0.45)


VO = [
    (0, 0.15, "The camera turned on by itself. And showed what was on her back."),
    (2, 0.2, "In total darkness, she felt her way to the hallway."),
    (3, 0.2, "The fuse box. She flipped the switch."),
    (4, 0.2, "Out the window, every house had light. The whole time."),
    (4, 2.5, "Someone had switched hers off. From inside."),
    (5, 0.2, "In the kitchen, she plugged the camera in to charge."),
    (6, 0.2, "Light. Finally safe."),
    (7, 0.2, "Then the screen lit up. Recording."),
    (8, 0.2, "Battery: one percent. And something was on her back."),
    (9, 0.2, "She woke up in bed. Morning. Just a dream."),
    (10, 0.2, "But the camera had a new recording. Three twelve a.m."),
    (10, 2.6, "Her, asleep. And it, sitting on her bed."),
    (11, 0.3, "Watching."),
]

if __name__ == '__main__':
    print('duration', render(SHOTS, sound, 'out.mp4', preview=PREVIEW, vo=VO))
