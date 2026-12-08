"""Galloping Gertie: 2D cartoon short. Renders frames timed to voice/words.json.

usage: python3 story.py OUT.mp4 [start_s end_s]   (silent video, 1080x1920 @30)
       python3 story.py --still T OUT.png
"""
import sys, os, math, random, subprocess
import cairo

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from engine import *  # noqa

DUR = 67.6
# shot boundaries (seconds), from words.json
SHOTS = [
    ("hook", 0.0, 6.3), ("open", 6.3, 14.2), ("roll", 14.2, 18.4), ("workers", 18.4, 20.05),
    ("riders", 20.05, 22.8), ("windup", 22.8, 26.85), ("endon", 26.85, 28.15), ("grow", 28.15, 31.3),
    ("prof", 31.3, 34.15), ("clock", 34.15, 35.0), ("snap", 35.0, 38.45), ("relief", 38.45, 39.75),
    ("class", 39.75, 44.45), ("kid", 44.45, 48.25), ("strip", 48.25, 52.45), ("morph", 52.45, 54.6),
    ("tunnel", 54.6, 58.75), ("reef", 58.75, 63.65), ("ask", 63.65, DUR),
]
KICKS = [(3.06, 22), (35.74, 14), (37.02, 34), (65.02, 10)]
FLASH = [(6.3, 0.35), (3.06, 0.18)]

ROAD = (0.56, 0.56, 0.6)
GIRDER = (0.33, 0.45, 0.42)
STEEL = (0.42, 0.52, 0.5)
CABLE = (0.2, 0.22, 0.25)


# ---------------------------------------------------------------- camera
def cam(ctx, cx, cy, zoom, roll=0.0, shake=(0, 0)):
    ctx.translate(W / 2 + shake[0], H / 2 + shake[1])
    ctx.rotate(math.radians(roll))
    ctx.scale(zoom, zoom)
    ctx.translate(-cx, -cy)


def shake_at(T):
    sx = sy = 0.0
    for t0, amp in KICKS:
        f = (T - t0) * FPS
        if 0 <= f < 8:
            k = amp * (1 - f / 8) ** 1.5
            sgn = 1 if int(f) % 2 == 0 else -1
            sx += sgn * k
            sy -= sgn * k * 0.6
    return sx, sy


def glide(t, t0, t1, a, b):
    return lerp(a, b, smooth((t - t0) / max(1e-6, t1 - t0)))


# ---------------------------------------------------------------- scenery
def sky(ctx, mood, t=0.0):
    if mood == "day":
        vgrad(ctx, -3000, -3000, 5000, 1400, [(0, rgb("3e7fd2")), (0.55, rgb("7fb1e6")), (1, rgb("cfe2f5"))])
    elif mood == "storm":
        vgrad(ctx, -3000, -3000, 5000, 1400, [(0, rgb("2b3346")), (0.6, rgb("4d5a70")), (1, rgb("7c889a"))])
    elif mood == "grey":
        vgrad(ctx, -3000, -3000, 5000, 1400, [(0, rgb("5f7086")), (0.6, rgb("8d9aab")), (1, rgb("b9c2cc"))])


def sun(ctx, x, y, r, t):
    for i in range(12):
        a = i * math.pi / 6 + t * 0.3
        ctx.move_to(x + math.cos(a) * r * 1.25, y + math.sin(a) * r * 1.25)
        ctx.line_to(x + math.cos(a) * r * 1.6, y + math.sin(a) * r * 1.6)
        stroke(ctx, (1, 0.85, 0.3), 12)
    ctx.arc(x, y, r, 0, 2 * math.pi); fill_ink(ctx, (1, 0.86, 0.32), 7)


def hills(ctx, mood, base=900, t=0.0, bend=0.0):
    dark = mood != "day"
    cols = [(0.36, 0.55, 0.42), (0.24, 0.45, 0.33)] if not dark else [(0.32, 0.42, 0.4), (0.22, 0.33, 0.31)]
    for j, col in enumerate(cols):
        ctx.new_path(); ctx.move_to(-3000, base + 200)
        for x in range(-3000, 5001, 100):
            y = base - 150 + j * 70 - 120 * math.sin(x * 0.0021 + j * 2) - 60 * math.sin(x * 0.0057 + j)
            ctx.line_to(x, y)
        ctx.line_to(5000, base + 200); ctx.close_path()
        ctx.set_source_rgb(*col); ctx.fill()
    # pines along the far shore
    rnd = random.Random(4)
    for i in range(70):
        x = -2600 + i * 100 + rnd.uniform(-30, 30)
        h = rnd.uniform(70, 130)
        y = base - 20 - 40 * math.sin(x * 0.003)
        b = bend * (0.6 + 0.4 * math.sin(t * 6 + i))
        ctx.new_path(); ctx.move_to(x - h * 0.28, y); ctx.line_to(x + h * 0.28, y)
        ctx.line_to(x + b * h * 0.4, y - h); ctx.close_path()
        fill_ink(ctx, (0.15, 0.36, 0.27) if not dark else (0.14, 0.27, 0.25), 3)


def water(ctx, top, t, mood="day", y1=3000):
    c = {"day": [rgb("4a9bc9"), rgb("2d6f9e")], "storm": [rgb("44607a"), rgb("2a3e52")],
         "grey": [rgb("5d7f98"), rgb("3a5770")]}[mood]
    vgrad(ctx, -3000, top, 5000, y1, [(0, c[0]), (1, c[1])])
    rnd = random.Random(9)
    for i in range(60):
        y = top + 20 + (i ** 1.4) * 9
        if y > y1: break
        x = (rnd.uniform(-2600, 4600) + t * 40 * (1 + (mood != "day") * 2)) % 7200 - 2600
        L = 60 + i * 2
        ctx.move_to(x, y); ctx.curve_to(x + L * 0.3, y - 8, x + L * 0.6, y - 8, x + L, y)
        ctx.set_source_rgba(1, 1, 1, 0.35); ctx.set_line_width(4); ctx.stroke()


def rain(ctx, t, n=120, alpha=0.35):
    rnd = random.Random(11)
    for i in range(n):
        x = (rnd.uniform(-3000, 5000) + t * 500) % 8000 - 3000
        y = (rnd.uniform(-3000, 3000) + t * 2200) % 6000 - 3000
        ctx.move_to(x, y); ctx.line_to(x - 18, y + 70)
        ctx.set_source_rgba(0.85, 0.9, 1, alpha); ctx.set_line_width(3); ctx.stroke()


def bunting(ctx, x0, x1, ytop, sag, t):
    cols = [(0.91, 0.33, 0.3), (1, 0.82, 0.25), (0.3, 0.62, 0.9), (0.35, 0.72, 0.45), (1, 1, 1)]
    n = int((x1 - x0) / 46)
    ctx.move_to(x0, ytop)
    ctx.curve_to(x0 + (x1 - x0) * 0.3, ytop + sag * 1.3, x1 - (x1 - x0) * 0.3, ytop + sag * 1.3, x1, ytop)
    stroke(ctx, INK, 3)
    for i in range(n):
        u = (i + 0.5) / n
        x = lerp(x0, x1, u); y = ytop + sag * 4 * u * (1 - u)
        sw = math.sin(t * 5 + i) * 5
        ctx.new_path(); ctx.move_to(x - 16, y); ctx.line_to(x + 16, y); ctx.line_to(x + sw, y + 38); ctx.close_path()
        fill_ink(ctx, cols[i % 5], 2.5)


# ---------------------------------------------------------------- bridge
class Bridge:
    def __init__(self, xa=0, xb=1700, base=1000, depth=60, tower_h=430, side=700):
        self.xa, self.xb, self.base, self.depth, self.th, self.side = xa, xb, base, depth, tower_h, side

    def u(self, x):
        return (x - self.xa) / (self.xb - self.xa)

    def disp(self, x, t, vamp, tamp, vfreq=0.55, tfreq=0.45, tphase=0.0):
        """vertical displacement w and twist offset d (px) at x."""
        u = self.u(x)
        if 0 <= u <= 1:
            w = vamp * math.sin(2 * math.pi * u) * math.sin(2 * math.pi * vfreq * t)
            w += vamp * 0.35 * math.sin(3 * math.pi * u) * math.sin(2 * math.pi * vfreq * 1.3 * t + 1)
            d = tamp * math.sin(2 * math.pi * u) * math.sin(2 * math.pi * tfreq * t + tphase)
        else:
            k = 0.12
            w = vamp * k * math.sin(math.pi * (u if u < 0 else u - 1) * 3) * math.sin(2 * math.pi * vfreq * t)
            d = 0
        return w, d

    def edges(self, x, t, vamp, tamp, **kw):
        w, d = self.disp(x, t, vamp, tamp, **kw)
        near = self.base + w - d
        far = self.base - self.depth + w + d
        return near, far

    def cable_y(self, x, far=False):
        top = self.base - self.th
        u = self.u(x)
        if 0 <= u <= 1:
            y = top + (self.th - 55) * 4 * u * (1 - u)
        else:
            uu = (-u if u < 0 else u - 1) * (self.xb - self.xa) / self.side
            y = top + (self.th - 40) * min(1, uu) ** 0.9
        return y - (self.depth if far else 0)

    def draw(self, ctx, t, vamp=0, tamp=0, gap=None, fall=0.0, cars=(), lamps=True, bunt=False,
             x0=None, x1=None, kw=None, flags_t=0.0):
        kw = kw or {}
        x0 = self.xa - self.side if x0 is None else x0
        x1 = self.xb + self.side if x1 is None else x1
        xs = [x0 + (x1 - x0) * i / 160 for i in range(161)]

        def in_gap(x):
            return gap is not None and gap[0] < self.u(x) < gap[1]

        # far tower legs
        for xt in (self.xa, self.xb):
            self._leg(ctx, xt, self.base - self.depth, True)
        # far cable + hangers
        self._cable(ctx, xs, True)
        self._hangers(ctx, t, vamp, tamp, kw, True, in_gap, fall)
        # deck
        segs, cur = [], []
        for x in xs:
            if in_gap(x):
                if cur: segs.append(cur); cur = []
            else:
                cur.append(x)
        if cur: segs.append(cur)
        for sg in segs:
            self._deck(ctx, sg, t, vamp, tamp, kw, lamps)
        # falling middle piece
        if gap is not None and fall < 1.05:
            gx = [self.xa + (self.xb - self.xa) * (gap[0] + (gap[1] - gap[0]) * i / 40) for i in range(41)]
            ctx.save()
            cx = (gx[0] + gx[-1]) / 2
            ctx.translate(cx, self.base + fall * fall * 900)
            ctx.rotate(math.radians(fall * 14))
            ctx.translate(-cx, -self.base)
            self._deck(ctx, gx, t, vamp * (1 - fall), tamp * (1 - fall) + fall * 30, kw, False)
            ctx.restore()
        for c in cars:
            self._car(ctx, c, t, vamp, tamp, kw)
        if bunt:
            bunting(ctx, self.xa + 20, self.xb - 20, self.cable_y(self.xa + 20) + 6, self.th * 0.75, flags_t)
        # near hangers, cable, near tower legs
        self._hangers(ctx, t, vamp, tamp, kw, False, in_gap, fall)
        self._cable(ctx, xs, False)
        for xt in (self.xa, self.xb):
            self._leg(ctx, xt, self.base, False)
            ctx.rectangle(xt - 26, self.base - self.th - self.depth + 40, 52, self.depth + 6)
            fill_ink(ctx, STEEL, 5)
            ctx.rectangle(xt - 26, self.base - self.th * 0.45 - self.depth, 52, self.depth + 6)
            fill_ink(ctx, STEEL, 5)

    def _leg(self, ctx, xt, yb, far):
        col = mix(STEEL, (0.6, 0.66, 0.7), 0.35) if far else STEEL
        top = yb - self.th - 10
        ctx.new_path(); ctx.move_to(xt - 20, top); ctx.line_to(xt + 20, top)
        ctx.line_to(xt + 26, yb + 260); ctx.line_to(xt - 26, yb + 260); ctx.close_path()
        fill_ink(ctx, col, 5)
        ctx.rectangle(xt - 30, top - 14, 60, 18); fill_ink(ctx, col, 5)

    def _cable(self, ctx, xs, far):
        ctx.new_path()
        for i, x in enumerate(xs):
            y = self.cable_y(x, far)
            (ctx.move_to if i == 0 else ctx.line_to)(x, y)
        stroke(ctx, INK, 11 if not far else 8)
        ctx.new_path()
        for i, x in enumerate(xs):
            y = self.cable_y(x, far)
            (ctx.move_to if i == 0 else ctx.line_to)(x, y)
        stroke(ctx, CABLE if not far else (0.38, 0.42, 0.46), 6 if not far else 4)

    def _hangers(self, ctx, t, vamp, tamp, kw, far, in_gap, fall):
        step = 55
        x = self.xa + step
        while x < self.xb - 10:
            yc = self.cable_y(x, far)
            near, farv = self.edges(x, t, vamp, tamp, **kw)
            yd = farv if far else near - 4
            if in_gap(x):
                yd = yc + 70 + 30 * math.sin(t * 7 + x)  # snapped, dangling
            ctx.move_to(x, yc); ctx.line_to(x, yd)
            ctx.set_source_rgb(*(CABLE if not far else (0.4, 0.44, 0.48)))
            ctx.set_line_width(3 if not far else 2.4); ctx.stroke()
            x += step

    def _deck(self, ctx, xs, t, vamp, tamp, kw, lamps):
        nears, fars = [], []
        for x in xs:
            n, f = self.edges(x, t, vamp, tamp, **kw)
            nears.append(n); fars.append(f)
        # girder side face (below near edge)
        ctx.new_path()
        for x, n in zip(xs, nears): ctx.line_to(x, n)
        for x, n in zip(reversed(xs), reversed(nears)): ctx.line_to(x, n + 26)
        ctx.close_path(); fill_ink(ctx, GIRDER, 5)
        # road surface; flipped (underside visible) where far edge drops below near edge
        for i in range(len(xs) - 1):
            ctx.new_path()
            ctx.move_to(xs[i], fars[i]); ctx.line_to(xs[i + 1], fars[i + 1])
            ctx.line_to(xs[i + 1], nears[i + 1]); ctx.line_to(xs[i], nears[i]); ctx.close_path()
            under = fars[i] > nears[i]
            ctx.set_source_rgb(*(mix(GIRDER, (0, 0, 0), 0.2) if under else ROAD)); ctx.fill_preserve()
            ctx.set_line_width(1.2); ctx.stroke()
        ctx.new_path()
        for x, f in zip(xs, fars): ctx.line_to(x, f)
        stroke(ctx, INK, 5)
        ctx.new_path()
        for x, n in zip(xs, nears): ctx.line_to(x, n)
        stroke(ctx, INK, 5)
        # centre dashes
        for i in range(0, len(xs) - 1, 2):
            m0 = (nears[i] + fars[i]) / 2; m1 = (nears[i + 1] + fars[i + 1]) / 2
            ctx.move_to(xs[i], m0); ctx.line_to(xs[i + 1], m1)
            ctx.set_source_rgb(1, 0.9, 0.5); ctx.set_line_width(4); ctx.stroke()
        # railing posts / lamps on near edge
        for i in range(0, len(xs), 4):
            ctx.move_to(xs[i], nears[i]); ctx.line_to(xs[i], nears[i] - 22)
            stroke(ctx, INK, 3)
        ctx.new_path()
        for i in range(0, len(xs)): ctx.line_to(xs[i], nears[i] - 22)
        stroke(ctx, INK, 3)
        if lamps:
            for i in range(10, len(xs), 22):
                if i + 1 >= len(xs): break
                ang = math.atan2((fars[i] - nears[i]) - (-self.depth), self.depth)
                L = 120
                tx = xs[i] - math.sin(ang) * L * 0.9
                ty = nears[i] - 22 - math.cos(ang) * L
                ctx.move_to(xs[i], nears[i] - 22); ctx.line_to(tx, ty); stroke(ctx, INK, 6)
                ctx.arc(tx, ty, 11, 0, 2 * math.pi); fill_ink(ctx, (1, 0.93, 0.6), 4)

    def _car(self, ctx, c, t, vamp, tamp, kw):
        x, col = c[0], c[1]
        happy = c[2] if len(c) > 2 else False
        n1, f1 = self.edges(x - 30, t, vamp, tamp, **kw)
        n2, f2 = self.edges(x + 30, t, vamp, tamp, **kw)
        lane = 0.66
        y1 = lerp(f1, n1, lane); y2 = lerp(f2, n2, lane)
        ang = math.atan2(y2 - y1, 60)
        car(ctx, x, (y1 + y2) / 2, ang, col, t, happy)


def car(ctx, x, y, ang, col, t=0, happy=False, s=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    if happy:  # driver with arms up through the open top
        for sx in (-12, 16):
            ctx.move_to(sx, -50); ctx.line_to(sx + (sx > 0) * 8 - 4, -88 + 4 * math.sin(t * 12 + sx))
            stroke(ctx, INK, 4)
        ellipse(ctx, 2, -62, 15, 14); fill_ink(ctx, SKINS[1], 3)
        ctx.arc(-3, -64, 2.2, 0, 7); ctx.arc(7, -64, 2.2, 0, 7); ctx.set_source_rgb(*INK); ctx.fill()
        ctx.arc(2, -60, 6, 0.1 * math.pi, 0.9 * math.pi); stroke(ctx, INK, 2.5)
    ctx.new_path()
    ctx.move_to(-48, -8); ctx.curve_to(-48, -30, -30, -34, -20, -36)
    ctx.curve_to(-14, -58, 18, -58, 24, -36); ctx.curve_to(40, -34, 50, -26, 50, -8); ctx.close_path()
    fill_ink(ctx, col, 4)
    ctx.new_path(); ctx.move_to(-12, -38); ctx.curve_to(-8, -52, 14, -52, 18, -38); ctx.close_path()
    fill_ink(ctx, (0.75, 0.88, 0.95), 3)
    for wx in (-30, 32):
        ctx.arc(wx, -6, 11, 0, 2 * math.pi); fill_ink(ctx, (0.15, 0.15, 0.17), 3)
        ctx.arc(wx, -6, 4, 0, 2 * math.pi); ctx.set_source_rgb(0.7, 0.7, 0.7); ctx.fill()
    ctx.restore()


GB = Bridge(xa=0, xb=1700, base=1000, depth=105)
CARS = [(260, (0.85, 0.3, 0.3)), (640, (0.3, 0.5, 0.85)), (1080, (0.95, 0.75, 0.25)), (1430, (0.4, 0.7, 0.45))]


def foreground(ctx, mood, t, bend=0.0):
    g = (0.38, 0.55, 0.36) if mood == 'day' else (0.27, 0.36, 0.32)
    ctx.new_path(); ctx.move_to(-2000, 1560)
    for x in range(-2000, 3700, 80): ctx.line_to(x, 1520 + 40 * math.sin(x * 0.004) + 25 * math.sin(x * 0.013))
    ctx.line_to(3700, 3000); ctx.line_to(-2000, 3000); ctx.close_path(); fill_ink(ctx, g, 6)
    rnd = random.Random(21)
    for i in range(26):
        x = -1900 + i * 215 + rnd.uniform(-60, 60)
        if 380 < x < 1320 and i % 3: continue
        h = rnd.uniform(260, 420); y = 1560 + rnd.uniform(0, 80)
        b = bend * (0.7 + 0.3 * math.sin(t * 5 + i))
        ctx.rectangle(x - 9, y - 30, 18, 40); fill_ink(ctx, (0.4, 0.27, 0.17), 4)
        for k in range(3):
            yy = y - 20 - k * h * 0.26; ww = h * (0.3 - k * 0.07)
            ctx.new_path(); ctx.move_to(x - ww, yy); ctx.line_to(x + ww, yy); ctx.line_to(x + b * 40 * (k + 1), yy - h * 0.42); ctx.close_path()
            fill_ink(ctx, (0.13, 0.36, 0.25) if mood == 'day' else (0.12, 0.26, 0.23), 5)
    for i in range(8):
        x = -1500 + i * 600 + rnd.uniform(-100, 100)
        ellipse(ctx, x, 1600, rnd.uniform(60, 110), rnd.uniform(35, 55)); fill_ink(ctx, (0.55, 0.55, 0.58), 5)


def world_wide(ctx, t, mood, vamp, tamp, cars=CARS, gap=None, fall=0, bunt=False, kw=None, wind=0.0, bend=0.0, fg=True):
    sky(ctx, mood, t)
    if mood == "day":
        sun(ctx, 1420, 300, 70, t)
        for i, (cx, cy, s) in enumerate([(200, 250, 90), (900, 160, 70), (1600, 420, 80), (-300, 420, 60)]):
            cloud(ctx, cx + t * 10 * (1 + i % 2), cy, s)
    else:
        for i, (cx, cy, s) in enumerate([(100, 200, 140), (700, 120, 160), (1300, 260, 150), (1900, 150, 140), (-500, 300, 140)]):
            cloud(ctx, cx + t * (40 + 60 * wind), cy, s, (0.42, 0.47, 0.55) if mood == "storm" else (0.68, 0.72, 0.78))
    hills(ctx, mood, 960, t, bend)
    water(ctx, 980, t, mood)
    GB.draw(ctx, t, vamp, tamp, gap=gap, fall=fall, cars=cars, bunt=bunt, kw=kw, flags_t=t)
    if wind > 0:
        wind_streaks(ctx, t, wind, area=(-1200, -200, 2900, 1400), alpha=0.5)
    if fg:
        foreground(ctx, mood, t, bend)


def splash(ctx, x, y, k):
    if k <= 0 or k > 1.6: return
    rnd = random.Random(3)
    for i in range(40):
        a = math.radians(rnd.uniform(200, 340))
        sp = rnd.uniform(400, 1300)
        px = x + math.cos(a) * sp * k * rnd.uniform(0.3, 1)
        py = y + math.sin(a) * sp * k + 900 * k * k
        r = rnd.uniform(14, 40) * (1.4 - k * 0.6)
        if r > 0:
            ctx.arc(px, py, r, 0, 2 * math.pi); fill_ink(ctx, (0.92, 0.97, 1), 4)
    ellipse(ctx, x, y, 700 * min(1, k * 2), 60 * (1.6 - k)); fill_ink(ctx, (0.9, 0.96, 1), 5)


# ---------------------------------------------------------------- shots
def sh_hook(ctx, t, T):
    z = 1.0 + 0.02 * t
    cam(ctx, 850, 1000 + 192 / z, z, -3 + 0.6 * t, shake_at(T))
    world_wide(ctx, T, "storm", 25, 85, cars=[], wind=1.4, bend=0.6, kw={"tfreq": 0.5})
    rain(ctx, T)


def sh_open(ctx, t, T):
    # glide from the crowd on the shore up to the full span
    cx = glide(t, 3.6, 5.2, 300, 850); cy = glide(t, 3.6, 5.2, 1000, 780)
    z = glide(t, 3.6, 5.2, 0.82, 0.6) * (1 + 0.004 * t)
    if t > 6.0:  # "beautifully thin": push to the deck
        cx = glide(t, 6.0, 6.9, 850, 1200); cy = glide(t, 6.0, 6.9, 780, 960); z = glide(t, 6.0, 6.9, 0.6, 1.5) * (1 + 0.006 * (t - 6.9) * (t > 6.9))
    cam(ctx, cx, cy, z, 0, shake_at(T))
    world_wide(ctx, T, "day", 0, 0, cars=[(400, (0.85, 0.3, 0.3)), (1300, (0.3, 0.5, 0.85))], bunt=True, fg=False)
    # crowd on the near shore
    ctx.new_path(); ctx.move_to(-1500, 1320); ctx.curve_to(-500, 1220, 300, 1240, 900, 1360)
    ctx.curve_to(1200, 1500, 1500, 1900, 1700, 2400); ctx.line_to(-1500, 2400); ctx.close_path(); fill_ink(ctx, (0.45, 0.68, 0.4), 6)
    for i in range(14):
        x = -560 + i * 82 + (i % 2) * 20
        cheer = 150 + 25 * math.sin(T * 8 + i)
        person(ctx, x, 1420 + (i % 3) * 40, 260, T, seed=i + 1, arms=(cheer, cheer if i % 3 else 30),
               expr="grin" if i % 2 else "wide", hair_style="long" if i % 4 == 1 else "tuft",
               hat="fedora" if i % 5 == 2 else None, bob=0.02 * abs(math.sin(T * 6 + i)))
    rnd = random.Random(5)
    for i in range(50):  # confetti
        x = -600 + rnd.uniform(0, 1400) + 40 * math.sin(T * 2 + i)
        y = 700 + ((rnd.uniform(0, 900) + T * 160) % 900)
        ctx.save(); ctx.translate(x, y); ctx.rotate(T * 4 + i)
        ctx.rectangle(-7, -4, 14, 8); ctx.set_source_rgb(*SHIRTS[i % 8]); ctx.fill(); ctx.restore()


def sh_roll(ctx, t, T):
    vamp = glide(t, 0.0, 2.6, 4, 42)
    z = 0.95 + 0.01 * t
    cam(ctx, 850, 1000 + 192 / z, z, 0, shake_at(T))
    world_wide(ctx, T, "day", vamp, 0, kw={"vfreq": 0.5})


def sh_workers(ctx, t, T):
    cam(ctx, 700, 1150, 0.95 + 0.01 * t, 1.5, shake_at(T))
    world_wide(ctx, T, "day", 42, 0, kw={"vfreq": 0.5}, fg=False)
    ctx.new_path(); ctx.move_to(-800, 1500); ctx.curve_to(200, 1420, 900, 1440, 1700, 1520)
    ctx.line_to(1700, 2600); ctx.line_to(-800, 2600); ctx.close_path(); fill_ink(ctx, (0.62, 0.55, 0.42), 6)
    for i, x in enumerate([260, 560, 880, 1150]):
        point = 125 + 8 * math.sin(T * 3 + i)
        laugh = abs(math.sin(T * 9 + i)) * 0.03
        person(ctx, x, 1700 + (i % 2) * 30, 380, T, seed=20 + i, hat="hardhat", shirt=(0.95, 0.55, 0.2) if i % 2 else (0.3, 0.45, 0.7),
               arms=(20, point) if i % 2 == 0 else (point + 20, 30), expr="grin", look=0.6, bob=laugh)


def sh_riders(ctx, t, T):
    # close side view: one car riding a big swell; camera follows the car
    xcar = 380 + 160 * t
    near, far = GB.edges(xcar, T, 42, 0, vfreq=0.5)
    cam(ctx, xcar, (near + far) / 2 - 40, 2.1 + 0.02 * t, 0, shake_at(T))
    world_wide(ctx, T, "day", 42, 0, cars=[(xcar - 260, (0.4, 0.7, 0.45), True), (xcar, (0.85, 0.3, 0.3), True),
                                           (xcar + 280, (0.3, 0.5, 0.85), True)], kw={"vfreq": 0.5})


def sh_windup(ctx, t, T):
    w = glide(t, 0.6, 3.0, 0.1, 1.0)
    vamp = glide(t, 1.5, 2.6, 42, 6)          # "the rolling stops" (25.14)
    tamp = glide(t, 2.9, 4.0, 0, 34)          # "starts to twist" (25.92)
    z = 0.95 + 0.012 * t
    cam(ctx, 850, 1000 + 192 / z, z, 0, shake_at(T))
    world_wide(ctx, T, "grey", vamp, tamp, cars=[], wind=w, bend=0.4 * w, kw={"vfreq": 0.5, "tfreq": 0.5, "tphase": -2 * math.pi * 0.5 * 25.92})


def sh_endon(ctx, t, T):
    # looking down the road: deck tilts left up / right down like a seesaw
    vgrad(ctx, -1000, -1000, 2200, 1400, [(0, rgb("5f7086")), (1, rgb("b9c2cc"))])
    cam(ctx, 540, 960, 1.0 + 0.01 * t, 0, shake_at(T))
    water(ctx, 1250, T, "grey")
    wind_streaks(ctx, T, 1.0, area=(-400, 0, 1500, 1900), alpha=0.5)
    ang = -16 * math.sin(2 * math.pi * 0.62 * (T - 26.92) + math.pi / 2) * (1 if True else 0)
    ang = 16 * math.cos(2 * math.pi * 0.65 * (T - 26.92))  # +16 at "left side up"
    # cables from above
    for sx in (-1, 1):
        ctx.move_to(540 + sx * 420, -400); ctx.line_to(540 + sx * 420, 900); stroke(ctx, CABLE, 10)
    ctx.save(); ctx.translate(540, 960); ctx.rotate(math.radians(-ang))
    ctx.rectangle(-430, -10, 860, 70); fill_ink(ctx, GIRDER, 7)
    ctx.rectangle(-430, -30, 860, 26); fill_ink(ctx, ROAD, 6)
    for sx in (-1, 1):
        ctx.move_to(sx * 400, -30); ctx.line_to(sx * 400, -330); stroke(ctx, INK, 9)
        ctx.arc(sx * 400, -340, 18, 0, 2 * math.pi); fill_ink(ctx, (1, 0.93, 0.6), 5)
        ctx.move_to(sx * 420, 0); ctx.line_to(sx * 420, -1400); stroke(ctx, CABLE, 6)
    ctx.restore()


def sh_grow(ctx, t, T):
    tamp = glide(t, 0.0, 3.0, 40, 95)
    z = glide(t, 0, 3, 1.15, 0.9)
    cam(ctx, 850, 1000 + 192 / z, z, glide(t, 0, 3, -1, 3), shake_at(T))
    world_wide(ctx, T, "storm", 6, tamp, cars=[], wind=1.3, bend=0.6, kw={"tfreq": 0.55})
    rain(ctx, T, 60, 0.25)


def professor(ctx, x, y, h, T, walk=None, arms=None, expr="open", seed=42, crank=False):
    def hold(c, hr, hl, HH):
        pass
    return person(ctx, x, y, h, T, seed=seed, shirt=(0.55, 0.42, 0.3), coat=True, glasses=True,
                  hat="fedora", expr=expr, arms=arms or (40, 40), walk=walk, skin=SKINS[0], pants=(0.3, 0.28, 0.3))


def film_camera(ctx, x, y, s, T, crank=True):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for a in (-0.35, 0, 0.35):
        ctx.move_to(0, -150); ctx.line_to(math.sin(a) * 120, 0); stroke(ctx, INK, 8)
    ctx.rectangle(-70, -260, 140, 110); fill_ink(ctx, (0.25, 0.22, 0.2), 6)
    ctx.rectangle(70, -230, 50, 50); fill_ink(ctx, (0.15, 0.15, 0.15), 5)
    for cx in (-35, 35):
        ctx.arc(cx, -300, 44, 0, 2 * math.pi); fill_ink(ctx, (0.3, 0.27, 0.25), 5)
        a = T * 9
        ctx.move_to(cx, -300); ctx.line_to(cx + math.cos(a) * 40, -300 + math.sin(a) * 40); stroke(ctx, (0.8, 0.8, 0.8), 4)
    a = T * 9 if crank else 0
    ctx.move_to(-70, -205); ctx.line_to(-70 - 34 * math.cos(a), -205 + 34 * math.sin(a)); stroke(ctx, INK, 6)
    ctx.restore()


def sh_prof(ctx, t, T):
    cam(ctx, 700, 1250, 0.95 + 0.008 * t, 0, shake_at(T))
    world_wide(ctx, T, "storm", 6, 95, cars=[], wind=1.3, bend=0.6, kw={"tfreq": 0.55}, fg=False)
    ctx.new_path(); ctx.move_to(-900, 1500); ctx.curve_to(200, 1440, 900, 1440, 1800, 1520)
    ctx.line_to(1800, 2600); ctx.line_to(-900, 2600); ctx.close_path(); fill_ink(ctx, (0.42, 0.5, 0.38), 6)
    x = glide(t, 0.2, 1.7, -300, 520)
    walking = t < 1.75
    if walking:
        professor(ctx, x, 1760, 420, T, walk=T * 12, arms=(70, 70), expr="open")
        film_camera(ctx, x + 120, 1700, 0.55, T, crank=False)
    else:
        film_camera(ctx, 720, 1770, 0.8, T, crank=True)
        professor(ctx, 520, 1760, 420, T, arms=(20, 95), expr="shock", seed=42)
    rain(ctx, T, 60, 0.25)


def sh_clock(ctx, t, T):
    ctx.set_source_rgb(*rgb("4d5a70")); ctx.paint()
    cam(ctx, 540, 960, 1.0 + 0.03 * t, 0, shake_at(T))
    ctx.arc(540, 960, 330, 0, 2 * math.pi); fill_ink(ctx, (0.97, 0.94, 0.85), 14)
    for i in range(12):
        a = i * math.pi / 6
        ctx.move_to(540 + math.sin(a) * 270, 960 - math.cos(a) * 270)
        ctx.line_to(540 + math.sin(a) * 300, 960 - math.cos(a) * 300); stroke(ctx, INK, 12 if i % 3 == 0 else 6)
    m = glide(t, 0, 0.35, -0.4, 0.0) * math.pi / 30 * 60 / 12  # minute hand settles on 12
    ctx.move_to(540, 960); ctx.line_to(540 + math.sin(m) * 240, 960 - math.cos(m) * 240); stroke(ctx, INK, 14)
    h = -math.pi / 6
    ctx.move_to(540, 960); ctx.line_to(540 + math.sin(h) * 160, 960 - math.cos(h) * 160); stroke(ctx, INK, 20)
    ctx.arc(540, 960, 22, 0, 2 * math.pi); fill_ink(ctx, (0.9, 0.3, 0.3), 6)


def sh_snap(ctx, t, T):
    t_tear, t_drop, t_hit = 35.74, 36.5, 37.02
    gap = (0.3, 0.7) if T >= t_tear else None
    fall = 0.0
    if T >= t_drop:
        fall = min(1.1, (T - t_drop) / (t_hit - t_drop))
    elif T >= t_tear:
        fall = 0.04 * math.sin((T - t_tear) * 30) ** 2
    tamp = 95 if T < t_tear else glide(T, t_tear, t_drop + 1, 95, 20)
    z = 0.82 + 0.006 * t + (0.06 * smooth((T - t_hit) / 0.6) if T > t_hit else 0)
    cam(ctx, 850, 1000 + 160 / z, z, 0, shake_at(T))
    world_wide(ctx, T, "storm", 6, tamp, cars=[], gap=gap, fall=fall, wind=1.2, bend=0.5, kw={"tfreq": 0.55})
    if T >= t_hit:
        splash(ctx, 850, 1000, (T - t_hit) / 1.2)
    rain(ctx, T, 60, 0.25)


def sh_relief(ctx, t, T):
    sky(ctx, "grey"); cam(ctx, 540, 1150, 1.25 + 0.01 * t, 0, shake_at(T))
    hills(ctx, "grey", 900, T)
    water(ctx, 980, T, "grey")
    ctx.new_path(); ctx.move_to(-400, 1300); ctx.curve_to(200, 1250, 800, 1250, 1500, 1320)
    ctx.line_to(1500, 2400); ctx.line_to(-400, 2400); ctx.close_path(); fill_ink(ctx, (0.42, 0.5, 0.38), 6)
    film_camera(ctx, 760, 1640, 0.8, T, crank=False)
    wipe = 150 + 10 * math.sin(T * 10)
    professor(ctx, 460, 1640, 520, T, arms=(20, wipe), expr="smile" if t > 0.3 else "o")
    if t > 0.25:  # sweat drop flying off
        k = (t - 0.25) / 0.8
        ellipse(ctx, 560 + 120 * k, 1060 - 100 * k + 200 * k * k, 12, 18); fill_ink(ctx, (0.6, 0.85, 1), 3)


def screen_bridge(ctx, x, y, w, h, T):
    ctx.save(); ctx.rectangle(x, y, w, h); ctx.clip()
    ctx.translate(x, y); ctx.scale(w / 2400, h / 1350); ctx.translate(-50, -300)
    world_wide(ctx, T, "grey", 6, 90, cars=[], kw={"tfreq": 0.55}, fg=False)
    ctx.restore()
    # film look: desaturate + flicker
    ctx.rectangle(x, y, w, h)
    ctx.set_source_rgba(0.85, 0.82, 0.7, 0.45 + 0.05 * math.sin(T * 40)); ctx.fill()
    ctx.rectangle(x, y, w, h); stroke(ctx, INK, 8)


def sh_class(ctx, t, T):
    ctx.set_source_rgb(*rgb("e9dcc4")); ctx.paint()
    cam(ctx, 540, 900, 1.0 + 0.008 * t, 0, shake_at(T))
    ctx.rectangle(-400, 1250, 1900, 1200); ctx.set_source_rgb(*rgb("b98a5e")); ctx.fill()
    ctx.rectangle(110, 240, 860, 560); fill_ink(ctx, (0.96, 0.96, 0.94), 8)
    screen_bridge(ctx, 140, 270, 800, 450, T)
    # projector beam from behind
    ctx.new_path(); ctx.move_to(540, 2100); ctx.line_to(140, 270); ctx.line_to(940, 270); ctx.close_path()
    ctx.set_source_rgba(1, 1, 0.85, 0.12); ctx.fill()
    # teacher pointing at the screen
    person(ctx, 1010, 1240, 420, T, seed=31, shirt=(0.35, 0.4, 0.55), arms=(20, 160), glasses=True, expr="smile", look=-0.6)
    # students from behind (heads + shoulders), three rows
    rnd = random.Random(8)
    for row, (yy, s) in enumerate([(1380, 0.75), (1600, 0.9), (1860, 1.1)]):
        for i in range(4):
            x = 170 + i * 250 + (row % 2) * 60
            col = SHIRTS[(i + row * 3) % 8]
            hw = 120 * s
            ctx.new_path(); ctx.move_to(x - hw, yy + 200 * s); ctx.curve_to(x - hw, yy + 40 * s, x + hw, yy + 40 * s, x + hw, yy + 200 * s)
            ctx.close_path(); fill_ink(ctx, col, 6)
            ellipse(ctx, x, yy - 20 * s, 80 * s, 78 * s); fill_ink(ctx, HAIRS[rnd.randrange(5)], 6)
    # one student turns around grinning with popcorn
    if t > 2.6:
        person(ctx, 860, 2020, 520, T, seed=55, shirt=(0.95, 0.55, 0.2), arms=(60, 120), expr="grin", legs=False)


def paper_strip(ctx, x, y, L, wdt, T, amp, freq=3.0, lift=0.0, col=(1, 1, 1)):
    """strip from (x,y) to the right; twists with amplitude amp (rad)."""
    N = 60
    pts = []
    for i in range(N + 1):
        u = i / N
        th = amp * u * math.sin(2 * math.pi * (freq * T) - u * 5)
        yy = y + (1 - lift) * 140 * u * u - lift * 30 * u + amp * 25 * u * math.sin(2 * math.pi * freq * T * 1.3 - u * 4)
        pts.append((x + L * u, yy, th))
    for i in range(N):
        x0, y0, a0 = pts[i]; x1, y1, a1 = pts[i + 1]
        h0 = wdt / 2 * math.cos(a0); h1 = wdt / 2 * math.cos(a1)
        ctx.new_path(); ctx.move_to(x0, y0 - h0); ctx.line_to(x1, y1 - h1); ctx.line_to(x1, y1 + h1); ctx.line_to(x0, y0 + h0)
        ctx.close_path()
        shade = 0.82 if math.sin(a0) > 0.4 else 1.0
        ctx.set_source_rgb(*(c * shade for c in col)); ctx.fill_preserve(); ctx.set_line_width(1); ctx.stroke()
    for sgn in (-1, 1):
        ctx.new_path()
        for (xx, yy, a) in pts: ctx.line_to(xx, yy + sgn * wdt / 2 * math.cos(a))
        stroke(ctx, INK, 5)


def sh_kid(ctx, t, T):
    ctx.set_source_rgb(*rgb("bfe3f0")); ctx.paint()
    cam(ctx, 540, 1000, 1.0 + 0.01 * t, 0, shake_at(T))
    ctx.rectangle(-300, 1500, 1700, 900); ctx.set_source_rgb(*rgb("e6d3a8")); ctx.fill()
    # window with tree
    ctx.rectangle(640, 260, 340, 420); fill_ink(ctx, (0.75, 0.9, 1), 7)
    cloud(ctx, 800, 400, 50)
    blowing = T > 46.3
    kid = person(ctx, 330, 1700, 780, T, seed=3, shirt=(0.3, 0.62, 0.9), skin=SKINS[2], hair=HAIRS[1],
                 arms=(30, 80), expr="blow" if blowing else "smile", look=0.4)
    hx, hy = kid["head"]
    sx, sy = hx + 140, hy + 70
    amp = 0 if not blowing else min(1.2, (T - 46.3) * 0.9)
    lift = 0 if not blowing else min(1, (T - 46.3) * 2.5)
    paper_strip(ctx, sx, sy, 560, 70, T, amp * (0.25 if T < 48.3 else 1), freq=2.6, lift=lift)
    if blowing:
        puff_lines(ctx, hx + 110, hy + 40, (T * 3) % 1, 1, 3, 220, (0.3, 0.55, 0.8))


def sh_strip(ctx, t, T):
    ctx.set_source_rgb(*rgb("bfe3f0")); ctx.paint()
    cam(ctx, 540, 960, 1.0 + 0.012 * t, 0, shake_at(T))
    paper_strip(ctx, 60, 900, 960, 150, T, 1.25, freq=1.6, lift=1)
    wind_streaks(ctx, T, 1.2, col=(0.3, 0.55, 0.8), alpha=0.7, area=(-300, 500, 1300, 1400))
    # a little person standing on the strip, holding on for dear life
    if T > 50.1:
        k = T * 1.6
        lean = 14 * math.sin(2 * math.pi * k)
        person(ctx, 640, 960 + 30 * math.sin(2 * math.pi * 1.6 * T * 1.3 - 3), 260, T, seed=12,
               arms=(150, 150), expr="shock", lean=lean)


def sh_morph(ctx, t, T):
    k = smooth((t - 0.1) / 1.4)
    ctx.set_source_rgb(*rgb("bfe3f0")); ctx.paint()
    ctx.save()
    cam(ctx, 540, 960, 1.0, 0, shake_at(T))
    ctx.push_group()
    paper_strip(ctx, 60, 900, 960, 150, T, 1.25, freq=1.6, lift=1)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(1 - k)
    ctx.restore()
    if k > 0:
        ctx.save(); ctx.push_group()
        z = lerp(1.6, 0.95, k)
        cam(ctx, 850, 1000 + 192 / z, z, 0, shake_at(T))
        world_wide(ctx, T, "grey", 6, 95, cars=[], kw={"tfreq": 0.55})
        ctx.pop_group_to_source(); ctx.paint_with_alpha(k); ctx.restore()


def sh_tunnel(ctx, t, T):
    ctx.set_source_rgb(*rgb("d8dde3")); ctx.paint()
    cam(ctx, 540, 1000, 1.0 + 0.008 * t, 0, shake_at(T))
    # tunnel walls in perspective
    ctx.new_path(); ctx.move_to(-200, 300); ctx.line_to(1300, 300); ctx.line_to(1100, 600); ctx.line_to(0, 600); ctx.close_path()
    fill_ink(ctx, (0.75, 0.79, 0.84), 6)
    ctx.rectangle(-200, 1300, 1500, 1000); ctx.set_source_rgb(0.6, 0.63, 0.67); ctx.fill()
    # fan
    fx, fy = 160, 880
    ctx.arc(fx, fy, 260, 0, 2 * math.pi); fill_ink(ctx, (0.4, 0.44, 0.5), 9)
    for i in range(5):
        a = T * 14 + i * 2 * math.pi / 5
        ctx.new_path(); ctx.move_to(fx, fy)
        ctx.curve_to(fx + math.cos(a) * 160, fy + math.sin(a) * 160, fx + math.cos(a + 0.5) * 230, fy + math.sin(a + 0.5) * 230,
                     fx + math.cos(a + 0.35) * 230, fy + math.sin(a + 0.35) * 230)
        ctx.close_path(); fill_ink(ctx, (0.85, 0.87, 0.9), 5)
    ctx.arc(fx, fy, 36, 0, 2 * math.pi); fill_ink(ctx, (0.3, 0.32, 0.36), 6)
    wind_streaks(ctx, T, 1.1, col=(0.4, 0.55, 0.75), alpha=0.6, area=(300, 650, 1300, 1150))
    # table + model bridge (steady)
    ctx.rectangle(330, 1180, 700, 40); fill_ink(ctx, (0.6, 0.42, 0.28), 6)
    for lx in (360, 990):
        ctx.rectangle(lx - 12, 1220, 24, 240); fill_ink(ctx, (0.6, 0.42, 0.28), 5)
    ctx.save(); ctx.translate(450, 1170); ctx.scale(0.28, 0.28); ctx.translate(-GB.xa + 0, -GB.base)
    GB.draw(ctx, T, 2, 1.5 * math.sin(T * 5), cars=[], lamps=False, x0=-150, x1=1850)
    ctx.restore()
    # engineers
    person(ctx, 690, 1700, 520, T, seed=61, shirt=(1, 1, 1), coat=True, glasses=True, arms=(20, 70 if t < 3.0 else 165),
           expr="smile" if t < 3.0 else "grin", look=-0.4)
    person(ctx, 950, 1760, 560, T, seed=62, shirt=(0.95, 0.95, 0.95), coat=True, hat="hardhat", arms=(60, 60), expr="o", look=-0.6)


def sh_reef(ctx, t, T):
    vgrad(ctx, -500, -500, 1600, 2400, [(0, rgb("3a9bc0")), (0.5, rgb("1f6d93")), (1, rgb("0f3f5c"))])
    cam(ctx, 540, 1000, 1.0 + 0.01 * t, 0, shake_at(T))
    for i in range(6):  # light rays
        x = 100 + i * 190 + 30 * math.sin(T * 0.7 + i)
        ctx.new_path(); ctx.move_to(x, -300); ctx.line_to(x + 80, -300); ctx.line_to(x + 260, 1900); ctx.line_to(x + 140, 1900)
        ctx.close_path(); ctx.set_source_rgba(1, 1, 1, 0.07); ctx.fill()
    # sand floor
    ctx.new_path(); ctx.move_to(-400, 1500)
    for x in range(-400, 1600, 50): ctx.line_to(x, 1500 + 30 * math.sin(x * 0.01))
    ctx.line_to(1600, 2400); ctx.line_to(-400, 2400); ctx.close_path(); fill_ink(ctx, (0.85, 0.77, 0.55), 6)
    # sunken deck section, tilted, mossy
    ctx.save(); ctx.translate(540, 1420); ctx.rotate(math.radians(-8))
    ctx.rectangle(-560, -40, 1120, 90); fill_ink(ctx, (0.33, 0.45, 0.38), 7)
    ctx.rectangle(-560, -80, 1120, 44); fill_ink(ctx, (0.45, 0.5, 0.48), 6)
    for i in range(9):
        x = -500 + i * 125
        ctx.move_to(x, -80); ctx.line_to(x + 10, -220 + 20 * math.sin(i)); stroke(ctx, (0.25, 0.3, 0.3), 6)
    ctx.restore()
    # seaweed
    for i, x in enumerate([60, 200, 880, 1000]):
        ctx.new_path(); ctx.move_to(x, 1520)
        for k in range(1, 10):
            ctx.line_to(x + 25 * math.sin(T * 2 + k * 0.6 + i), 1520 - k * 45)
        stroke(ctx, INK, 22); ctx.new_path(); ctx.move_to(x, 1520)
        for k in range(1, 10):
            ctx.line_to(x + 25 * math.sin(T * 2 + k * 0.6 + i), 1520 - k * 45)
        stroke(ctx, (0.3, 0.65, 0.35), 14)
    # fish school
    cols = [(1, 0.6, 0.2), (1, 0.85, 0.3), (0.5, 0.8, 0.9), (0.95, 0.45, 0.5)]
    for i in range(9):
        d = 1 if i % 2 == 0 else -1
        sp = 120 + i * 13
        x = ((i * 233 + d * T * sp) % 1500) - 200
        y = 600 + i * 70 + 20 * math.sin(T * 2 + i)
        fish(ctx, x, y, 1.1, cols[i % 4], T, i, d)
    # octopus arrives on the deck (60.96)
    ok = smooth((T - 60.6) / 0.8)
    octopus(ctx, 620, lerp(1700, 1300, ok), 1.0, T)
    # bubbles
    rnd = random.Random(2)
    for i in range(18):
        x = rnd.uniform(0, 1080) + 10 * math.sin(T * 3 + i)
        y = 1500 - ((rnd.uniform(0, 1500) + T * 120) % 1500)
        ctx.arc(x, y, rnd.uniform(6, 16), 0, 2 * math.pi); stroke(ctx, (0.85, 0.95, 1), 3)


def sh_ask(ctx, t, T):
    vgrad(ctx, 0, 0, W, H, [(0, rgb("ffe27a")), (1, rgb("ffb84d"))])
    cam(ctx, 540, 1000, 1.0 + 0.01 * t, 0, shake_at(T))
    for i in range(16):
        a = i * math.pi / 8 + T * 0.4
        ctx.new_path(); ctx.move_to(540, 950)
        ctx.line_to(540 + math.cos(a) * 2000, 950 + math.sin(a) * 2000)
        ctx.line_to(540 + math.cos(a + 0.18) * 2000, 950 + math.sin(a + 0.18) * 2000); ctx.close_path()
        ctx.set_source_rgba(1, 1, 1, 0.18); ctx.fill()
    pop = 1 + 0.12 * math.exp(-max(0, T - 65.06) * 6) * (T > 65.06)
    ctx.save(); ctx.translate(540, 1500); ctx.scale(pop, pop); ctx.translate(-540, -1500)
    banana(ctx, 560, 1560, 1100, T, expr="grin", wave=True, coin=T > 64.9)
    ctx.restore()
    rnd = random.Random(6)
    for i in range(14):
        x = rnd.uniform(80, 1000); y = rnd.uniform(250, 1700)
        s = 14 + 10 * math.sin(T * 5 + i)
        ctx.new_path()
        for k in range(8):
            r = s * (2.2 if k % 2 == 0 else 0.7)
            a = k * math.pi / 4
            ctx.line_to(x + math.cos(a) * r, y + math.sin(a) * r)
        ctx.close_path(); ctx.set_source_rgb(1, 1, 1); ctx.fill()


SCENES = {n: globals()["sh_" + n] for n, _, _ in SHOTS}


def frame(T):
    surf, ctx = new_frame()
    for name, a, b in SHOTS:
        if a <= T < b or (name == "ask" and T >= a):
            ctx.save(); SCENES[name](ctx, T - a, T); ctx.restore()
            break
    for t0, d in FLASH:
        if t0 - 0.06 <= T < t0 + d:
            k = 1 - (T - t0) / d if T >= t0 else 1
            ctx.set_source_rgba(1, 1, 1, max(0, min(1, k)) * 0.95); ctx.paint()
    return surf


def main():
    if sys.argv[1] == "--still":
        frame(float(sys.argv[2])).write_to_png(sys.argv[3]); return
    out = sys.argv[1]
    a = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
    b = float(sys.argv[3]) if len(sys.argv) > 3 else DUR
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                          "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    n0, n1 = int(round(a * FPS)), int(round(b * FPS))
    for f in range(n0, n1):
        p.stdin.write(bytes(frame(f / FPS).get_data()))
    p.stdin.close(); p.wait()


if __name__ == "__main__":
    main()
