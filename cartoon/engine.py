"""Small 2D cartoon engine (pycairo): bean-head stick characters, props, helpers.

Style: plum ink outlines, bean heads (h/w .94), stick limbs, ink-dot hands,
~3.5 head-heights per adult, blinks every 0.5-2.3 s, walk bob ~5 %.
"""
import math, random
import cairo

W, H, FPS = 1080, 1920, 30
INK = (0.141, 0.090, 0.149)          # plum #241726
SKINS = [(1.0, 0.86, 0.72), (0.96, 0.78, 0.6), (0.85, 0.64, 0.46), (0.62, 0.43, 0.3), (0.45, 0.3, 0.22)]
SHIRTS = [(0.91, 0.36, 0.33), (0.25, 0.55, 0.85), (0.98, 0.75, 0.25), (0.35, 0.7, 0.45),
          (0.62, 0.42, 0.78), (0.95, 0.55, 0.2), (0.2, 0.65, 0.68), (0.85, 0.4, 0.6)]
HAIRS = [(0.25, 0.16, 0.1), (0.1, 0.08, 0.07), (0.55, 0.35, 0.15), (0.85, 0.65, 0.3), (0.6, 0.6, 0.6)]


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def lerp(a, b, k):
    return a + (b - a) * k


def mix(c1, c2, k):
    return tuple(lerp(a, b, k) for a, b in zip(c1, c2))


def smooth(k):
    k = min(1.0, max(0.0, k))
    return k * k * k * (k * (k * 6 - 15) + 10)


def new_frame():
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    return surf, ctx


def fill_ink(ctx, fill, lw=6, ink=INK):
    ctx.set_source_rgb(*fill)
    ctx.fill_preserve()
    ctx.set_source_rgb(*ink)
    ctx.set_line_width(lw)
    ctx.stroke()


def stroke(ctx, col=INK, lw=6):
    ctx.set_source_rgb(*col)
    ctx.set_line_width(lw)
    ctx.stroke()


def vgrad(ctx, x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for o, c in stops:
        g.add_color_stop_rgb(o, *c)
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
    ctx.set_source(g)
    ctx.fill()


def ellipse(ctx, cx, cy, rx, ry):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()


def cloud(ctx, x, y, s, col=(1, 1, 1), lw=5):
    ctx.new_path()
    for dx, dy, r in [(-0.9, 0.1, 0.55), (-0.35, -0.25, 0.7), (0.3, -0.3, 0.6), (0.85, 0.05, 0.5), (0, 0.2, 0.6)]:
        ctx.new_sub_path()
        ctx.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi)
    ctx.set_source_rgb(*col)
    ctx.fill()


def blink_on(t, seed):
    """True during a 4-frame blink; blinks every 0.5-2.3 s per character."""
    rnd = random.Random(seed)
    tt = rnd.uniform(0, 1.5)
    while tt < t + 1:
        if tt <= t < tt + 4 / FPS:
            return True
        tt += rnd.uniform(0.5, 2.3)
    return False


def face(ctx, cx, cy, hw, hh, expr="smile", blink=False, look=0.0, glasses=False):
    lw = max(3, hw * 0.05)
    ex = hw * 0.26 / 2 * 2  # half of eye spacing * 2 = .26 W apart overall
    ex = hw * 0.13
    ox = look * hw * 0.12
    ey = cy - hh * 0.06
    er = hw * 0.055 * (1.45 if expr in ("wide", "shock") else 1)
    ctx.set_source_rgb(*INK)
    for s in (-1, 1):
        if blink:
            ctx.move_to(cx + ox + s * ex - er, ey); ctx.line_to(cx + ox + s * ex + er, ey)
            ctx.set_line_width(lw); ctx.stroke()
        else:
            ctx.arc(cx + ox + s * ex, ey, er, 0, 2 * math.pi); ctx.fill()
    if glasses:
        for s in (-1, 1):
            ctx.arc(cx + ox + s * ex, ey, er * 2.3, 0, 2 * math.pi)
            stroke(ctx, INK, lw * 0.7)
        ctx.move_to(cx + ox - ex + er * 2.3, ey); ctx.line_to(cx + ox + ex - er * 2.3, ey); stroke(ctx, INK, lw * 0.7)
    if expr in ("worried", "shock"):
        for s in (-1, 1):
            ctx.move_to(cx + ox + s * ex - er * 1.8, ey - hh * 0.14 + (s * hh * 0.03))
            ctx.line_to(cx + ox + s * ex + er * 1.8, ey - hh * 0.14 - (s * hh * 0.03))
            stroke(ctx, INK, lw)
    my = cy + hh * 0.2
    mw = hw * 0.16
    ctx.new_path()
    if expr in ("smile", "wide"):
        ctx.arc(cx + ox, my - mw * 0.4, mw, 0.15 * math.pi, 0.85 * math.pi); stroke(ctx, INK, lw)
    elif expr == "grin":
        ctx.move_to(cx + ox - mw, my - mw * 0.2)
        ctx.curve_to(cx + ox - mw * 0.6, my + mw * 0.9, cx + ox + mw * 0.6, my + mw * 0.9, cx + ox + mw, my - mw * 0.2)
        ctx.close_path(); fill_ink(ctx, (0.55, 0.12, 0.18), lw)
    elif expr in ("open", "shock"):
        ellipse(ctx, cx + ox, my, mw * 0.55, mw * 0.75); fill_ink(ctx, (0.45, 0.1, 0.15), lw)
    elif expr == "o":
        ellipse(ctx, cx + ox, my, mw * 0.3, mw * 0.38); fill_ink(ctx, (0.45, 0.1, 0.15), lw)
    elif expr == "worried":
        ctx.arc_negative(cx + ox, my + mw * 0.9, mw * 0.8, -0.2 * math.pi, -0.8 * math.pi); stroke(ctx, INK, lw)
    elif expr == "blow":
        ellipse(ctx, cx + ox + hw * 0.1, my, mw * 0.25, mw * 0.3); fill_ink(ctx, (0.45, 0.1, 0.15), lw)
    else:  # flat
        ctx.move_to(cx + ox - mw * 0.7, my); ctx.line_to(cx + ox + mw * 0.7, my); stroke(ctx, INK, lw)


def person(ctx, x, y, h, t=0.0, seed=0, shirt=None, pants=(0.25, 0.27, 0.4), skin=None, hair=None,
           hat=None, expr="smile", arms=(10, 10), walk=None, look=0.0, glasses=False, coat=False,
           bob=0.0, hold=None, lean=0.0, legs=True, hair_style="tuft"):
    """Draw a bean-head stick character with feet at (x, y), total height h px.

    arms: (left, right) angles in degrees away from hanging down (90 = horizontal, 170 = up).
    walk: phase in radians or None. hold(ctx, hand_r_xy, hand_l_xy, HH) draws a prop.
    """
    rnd = random.Random(seed)
    shirt = shirt or SHIRTS[seed % len(SHIRTS)]
    skin = skin or SKINS[rnd.randrange(len(SKINS))]
    hair = hair or HAIRS[rnd.randrange(len(HAIRS))]
    HH = h / 3.5
    hw = HH / 0.94
    lw = max(3.0, h * 0.011)
    yb = y - bob * h
    if walk is not None:
        yb -= abs(math.sin(walk)) * 0.05 * h
    ctx.save()
    ctx.translate(x, yb)
    ctx.rotate(math.radians(lean))
    hip = -1.4 * HH
    sh = hip - 1.15 * HH
    # legs
    if legs:
        for s in (-1, 1):
            fx = s * 0.14 * hw
            if walk is not None:
                fx += s * math.sin(walk) * 0.38 * HH
            ctx.move_to(s * 0.12 * hw, hip)
            ctx.line_to(fx, -0.05 * HH)
            stroke(ctx, pants, lw * 1.9)
            ctx.move_to(s * 0.12 * hw, hip); ctx.line_to(fx, -0.05 * HH)
            ctx.set_source_rgba(*INK, 0.0)
            ellipse(ctx, fx + s * 0.06 * HH, -0.04 * HH, 0.13 * HH, 0.07 * HH)
            fill_ink(ctx, INK, lw * 0.5)
    # torso (bean / trapezoid)
    tw_top, tw_bot = hw * 0.42, hw * 0.5
    if coat:
        tw_bot = hw * 0.62
    ctx.new_path()
    ctx.move_to(-tw_top, sh + 0.12 * HH)
    ctx.curve_to(-tw_top, sh - 0.05 * HH, tw_top, sh - 0.05 * HH, tw_top, sh + 0.12 * HH)
    ctx.line_to(tw_bot, hip + (0.25 * HH if coat else 0.05 * HH))
    ctx.curve_to(tw_bot * 0.5, hip + 0.18 * HH, -tw_bot * 0.5, hip + 0.18 * HH, -tw_bot, hip + (0.25 * HH if coat else 0.05 * HH))
    ctx.close_path()
    fill_ink(ctx, shirt, lw)
    # arms
    hands = []
    for i, s in enumerate((-1, 1)):
        a = math.radians(arms[i])
        if walk is not None and arms[i] < 40:
            a += math.radians(18) * math.sin(walk + (0 if s < 0 else math.pi))
        L = 1.15 * HH
        sx, sy = s * tw_top * 0.95, sh + 0.18 * HH
        hx, hy = sx + s * math.sin(a) * L, sy + math.cos(a) * L
        ctx.move_to(sx, sy); ctx.line_to(hx, hy); stroke(ctx, shirt if coat else skin, lw * 1.5)
        ctx.move_to(sx, sy); ctx.line_to(hx, hy); stroke(ctx, INK, lw * 0.35)
        ctx.arc(hx, hy, 0.085 * HH, 0, 2 * math.pi); fill_ink(ctx, skin, lw * 0.6)
        hands.append((hx, hy))
    # head
    hc_y = sh - 0.52 * HH
    ellipse(ctx, 0, hc_y, hw / 2, HH / 2)
    fill_ink(ctx, skin, lw)
    if hat == "hardhat":
        ctx.new_path(); ctx.arc(0, hc_y - HH * 0.1, hw * 0.47, math.pi, 2 * math.pi); ctx.close_path()
        fill_ink(ctx, (0.98, 0.8, 0.15), lw)
        ctx.rectangle(-hw * 0.62, hc_y - HH * 0.14, hw * 1.24, HH * 0.09); fill_ink(ctx, (0.98, 0.8, 0.15), lw)
    elif hat == "fedora":
        ctx.rectangle(-hw * 0.62, hc_y - HH * 0.33, hw * 1.24, HH * 0.08); fill_ink(ctx, (0.35, 0.25, 0.18), lw)
        ctx.rectangle(-hw * 0.34, hc_y - HH * 0.62, hw * 0.68, HH * 0.32); fill_ink(ctx, (0.35, 0.25, 0.18), lw)
    elif hair_style == "tuft":
        ctx.new_path()
        ctx.arc(0, hc_y, hw / 2, math.pi * 1.08, math.pi * 1.92)
        ctx.curve_to(hw * 0.2, hc_y - HH * 0.32, -hw * 0.2, hc_y - HH * 0.25, -hw * 0.46, hc_y - HH * 0.12)
        ctx.close_path(); fill_ink(ctx, hair, lw)
    elif hair_style == "long":
        ctx.new_path()
        ctx.arc(0, hc_y, hw / 2 + lw, math.pi * 0.9, math.pi * 2.1)
        ctx.line_to(hw * 0.55, hc_y + HH * 0.45); ctx.line_to(hw * 0.38, hc_y + HH * 0.45)
        ctx.line_to(hw * 0.4, hc_y - HH * 0.1); ctx.line_to(-hw * 0.4, hc_y - HH * 0.1)
        ctx.line_to(-hw * 0.38, hc_y + HH * 0.45); ctx.line_to(-hw * 0.55, hc_y + HH * 0.45)
        ctx.close_path(); fill_ink(ctx, hair, lw)
    face(ctx, 0, hc_y + HH * 0.04, hw, HH, expr, blink_on(t, seed * 7 + 3), look, glasses)
    if hold:
        hold(ctx, hands[1], hands[0], HH)
    ctx.restore()
    return {"head": (x, yb + hc_y), "HH": HH}


def banana(ctx, x, y, h, t=0.0, expr="grin", wave=True, seed=99, coin=True):
    """Banana mascot: curved body with face, stick limbs."""
    lw = max(3, h * 0.012)
    s = h / 1000.0
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    sway = math.sin(t * 3) * 3
    ctx.rotate(math.radians(sway))
    # legs
    for dx in (-60, 60):
        ctx.move_to(dx, -230); ctx.line_to(dx * 1.2, -20); stroke(ctx, INK, 16)
        ellipse(ctx, dx * 1.2 + (12 if dx > 0 else -12), -14, 40, 20); fill_ink(ctx, INK, 4)
    # body
    ctx.new_path()
    ctx.move_to(-40, -980)
    ctx.curve_to(-260, -800, -250, -380, -60, -230)
    ctx.curve_to(40, -170, 170, -200, 210, -260)
    ctx.curve_to(60, -330, -40, -560, 30, -960)
    ctx.close_path()
    fill_ink(ctx, (1.0, 0.86, 0.2), 14)
    ctx.new_path(); ctx.move_to(-40, -980); ctx.curve_to(-30, -1010, 10, -1010, 30, -960); ctx.close_path()
    fill_ink(ctx, (0.45, 0.3, 0.12), 10)
    ellipse(ctx, 205, -262, 18, 14); fill_ink(ctx, (0.35, 0.22, 0.1), 6)
    face(ctx, -95, -600, 300, 320, expr, blink_on(t, seed))
    # arms
    wav = math.sin(t * 9) * 25 if wave else 0
    ctx.move_to(-205, -520); ctx.line_to(-330, -720 + wav); stroke(ctx, INK, 16)
    ctx.arc(-330, -720 + wav, 26, 0, 2 * math.pi); fill_ink(ctx, (1, 0.86, 0.2), 8)
    ctx.move_to(-10, -470); ctx.line_to(170, -560); stroke(ctx, INK, 16)
    if coin:
        ctx.arc(230, -600, 95, 0, 2 * math.pi); fill_ink(ctx, (1.0, 0.78, 0.15), 14)
        ctx.arc(230, -600, 70, 0, 2 * math.pi); stroke(ctx, (0.85, 0.6, 0.1), 8)
        ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(110); ctx.set_source_rgb(0.6, 0.4, 0.05)
        e = ctx.text_extents("$"); ctx.move_to(230 - e.width / 2 - e.x_bearing, -600 + e.height / 2)
        ctx.show_text("$")
    ctx.restore()


def fish(ctx, x, y, s, col, t, seed=0, d=1):
    ctx.save(); ctx.translate(x, y); ctx.scale(s * d, s)
    wig = math.sin(t * 8 + seed) * 0.25
    ctx.new_path(); ctx.move_to(-38, 0); ctx.line_to(-70, -24 + wig * 20); ctx.line_to(-70, 24 + wig * 20); ctx.close_path()
    fill_ink(ctx, col, 4)
    ellipse(ctx, 0, 0, 45, 26); fill_ink(ctx, col, 4)
    ctx.arc(22, -6, 5, 0, 2 * math.pi); ctx.set_source_rgb(*INK); ctx.fill()
    ctx.restore()


def octopus(ctx, x, y, s, t, col=(0.93, 0.45, 0.3)):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for i in range(8):
        a0 = math.pi * (0.1 + 0.8 * i / 7)
        ctx.new_path(); ctx.move_to(math.cos(a0) * 50, 20)
        for k in range(1, 12):
            r = 50 + k * 14
            ang = a0 + 0.25 * math.sin(t * 2.5 + i + k * 0.5) * k / 12
            ctx.line_to(math.cos(ang) * r, 20 + math.sin(ang) * r * 0.55 + k * 6)
        stroke(ctx, INK, 30); ctx.new_path(); ctx.move_to(math.cos(a0) * 50, 20)
        for k in range(1, 12):
            r = 50 + k * 14
            ang = a0 + 0.25 * math.sin(t * 2.5 + i + k * 0.5) * k / 12
            ctx.line_to(math.cos(ang) * r, 20 + math.sin(ang) * r * 0.55 + k * 6)
        stroke(ctx, col, 20)
    ellipse(ctx, 0, -40, 85, 95); fill_ink(ctx, col, 7)
    face(ctx, 0, -10, 150, 140, "smile", blink_on(t, 77))
    ctx.restore()


def puff_lines(ctx, x, y, k, d=1, n=3, length=160, col=(1, 1, 1)):
    for i in range(n):
        off = (i - (n - 1) / 2) * 34
        s = x + d * (20 + k * 60)
        ctx.move_to(s, y + off); ctx.line_to(s + d * length * (0.6 + 0.4 * k), y + off * 1.3)
        stroke(ctx, col, 7)


def wind_streaks(ctx, t, strength, seed=1, col=(1, 1, 1), alpha=0.6, area=(0, 0, W, H)):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = area
    n = int(14 * strength)
    for i in range(n):
        y = rnd.uniform(y0, y1)
        sp = rnd.uniform(900, 1700) * (0.5 + strength * 0.5)
        L = rnd.uniform(120, 300) * (0.6 + strength * 0.4)
        x = (rnd.uniform(0, x1 - x0 + 600) + sp * t) % (x1 - x0 + 600) + x0 - 300
        ctx.move_to(x, y)
        ctx.curve_to(x + L * 0.4, y - 10, x + L * 0.7, y + 10, x + L, y)
        ctx.set_source_rgba(*col, alpha)
        ctx.set_line_width(5)
        ctx.stroke()
