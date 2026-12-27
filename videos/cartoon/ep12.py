"""Story 12-14 "FLOOR 13" — Part 1 (engine v2). Genre: elevator survival / urban-legend thriller.
New world: an office tower at night. New cast: Dani (pizza courier). The elevator climbs past floor 12 to a floor that
does not exist; something knocks from above. Ends the instant Dani looks up at the ceiling hatch.
usage: python3 ep12.py [--preview]
"""
import sys, math
from engine import *
from fx2 import *
from fx2 import _hp, _lp

PREVIEW = '--preview' in sys.argv
DANI = dict(DEFAULT2, hair='#5a2b1c', hairstyle='long', top='#e8793a', top2='#fff1e0', pants='#2b3144', shoe='#f2f2f2',
            iris='#3a5a3a', skin='#e9bf9b')
BL = lambda t, ph=0.0: ((t + ph) % 3.1) > 2.98


def disp_floor(t, seq):
    """seq = [(t0, label)] -> current label."""
    cur = seq[0][1]
    for t0, lab in seq:
        if t >= t0: cur = lab
    return cur


def shot_hook(ctx, t, T):
    ctx.save(); cam(ctx, 1.0 + 0.06 * seg(t, 0, T), 540, 900, t=t)
    panel(ctx, t, floor='9', show13=0.0)
    ctx.restore()
    tag(ctx, '12 FLOORS. NO 13.', 540, 170, a=seg(t, 0.3, 0.7))
    glow(ctx, 540, 520, 700, (1, 0.55, 0.12), 0.10)


def title_card(ctx, t, T):
    elevator_back(ctx, t, light=0.35)
    ctx.set_source_rgba(0, 0, 0, 0.6); ctx.paint()
    a = seg(t, 0.0, 0.3) * (1 - seg(t, T - 0.3, T))
    text(ctx, 'FLOOR 13', W / 2, 1000, 150, (1, 0.3, 0.25), a=a)
    text(ctx, 'part 1', W / 2, 1090, 52, (0.82, 0.82, 0.88), weight=cairo.FONT_WEIGHT_NORMAL, a=a)


def shot_corridor(ctx, t, T):
    ctx.save(); cam(ctx, 1.0 + 0.04 * seg(t, 0, T), 540, 1000, t=t)
    hallway(ctx, bulb=True)
    ctx.restore()
    u = seg(t, 0.0, 1.4)
    person2(ctx, lerp(200, 440, u), 1560, 0.82, DANI, t=t, face=1, walk=t * 0.9 if u < 1 else None, look=(0.7, 0),
            brow=0.2, talk=voice_level() if t > 1.4 else 0.0, blink=BL(t), mouth='line')
    pizza(ctx, lerp(200, 440, u) + 120, 1560 - 295, 0.8)
    dust(ctx, t, 100, 300, 980, 1500, n=30, a=0.4)
    darkness(ctx, 0.3, [(540, 900, 700, 0.5)])


def shot_enter(ctx, t, T):
    ctx.save(); cam(ctx, 1.05 + 0.05 * seg(t, 0, T), 540, 1150, t=t)
    elevator_back(ctx, t, light=1.0 if t < 2.3 else 0.8 + 0.2 * (math.sin(t * 25) > 0))
    u = seg(t, 0.0, 1.3)
    person2(ctx, lerp(-120, 540, u), 1640, 1.0, DANI, t=t, face=1, walk=t * 0.9 if u < 1 else None, look=(0, 0),
            brow=0.1, blink=BL(t), mouth='line', armR=(0.5, 1.5) if u >= 1 else None)
    pizza(ctx, lerp(-120, 540, u) + 150, 1640 - 330, 0.85)
    ctx.restore()
    if t > 2.0: ding(Mixer, t) if False else None


def shot_down(ctx, t, T):
    ctx.save(); cam(ctx, 1.0 + 0.05 * seg(t, 0, T), 540, 900, t=t)
    seq = [(0.0, '9'), (0.35, '8'), (0.7, '7'), (1.05, '6'), (1.4, '5'), (1.75, '4'), (2.1, '3'), (2.45, '2'),
           (2.8, '3'), (3.05, '4'), (3.3, '5')]
    panel(ctx, t, floor=disp_floor(t, seq), red=seg(t, 2.6, 3.4) * 0.6)
    ctx.restore()


def shot_dani_worried(ctx, t, T):
    ctx.save(); cam(ctx, lerp(1.25, 1.5, seg(t, 0, T)), 540, 1100, t=t, shake=0.15 * seg(t, 0.2, 1.0))
    elevator_back(ctx, t, light=0.7 + 0.3 * (math.sin(t * 17) > -0.2), red=0.0)
    person2(ctx, 540, 1640, 1.0, DANI, t=t, face=1, look=(0, -0.9) if t < 1.0 else (0, 0), brow=-0.6, browy=0.5,
            eyes=1.1, mouth='o' if t < 0.9 else 'line', talk=voice_level() if t > 1.0 else 0.0, blink=BL(t, 0.5))
    ctx.restore()
    darkness(ctx, 0.25, [(540, 1000, 600, 0.6)])


def shot_phone(ctx, t, T):
    ctx.set_source_rgb(0.02, 0.03, 0.06); ctx.paint()
    lines = []
    if t > 0.9: lines.append("don't get out")
    if t > 2.1: lines.append("don't look up")
    phone(ctx, 540, 900, 1.45 * (0.96 + 0.04 * seg(t, 0, 1.0)), t, lines, buzz=1.0 if (0.85 < t < 1.2 or 2.05 < t < 2.4) else 0.0)
    darkness(ctx, 0.2)


def shot_thirteen(ctx, t, T):
    ctx.save(); cam(ctx, 1.0 + 0.06 * seg(t, 0, T), 540, 900, t=t, shake=0.2 * seg(t, 1.4, 2.0))
    seq = [(0.0, '11'), (0.4, '12'), (1.0, '13')]
    panel(ctx, t, floor=disp_floor(t, seq), show13=seg(t, 0.9, 1.3), red=seg(t, 0.9, 1.4))
    ctx.restore()
    tag(ctx, 'THIS BUTTON DID NOT EXIST', 540, 170, a=seg(t, 1.4, 1.8), size=36)


def shot_dark(ctx, t, T):
    ctx.save(); cam(ctx, 1.1 + 0.08 * seg(t, 0, T), 540, 1150, t=t, shake=0.35 * (1 if t > 1.5 else 0.2))
    off = seg(t, 0.3, 0.55)
    elevator_back(ctx, t, light=lerp(1.0, 0.0, off), red=seg(t, 0.8, 1.2))
    person2(ctx, 540, 1640, 1.0, DANI, t=t, face=1, look=(0, -0.8) if t > 2.0 else (0.5, 0), brow=-0.8, browy=0.7, eyes=1.2,
            mouth='o', tremble=0.35, blink=False, armL=(-0.2, 1.7), armR=(-0.2, 1.7), shadow=True)
    ctx.restore()
    for k in range(3):
        ts = t - 1.3 - k * 0.7
        if 0 <= ts < 0.6: ring(ctx, 540, 150, ts, r=420, w=14, c=(1, 0.2, 0.2))


def shot_hatch(ctx, t, T):
    """POV up at the ceiling: panel slides open on darkness; cut as the thing begins to appear."""
    ctx.set_source_rgb(0.04, 0.04, 0.06); ctx.paint()
    cx, cy = 540, 880
    g = cairo.RadialGradient(cx, cy, 80, cx, cy, 1100); g.add_color_stop_rgb(0, *col('#5b606c')); g.add_color_stop_rgb(1, *col('#16181d'))
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    for k in range(-5, 6):
        ctx.move_to(cx + k * 260, 0); ctx.line_to(cx + k * 90, cy - 330); stroke(ctx, (0, 0, 0), 4, 0.35)
        ctx.move_to(cx + k * 260, H); ctx.line_to(cx + k * 90, cy + 330); stroke(ctx, (0, 0, 0), 4, 0.35)
    rrect(ctx, cx - 360, cy - 250, 720, 500, 18); vol(ctx, col('#9aa0ab'), 6)
    op = seg(t, 0.8, 2.6)
    w = 700 * op
    ctx.rectangle(cx - 350 + (700 - w), cy - 240, w, 480); fill(ctx, (0.0, 0.0, 0.02))
    rrect(ctx, cx - 350, cy - 240, 700 - w, 480, 10); vol(ctx, col('#b8bdc8'), 5)
    glow(ctx, cx, cy, 700, (1, 0.12, 0.12), 0.35 * (0.7 + 0.3 * math.sin(t * 8)))
    if t > 2.7:
        a = seg(t, 2.7, 3.3)
        for sx in (-70, 70):
            ellipse(ctx, cx + sx, cy - 30, 26 * a, 38 * a); fill(ctx, (1, 1, 1), a)
        ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD)
        for sx in (-70, 70): glow(ctx, cx + sx, cy - 30, 160, (1, 1, 1), 0.3 * a)
        ctx.restore()
    for r in range(6):
        pass
    darkness(ctx, 0.15)


def shot_end(ctx, t, T):
    ctx.set_source_rgb(0.02, 0.02, 0.05); ctx.paint()
    a = seg(t, 0.05, 0.3)
    text(ctx, 'TO BE CONTINUED...', W / 2, 920, 84, (1, 0.35, 0.3), a=a)
    text(ctx, 'part 2 tonight', W / 2, 1010, 52, (0.82, 0.82, 0.9), weight=cairo.FONT_WEIGHT_NORMAL, a=seg(t, 0.5, 0.9))


SHOTS = [
    (3.4, shot_hook), (1.6, title_card), (3.8, shot_corridor), (3.4, shot_enter), (3.6, shot_down), (3.4, shot_dani_worried),
    (3.8, shot_phone), (3.6, shot_thirteen), (3.8, shot_dark), (4.0, shot_hatch), (2.4, shot_end),
]

FXCFG = {0: dict(bloom=0.6, warm=(0.05, 0.02, 0.0)), 4: dict(bloom=0.7), 6: dict(bloom=0.8, tint=(0.0, 0.03, 0.08)),
         7: dict(bloom=0.9), 8: dict(bloom=0.7, vig=0.8), 9: dict(bloom=0.8, vig=0.9, thr=0.7), 2: dict(tint=(0.0, 0.02, 0.05))}


def sound(mx, S):
    total = sum(d for d, _ in SHOTS)
    music(mx, 0.0, S[10] - 0.2, bpm=100, amp=0.8)
    roomtone(mx, 0, total, 0.05); elevator_hum(mx, S[3], S[9] - S[3], 0.07)
    for i in range(2, 10): whoosh2(mx, S[i], 0.5, 0.15)
    ding(mx, S[0] + 0.3, 0.25); whoosh2(mx, S[0] + 1.6, 0.6, 0.2); stab(mx, S[0] + 2.4, (196, 233.1, 293.7), 0.7)
    impact(mx, S[1], 0.5)
    steps(mx, S[2] + 0.1, 3, 0.4, 0.16); knock_metal(mx, S[2] + 2.0, 0.3)
    steps(mx, S[3] + 0.1, 3, 0.4, 0.14); ding(mx, S[3] + 1.5, 0.28)
    for k, tt in enumerate((0.35, 0.7, 1.05, 1.4, 1.75, 2.1, 2.45)): mx.put(S[4] + tt, np.sin(2 * np.pi * 1200 * mx.tt(0.05)) * np.exp(-mx.tt(0.05) * 60), 0.1)
    stab(mx, S[4] + 2.6, (196, 233.1, 277.2), 0.8); riser2(mx, S[4] + 2.5, 1.5, 0.2)
    buzz(mx, S[5] + 0.0, 0.25); mx.heartbeat(S[5] + 0.8, 3, 90, 0.3)
    mx.put(S[6] + 0.9, np.sin(2 * np.pi * 1760 * mx.tt(0.15)) * np.exp(-mx.tt(0.15) * 18), 0.2)
    mx.put(S[6] + 2.1, np.sin(2 * np.pi * 1760 * mx.tt(0.15)) * np.exp(-mx.tt(0.15) * 18), 0.2); buzz(mx, S[6] + 0.9, 0.18); buzz(mx, S[6] + 2.1, 0.18)
    for k, tt in enumerate((0.0, 0.4, 0.8)): ding(mx, S[7] + tt, 0.18 + 0.05 * k)
    stab(mx, S[7] + 1.0, (185, 220, 277.2), 1.0); impact(mx, S[7] + 1.0, 0.8); riser2(mx, S[7] + 1.2, 2.2, 0.22)
    powerdown(mx, S[8] + 0.3, 0.6)
    for k in range(3): knock_metal(mx, S[8] + 1.8 + k * 0.5, 0.85 - 0.0 * k)
    mx.heartbeat(S[8] + 0.6, 6, 120, 0.4)
    mx.creak(S[9] + 0.8, 1.8, 0.28); riser2(mx, S[9] + 0.6, 2.8, 0.3); mx.sting(S[9] + 2.7, 1.0)
    impact(mx, S[10], 0.9)


VO = [
    (0, 0.2, "There are twelve floors in this building. There is no thirteen."),
    (2, 0.2, "Dani delivered one last pizza. Nobody opened the door."),
    (2, 2.6, "Prank order. Great.", 'af_bella', 1.0),
    (3, 0.3, "She stepped into the elevator, and pressed one."),
    (4, 0.2, "Eight. Seven. Six. Down to two. And then, the numbers started to climb."),
    (5, 1.0, "Okay. That is not funny.", 'af_bella', 1.0),
    (6, 0.2, "Her phone had no signal. But a message arrived."),
    (7, 0.1, "Twelve. And then, a button that was never there."),
    (8, 0.3, "The lights died. Something knocked, from above."),
    (9, 0.3, "Dani looked up."),
]

if __name__ == '__main__':
    print('duration', render(SHOTS, sound, 'out.mp4', preview=PREVIEW, vo=VO, post=make_post(FXCFG),
                             finish=lambda mx: reverb(mx, 0.22, 1.2)))
