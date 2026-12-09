"""Satisfying physics short: one ball in a ring, two spinning gear-arms.
Every arm hit splits a ball in two. At the end a green ball starts converting the rest.
Deterministic: same seed -> same video. Renders frames to ffmpeg, events to a WAV.

usage: python3 sim.py [--preview]   (preview = contact sheet of stills only)
"""
import math, sys, subprocess, json, wave
import numpy as np
import cairo
from scipy.spatial import cKDTree

W, H, FPS = 1080, 1920, 60
DUR = float(sys.argv[sys.argv.index('--dur') + 1]) if '--dur' in sys.argv else 18.0
SEED = int(sys.argv[sys.argv.index('--seed') + 1]) if '--seed' in sys.argv else 11
SUB = 4
CX, CY, R = W / 2, 1010, 440
BR = 11.0                      # ball radius
CAP = 900
SPEED = 520.0
GEAR_X = [CX - R, CX + R]
rng = np.random.default_rng(SEED)

PALETTE = [(0.20, 0.80, 0.25), (0.25, 0.60, 1.00), (0.52, 0.45, 1.00),
           (1.00, 0.27, 0.45), (0.95, 0.16, 0.10)]
GREEN = (0.15, 0.85, 0.20)

# arm shapes, in arm-local coords (x points into the arena), length units = px
SHAPES = {
    'V': [[(0, 0), (190, -120)], [(0, 0), (190, 120)]],
    'U': [[(40, -110), (40, 110)], [(40, -110), (190, -110)], [(40, 110), (190, 110)]],
    'D': [[(30, 0), (130, -100)], [(130, -100), (230, 0)], [(230, 0), (130, 100)], [(130, 100), (30, 0)]],
    'T': [[(0, 0), (150, 0)], [(150, -110), (150, 110)]],
    'L': [[(0, 0), (200, 0)], [(200, 0), (200, -120)]],
}
SEQ = ['D', 'V', 'U', 'D', 'T', 'V', 'L', 'U', 'D', 'T', 'V', 'U', 'D', 'L', 'T', 'V', 'U', 'D', 'V']
SHAPE_DT = 1.0                 # seconds per arm shape (2 beats at 120 BPM)
ARM_K = 1.35
ARM_T = 22.0                   # arm stroke thickness
INFECT_T = 10.5           # green takeover starts


def arm_state(t, side):
    """angle and angular velocity of arm on side 0 (left) / 1 (right)."""
    k = int(t / SHAPE_DT)
    base = 0.0 if side == 0 else math.pi
    w = (2.6 + 0.9 * math.sin(k * 1.7 + side)) * (1 if (k + side) % 2 == 0 else -1)
    ang = base + 0.55 * math.sin(t * 2.1 + side * 1.3) + w * 0.18 * math.sin(t * 3.0 + side)
    dang = 0.55 * 2.1 * math.cos(t * 2.1 + side * 1.3) + w * 0.18 * 3.0 * math.cos(t * 3.0 + side)
    return SEQ[k % len(SEQ)], ang, dang


def arm_segments(t, side):
    name, ang, dang = arm_state(t, side)
    gx, gy = GEAR_X[side], CY
    c, s = math.cos(ang), math.sin(ang)
    segs = []
    for (a, b) in SHAPES[name]:
        p = [(gx + c * x * ARM_K - s * y * ARM_K, gy + s * x * ARM_K + c * y * ARM_K) for (x, y) in (a, b)]
        segs.append(p)
    return name, segs, dang, (gx, gy)


# --- state
pos = np.array([[CX - 60, CY - 40]], float)
vel = np.array([[-SPEED * 0.95, SPEED * 0.3]])
col = np.array([0])                     # palette index, -1 = green infected
cool = np.array([0.0])                  # split cooldown
events = []                             # (t, kind, n)


def step(t, dt):
    global pos, vel, col, cool
    n = len(pos)
    pos += vel * dt
    cool -= dt
    # ring wall
    d = pos - (CX, CY)
    dist = np.hypot(d[:, 0], d[:, 1])
    out = dist > R - BR
    if out.any():
        nrm = d[out] / dist[out, None]
        pos[out] = (CX, CY) + nrm * (R - BR)
        vn = (vel[out] * nrm).sum(1)
        vel[out] -= 2 * np.maximum(vn, 0)[:, None] * nrm
        if n < 40:
            for _ in range(int(out.sum())):
                events.append((t, 'wall', n))
    # ball-ball soft collisions
    if n > 1:
        tree = cKDTree(pos)
        pr = tree.query_pairs(2 * BR, output_type='ndarray')
        if len(pr):
            i, j = pr[:, 0], pr[:, 1]
            dv = pos[j] - pos[i]
            dd = np.hypot(dv[:, 0], dv[:, 1]) + 1e-6
            nv = dv / dd[:, None]
            ov = (2 * BR - dd) * 0.5
            np.add.at(pos, i, -nv * ov[:, None])
            np.add.at(pos, j, nv * ov[:, None])
            rel = ((vel[j] - vel[i]) * nv).sum(1)
            m = rel < 0
            imp = (rel * m)[:, None] * nv
            np.add.at(vel, i, imp)
            np.add.at(vel, j, -imp)
            # infection
            if t >= INFECT_T:
                gi, gj = col[i] == -1, col[j] == -1
                mix = gi ^ gj
                rr_ = rng.random(len(i))
                spread = mix & (rr_ < 0.045)
                back = mix & (rr_ > 1 - 0.022)            # red fights back
                lost = np.unique(np.concatenate([i[back & gi], j[back & gj]]))
                newly = np.concatenate([j[spread & gi], i[spread & gj]])
                newly = np.unique(newly)
                newly = newly[col[newly] != -1]
                newly = np.setdiff1d(newly, lost)
                if len(lost) and (col == -1).sum() > len(lost) + 1:
                    col[lost] = len(PALETTE) - 1
                if len(newly):
                    col[newly] = -1
                    for _ in range(min(len(newly), 3)):
                        events.append((t, 'infect', int((col == -1).sum())))
    # arms
    hits = np.zeros(n, bool)
    for side in (0, 1):
        _, segs, dang, (gx, gy) = arm_segments(t, side)
        for (a, b) in segs:
            a = np.array(a); b = np.array(b)
            ab = b - a
            L2 = (ab ** 2).sum()
            u = np.clip(((pos - a) @ ab) / L2, 0, 1)
            q = a + u[:, None] * ab
            dv = pos - q
            dd = np.hypot(dv[:, 0], dv[:, 1]) + 1e-6
            hit = dd < BR + ARM_T / 2
            if hit.any():
                nv = dv[hit] / dd[hit, None]
                pos[hit] = q[hit] + nv * (BR + ARM_T / 2)
                rq = q[hit] - (gx, gy)
                vw = dang * np.stack([-rq[:, 1], rq[:, 0]], 1)    # arm surface velocity
                rv = vel[hit] - vw
                vn = (rv * nv).sum(1)
                rv -= 2 * np.minimum(vn, 0)[:, None] * nv
                vel[hit] = rv + vw
                hits |= hit
    # keep speed lively but bounded
    sp = np.hypot(vel[:, 0], vel[:, 1]) + 1e-6
    target = np.clip(sp, SPEED * 0.55, SPEED * 1.6)
    vel *= (target / sp)[:, None]
    # split on arm hit
    can = hits & (cool <= 0) & (col != -1)
    idx = np.nonzero(can)[0]
    room = CAP - n
    if t < INFECT_T and room > 0 and len(idx):
        idx = idx[:room]
        phase = min(int(t / (INFECT_T / len(PALETTE))), len(PALETTE) - 1)
        ang = rng.uniform(0.35, 0.8, len(idx)) * rng.choice([-1, 1], len(idx))
        c, s = np.cos(ang), np.sin(ang)
        v = vel[idx]
        nvl = np.stack([v[:, 0] * c - v[:, 1] * s, v[:, 0] * s + v[:, 1] * c], 1)
        newp = pos[idx] + nvl / (np.hypot(nvl[:, 0], nvl[:, 1])[:, None] + 1e-6) * BR * 0.9
        pos = np.vstack([pos, newp]); vel = np.vstack([vel, nvl])
        col[idx] = phase
        col = np.concatenate([col, np.full(len(idx), phase)])
        cd = 0.15 + 0.0003 * n
        cool[idx] = cd
        cool = np.concatenate([cool, np.full(len(idx), cd)])
        for _ in range(min(len(idx), 4)):
            events.append((t, 'split', len(pos)))
    elif t >= INFECT_T and not (col == -1).any():
        k = np.argsort(np.hypot(*(pos - (CX, CY)).T))[:3]
        col[k] = -1
        events.append((t, 'seed', n))


# --- drawing
def rr(ctx, pts, w, rgb):
    ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgb(*rgb)
    ctx.move_to(*pts[0]); ctx.line_to(*pts[1]); ctx.stroke()


def gear(ctx, x, y, ang):
    ctx.new_path(); ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    ctx.set_source_rgb(0.80, 0.78, 0.80)
    teeth, r1, r2 = 12, 22, 30
    for k in range(teeth * 2):
        a = k * math.pi / teeth
        r = r2 if k % 2 == 0 else r1
        ctx.line_to(r * math.cos(a - 0.12), r * math.sin(a - 0.12))
        ctx.line_to(r * math.cos(a + 0.12), r * math.sin(a + 0.12))
    ctx.close_path(); ctx.fill()
    ctx.set_source_rgb(0, 0, 0); ctx.arc(0, 0, 9, 0, 2 * math.pi); ctx.fill()
    ctx.restore()


def text_c(ctx, s, y, size, rgb, weight=cairo.FONT_WEIGHT_BOLD):
    ctx.select_font_face('Inter Display', cairo.FONT_SLANT_NORMAL, weight)
    ctx.set_font_size(size)
    xb, yb, tw, th, xa, ya = ctx.text_extents(s)
    ctx.move_to(W / 2 - tw / 2 - xb, y); ctx.set_source_rgb(*rgb); ctx.show_text(s); ctx.new_path()


def draw(ctx, t):
    ctx.set_source_rgb(0, 0, 0); ctx.paint()
    ctx.set_line_width(4); ctx.set_source_rgb(0.92, 0.92, 0.92)
    ctx.arc(CX, CY, R, 0, 2 * math.pi); ctx.stroke()
    for i in range(len(pos)):
        rgb = GREEN if col[i] == -1 else PALETTE[col[i]]
        ctx.set_source_rgb(*rgb)
        ctx.arc(pos[i, 0], pos[i, 1], BR, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.35)
        ctx.arc(pos[i, 0] - BR * 0.35, pos[i, 1] - BR * 0.35, BR * 0.32, 0, 2 * math.pi); ctx.fill()
    for side in (0, 1):
        _, segs, _, (gx, gy) = arm_segments(t, side)
        for sg in segs:
            rr(ctx, sg, ARM_T, (0.62, 0.60, 0.62))
            rr(ctx, sg, ARM_T - 8, (0.74, 0.72, 0.74))
        gear(ctx, gx, gy, t * (3 if side == 0 else -3))
    # header: counter
    n = len(pos); g = int((col == -1).sum())
    if t < INFECT_T:
        text_c(ctx, f'{n}', 330, 190, (1, 1, 1))
        text_c(ctx, 'shar' if n < 2 else 'ta shar', 405, 52, (0.6, 0.6, 0.6), cairo.FONT_WEIGHT_NORMAL)
        if t < 2.5:
            text_c(ctx, 'Har tegishda ikkiga bo‘linadi', 1640, 50, (1, 1, 1))
            text_c(ctx, 'Nechta bo‘ladi?', 1710, 50, (0.6, 0.6, 0.6), cairo.FONT_WEIGHT_NORMAL)
    else:
        text_c(ctx, f'{g}', 330, 190, GREEN)
        text_c(ctx, f'/ {n}', 405, 52, (0.6, 0.6, 0.6), cairo.FONT_WEIGHT_NORMAL)
        if t < DUR - 3.0:
            text_c(ctx, 'Yashil hammasini egallaydimi?', 1660, 50, (1, 1, 1))
        else:
            text_c(ctx, 'Yashilmi yoki qizil?', 1640, 56, (1, 1, 1))
            text_c(ctx, 'Kommentga yozing', 1715, 50, (0.6, 0.6, 0.6), cairo.FONT_WEIGHT_NORMAL)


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
    stills = []
    for f in range(nf):
        t0 = f / FPS
        for s in range(SUB):
            step(t0 + s / (FPS * SUB), 1 / (FPS * SUB))
        draw(ctx, t0 + 1 / FPS)
        if proc:
            proc.stdin.write(surf.get_data())
        if preview and f % 60 == 30:
            surf.write_to_png(f'preview_{f // 60:02d}.png'); stills.append(f)
        if f % 120 == 0:
            print(f'{t0:5.1f}s balls={len(pos)} green={(col == -1).sum()}', flush=True)
    if proc:
        proc.stdin.close(); proc.wait()
    json.dump(events, open('events.json', 'w'))
    print('done', len(pos), 'events', len(events))


if __name__ == '__main__':
    main()
