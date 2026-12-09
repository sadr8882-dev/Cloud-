"""Satisfying physics short (v3, after a frame-by-frame study of the reference).

Two pincers sit on the ring at 9 and 3 o'clock, each a pair of L-shaped jaws hinged on a gear.
Both move as exact mirror images through one cycle:  open "<"  ->  bracket "["  ->  diamond
(balls locked inside)  ->  flat "T" (crushed).  Every ball crushed becomes two balls of the
next colour, popped out as a packed cluster toward the centre. Balls fly freely and spread
over the ring. No on-screen text.

usage: python3 sim.py [--preview] [--seed N] [--dur S]
"""
import math, sys, subprocess, json
import numpy as np
import cairo
from scipy.spatial import cKDTree

W, H, FPS = 1080, 1920, 60
arg = lambda k, d: type(d)(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
DUR = arg('--dur', 24.5)
SEED = arg('--seed', 3)
SUB = 4
CX, CY, R = W / 2, 960, 470
BR = 10.5
CAP = 1500
PERIOD = arg('--period', 1.1)
JL = arg('--jl', 0.58) * R                 # length of each jaw bar
ARM_T = 20.0
CRUISE = arg('--cruise', 170.0)
rng = np.random.default_rng(SEED)
FREEZE = PERIOD * round(arg('--freeze', 20.9) / PERIOD)    # jaws stop, fully open
BREAK_T = FREEZE + 0.45                                     # the ring shatters
CRACK_T = BREAK_T - 0.7                                     # cracks appear first
GRAV = 1100.0
frng = np.random.default_rng(99)
NFR = 15
_cuts = np.arange(NFR) * 2 * np.pi / NFR + frng.uniform(-0.12, 0.12, NFR)
FRAGS = [dict(a0=_cuts[i], a1=_cuts[(i + 1) % NFR] + (2 * np.pi if i == NFR - 1 else 0),
              v=frng.uniform(260, 520), spin=frng.uniform(-3, 3), drift=frng.uniform(-60, 60))
         for i in range(NFR)]

PALETTE = [(0.13, 0.75, 0.20), (0.22, 0.55, 1.00), (0.50, 0.42, 1.00),
           (1.00, 0.25, 0.48), (0.93, 0.12, 0.08)]


def ease(u):
    u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)


def phi_at(t):
    t = min(t, FREEZE)
    """jaw opening angle, one smooth stroke per period: 135 deg open -> 0 crushed -> open.
    A cosine with a gentle bias so the jaws linger a little when open and press firmly."""
    k = math.floor(t / PERIOD + 1e-9); u = (t - k * PERIOD) / PERIOD
    c = 0.5 - 0.5 * math.cos(2 * math.pi * u)          # 0 open .. 1 closed (u = 0.5)
    return math.radians(135) * (1 - c ** 2.2)


def pincer(t, side):
    """(gear, elbow, tip) of the upper and lower jaw for one side."""
    f = phi_at(t)
    gx = CX - R if side == 0 else CX + R
    sx = 1 if side == 0 else -1
    G = np.array([gx, CY])
    jaws = []
    for sy in (-1, 1):
        d1 = np.array([sx * math.cos(f), sy * math.sin(f)])
        d2 = np.array([sx * math.sin(f), -sy * math.cos(f)])
        E = G + JL * d1
        T = E + JL * d2
        jaws.append((G, E, T))
    return jaws


def segments(t):
    segs = []
    for side in (0, 1):
        for G, E, T in pincer(t, side):
            segs += [(G, E), (E, T)]
    return segs


def in_poly(p, poly):
    x, y = p[:, 0], p[:, 1]
    ins = np.zeros(len(p), bool)
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        c = ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-9) + x1)
        ins ^= c
    return ins


pos = np.array([[CX - 150, CY + 40]], float)
vel = np.array([[-110.0, -30.0]])
col = np.array([0])
held = [[], []]
broke = [False]
cracked = [False]
grow = np.array([1.0])
events = []
flash = []
last_cycle = [-1, -1]
caught_cycle = [-1, -1]


def grow_keep(keep):
    global grow
    grow = grow[keep]


def grow_add(n, start):
    global grow
    grow = np.concatenate([grow, np.full(n, start)])


def crush_point(side):
    gx = CX - R if side == 0 else CX + R
    return np.array([gx + (JL if side == 0 else -JL), CY])


def step(t, dt):
    global pos, vel, col
    k = math.floor(t / PERIOD + 1e-9); u = (t - k * PERIOD) / PERIOD
    segs = segments(t)
    psegs = segments(t - dt)
    n = len(pos)
    if t >= BREAK_T:
        if not broke[0]:
            broke[0] = True
            d0 = pos - (CX, CY); r0 = np.hypot(d0[:, 0], d0[:, 1]) + 1e-6
            vel += d0 / r0[:, None] * rng.uniform(250, 600, n)[:, None]
            events.append((t, 'break', 0, n))
        vel[:, 1] += GRAV * dt
        pos += vel * dt
        return
    if t >= CRACK_T and not cracked[0]:
        cracked[0] = True
        events.append((t, 'crack', 0, n))
    pos += vel * dt
    d = pos - (CX, CY)
    dist = np.hypot(d[:, 0], d[:, 1]) + 1e-9
    out = dist > R - BR
    if out.any():
        nrm = d[out] / dist[out, None]
        pos[out] = (CX, CY) + nrm * (R - BR)
        vn = (vel[out] * nrm).sum(1)
        vel[out] -= 2.0 * np.maximum(vn, 0)[:, None] * nrm
        # never let a ball skate along the wall: bounce it a little inward
        sp_o = np.hypot(vel[out, 0], vel[out, 1]) + 1e-6
        inward = (-(vel[out] * nrm).sum(1) / sp_o)
        weak = inward < 0.35
        if weak.any():
            idx_o = np.nonzero(out)[0][weak]
            vel[idx_o] = vel[idx_o] * 0.75 - nrm[weak] * sp_o[weak, None] * 0.6
    if n > 1:
        tree = cKDTree(pos)
        pr = tree.query_pairs(2 * BR, output_type='ndarray')
        if len(pr):
            i, j = pr[:, 0], pr[:, 1]
            dv = pos[j] - pos[i]
            dd = np.hypot(dv[:, 0], dv[:, 1]) + 1e-6
            nv = dv / dd[:, None]
            ov = np.maximum(0, 2 * BR - dd) * 0.5
            np.add.at(pos, i, -nv * ov[:, None]); np.add.at(pos, j, nv * ov[:, None])
            rel = ((vel[j] - vel[i]) * nv).sum(1)
            imp = (rel * (rel < 0))[:, None] * nv * 0.95          # near-elastic bounce
            np.add.at(vel, i, imp); np.add.at(vel, j, -imp)
    for (a, b), (pa, pb) in zip(segs, psegs):
        ab = b - a; L2 = (ab ** 2).sum() + 1e-9
        uu = np.clip(((pos - a) @ ab) / L2, 0, 1)
        q = a + uu[:, None] * ab
        dv = pos - q
        dd = np.hypot(dv[:, 0], dv[:, 1]) + 1e-6
        hit = dd < BR + ARM_T / 2
        if hit.any():
            nv = dv[hit] / dd[hit, None]
            pos[hit] = q[hit] + nv * (BR + ARM_T / 2)
            vw = ((a - pa) + uu[hit, None] * ((b - pb) - (a - pa))) / dt
            rv = vel[hit] - vw
            vn = (rv * nv).sum(1)
            rv -= 1.8 * np.minimum(vn, 0)[:, None] * nv
            vel[hit] = rv + vw
    # soft speed regulation (no hard clamp): every ball eases toward a cruising speed
    sp = np.hypot(vel[:, 0], vel[:, 1]) + 1e-6
    vel *= (1 + (CRUISE - sp) / sp * min(1.0, 1.5 * dt))[:, None]
    sp = np.hypot(vel[:, 0], vel[:, 1]) + 1e-6
    vel *= (np.minimum(sp, 3.0 * CRUISE) / sp)[:, None]           # safety: no energy blow-up
    grow[:] = np.minimum(1.0, grow + dt / 0.18)
    for side in (0, 1):
        if t < FREEZE and 0.36 <= u < 0.5 and caught_cycle[side] != k:
            caught_cycle[side] = k
            up, lo = pincer(t, side)
            poly = np.array([up[0], up[1], up[2], lo[2], lo[1]])
            ins = np.nonzero(in_poly(pos, poly))[0]
            if len(ins):
                C = crush_point(side)
                held[side] = [(int(col[i]), pos[i] - C) for i in ins]
                keep = np.ones(len(pos), bool); keep[ins] = False
                pos, vel, col = pos[keep], vel[keep], col[keep]
                grow_keep(keep)
                events.append((t, 'lock', side, len(ins)))
        if u >= 0.5 and last_cycle[side] != k:
            last_cycle[side] = k
            if held[side]:
                m = min(len(held[side]) * 2, max(0, CAP - len(pos)))
                C = crush_point(side)
                dirx = 1 if side == 0 else -1
                f = phi_at(t); squash = min(1.0, f / math.radians(45))
                base = 0.0 if side == 0 else math.pi           # toward the inside of the ring
                newp, newv, newc = [], [], []
                for c, off in held[side]:
                    p = C + off * squash
                    for s_ in (-1, 1):
                        if len(newp) >= m: break
                        a = base + rng.uniform(-1.25, 1.25)
                        sp_ = rng.uniform(200, 320)
                        newp.append(p + s_ * np.array([0.0, BR * 0.6]))
                        newv.append([math.cos(a) * sp_, math.sin(a) * sp_])
                        newc.append((c + 1) % len(PALETTE))
                if newp:
                    pos = np.vstack([pos, np.array(newp)]); vel = np.vstack([vel, np.array(newv)])
                    col = np.concatenate([col, np.array(newc, int)])
                    grow_add(len(newp), 0.55)
                events.append((t, 'crush', side, len(held[side])))
                flash.append((t, C[0], C[1]))
                held[side] = []


def ball(ctx, x, y, rgb, r=BR):
    g = cairo.RadialGradient(x - r * 0.35, y - r * 0.4, r * 0.1, x, y, r)
    g.add_color_stop_rgb(0, min(1, rgb[0] + 0.45), min(1, rgb[1] + 0.45), min(1, rgb[2] + 0.45))
    g.add_color_stop_rgb(0.55, *rgb)
    g.add_color_stop_rgb(1, rgb[0] * 0.55, rgb[1] * 0.55, rgb[2] * 0.55)
    ctx.set_source(g); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()


def bar(ctx, a, b):
    ctx.new_path(); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(ARM_T); ctx.set_source_rgb(0.45, 0.43, 0.46)
    ctx.move_to(*a); ctx.line_to(*b); ctx.stroke()
    ctx.set_line_width(ARM_T - 6); ctx.set_source_rgb(0.72, 0.70, 0.73)
    ctx.move_to(*a); ctx.line_to(*b); ctx.stroke()


def gear(ctx, x, y, ang):
    ctx.new_path(); ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    teeth, r1, r2 = 12, 24, 33
    for k in range(teeth * 2):
        a = k * math.pi / teeth
        r = r2 if k % 2 == 0 else r1
        ctx.line_to(r * math.cos(a - 0.12), r * math.sin(a - 0.12))
        ctx.line_to(r * math.cos(a + 0.12), r * math.sin(a + 0.12))
    ctx.close_path()
    ctx.set_source_rgb(0.88, 0.86, 0.88); ctx.fill_preserve()
    ctx.set_line_width(2); ctx.set_source_rgb(0.5, 0.48, 0.5); ctx.stroke()
    ctx.set_source_rgb(0.55, 0.53, 0.56); ctx.arc(0, 0, 12, 0, 2 * math.pi); ctx.fill()
    ctx.restore()


def draw_ring(ctx, t):
    ctx.new_path(); ctx.set_line_width(3); ctx.set_source_rgb(0.95, 0.95, 0.95)
    if t < BREAK_T:
        ctx.arc(CX, CY, R, 0, 2 * math.pi); ctx.stroke()
        if t >= CRACK_T:                     # hairline cracks grow across the ring at each cut
            g = min(1.0, (t - CRACK_T) / (BREAK_T - CRACK_T))
            ctx.set_line_width(2)
            for i, fr in enumerate(FRAGS):
                if i / NFR > g * 1.4: continue
                a = fr['a0']; L = 26 * g
                x0, y0 = CX + math.cos(a) * R, CY + math.sin(a) * R
                ctx.move_to(x0 - math.cos(a) * L, y0 - math.sin(a) * L)
                ctx.line_to(x0 + math.cos(a + 0.25) * 6, y0 + math.sin(a + 0.25) * 6)
                ctx.line_to(x0 + math.cos(a) * L, y0 + math.sin(a) * L)
                ctx.stroke()
        return
    a = t - BREAK_T
    for fr in FRAGS:
        mid = 0.5 * (fr['a0'] + fr['a1'])
        ox = math.cos(mid) * fr['v'] * a + fr['drift'] * a
        oy = math.sin(mid) * fr['v'] * a + 0.5 * GRAV * a * a
        px, py = CX + math.cos(mid) * R, CY + math.sin(mid) * R
        ctx.save(); ctx.translate(px + ox, py + oy); ctx.rotate(fr['spin'] * a); ctx.translate(-px, -py)
        ctx.new_path(); ctx.arc(CX, CY, R, fr['a0'] + 0.01, fr['a1'] - 0.01); ctx.stroke()
        ctx.restore()


def draw(ctx, t):
    ctx.set_source_rgb(0, 0, 0); ctx.paint()
    draw_ring(ctx, t)
    for i in range(len(pos)):
        g_ = grow[i]; ball(ctx, pos[i, 0], pos[i, 1], PALETTE[col[i]], BR * (g_ * (2 - g_)))
    f = phi_at(t)
    squash = min(1.0, f / math.radians(45))
    for side in (0, 1):
        C = crush_point(side)
        for c, off in held[side]:
            p = C + off * squash
            ball(ctx, p[0], p[1], PALETTE[c], BR * (0.55 + 0.45 * squash))
    for side in (0, 1):
        gx = CX - R if side == 0 else CX + R
        ctx.save()
        if t > BREAK_T:                       # the pincers tumble away with the ring
            a = t - BREAK_T
            ctx.translate(gx + (-1 if side == 0 else 1) * 160 * a, CY + 0.5 * GRAV * a * a - 120 * a)
            ctx.rotate((-1.4 if side == 0 else 1.4) * a)
            ctx.translate(-gx, -CY)
        for G, E, T in pincer(t, side):
            bar(ctx, G, E); bar(ctx, E, T)
        gear(ctx, gx, CY, f * 2 * (1 if side == 0 else -1))
        ctx.restore()
    for (t0, x, y) in flash:
        a = t - t0
        if 0 <= a < 0.22:
            k = a / 0.22
            ctx.new_path(); ctx.set_line_width(6 * (1 - k)); ctx.set_source_rgba(1, 1, 1, 1 - k)
            ctx.arc(x, y, 18 + 70 * k, 0, 2 * math.pi); ctx.stroke()


def main():
    preview = '--preview' in sys.argv
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    nf = int(DUR * FPS)
    proc = None
    if not preview:
        proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra',
                                 '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264',
                                 '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', 'video.mp4'],
                                stdin=subprocess.PIPE)
    for f in range(nf):
        t0 = f / FPS
        for s in range(SUB):
            step(t0 + s / (FPS * SUB), 1 / (FPS * SUB))
        draw(ctx, t0 + 1 / FPS)
        if proc:
            proc.stdin.write(surf.get_data())
        if preview and f % 24 == 0:
            surf.write_to_png(f'preview_{f // 24:03d}.png')
    if proc:
        proc.stdin.close(); proc.wait()
    json.dump(events, open('events.json', 'w'))
    cr = [e for e in events if e[1] == 'crush']
    print('done', len(pos), 'crushes:', [(round(e[0], 1), e[3]) for e in cr])


if __name__ == '__main__':
    main()
