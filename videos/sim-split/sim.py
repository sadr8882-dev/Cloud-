"""Satisfying physics short: balls fly freely inside a ring. Two metal clamps on the
left and right edges move as exact mirror images: they aim at the balls, swing in and
squeeze. Every ball caught in the squeeze doubles, and the squeezed balls change colour.
Deterministic: same seed -> same video. Renders frames to ffmpeg, events to events.json.

usage: python3 sim.py [--preview] [--seed N] [--dur S]
"""
import math, sys, subprocess, json
import numpy as np
import cairo
from scipy.spatial import cKDTree

W, H, FPS = 1080, 1920, 60
arg = lambda k, d: type(d)(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
DUR = arg('--dur', 18.0)
SEED = arg('--seed', 3)
SUB = 4
CX, CY, R = W / 2, 1010, 440
BR = 10.0
CAP = 1000
SPEED = 430.0
PERIOD = 1.0                      # one squeeze per 2 beats at 120 BPM
ARM_T = 22.0
rng = np.random.default_rng(SEED)

PALETTE = [(0.20, 0.82, 0.28), (0.25, 0.60, 1.00), (0.55, 0.45, 1.00), (1.00, 0.30, 0.55),
           (0.96, 0.18, 0.12), (1.00, 0.55, 0.10), (1.00, 0.85, 0.15)]

# cup profiles, local frame: x from cup base toward the centre, y across. (x, half-width)
CUPS = {
    'U': [(0, 120), (120, 120)],
    'V': [(0, 70), (130, 155)],
    'F': [(0, 90), (60, 110), (125, 160)],        # flared bucket
    'S': [(0, 140), (115, 140)],                  # wide shallow
}
SEQ = ['U', 'V', 'F', 'U', 'S', 'V', 'F', 'U', 'V', 'S', 'F', 'U', 'V', 'F', 'S', 'U', 'V', 'F', 'U', 'V']


def ease(u):
    return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, u)))


class Clamp:
    """Mirror-symmetric clamp state; aim follows the balls, extension follows the beat."""
    def __init__(self):
        self.aim = 0.0            # angle of the left arm (rad); right arm mirrors it

    def update(self, t, dt, pos):
        k = int(t / PERIOD); u = (t % PERIOD) / PERIOD
        if u < 0.35 and len(pos):                 # re-aim only while open
            near = pos[np.abs(pos[:, 0] - CX) < R * 0.75]
            ty = np.median(near[:, 1]) if len(near) else np.median(pos[:, 1])
            target = math.atan2(ty - CY, R)
            target = max(-0.62, min(0.62, target))
            self.aim += (target - self.aim) * min(1.0, dt * 9)
        return k, u

    def geometry(self, t):
        """returns list of (side, segments, local frame) for both arms at time t."""
        k = int(t / PERIOD); u = (t % PERIOD) / PERIOD
        prof = CUPS[SEQ[k % len(SEQ)]]
        depth = prof[-1][0]
        reach = R / math.cos(self.aim) - depth - 14     # cup front meets the centre line
        rest = 70.0
        if u < 0.35:   e = rest
        elif u < 0.55: e = rest + (reach - rest) * ease((u - 0.35) / 0.20)
        elif u < 0.68: e = reach
        else:          e = rest + (reach - rest) * (1 - ease((u - 0.68) / 0.27))
        out = []
        for side in (0, 1):
            gx = CX - R if side == 0 else CX + R
            ang = self.aim if side == 0 else math.pi - self.aim
            c, s = math.cos(ang), math.sin(ang)
            def P(x, y):
                return (gx + c * x - s * y, CY + s * x + c * y)
            pts_top = [P(e + x, -h) for x, h in prof]
            pts_bot = [P(e + x, h) for x, h in prof]
            segs = [[P(0, 0), P(e, 0)], [pts_top[0], pts_bot[0]]]
            segs += [[pts_top[i], pts_top[i + 1]] for i in range(len(prof) - 1)]
            segs += [[pts_bot[i], pts_bot[i + 1]] for i in range(len(prof) - 1)]
            out.append((side, segs, (gx, ang, e, prof)))
        return out, u


def inside_cups(pos, geo):
    hit = np.zeros(len(pos), bool)
    for side, segs, (gx, ang, e, prof) in geo:
        c, s = math.cos(ang), math.sin(ang)
        d = pos - (gx, CY)
        lx = d[:, 0] * c + d[:, 1] * s - e
        ly = -d[:, 0] * s + d[:, 1] * c
        xs = [p[0] for p in prof]; hs = [p[1] for p in prof]
        hw = np.interp(lx, xs, hs)
        hit |= (lx > -BR) & (lx < xs[-1] + 8) & (np.abs(ly) < hw - BR * 0.3)
    return hit


# --- state
pos = np.array([[CX + 40, CY - 120]], float)
vel = np.array([[-SPEED * 0.5, SPEED * 0.86]])
col = np.array([0])
events = []
clamp = Clamp()
prev_geo = None
squeezed_k = -1


def seg_arrays(geo):
    A, B = [], []
    for _, segs, _ in geo:
        for a, b in segs:
            A.append(a); B.append(b)
    return np.array(A), np.array(B)


def step(t, dt):
    global pos, vel, col, prev_geo, squeezed_k
    k, u = clamp.update(t, dt, pos)
    geo, u = clamp.geometry(t)
    A, B = seg_arrays(geo)
    if prev_geo is None or len(prev_geo[0]) != len(A):
        pA, pB = A, B
    else:
        pA, pB = prev_geo
    prev_geo = (A, B)
    n = len(pos)
    pos += vel * dt
    # ring
    d = pos - (CX, CY)
    dist = np.hypot(d[:, 0], d[:, 1])
    out = dist > R - BR
    if out.any():
        nrm = d[out] / dist[out, None]
        pos[out] = (CX, CY) + nrm * (R - BR)
        vn = (vel[out] * nrm).sum(1)
        vel[out] -= 2 * np.maximum(vn, 0)[:, None] * nrm
        if n < 30:
            for _ in range(int(out.sum())):
                events.append((t, 'wall', n))
    # balls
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
            imp = (rel * (rel < 0))[:, None] * nv
            np.add.at(vel, i, imp)
            np.add.at(vel, j, -imp)
    # metal arms (moving segments)
    for s in range(len(A)):
        a, b, pa, pb = A[s], B[s], pA[s], pB[s]
        ab = b - a
        L2 = (ab ** 2).sum() + 1e-9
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
            rv -= 2 * np.minimum(vn, 0)[:, None] * nv
            vel[hit] = rv + vw
    sp = np.hypot(vel[:, 0], vel[:, 1]) + 1e-6
    vel *= (np.clip(sp, SPEED * 0.6, SPEED * 2.2) / sp)[:, None]
    # the squeeze: at full close, every ball inside the cups doubles and changes colour
    if u >= 0.60 and squeezed_k != k:
        squeezed_k = k
        idx = np.nonzero(inside_cups(pos, geo))[0]
        idx = idx[:max(0, CAP - n)]
        if len(idx):
            col[idx] = (col[idx] + 1) % len(PALETTE)
            ang = rng.uniform(0, 2 * np.pi, len(idx))
            off = np.stack([np.cos(ang), np.sin(ang)], 1) * BR * 0.8
            newp = pos[idx] + off
            pos[idx] -= off
            nvl = np.stack([np.cos(ang + 1.6), np.sin(ang + 1.6)], 1) * SPEED
            pos = np.vstack([pos, newp]); vel = np.vstack([vel, nvl])
            col = np.concatenate([col, col[idx]])
        events.append((t, 'squeeze', len(pos), int(len(idx))))
        prev_geo = None


# --- drawing
def line(ctx, a, b, w, rgb):
    ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgb(*rgb); ctx.move_to(*a); ctx.line_to(*b); ctx.stroke()


def gear(ctx, x, y, ang):
    ctx.new_path(); ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    ctx.set_source_rgb(0.82, 0.80, 0.82)
    teeth, r1, r2 = 12, 22, 31
    for k in range(teeth * 2):
        a = k * math.pi / teeth
        r = r2 if k % 2 == 0 else r1
        ctx.line_to(r * math.cos(a - 0.12), r * math.sin(a - 0.12))
        ctx.line_to(r * math.cos(a + 0.12), r * math.sin(a + 0.12))
    ctx.close_path(); ctx.fill()
    ctx.set_source_rgb(0, 0, 0); ctx.arc(0, 0, 9, 0, 2 * math.pi); ctx.fill()
    ctx.restore()


def text_c(ctx, s, y, size, rgb, weight=cairo.FONT_WEIGHT_BOLD):
    ctx.new_path()
    ctx.select_font_face('Inter Display', cairo.FONT_SLANT_NORMAL, weight)
    ctx.set_font_size(size)
    xb, yb, tw, th, xa, ya = ctx.text_extents(s)
    ctx.move_to(W / 2 - tw / 2 - xb, y); ctx.set_source_rgb(*rgb); ctx.show_text(s); ctx.new_path()


def draw(ctx, t):
    ctx.set_source_rgb(0, 0, 0); ctx.paint()
    ctx.set_line_width(4); ctx.set_source_rgb(0.92, 0.92, 0.92)
    ctx.new_path(); ctx.arc(CX, CY, R, 0, 2 * math.pi); ctx.stroke()
    for i in range(len(pos)):
        ctx.set_source_rgb(*PALETTE[col[i]])
        ctx.arc(pos[i, 0], pos[i, 1], BR, 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.35)
        ctx.arc(pos[i, 0] - BR * 0.35, pos[i, 1] - BR * 0.35, BR * 0.32, 0, 2 * math.pi); ctx.fill()
    geo, u = clamp.geometry(t)
    for side, segs, (gx, ang, e, prof) in geo:
        for a, b in segs:
            line(ctx, a, b, ARM_T, (0.58, 0.57, 0.60))
        for a, b in segs:
            line(ctx, a, b, ARM_T - 9, (0.76, 0.75, 0.78))
        gear(ctx, gx, CY, (e / 30.0) * (1 if side == 0 else -1))
    for e in events[::-1]:
        if e[1] != 'squeeze':
            continue
        age = t - e[0]
        if 0 <= age < 0.45 and e[3] > 0:
            a = 1 - age / 0.45
            ctx.new_path()
            ctx.select_font_face('Inter Display', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            ctx.set_font_size(70 + 30 * (1 - a))
            msg = '×2'
            xb, yb, tw, th, _, _ = ctx.text_extents(msg)
            my = CY + R * math.tan(clamp.aim) - 205 - 50 * (1 - a)
            ctx.move_to(CX - tw / 2 - xb, my); ctx.set_source_rgba(1, 1, 1, a); ctx.show_text(msg); ctx.new_path()
        break
    n = len(pos)
    text_c(ctx, f'{n}', 330, 190, (1, 1, 1))
    text_c(ctx, 'ball' if n == 1 else 'balls', 405, 52, (0.6, 0.6, 0.6), cairo.FONT_WEIGHT_NORMAL)
    if t < 3.0:
        text_c(ctx, 'Every squeeze doubles them', 1640, 52, (1, 1, 1))
        text_c(ctx, 'and changes their colour', 1712, 46, (0.6, 0.6, 0.6), cairo.FONT_WEIGHT_NORMAL)
    elif t > DUR - 3.0:
        text_c(ctx, 'How many after the next squeeze?', 1640, 50, (1, 1, 1))
        text_c(ctx, 'Comment your guess', 1712, 46, (0.6, 0.6, 0.6), cairo.FONT_WEIGHT_NORMAL)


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
        if preview and f % 30 == 18:
            surf.write_to_png(f'preview_{f // 30:02d}.png')
    if proc:
        proc.stdin.close(); proc.wait()
    json.dump(events, open('events.json', 'w'))
    sq = [e for e in events if e[1] == 'squeeze']
    print('done', len(pos), 'squeezes:', [(round(e[0], 1), e[3]) for e in sq])


if __name__ == '__main__':
    main()
