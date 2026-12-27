"""Story 12-14 "FLOOR 13" — Part 2 (finale), engine v2. Dani vs the thing that only moves when she blinks.
Locations: elevator, floor 13 office, lobby (morning). Voices: narrator am_liam, Dani af_bella, cleaner bf_emma.
usage: python3 ep13.py [--preview]
"""
import sys, math
from engine import *
from fx2 import *
from fx2 import _hp, _lp, CLEANER2

PREVIEW = '--preview' in sys.argv
DANI = dict(DEFAULT2, hair='#5a2b1c', hairstyle='long', top='#e8793a', top2='#fff1e0', pants='#2b3144', shoe='#f2f2f2',
            iris='#3a5a3a', skin='#e9bf9b')
BL = lambda t, ph=0.0: ((t + ph) % 3.1) > 2.98


def blink_flash(ctx, t, times, w=0.12):
    for tb in times:
        if tb <= t < tb + w:
            ctx.set_source_rgba(0, 0, 0, 1); ctx.paint(); return True
    return False


def thing_x(t, times, xs):
    """x of the thing: steps closer at each blink."""
    i = sum(1 for tb in times if t >= tb + 0.06)
    return xs[min(i, len(xs) - 1)]


def shot_hook(ctx, t, T):
    ctx.save(); cam(ctx, 1.0 + 0.04 * seg(t, 0, T), 540, 1150, t=t, shake=0.1 * seg(t, 0.4, 1.0))
    elevator_back(ctx, t, light=0.25, red=0.8)
    drop = seg(t, 0.2, 0.55)
    figure(ctx, 840, lerp(-600, 1640, drop ** 2), 1.0, alpha=1.0, eyes=1.0, t=t)
    person2(ctx, 280, 1640, 1.0, DANI, t=t, face=1, look=(0, -0.9) if t < 0.6 else (1, 0), brow=-0.8, browy=0.7, eyes=1.2,
            mouth='o', tremble=0.3, blink=(1.7 < t < 1.82 or 2.7 < t < 2.82))
    ctx.restore()
    if 1.7 < t < 1.82 or 2.7 < t < 2.82: ctx.set_source_rgba(0, 0, 0, 1); ctx.paint()
    if 0.55 < t < 0.8: ring(ctx, 840, 1640, t - 0.55, r=420, w=16, c=(1, 0.3, 0.3))
    tag(ctx, 'IT ONLY MOVES WHEN YOU BLINK', 540, 190, a=seg(t, 2.2, 2.6), size=34)


def title_card(ctx, t, T):
    elevator_back(ctx, t, light=0.2, red=0.5)
    ctx.set_source_rgba(0, 0, 0, 0.62); ctx.paint()
    a = seg(t, 0.0, 0.3) * (1 - seg(t, T - 0.3, T))
    text(ctx, 'FLOOR 13', W / 2, 1000, 150, (1, 0.3, 0.25), a=a)
    text(ctx, 'part 2', W / 2, 1090, 52, (0.82, 0.82, 0.88), weight=cairo.FONT_WEIGHT_NORMAL, a=a)


def shot_office(ctx, t, T):
    ctx.save(); cam(ctx, lerp(1.0, 1.12, seg(t, 0, T)), 540, 1000, t=t, shake=0.05)
    office13(ctx, t)
    person2(ctx, 210, 1700, 0.7, DANI, t=t, face=1, look=(1, -0.1), brow=-0.5, browy=0.4, eyes=1.1, mouth='o', blink=BL(t, 0.7))
    ctx.restore()
    darkness(ctx, 0.1, [(540, 900, 800, 0.5)])
    tag(ctx, 'DOZENS OF PEOPLE. ALL FROZEN.', 540, 190, a=seg(t, 1.2, 1.6), size=32)


def shot_phone(ctx, t, T):
    ctx.set_source_rgb(0.02, 0.03, 0.06); ctx.paint()
    lines = []
    if t > 0.7: lines.append("keep looking at it")
    if t > 1.9: lines.append("until sunrise")
    phone(ctx, 540, 900, 1.45 * (0.96 + 0.04 * seg(t, 0, 1.0)), t, lines, buzz=1.0 if (0.6 < t < 1.0 or 1.8 < t < 2.2) else 0.0)
    darkness(ctx, 0.2)


def shot_standoff(ctx, t, T):
    times = [0.9, 1.7, 2.5, 3.3]; xs = [930, 810, 690, 570, 450]
    ctx.save(); cam(ctx, 1.0 + 0.05 * seg(t, 0, T), 560, 1150, t=t, shake=0.1 + 0.25 * seg(t, 3.0, T))
    elevator_back(ctx, t, light=0.3, red=0.75)
    fx = thing_x(t, times, xs)
    figure(ctx, fx, 1640, 1.0, t=t, reach=seg(t, 3.4, T) * 0.9)
    person2(ctx, 230, 1640, 1.0, DANI, t=t, face=1, look=(1, 0), brow=-0.9, browy=0.8, eyes=1.35, mouth='line',
            talk=voice_level(), tremble=0.45, blink=False)
    ctx.restore()
    blink_flash(ctx, t, times)
    darkness(ctx, 0.2, [(300, 1100, 600, 0.6)])


def shot_stare(ctx, t, T):
    ctx.set_source_rgb(0.02, 0.02, 0.05); ctx.paint()
    seq = [(0.0, '13')] + [(0.5 + k * 0.27, str(12 - k)) for k in range(12)]
    cur = seq[0][1]
    for t0, lab in seq:
        if t >= t0: cur = lab
    rrect(ctx, 250, 260, 580, 320, 28); ctx.set_source_rgb(*col('#160a06')); ctx.fill_preserve(); ctx.set_source_rgb(0, 0, 0); ctx.set_line_width(7); ctx.stroke()
    digits(ctx, cur, 540, 500, 250, mix((1, 0.55, 0.12), (1, 0.12, 0.1), 0.6))
    # a huge unblinking eye
    cx, cy = 540, 1100
    ctx.save(); cam_ = 1.0 + 0.1 * seg(t, 0, T); ctx.translate(cx, cy); ctx.scale(cam_, cam_)
    ctx.move_to(-420, 0); ctx.curve_to(-250, -250, 250, -250, 420, 0); ctx.curve_to(250, 250, -250, 250, -420, 0); ctx.close_path()
    ctx.set_source_rgb(*col('#f3e8e2')); ctx.fill_preserve(); ctx.set_source_rgb(0.05, 0.03, 0.04); ctx.set_line_width(12); ctx.stroke()
    ctx.save(); ctx.move_to(-420, 0); ctx.curve_to(-250, -250, 250, -250, 420, 0); ctx.curve_to(250, 250, -250, 250, -420, 0); ctx.close_path(); ctx.clip()
    rg = np.random.default_rng(2)
    for k in range(9):                                           # red veins
        a_ = math.pi + (rg.random() - 0.5) * 2.4 if k % 2 else (rg.random() - 0.5) * 2.4
        ctx.move_to(math.cos(a_) * 430, math.sin(a_) * 130); ctx.curve_to(math.cos(a_) * 300, math.sin(a_) * 100 + 20, math.cos(a_) * 220, math.sin(a_) * 60, math.cos(a_) * 140, math.sin(a_) * 20)
        ctx.set_source_rgba(0.85, 0.15, 0.15, 0.5); ctx.set_line_width(4); ctx.stroke()
    ix = math.sin(t * 5) * 5
    ellipse(ctx, ix, 0, 140, 140); ctx.set_source_rgb(*col('#3a6a4a')); ctx.fill()
    ellipse(ctx, ix, 0, 72, 72); ctx.set_source_rgb(0.02, 0.02, 0.03); ctx.fill()
    ellipse(ctx, ix - 40, -44, 26, 26); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.fill()
    ctx.restore()
    ctx.restore()
    tr = seg(t, 1.2, T)
    ellipse(ctx, 300, 1300 + tr * 260, 14, 22); ctx.set_source_rgba(0.6, 0.85, 1, 0.9 * (1 - tr * 0.4)); ctx.fill()
    label(ctx, "SHE DOESN'T BLINK", 540, 1520, 40, bg=WHITE, a=seg(t, 0.4, 0.8)) if False else None
    tag(ctx, '13 FLOORS. NO BLINK.', 540, 190, a=seg(t, 0.3, 0.7), size=34)


def shot_lobby(ctx, t, T):
    ctx.save(); cam(ctx, 1.0 + 0.03 * seg(t, 0, T), 540, 1000, t=t)
    lobby(ctx, t, doors_open=seg(t, 0.2, 0.8))
    u = seg(t, 0.6, 2.0)
    person2(ctx, lerp(280, 440, u), 1640, 1.0, DANI, t=t, face=1, walk=t * 0.8 if u < 1 else None, look=(0.6, 0), brow=-0.4, browy=0.3, mouth='o' if u >= 1 else 'line', blink=BL(t, 1.2), tremble=0.12 if u >= 1 else 0.0)
    person2(ctx, 800, 1640, 0.97, CLEANER2, t=t, face=-1, look=(-1, 0), brow=0.2, mouth='smile' if t > 3.6 else 'line', talk=voice_level() if t > 2.6 else 0.0, blink=BL(t, 0.3))
    ctx.move_to(930, 1640); ctx.line_to(1000, 1180); stroke(ctx, rgb('#7b5a3a'), 12)          # mop
    ctx.move_to(990, 1180); ctx.curve_to(1020, 1130, 1060, 1150, 1050, 1190); ctx.close_path(); ctx.set_source_rgb(0.85, 0.85, 0.8); ctx.fill()
    ctx.restore()


def shot_twist(ctx, t, T):
    ctx.save(); cam(ctx, lerp(1.0, 1.25, seg(t, 0.6, T)), 560, 1150, t=t)
    lobby(ctx, t, doors_open=1.0)
    figure(ctx, 270, 1330, 0.85, alpha=seg(t, 2.2, 3.0), eyes=1.0, t=t) if False else None
    person2(ctx, 600, 1700, 1.0, DANI, t=t, face=1, look=(0, 0.5), brow=-0.5, browy=0.4, mouth='line', blink=BL(t, 0.2), tremble=0.15)
    ctx.restore()
    phone(ctx, 880, 1200, 0.55, t, ["NEW ORDER", "Floor 13"], buzz=1.0 if 0.3 < t < 0.8 else 0.0, a=seg(t, 0.2, 0.5))
    # two white eyes appear in the dark elevator behind her
    ea = seg(t, 2.4, 2.9)
    if ea > 0:
        for sx in (-1, 1): ellipse(ctx, 270 + sx * 34, 760, 12 * ea, 9 * ea); ctx.set_source_rgba(0.95, 0.97, 1, ea); ctx.fill()
        glow(ctx, 270, 760, 200, (1, 1, 1), 0.25 * ea)


def shot_end(ctx, t, T):
    ctx.set_source_rgb(0.02, 0.02, 0.05); ctx.paint()
    a = seg(t, 0.05, 0.3)
    text(ctx, 'THE END', W / 2, 960, 110, (0.92, 0.92, 0.95), a=a)
    text(ctx, 'new story tomorrow', W / 2, 1050, 46, (0.6, 0.6, 0.66), weight=cairo.FONT_WEIGHT_NORMAL, a=seg(t, 0.6, 1.0))


SHOTS = [
    (3.6, shot_hook), (1.6, title_card), (4.2, shot_office), (3.6, shot_phone), (4.6, shot_standoff), (4.0, shot_stare),
    (4.8, shot_lobby), (4.4, shot_twist), (2.4, shot_end),
]

FXCFG = {0: dict(bloom=0.7, vig=0.8), 2: dict(bloom=0.6, vig=0.8, tint=(0.0, 0.02, 0.05)), 3: dict(bloom=0.8, tint=(0.0, 0.03, 0.08)),
         4: dict(bloom=0.7, vig=0.8), 5: dict(bloom=0.6, vig=0.8), 6: dict(bloom=0.5, warm=(0.06, 0.04, 0.0)), 7: dict(bloom=0.5, vig=0.7)}


def sound(mx, S):
    total = sum(d for d, _ in SHOTS)
    music(mx, 0.0, S[8] - 0.2, bpm=100, amp=0.8)
    roomtone(mx, 0, total, 0.05); elevator_hum(mx, 0, S[5] - 0.2, 0.06)
    for i in range(2, 8): whoosh2(mx, S[i], 0.5, 0.15)
    impact(mx, S[0] + 0.5, 0.9); mx.heartbeat(S[0] + 0.8, 5, 100, 0.35)
    for tb in (1.7, 2.7): impact(mx, S[0] + tb, 0.4)
    impact(mx, S[1], 0.5)
    ding(mx, S[2] + 0.2, 0.25); riser2(mx, S[2] + 0.6, 2.8, 0.15); mx.sting(S[2] + 3.4, 0.5)
    buzz(mx, S[3] + 0.6, 0.18); buzz(mx, S[3] + 1.8, 0.18)
    mx.heartbeat(S[4] + 0.3, 8, 120, 0.4)
    for tb in (0.9, 1.7, 2.5, 3.3): impact(mx, S[4] + tb, 0.55); mx.creak(S[4] + tb, 0.5, 0.12)
    riser2(mx, S[4] + 2.5, 2.0, 0.25); stab(mx, S[4] + 4.3, (185, 220, 277.2), 0.9)
    for k in range(12): mx.put(S[5] + 0.5 + k * 0.27, np.sin(2 * np.pi * 1200 * mx.tt(0.05)) * np.exp(-mx.tt(0.05) * 60), 0.1)
    mx.heartbeat(S[5] + 0.2, 8, 110, 0.35); riser2(mx, S[5] + 0.4, 3.4, 0.22)
    ding(mx, S[6] + 0.2, 0.3); steps(mx, S[6] + 1.2, 3, 0.4, 0.14); mx.sting(S[6] + 0.3, 0.3)
    buzz(mx, S[7] + 0.3, 0.2); mx.put(S[7] + 0.3, np.sin(2 * np.pi * 1760 * mx.tt(0.15)) * np.exp(-mx.tt(0.15) * 18), 0.2)
    stab(mx, S[7] + 2.4, (185, 220, 277.2), 1.0); impact(mx, S[7] + 2.4, 0.8)
    impact(mx, S[8], 0.7)


VO = [
    (0, 0.4, "It dropped from the hatch. And Dani saw the rule. It only moved when she blinked."),
    (2, 0.2, "The doors opened on floor thirteen. Dozens of people, frozen in place. Every one of them had blinked."),
    (3, 0.2, "Her phone buzzed. One last message."),
    (4, 0.3, "Don't blink. Don't blink. Don't blink.", 'af_bella', 0.95),
    (5, 0.2, "She pressed one. And stared for thirteen floors, without blinking."),
    (6, 0.2, "The doors opened on the lobby. Morning."),
    (6, 2.6, "Honey, this building only has twelve floors.", 'bf_emma', 0.95),
    (7, 0.2, "Then her phone buzzed. A new order. Delivery address: floor thirteen."),
]

if __name__ == '__main__':
    print('duration', render(SHOTS, sound, 'out.mp4', preview=PREVIEW, vo=VO, post=make_post(FXCFG),
                             finish=lambda mx: reverb(mx, 0.22, 1.2)))
