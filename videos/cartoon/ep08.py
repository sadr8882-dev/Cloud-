"""Story 12-12b "HEARTBEAT 4" — Part 1. Genre: sci-fi thriller. NEW world: space station; NEW cast:
Commander Ava, engineer Leo, doctor Mia. Three crew... the sensors count four heartbeats. The fourth is
in sealed Cargo Bay C. They open it: empty. The scanner still beeps: the heartbeat is in the room. It
points at Leo. (cut at the peak)
usage: python3 ep08.py [--preview]
"""
import sys, math
from engine import *

PREVIEW = '--preview' in sys.argv
AVA, LEO, MIA = CAST['ava'], CAST['leo'], CAST['mia']


def hearts(ctx, x, y, w, h, t, n=3, fourth=0.0):
    text(ctx, 'LIFE SIGNS', x + w / 2, y + 90, 54, (0.3, 1, 0.5))
    for i in range(4):
        if i == 3 and fourth <= 0: continue
        cx, cy = x + 130 + i * 180, y + 270
        beat = 1 + 0.12 * max(0, math.sin(t * 7 + i))
        col = (1, 0.25, 0.25) if i == 3 else (0.3, 1, 0.5)
        ctx.save(); ctx.translate(cx, cy); ctx.scale(beat * (fourth if i == 3 else 1), beat * (fourth if i == 3 else 1))
        ctx.move_to(0, 40); ctx.curve_to(-90, -20, -40, -90, 0, -40); ctx.curve_to(40, -90, 90, -20, 0, 40)
        fill(ctx, col); ctx.restore()
    text(ctx, f'CREW: 3   HEARTBEATS: {4 if fourth > 0 else 3}', x + w / 2, y + 420, 46,
         (1, 0.25, 0.25) if fourth > 0 else (0.3, 1, 0.5))


def station_map(ctx, x, y, w, h, t):
    text(ctx, 'STATION MAP', x + w / 2, y + 70, 46, (0.3, 1, 0.5))
    mods = [('CONTROL', 60, 140, 220, 120), ('LAB', 300, 140, 160, 120), ('MED', 480, 140, 160, 120),
            ('HUB', 300, 280, 160, 100), ('CARGO C', 480, 290, 260, 140)]
    for name, mx_, my_, mw, mh in mods:
        ctx.rectangle(x + mx_, y + my_, mw, mh); stroke(ctx, (0.3, 1, 0.5), 4)
        text(ctx, name, x + mx_ + mw / 2, y + my_ + mh - 16, 26, (0.3, 1, 0.5))
    for k in range(3):
        ellipse(ctx, x + 110 + k * 50, y + 190, 12, 12); fill(ctx, (0.3, 1, 0.5))
    if int(t * 3) % 2 == 0:
        ellipse(ctx, x + 610, y + 350, 16, 16); fill(ctx, (1, 0.2, 0.2))


def shot_hook(ctx, t, T):
    ctx.save(); cam(ctx, 1.25, 540, 640, t=t)
    control_room(ctx, lambda c, x, y, w, h, tt: hearts(c, x, y, w, h, tt, fourth=seg(tt, 0.8, 1.2)), t=t, alarm=seg(t, 1.0, 1.3) * (0.5 + 0.5 * math.sin(t * 8)))
    ctx.restore()


def title_card(ctx, t, T):
    station_corridor(ctx); darkness(ctx, 0.85, [(540, 560, 300, 0.5)])
    a = seg(t, 0.0, 0.3) * (1 - seg(t, T - 0.3, T))
    text(ctx, 'HEARTBEAT 4', W / 2, 1100, 110, (1, 1, 1), a=a)
    text(ctx, 'part 1', W / 2, 1190, 52, (0.75, 0.75, 0.8), weight=cairo.FONT_WEIGHT_NORMAL, a=a)


def shot_intro(ctx, t, T):
    u = seg(t, 0, T)
    ctx.save(); cam(ctx, 1.35, lerp(420, 620, u), 1050, t=t)
    station_corridor(ctx)
    person(ctx, lerp(280, 640, u), 1600, 1.0, style=AVA, walk=t * 0.8, look=(1, 0), t=t)
    ctx.restore()


def shot_crew(ctx, t, T):
    ctx.save(); cam(ctx, 1.25, 540, 1150, t=t)
    control_room(ctx, lambda c, x, y, w, h, tt: hearts(c, x, y, w, h, tt), t=t)
    person(ctx, 270, 1640, 0.95, style=LEO, look=(0.5, 0), blink=(1.2 < t < 1.32), t=t)
    person(ctx, 540, 1660, 1.0, style=AVA, look=(0, 0), t=t)
    person(ctx, 810, 1640, 0.95, style=MIA, look=(-0.5, 0), t=t)
    ctx.restore()


def shot_screen(ctx, t, T):
    al = seg(t, 1.4, 1.7) * (0.5 + 0.5 * math.sin(t * 8))
    ctx.save(); cam(ctx, 1.25, 540, 640, t=t)
    control_room(ctx, lambda c, x, y, w, h, tt: hearts(c, x, y, w, h, tt, fourth=seg(tt, 1.4, 1.8)), t=t, alarm=al)
    ctx.restore()


def shot_glitch(ctx, t, T):
    ctx.save(); cam(ctx, 2.6, 300, 1000, t=t)
    control_room(ctx, t=t, alarm=0.4 + 0.4 * math.sin(t * 8))
    person(ctx, 300, 1600, 1.0, style=LEO, look=(0.6, -0.2), mouth='line', blink=(1.0 < t < 1.12), t=t)
    ctx.restore()


def shot_map(ctx, t, T):
    ctx.save(); cam(ctx, 1.25, 540, 640, t=t)
    control_room(ctx, station_map, t=t, alarm=0.4 + 0.4 * math.sin(t * 8))
    ctx.restore()


def shot_walk(ctx, t, T):
    u = seg(t, 0, T)
    ctx.save(); cam(ctx, 1.35, lerp(420, 620, u), 1050, t=t)
    station_corridor(ctx, alarm=0.6 + 0.4 * math.sin(t * 8))
    person(ctx, lerp(260, 560, u), 1600, 1.0, style=AVA, walk=t * 0.9, look=(1, 0), t=t)
    person(ctx, lerp(80, 380, u), 1620, 0.95, style=LEO, walk=t * 0.9 + 0.3, look=(1, 0), t=t)
    scanner(ctx, lerp(260, 560, u) + 95, 1250, 0.6, dots=[(0.6, -0.3)], ping=t)
    ctx.restore()


def shot_hatch(ctx, t, T):
    ctx.save(); cam(ctx, 1.2, 540, 1000, t=t)
    cargo_bay(ctx, wheel=0.5 * seg(t, 1.6, T))
    ctx.restore()
    scanner(ctx, 800, 1170, 1.8, dots=[(0.1, -0.5)], ping=t * (1 + t), ang=-0.15)


def shot_open(ctx, t, T):
    ctx.save(); cam(ctx, 1.2, 540, 1000, t=t)
    cargo_bay(ctx, hatch_open=seg(t, 0.4, 2.2), wheel=0.5)
    ctx.restore()
    darkness(ctx, 0.3, [(540, 900, 600, 0.5)], tint=(0.1, 0, 0))


def shot_inside(ctx, t, T):
    ctx.save(); cam(ctx, 1.3, 540, 1150, t=t)
    cargo_bay(ctx, inside=True)
    person(ctx, 380, 1600, 1.0, style=AVA, look=(math.sin(t), 0), t=t)
    person(ctx, 700, 1610, 0.97, style=LEO, look=(-math.sin(t), 0), t=t)
    ctx.restore()
    darkness(ctx, 0.6, [(540, 1100, 600, 0.6)])


def shot_scan(ctx, t, T):
    ctx.set_source_rgb(*rgb('#3a3e48')); ctx.paint()
    scanner(ctx, 540, 1000, 5.2, dots=[(0.0, 0.0)], ping=t * 1.8)
    darkness(ctx, 0.35, [(540, 820, 500, 0.6)])


def shot_cliff(ctx, t, T):
    u = seg(t, 0.2, T - 0.4)
    ctx.save(); cam(ctx, lerp(1.4, 2.4, u), lerp(540, 700, u), lerp(1150, 1000, u), t=t)
    cargo_bay(ctx, inside=True)
    person(ctx, 380, 1600, 1.0, style=AVA, look=(1, 0), mouth='line', t=t)
    person(ctx, 700, 1610, 0.97, style=LEO, look=(-1, 0), eyes='wide', mouth='o' if t > 1.6 else 'line', tremble=0.4, t=t)
    scanner(ctx, 480, 1250, 0.7, dots=[(0.9, 0.0)], ping=t * 3, ang=lerp(0.6, -0.4, u))
    ctx.restore()
    darkness(ctx, 0.55, [(700, 1000, 400, 0.6)], tint=(0.1, 0, 0))


def shot_end(ctx, t, T):
    a = seg(t, 0.05, 0.3)
    text(ctx, 'TO BE CONTINUED...', W / 2, 960, 86, (0.92, 0.92, 0.95), a=a)
    text(ctx, 'Part 2 tonight', W / 2, 1050, 46, (0.6, 0.6, 0.66), weight=cairo.FONT_WEIGHT_NORMAL, a=seg(t, 0.6, 1.0))


SHOTS = [
    (2.6, shot_hook), (1.6, title_card), (3.4, shot_intro), (3.4, shot_crew), (3.4, shot_screen),
    (2.4, shot_glitch), (3.2, shot_map), (3.0, shot_walk), (3.4, shot_hatch), (2.6, shot_open),
    (2.6, shot_inside), (3.0, shot_scan), (2.6, shot_cliff), (3.0, shot_end),
]


def alarm(mx, t0, d):
    k = 0.0
    while k < d:
        tt = mx.tt(0.25); mx.put(t0 + k, np.sin(2 * np.pi * 880 * tt) * np.exp(-tt * 8) * 0.25); k += 0.5


def sound(mx, S):
    total = sum(d for d, _ in SHOTS)
    mx.drone(0, total - 3.0, 0.10, 62)
    mx.heartbeat(S[0], 3, 80, 0.4); mx.sting(S[0] + 1.0, 0.45)
    mx.heartbeat(S[4] + 1.4, 3, 80, 0.45); alarm(mx, S[4] + 1.4, 2.0)
    alarm(mx, S[5], 2.4); alarm(mx, S[6], 3.2); alarm(mx, S[7], 3.0)
    for k in range(10):
        mx.beep(S[8] + k * (0.5 - k * 0.035), 0.2)
    mx.creak(S[9] + 0.4, 1.6, 0.2)
    mx.heartbeat(S[10], 4, 90, 0.4)
    for k in range(8):
        mx.beep(S[11] + k * 0.3, 0.22)
    mx.riser(S[12], 2.4, 0.3); mx.sting(S[12] + 2.5, 0.85)


VO = [
    (0, 0.15, "Three people live on this station. The sensors count four heartbeats."),
    (2, 0.2, "Four hundred kilometres above Earth, Commander Ava runs a crew of three."),
    (3, 0.2, "Leo, the engineer. Mia, the doctor. Nobody else, for six months."),
    (4, 0.2, "Tonight, the computer counted a fourth heartbeat."),
    (5, 0.2, "Leo said it was a glitch."),
    (6, 0.2, "But the heartbeat had a location. Cargo Bay C."),
    (7, 0.2, "Sealed since launch."),
    (8, 0.2, "The scanner beeped faster. It was right behind this door."),
    (9, 0.2, "Ava opened the hatch."),
    (10, 0.2, "Nothing. Just crates."),
    (11, 0.2, "But the scanner kept beeping. The heartbeat was in the room. With them."),
    (12, 0.2, "And it was pointing at Leo."),
]

if __name__ == '__main__':
    print('duration', render(SHOTS, sound, 'out.mp4', preview=PREVIEW, vo=VO))
