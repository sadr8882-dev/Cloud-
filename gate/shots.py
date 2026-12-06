# THE GATE — timeline. Builds the scene (build.py) and defines apply(t), which sets every object for time t (seconds).
# usage:  blender -b -P shots.py -- render OUT_DIR [scale spp first last]     (resumable full render)
#         blender -b -P shots.py -- still OUT.jpg t [scale spp]                (one test frame)
import bpy, math, sys, os, random, time
from mathutils import Vector, Euler, Matrix, Quaternion
__file__ = os.path.abspath(__file__) if '__file__' in dir() else '/home/user/Cloud-/gate/shots.py'
HERE = os.path.dirname(__file__)
exec(open(HERE + '/build.py').read())

END = 56.0
NF = int(END * FPS)
PI = math.pi

def seg(t, a, b): return 0.0 if t <= a else 1.0 if t >= b else (t - a) / (b - a)
def ease(x): return x * x * (3 - 2 * x)
def eo(x): return 1 - (1 - x) ** 3
def ei(x): return x ** 3
def lerp(a, b, k): return a + (b - a) * k
def lv(a, b, k): return Vector(a).lerp(Vector(b), k)
def nz(t, sd): return math.sin(t * 1.13 + sd * 3.1) * .5 + math.sin(t * .71 + sd * 7.7) * .3 + math.sin(t * 2.33 + sd * 1.9) * .2
def fwd(h): return Vector((math.sin(h), -math.cos(h), 0))
def heading_to(a, b): d = Vector(b) - Vector(a); return math.atan2(d.x, -d.y)
def flick(t, sd=0): return .6 + .4 * math.sin(t * 37 + sd) * math.sin(t * 23 + sd * 2)

# ------------------------------------------------------------------ build
s = reset(); render_setup(s)
grass, rockm, cob = build_island(); V = build_village(); build_sky(); F = build_fx(); moon = lights()
kai = kai_build(); kn = knight_build(); dk = knight_build('dk', .92, faces=('old_tired',))
for o in dk.hair: o.hide_render = True
stone_sword = empty('stone_sword', (0, 0, 1.95)); stone_sword.rotation_euler = (PI, 0, 0)
sword_build('stone', stone_sword, (.25, .6, 1.0), bpy.data.materials['kai_gold'], length=1.35 * kai.sc)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam
cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36; cam.data.clip_end = 2000
s.frame_start, s.frame_end = 0, NF - 1
VT = {'v1': .6, 'v2': 9.6, 'v3': 16.6, 'v4': 40.8, 'v5': 43.8, 'k1': 46.6, 'v6': 51.0}   # mirrored in audio/mix.py
ALTAR = Vector((0, 0, 0)); LAND = Vector((0, -6.5, 0)); CLIFF = Vector((.4, 19.4, 0))

DEF_SW = (-.1, -.85, -.5)   # 'sw' = sword blade direction in Kai's body frame (forward -Y, his right -X, up +Z)
# ------------------------------------------------------------------ poses (joint -> euler). forward swing = -X; L arm out = -Y rot; R arm out = +Y
def mix(a, b, k):
    out = {}
    for j in set(a) | set(b):
        z = 0.0 if j == 'hz' else (DEF_SW if j == 'sw' else (0, 0, 0)); va, vb = a.get(j, z), b.get(j, z)
        out[j] = tuple(lerp(x, y, k) for x, y in zip(va, vb)) if isinstance(va, tuple) else lerp(va, vb, k)
    return out
def keys(t, ks, f=ease):
    if t <= ks[0][0]: return dict(ks[0][1])
    for (t0, a), (t1, b) in zip(ks, ks[1:]):
        if t < t1: return mix(a, b, f(seg(t, t0, t1)))
    return dict(ks[-1][1])
def add(*ps):
    out = {}
    for p in ps:
        for j, v in p.items():
            o = out.get(j, (0, 0, 0) if isinstance(v, tuple) else 0)
            out[j] = tuple(x + y for x, y in zip(o, v)) if isinstance(v, tuple) else o + v
    return out

IDLE = {'shL': (0, -.08, 0), 'shR': (0, .08, 0), 'elL': (-.15, 0, 0), 'elR': (-.15, 0, 0)}
def breathe(t, a=1.0): b = math.sin(t * 2.2) * .03 * a; return {'waist': (b * .5, 0, 0), 'neck': (-b * .5, 0, 0), 'shL': (0, -b, 0), 'shR': (0, b, 0)}
def cycle(ph, A=.7, B=.6, knee=.9, run=False):
    sn = math.sin(ph); cs = math.cos(ph)
    P = {'hpL': (-A * sn, 0, 0), 'hpR': (A * sn, 0, 0),
         'knL': (knee * max(0, cs) + (.25 if run else .08), 0, 0), 'knR': (knee * max(0, -cs) + (.25 if run else .08), 0, 0),
         'anL': (-.15 * sn, 0, 0), 'anR': (.15 * sn, 0, 0),
         'shL': (B * sn, -.1, 0), 'shR': (-B * sn, .1, 0), 'elL': (-(.9 if run else .25), 0, 0), 'elR': (-(.9 if run else .25), 0, 0),
         'waist': ((-.3 if run else -.04), math.sin(ph) * .06, 0), 'neck': ((.2 if run else .03), 0, 0), 'hz': -abs(math.sin(ph)) * (.08 if run else .03)}
    return P
def wind_tail(t, n, base, amp, sp, prefix):
    return {f'{prefix}{i}': (base + amp * math.sin(t * sp - i * .9) * (1 + i * .3), .25 * amp * math.sin(t * sp * .7 - i), 0) for i in range(n)}

# Kai poses (sword in the right hand)
GUARD = {'sw': (.25, -.6, .76), 'shR': (-.9, .25, .3), 'elR': (-.9, 0, 0), 'wrR': (-.4, 0, 0), 'shL': (-.6, -.2, -.3), 'elL': (-1.1, 0, 0),
         'hpL': (-.35, 0, -.1), 'hpR': (.3, 0, .1), 'knL': (.4, 0, 0), 'knR': (.5, 0, 0), 'waist': (-.12, 0, -.25), 'neck': (0, 0, .2), 'hz': -.12}
BLOCK_HI = {'sw': (.85, -.1, .5), 'shR': (-2.6, .5, 0), 'elR': (-.6, 0, 0), 'wrR': (0, 0, 1.5), 'shL': (-2.6, -.5, 0), 'elL': (-.6, 0, 0),
            'hpL': (-.5, 0, 0), 'hpR': (.4, 0, 0), 'knL': (.7, 0, 0), 'knR': (.9, 0, 0), 'waist': (.1, 0, 0), 'neck': (-.35, 0, 0), 'hz': -.3}
SLASH_A = {'sw': (-.35, .45, .82), 'shR': (-2.4, -.4, .6), 'elR': (-.3, 0, 0), 'wrR': (-.3, 0, 0), 'shL': (-.4, -.6, 0), 'elL': (-.8, 0, 0), 'waist': (.05, 0, .5), 'neck': (0, 0, -.3),
           'hpL': (-.5, 0, 0), 'hpR': (.4, 0, 0), 'knL': (.5, 0, 0), 'knR': (.6, 0, 0), 'hz': -.15}
SLASH_B = {'sw': (.8, -.55, -.2), 'shR': (-1.0, .9, -.4), 'elR': (-.1, 0, 0), 'wrR': (.3, 0, 0), 'shL': (.3, -.5, 0), 'elL': (-.5, 0, 0), 'waist': (-.35, 0, -.6), 'neck': (0, 0, .4),
           'hpL': (-.8, 0, 0), 'hpR': (.6, 0, 0), 'knL': (.8, 0, 0), 'knR': (.5, 0, 0), 'hz': -.3}
RAISE = {'sw': (0, -.05, 1), 'shR': (-3.0, .05, 0), 'elR': (-.05, 0, 0), 'wrR': (-1.4, 0, 0), 'shL': (-.3, -.7, 0), 'elL': (-.6, 0, 0), 'waist': (.12, 0, 0), 'neck': (-.5, 0, 0),
         'hpL': (-.15, 0, -.15), 'hpR': (.1, 0, .15), 'knL': (.15, 0, 0), 'knR': (.15, 0, 0)}
CROUCH = {'sw': (.25, -.7, .65), 'hpL': (-1.2, 0, -.1), 'hpR': (-1.2, 0, .1), 'knL': (1.9, 0, 0), 'knR': (1.9, 0, 0), 'anL': (-.6, 0, 0), 'anR': (-.6, 0, 0), 'waist': (-.5, 0, 0), 'hz': -.55,
          'shL': (-.6, -.3, 0), 'shR': (-.6, .3, 0), 'elL': (-.8, 0, 0), 'elR': (-.8, 0, 0)}
TUCK = {'sw': (0, -.35, .94), 'hpL': (-1.9, 0, 0), 'hpR': (-1.9, 0, 0), 'knL': (2.3, 0, 0), 'knR': (2.3, 0, 0), 'waist': (-.6, 0, 0), 'neck': (.4, 0, 0),
        'shL': (-1.2, -.3, 0), 'shR': (-1.0, .3, 0), 'elL': (-1.2, 0, 0), 'elR': (-1.0, 0, 0)}
THROWN = {'sw': (-.4, .2, .9), 'hpL': (-.6, 0, -.2), 'hpR': (-.2, 0, .2), 'knL': (.9, 0, 0), 'knR': (.5, 0, 0), 'waist': (.5, 0, 0), 'neck': (.4, 0, 0),
          'shL': (-2.0, -.8, 0), 'shR': (-1.6, .9, 0), 'elL': (-.3, 0, 0), 'elR': (-.3, 0, 0)}
PULL = {'sw': (0, -.12, -1), 'shR': (-1.5, 0, .78), 'elR': (-.2, 0, 0), 'wrR': (-.4, 0, 0), 'shL': (-1.5, 0, -.78), 'elL': (-.2, 0, 0),
        'hpL': (-.25, 0, 0), 'hpR': (.15, 0, 0), 'knL': (.45, 0, 0), 'knR': (.35, 0, 0), 'waist': (.12, 0, 0), 'neck': (.2, 0, 0), 'hz': -.12}
PULL_UP = {'sw': (0, -.12, 1), 'shR': (-2.9, 0, .45), 'elR': (-.2, 0, 0), 'wrR': (-.4, 0, 0), 'shL': (-2.8, 0, -.45), 'elL': (-.25, 0, 0), 'waist': (.2, 0, 0), 'neck': (-.35, 0, 0),
           'hpL': (-.1, 0, 0), 'hpR': (.05, 0, 0)}
POINT = {'sw': (0, -1, .08), 'shR': (-1.5, .1, .1), 'elR': (-.05, 0, 0), 'wrR': (-1.55, 0, 0), 'shL': (.1, -.25, 0), 'elL': (-.4, 0, 0), 'hpL': (-.35, 0, -.1), 'hpR': (.3, 0, .1),
         'knL': (.3, 0, 0), 'knR': (.3, 0, 0), 'waist': (-.05, 0, -.2), 'neck': (0, 0, .2), 'hz': -.06}
SPIN = {'sw': (-1, -.1, .05), 'shR': (-.1, 1.45, 0), 'elR': (-.05, 0, 0), 'shL': (-1.3, -.2, -.7), 'elL': (-1.7, 0, 0),
        'hpL': (-.5, 0, -.05), 'hpR': (.15, 0, .05), 'knL': (1.3, 0, 0), 'knR': (.25, 0, 0), 'neck': (-.2, 0, 0), 'waist': (-.1, 0, 0)}
HERO = {'sw': (-.55, .8, -.12), 'shR': (-.1, 1.2, 0), 'elR': (-.2, 0, 0), 'shL': (-1.25, -.15, 0), 'elL': (-.15, 0, 0),
        'hpL': (-1.5, 0, -.15), 'hpR': (-.15, 0, .1), 'knL': (1.7, 0, 0), 'knR': (2.2, 0, 0), 'anL': (-.3, 0, 0), 'anR': (.4, 0, 0),
        'waist': (-.55, 0, 0), 'neck': (-.5, 0, 0), 'hz': -.62}
LOOK_BACK = {'waist': (0, 0, .6), 'neck': (-.35, 0, .9), 'shL': (-.3, -.1, 0), 'elL': (-.8, 0, 0)}
LANTERN = {'shL': (-.55, -.05, 0), 'elL': (-.9, 0, 0), 'wrL': (1.4, 0, 0)}
# knight poses
K_STAND = {'sw': (-.25, -.85, -.45), 'shR': (-.25, .2, 0), 'elR': (-.3, 0, 0), 'wrR': (-.2, 0, 0), 'shL': (0, -.2, 0), 'elL': (-.2, 0, 0)}
K_LAND = {'sw': (0, -.5, -.85), 'hpL': (-1.45, 0, -.15), 'hpR': (.55, 0, .2), 'knL': (1.55, 0, 0), 'knR': (2.15, 0, 0), 'anL': (-.1, 0, 0), 'anR': (-.6, 0, 0), 'hz': -.62,
          'waist': (-.55, 0, 0), 'neck': (.35, 0, 0), 'shL': (-1.1, -.4, 0), 'elL': (-.2, 0, 0), 'shR': (.4, .6, 0), 'elR': (-.3, 0, 0), 'wrR': (0, 0, 0)}
K_FALL = {'sw': (0, .3, .95), 'hpL': (-.6, 0, -.2), 'hpR': (.2, 0, .2), 'knL': (.8, 0, 0), 'knR': (.6, 0, 0), 'shL': (-.3, -1.1, 0), 'shR': (-.3, 1.1, 0), 'elL': (-.3, 0, 0), 'elR': (-.3, 0, 0), 'waist': (-.2, 0, 0)}
K_OVER_A = {'sw': (0, .45, .9), 'shR': (-3.1, .1, .2), 'elR': (-.5, 0, 0), 'wrR': (-.6, 0, 0), 'shL': (-2.9, -.2, -.2), 'elL': (-.6, 0, 0), 'waist': (.25, 0, 0), 'neck': (-.2, 0, 0),
            'hpL': (-.4, 0, 0), 'hpR': (.3, 0, 0), 'knL': (.3, 0, 0), 'knR': (.4, 0, 0)}
K_OVER_B = {'sw': (0, -.97, -.22), 'shR': (-1.25, .1, 0), 'elR': (-.1, 0, 0), 'wrR': (-.2, 0, 0), 'shL': (-1.2, -.1, 0), 'elL': (-.2, 0, 0), 'waist': (-.45, 0, 0), 'neck': (.15, 0, 0),
            'hpL': (-.7, 0, 0), 'hpR': (.5, 0, 0), 'knL': (.7, 0, 0), 'knR': (.5, 0, 0), 'hz': -.2}
K_SWEEP_A = {'sw': (-.9, -.35, .05), 'shR': (-1.4, -.2, 1.3), 'elR': (-.3, 0, 0), 'wrR': (-1.0, 0, 0), 'shL': (-.3, -.4, 0), 'elL': (-.5, 0, 0), 'waist': (0, 0, 1.0), 'neck': (0, 0, -.7), 'hpL': (-.3, 0, 0), 'hpR': (.3, 0, 0), 'knL': (.4, 0, 0), 'knR': (.4, 0, 0), 'hz': -.15}
K_SWEEP_B = {'sw': (.9, -.35, .05), 'shR': (-1.4, .4, -1.3), 'elR': (-.1, 0, 0), 'wrR': (-1.0, 0, 0), 'shL': (-.3, -.4, 0), 'elL': (-.5, 0, 0), 'waist': (0, 0, -1.0), 'neck': (0, 0, .7), 'hpL': (-.3, 0, 0), 'hpR': (.3, 0, 0), 'knL': (.4, 0, 0), 'knR': (.4, 0, 0), 'hz': -.2}
K_SLAM = {'sw': (0, -.5, -.85), 'shR': (-1.0, .05, 0), 'elR': (0, 0, 0), 'wrR': (.45, 0, 0), 'shL': (-1.0, -.05, 0), 'elL': (0, 0, 0), 'waist': (-.75, 0, 0), 'neck': (.1, 0, 0),
          'hpL': (-1.0, 0, 0), 'hpR': (.3, 0, 0), 'knL': (1.2, 0, 0), 'knR': (1.1, 0, 0), 'hz': -.45}
K_KNEEL = {'hpL': (-.05, 0, 0), 'hpR': (-.05, 0, 0), 'knL': (1.55, 0, 0), 'knR': (1.55, 0, 0), 'anL': (.3, 0, 0), 'anR': (.3, 0, 0), 'hz': -.62,
           'waist': (-.45, 0, 0), 'neck': (.45, 0, 0), 'shL': (-.35, -.1, 0), 'shR': (-.25, .1, 0), 'elL': (-.5, 0, 0), 'elR': (-.4, 0, 0)}
K_KNEEL_UP = dict(K_KNEEL, waist=(.0, 0, 0), neck=(-.15, 0, 0))
K_HIT = {'shL': (-1.0, -1.2, 0), 'shR': (-.6, 1.2, 0), 'elL': (-.4, 0, 0), 'elR': (-.4, 0, 0), 'waist': (.55, 0, 0), 'neck': (-.4, 0, 0), 'hpL': (-.7, 0, 0), 'hpR': (.2, 0, 0), 'knL': (.6, 0, 0), 'knR': (.3, 0, 0), 'hz': -.2}
D_FLOAT = {'shL': (0, -.5, 0), 'shR': (0, .5, 0), 'elL': (-.2, 0, 0), 'elR': (-.2, 0, 0), 'hpL': (.1, 0, 0), 'hpR': (.1, 0, 0), 'knL': (.25, 0, 0), 'knR': (.3, 0, 0), 'anL': (.5, 0, 0), 'anR': (.5, 0, 0), 'neck': (-.4, 0, 0)}

# ------------------------------------------------------------------ deterministic particle bursts
BURSTS = []   # (t0, kind, pos, n, speed, life, grav, dir, spread, seed, size)
def burst(t0, kind, pos, n, speed, life, grav=-9.8, dirv=(0, 0, 1), spread=1.0, size=1.0):
    BURSTS.append((t0, kind, Vector(pos), n, speed, life, grav, Vector(dirv).normalized(), spread, len(BURSTS) * 7 + 3, size))
SWIRLS = []  # (t0, t1, center, n, radius, rise, size, seed)
def swirl(t0, t1, c, n, radius, rise, size): SWIRLS.append((t0, t1, Vector(c), n, radius, rise, size, len(SWIRLS) * 5 + 1))
def particles(t):
    out = {k: [] for k in ('spark', 'bspark', 'rspark', 'debris', 'dust', 'smoke')}
    for t0, t1, c, n, radius, rise, size, sd in SWIRLS:
        if not (t0 <= t < t1 + 1.0): continue
        rr = random.Random(sd); env = seg(t, t0, t0 + .6) * (1 - seg(t, t1, t1 + 1.0))
        for i in range(n):
            ph = rr.uniform(0, 6.28); z0 = rr.uniform(0, 2.2); w = rr.uniform(2.5, 4.5); r = radius * rr.uniform(.6, 1.2) * (1.4 - .5 * env)
            a = ph + w * (t - t0); z = (z0 + rise * (t - t0)) % 2.6
            p = c + Vector((math.cos(a) * r, math.sin(a) * r, z))
            out['smoke'].append((p, size * rr.uniform(.6, 1.1) * env * math.sin(min(1, z / 2.6) * PI) ** .5, ph + t))
    for t0, kind, pos, n, speed, life, grav, d, spread, sd, size in BURSTS:
        dt = t - t0
        if dt < 0 or dt > life * 1.6: continue
        rr = random.Random(sd)
        for i in range(n):
            u = Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))).normalized()
            v = (d + u * spread).normalized() * speed * rr.uniform(.35, 1.0)
            lf = life * rr.uniform(.5, 1.0); sz = size * rr.uniform(.5, 1.2); ph = rr.uniform(0, 6.28)
            if dt > lf: continue
            k = dt / lf
            if kind in ('dust', 'smoke'):
                drag = (1 - math.exp(-dt * 2.5)) / 2.5
                p = pos + v * drag + Vector((0, 0, .5 * dt * (.6 if kind == 'dust' else 1.0)))
                out[kind].append((p, sz * (.25 + .7 * eo(k)) * (1 - k ** 3), ph))
            else:
                p = pos + v * dt + Vector((0, 0, .5 * grav * dt * dt))
                vel = v + Vector((0, 0, grav * dt))
                if kind == 'debris':
                    if p.z < sz * .15: p.z = sz * .15; vel = Vector((0, 0, 0))
                    out[kind].append((p, sz * .25, ph + dt * 6 * (1 - min(1, dt)), vel))
                else:
                    out[kind].append((p, vel, sz * (1 - k)))
    return out

def set_mesh(o, verts, faces, uvs=None, fade=None, smooth=False):
    old = o.data; me = bpy.data.meshes.new(o.name + '_m'); me.from_pydata(verts, [], faces)
    for m in old.materials: me.materials.append(m)
    if o.name in ('dust', 'smoke') or smooth: me.shade_smooth()
    if uvs and faces:
        ul = me.uv_layers.new(name='UVMap')
        for lp in me.loops: ul.data[lp.index].uv = uvs[lp.vertex_index]
    if fade is not None and faces:
        at = me.attributes.new('fade', 'FLOAT', 'POINT')
        at.data.foreach_set('value', fade)
    o.data = me; bpy.data.meshes.remove(old)

def streak_geo(items, width=.025, stretch=.035):
    vs, fs = [], []
    for p, vel, sz in items:
        L = max(.06, vel.length * stretch) * (.5 + sz); dirv = vel.normalized() if vel.length > 1e-4 else Vector((0, 0, 1))
        a = p - dirv * L * .5; b = p + dirv * L * .5
        side = dirv.cross(Vector((0, 0, 1))); side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0))
        up = side.cross(dirv).normalized(); w = width * (.4 + sz)
        for ax in (side, up):
            i = len(vs); vs += [a - ax * w, a + ax * w, b + ax * w, b - ax * w]; fs.append((i, i + 1, i + 2, i + 3))
    return vs, fs
ICO = None
def blob_geo(items, sub=1):
    global ICO
    if ICO is None:
        import bmesh as bm_
        b = bm_.new(); bm_.ops.create_icosphere(b, subdivisions=sub, radius=1); ICO = ([v.co.copy() for v in b.verts], [[v.index for v in f.verts] for f in b.faces]); b.free()
    vs, fs = [], []
    for it in items:
        p, r, ph = it[0], it[1], it[2]
        if r <= .001: continue
        i = len(vs); rot = Euler((ph, ph * .7, ph * 1.3)).to_matrix()
        vs += [p + rot @ Vector((c.x * r, c.y * r, c.z * r * .8)) for c in ICO[0]]; fs += [tuple(i + j for j in f) for f in ICO[1]]
    return vs, fs
def cube_geo(items):
    vs, fs = [], []
    for p, r, ph, vel in items:
        v, f = cube_data(r * 2, r * 1.6, r * 1.3); rot = Euler((ph, ph * .6, ph * 1.4)).to_matrix(); i = len(vs)
        vs += [p + rot @ Vector(c) for c in v]; fs += [tuple(i + j for j in q) for q in f]
    return vs, fs

# ------------------------------------------------------------------ lightning
BOLTS = []   # (t0, dur, a, b, seed, width)
def bolt(t0, a, b, dur=.35, width=.12, branches=3): BOLTS.append((t0, dur, Vector(a), Vector(b), len(BOLTS) * 13 + 5, width, branches))
def bolt_path(a, b, rr, n=14, jag=.12):
    d = b - a; L = d.length; side = d.cross(Vector((0, 0, 1))); side = side.normalized() if side.length > .01 else Vector((1, 0, 0)); up = side.cross(d).normalized()
    pts = [a]
    for i in range(1, n):
        k = i / n; off = (side * rr.gauss(0, 1) + up * rr.gauss(0, 1)) * L * jag * math.sin(k * PI)
        pts.append(a + d * k + off)
    pts.append(b); return pts
def bolts_geo(t):
    vs, fs = [], []; mx = 0
    for t0, dur, a, b, sd, w, nb in BOLTS:
        dt = t - t0
        if not (0 <= dt < dur): continue
        on = 1.0 if dt < .06 else (1.0 if math.sin(dt * 90 + sd) > -.2 else 0.0); mx = max(mx, on * (1 - dt / dur * .5))
        if not on: continue
        rr = random.Random(sd + int(dt * 20)); main = bolt_path(a, b, rr)
        paths = [(main, w)]
        for j in range(nb):
            st = rr.randint(2, len(main) - 4); p0 = main[st]; dirv = (main[st + 1] - main[st - 1]).normalized()
            q = p0 + (dirv + Vector((rr.gauss(0, .6), rr.gauss(0, .6), rr.gauss(0, .3)))).normalized() * (b - a).length * rr.uniform(.12, .25)
            paths.append((bolt_path(p0, q, rr, 6, .18), w * .5))
        for pts, ww in paths:
            for p, q in zip(pts, pts[1:]):
                dd = (q - p).normalized(); sd_ = dd.cross(Vector((0, 0, 1))); sd_ = sd_.normalized() if sd_.length > .01 else Vector((1, 0, 0)); up = sd_.cross(dd)
                for ax in (sd_, up):
                    i = len(vs); vs += [p - ax * ww, p + ax * ww, q + ax * ww, q - ax * ww]; fs.append((i, i + 1, i + 2, i + 3))
    return vs, fs, mx

# ------------------------------------------------------------------ shockwaves, shakes, flashes
WAVES = []   # (t0, name, pos, r0, r1, dur, z_scale)
def wave(t0, name, pos, r1, dur=.6, r0=.3, zs=1.0): WAVES.append((t0, name, Vector(pos), r0, r1, dur, zs))
SHAKES = []  # (t0, amp, dur)
def shake(t0, amp, dur=.6): SHAKES.append((t0, amp, dur))
def shake_at(t):
    a = 0
    for t0, amp, dur in SHAKES:
        if t0 <= t < t0 + dur: a += amp * (1 - (t - t0) / dur) ** 2
    return a

# ------------------------------------------------------------------ the story beats (events)
# opening storm: distant lightning
for t0, a, b in [(2.0, (-60, 80, 50), (-55, 70, -10)), (4.3, (70, 60, 52), (75, 55, -15)), (7.4, (-25, -30, 52), (-15, -20, 2))]:
    bolt(t0, a, b, .4, .5, 4)
# the gate opens (9.6 - 12.4)
for i, t0 in enumerate([9.7, 10.2, 10.6, 11.0, 11.35, 11.7, 12.1]):
    ang = i * 2.1; bolt(t0, (math.cos(ang) * 4, -2 + math.sin(ang) * 4, 30), (math.cos(ang) * 18, -2 + math.sin(ang) * 16, 40 + i), .3, .3, 3)
bolt(12.3, (0, -2, 29), (3, -3, 3), .35, .35, 4)
shake(9.7, .25, 3.0); shake(12.3, .5, .8)
# knight lands at 14.0
T_LAND = 14.0
wave(T_LAND, 'wave_r', LAND + Vector((0, 0, .15)), 14, 1.0)
burst(T_LAND, 'debris', LAND, 60, 9, 2.0, size=1.1, spread=1.1)
burst(T_LAND, 'dust', LAND, 40, 9, 2.6, dirv=(0, 0, .25), spread=1.6, size=1.4)
burst(T_LAND, 'rspark', LAND + Vector((0, 0, .3)), 90, 14, .9, spread=1.2)
shake(T_LAND, 1.2, 1.2); bolt(13.95, (0, -2, 29), (0, -6.5, .5), .25, .25, 2)
# the sword is pulled at 22.4
T_PULL = 22.4
wave(T_PULL, 'wave_b', Vector((0, 0, 1.0)), 10, .9)
burst(T_PULL, 'bspark', Vector((0, 0, 1.8)), 140, 9, 1.2, grav=-3, spread=1.0)
shake(T_PULL, .6, 1.0)
# fight
T_JUMP = 26.95; T_TOUCH = 27.95; CL1 = 25.15; CLS = [29.45, 30.05, 30.65]; T_SLAM = 32.4; T_ZAP = 35.2; T_STRIKE = 37.4
def clash(t0, p, big=1.0):
    burst(t0, 'spark', p, int(70 * big), 10 * big, .7); burst(t0, 'bspark', p, int(40 * big), 8 * big, .6)
    shake(t0, .35 * big, .4)
wave(T_TOUCH, 'wave_b', Vector((0, -3.0, .1)), 4.0, .6, zs=.5)
burst(T_TOUCH, 'bspark', (0, -3.0, .2), 55, 8, .8, grav=-6, spread=1.3); burst(T_TOUCH, 'debris', (0, -3.0, 0), 30, 6, 1.3, size=.6)
burst(T_TOUCH, 'dust', (0, -3.0, 0), 18, 5, 1.6, dirv=(0, 0, .3), spread=1.6, size=.8); shake(T_TOUCH, .7, .7)
burst(27.3, 'spark', (0, -3.4, 1.3), 40, 6, .5, spread=1.0)          # the sweep scrapes under him
wave(T_SLAM, 'wave_r', Vector((0, -5.9, .12)), 9, .9)
burst(T_SLAM, 'debris', (0, -5.0, 0), 45, 8, 1.6, size=.8); burst(T_SLAM, 'rspark', (0, -5.0, .2), 80, 11, .8)
burst(T_SLAM, 'dust', (0, -5.0, 0), 25, 6, 2.0, dirv=(0, 0, .3), spread=1.5)
shake(T_SLAM, 1.0, 1.0)
bolt(T_ZAP, (0, -2, 30), (-.5, -1.15, 3.45), .9, .3, 5); bolt(T_ZAP + .25, (3, -2, 30), (-.5, -1.15, 3.45), .5, .2, 3)
burst(T_ZAP, 'bspark', (-.5, -1.15, 3.35), 120, 7, 1.4, grav=-2, spread=1.2); shake(T_ZAP, .6, 1.2)
wave(T_STRIKE, 'wave_b', Vector((0, -5.6, 1.4)), 12, .8, zs=1.0)
burst(T_STRIKE, 'bspark', (0, -5.6, 1.6), 200, 14, 1.2, spread=1.2); burst(T_STRIKE, 'debris', (0, -6.0, 1.6), 30, 9, 1.6, size=.5)
burst(T_STRIKE, 'rspark', (0, -6.0, 1.6), 60, 10, .8)
shake(T_STRIKE, 1.3, 1.2)
# helmet breaks, knight turns to smoke, the dark armor forms
T_HELM = 43.0; T_ASH = 48.6; T_ARMOR = 52.2; T_CLOSE = 55.0
burst(T_HELM, 'rspark', (0, -8.4, 1.9), 40, 4, .6, spread=1.3)
for i in range(12): burst(T_ASH + i * .12, 'smoke', (0, -8.3, .4 + i * .15), 8, .8, 1.4, dirv=(0, .6, 1), spread=.5, size=.3)
swirl(50.4, T_ARMOR + .3, (0, -6.4, 0), 70, .75, .9, .3)
burst(T_ARMOR, 'rspark', (0, -6.2, 1.4), 90, 7, 1.0, spread=1.3); shake(T_ARMOR, .5, .8)
wave(T_CLOSE, 'wave_w', Vector((0, -2, 30)), 30, 1.0, zs=1.0)

# ------------------------------------------------------------------ Kai: position / heading / pose per time
def kai_state(t):
    """returns pos, heading, pose dict, face, sword_on, lantern_on, extra root rotation"""
    P = dict(IDLE); face = 'neutral'; sword = t >= T_PULL; lant = t < 16.5; rootrot = (0, 0, 0); pos = Vector(CLIFF); h = PI
    blink = (int(t * 10) % 37 == 0)
    if t < 9.0:                                   # on the cliff, looking out; then turns to look back at the sky
        h = PI + .25; P = add(IDLE, breathe(t), LANTERN)
        k = ease(seg(t, 7.55, 8.3)); P = add(P, {j: tuple(x * k for x in v) for j, v in LOOK_BACK.items()})
        face = 'worried' if t > 7.6 else ('blink' if blink else 'neutral')
        if t > 8.3: face = 'shock'
    elif t < 16.5:                                # watching the gate open and the knight fall
        h = lerp(PI + .25, .15, ease(seg(t, 9.0, 9.8))); P = add(IDLE, breathe(t, 2), LANTERN, {'neck': (-.55, 0, 0)})
        face = 'shock' if t < 12.5 else 'scared'
        if 14.0 <= t < 14.5: P = add(P, {'waist': (.15, 0, 0), 'shL': (-.4, -.3, 0), 'shR': (-.6, .3, 0)})
        if t > 15.6: face = 'determined'
    elif t < 20.4:                                # run to the altar (stops on the top step)
        k = seg(t, 16.5, 20.2); pos = lv(CLIFF, (0, .72, 0), k); h = heading_to(CLIFF, (0, .72, 0))
        P = add(cycle(t * 11.5, .95, .9, 1.3, run=True), wind_tail(t, 4, -.9, .25, 14, 'tail'))
        face = 'determined'
        if t > 19.9: k2 = ease(seg(t, 19.9, 20.4)); pos.z = .6 * k2 + math.sin(k2 * PI) * .35
    elif t < T_PULL:                              # grips the hilt, strains
        pos = Vector((0, .72, .6)); h = 0.0
        k = ease(seg(t, 20.4, 20.9)); P = mix(IDLE, PULL, k)
        if t > 21.0:
            sh = math.sin(t * 40) * .03 * seg(t, 21.0, 21.4); P = add(P, {'waist': (sh, 0, sh), 'neck': (-.25, 0, 0)})
        face = 'determined' if t < 21.0 else 'grit'
    elif t < 24.0:                                # sword up! then points at the knight
        pos = Vector((0, .72, .6)); h = 0.0
        P = keys(t, [(T_PULL, PULL), (T_PULL + .35, PULL_UP), (23.2, PULL_UP), (23.7, POINT)], eo)
        face = 'yell' if t < 23.2 else 'determined'
    elif t < 26.6:                                # leaps down and blocks the overhead strike
        h = 0.0
        if t < 24.8:
            k = seg(t, 24.0, 24.8); pos = lv((0, .72, .6), (0, -3.55, 0), k); pos.z = lerp(.6, 0, k) + math.sin(k * PI) * 1.6
            P = keys(t, [(24.0, CROUCH), (24.15, TUCK), (24.65, TUCK), (24.8, CROUCH)])
        else:
            pos = Vector((0, -3.55, 0)); P = keys(t, [(24.8, CROUCH), (25.05, BLOCK_HI)], eo)
            if t > CL1: P = add(P, {'hz': -.06 * seg(t, CL1, CL1 + .2) + .03 * math.sin(t * 30) * seg(t, CL1, 26.6)})
        face = 'determined' if t < CL1 else 'grit'
    elif t < 29.0:                                # corkscrew aerial (720) over the sweep, hero landing
        if t < T_JUMP: pos = Vector((0, -3.55, 0)); P = keys(t, [(26.6, BLOCK_HI), (T_JUMP, CROUCH)]); h = 0.0
        elif t < T_TOUCH:
            k = seg(t, T_JUMP, T_TOUCH); pos = lv((0, -3.55, 0), (0, -3.0, 0), k); pos.z = math.sin(k * PI) * 2.3
            h = 4 * PI * ease(k); tilt = 1.25 * math.sin(min(1, k * 1.15) * PI)
            rootrot = (tilt, 0, 0); P = keys(t, [(T_JUMP, CROUCH), (T_JUMP + .12, SPIN), (T_TOUCH - .12, SPIN), (T_TOUCH, HERO)])
        else:
            h = 0.0; pos = Vector((0, -3.0, 0)); P = keys(t, [(T_TOUCH, HERO), (28.45, HERO), (28.9, GUARD)])
            P = add(P, {'hz': -.08 * math.exp(-(t - T_TOUCH) * 10) * math.sin((t - T_TOUCH) * 30)})
        face = 'yell' if T_JUMP < t < T_TOUCH else 'determined'
    elif t < 31.6:                                # three quick exchanges
        pos = lv((0, -3.0, 0), (0, -4.0, 0), ease(seg(t, 29.0, 29.4))); h = 0.0
        P = keys(t, [(29.0, GUARD), (29.3, SLASH_A), (CLS[0], SLASH_B), (29.75, SLASH_A), (CLS[1], SLASH_B), (30.35, SLASH_A), (CLS[2], SLASH_B), (31.2, GUARD)])
        face = 'grit' if any(abs(t - c) < .2 for c in CLS) else 'yell'
    elif t < 34.2:                                # thrown back by the slam, rolls, gets up
        h = 0.0
        if t < T_SLAM + .05: pos = Vector((0, -4.0, 0)); P = mix(GUARD, BLOCK_HI, ease(seg(t, 31.8, 32.3))); face = 'scared'
        elif t < 33.2:
            k = seg(t, T_SLAM + .05, 33.2); pos = lv((0, -4.0, 0), (0, -1.0, 0), eo(k)); pos.z = math.sin(k * PI) * 1.3
            rootrot = (-1.2 * math.sin(k * PI), 0, 0); P = THROWN; face = 'hurt'
        else:
            pos = Vector((0, -1.0, 0)); k = seg(t, 33.2, 34.2); P = keys(t, [(33.2, TUCK), (33.6, CROUCH), (34.2, GUARD)]); face = 'hurt'
            rootrot = (-2 * PI * eo(seg(t, 33.2, 33.6)), 0, 0) if t < 33.6 else (0, 0, 0)
            if t > 33.6: pos.z = 0
    elif t < 37.0:                                # raises the sword: lightning
        pos = Vector((0, -1.0, 0)); h = 0.0
        P = keys(t, [(34.2, GUARD), (34.9, RAISE), (36.6, RAISE), (37.0, SLASH_A)])
        if t > T_ZAP: P = add(P, {'waist': (math.sin(t * 50) * .02, 0, 0)})
        face = 'determined' if t < T_ZAP else 'yell'
    elif t < 40.0:                                # dash and final strike
        h = 0.0
        if t < T_STRIKE: pos = lv((0, -1.0, 0), (0, -4.9, 0), ei(seg(t, 37.0, T_STRIKE))); P = SLASH_A
        else: pos = lv((0, -4.9, 0), (0, -5.1, 0), eo(seg(t, T_STRIKE, 38))); P = keys(t, [(T_STRIKE, SLASH_B), (39.2, SLASH_B), (40.0, GUARD)])
        face = 'yell' if t < 38.4 else 'determined'
    elif t < 50.6:                                # walks to the kneeling knight, sees the face
        if t < 42.0: pos = lv((0, -5.1, 0), (0, -6.4, 0), ease(seg(t, 40.2, 42.0))); P = add(cycle(t * 7, .35, .25, .5), {'shR': (-.3, .1, 0)}) if t < 42 else IDLE
        else: pos = Vector((0, -6.4, 0)); P = add(IDLE, breathe(t), {'shR': (-.2, .1, 0), 'neck': (.25, 0, 0)})
        h = 0.0
        face = 'determined' if t < T_HELM else ('shock' if t < 46.2 else 'scared')
        if t > 44.8: P = add(P, {'shR': (.3, 0, 0), 'elR': (.1, 0, 0)})           # the sword hangs
    else:                                         # the smoke takes him
        pos = Vector((0, -6.4, 0)); h = 0.0
        k = ease(seg(t, 50.6, 52.0)); P = add(mix(IDLE, {'shL': (-.6, -.9, 0), 'shR': (-.6, .9, 0), 'elL': (-.9, 0, 0), 'elR': (-.9, 0, 0), 'neck': (-.4, 0, 0), 'waist': (.15, 0, 0)}, k),
                                              {'waist': (math.sin(t * 31) * .02 * k, 0, 0)})
        face = 'scared' if t < 51.7 else 'evil'
    if t < 16.5 or t > 40: P = add(P, wind_tail(t, 4, -.5 if t < 40 else -.3, .35 if t < 16.5 else .2, 6, 'tail'))
    elif 'tail0' not in P: P = add(P, wind_tail(t, 4, -.7, .3, 12, 'tail'))
    return pos, h, P, face, sword, lant, rootrot

def knight_state(t):
    P = dict(K_STAND); pos = Vector(LAND); h = PI; vis = 13.0 <= t < 50.2; face = 'old_pain'; helm = 1.0; eyes = 1.0; sword = True
    if t < T_LAND:                                # falling from the gate
        k = seg(t, 13.0, T_LAND); pos = lv((0, -2, 29), LAND, k * k); P = mix(K_FALL, K_LAND, ease(seg(t, 13.6, T_LAND)))
    elif t < 16.5:                                # rises out of the landing
        P = keys(t, [(T_LAND, K_LAND), (15.2, K_LAND), (16.4, K_STAND)])
        eyes = .3 + .7 * seg(t, 15.0, 15.4)
    elif t < 24.0:                                # waits, then steps toward the altar
        pos = lv(LAND, (0, -5.6, 0), ease(seg(t, 22.6, 24.0))); P = add(K_STAND, breathe(t, 1.5))
        if 22.6 < t < 24.0: P = add(P, cycle(t * 6, .3, .15, .4))
    elif t < 26.6:                                # overhead strike, blocked; pushes down
        pos = Vector((0, -5.6, 0)); P = keys(t, [(24.0, K_STAND), (24.9, K_OVER_A), (CL1, K_OVER_B), (26.4, K_OVER_B), (26.6, K_STAND)], eo)
        if t > CL1: P = add(P, {'waist': (.04 * math.sin(t * 30), 0, 0)})
    elif t < 29.0:                                # horizontal sweep
        pos = Vector((0, -5.6, 0)); P = keys(t, [(26.6, K_STAND), (26.95, K_SWEEP_A), (27.35, K_SWEEP_B), (28.4, K_STAND)], eo)
    elif t < 31.6:                                # exchanges
        pos = lv((0, -5.6, 0), (0, -6.0, 0), seg(t, 29, 31.6)); P = keys(t, [(29.0, K_STAND), (29.3, K_SWEEP_B), (CLS[0], K_SWEEP_A), (29.75, K_OVER_A), (CLS[1], K_OVER_B), (30.35, K_SWEEP_A), (CLS[2], K_SWEEP_B), (31.3, K_STAND)])
    elif t < 34.2:                                # the slam
        pos = Vector((0, -6.0, 0)); P = keys(t, [(31.6, K_STAND), (32.2, K_OVER_A), (T_SLAM, K_SLAM), (33.4, K_SLAM), (34.2, K_STAND)], eo)
    elif t < T_STRIKE:
        pos = lv((0, -6.0, 0), (0, -6.0, 0), 0); P = add(K_STAND, breathe(t, 2), {'neck': (-.35 * seg(t, T_ZAP, T_ZAP + .3), 0, 0)})
        if t > 36.6: P = mix(P, K_OVER_A, ease(seg(t, 36.6, T_STRIKE)))
    elif t < 40.0:                                # blown back, drops to the knees
        k = seg(t, T_STRIKE, 38.3); pos = lv((0, -6.0, 0), (0, -8.4, 0), eo(k))
        P = keys(t, [(T_STRIKE, K_HIT), (38.2, K_HIT), (38.7, K_KNEEL)]); sword = t < T_STRIKE + .02
        eyes = flick(t) if t < 39 else .7
    else:                                         # kneeling: helmet cracks, the face, the last words, ash
        pos = Vector((0, -8.4, 0)); sword = False
        P = add(keys(t, [(40.0, K_KNEEL), (42.5, K_KNEEL), (43.4, K_KNEEL_UP)]), breathe(t, 2))
        eyes = (flick(t * 3) if t < 42.6 else 0) * (1 if t < 42.9 else 0)
        helm = 1.0 if t < T_HELM else 0.0
        face = 'old_pain' if t < 44.5 else ('old_tired' if t < 46.4 else 'old_smile')
    return pos, h, P, face, vis, helm, eyes, sword

def dark_state(t):
    """the dark knight Kai becomes (from T_ARMOR)"""
    vis = T_ARMOR <= t < T_CLOSE + .1
    k = seg(t, 52.9, 54.9); pos = Vector((0, -6.4, 0)) + Vector((0, 4.4, 26.5)) * ei(k)
    P = mix(dict(K_STAND, neck=(-.3, 0, 0)), D_FLOAT, ease(seg(t, 52.6, 53.4)))
    sc = lerp(.8, 1.0, eo(seg(t, T_ARMOR, T_ARMOR + .4))) * (1 - .8 * ei(k))
    return pos, PI * 0 + 0.0, P, vis, sc

# ------------------------------------------------------------------ Kai rig helpers: pose with pivot, sword aim, cloth scarf, sword trails
KAI_CZ = 1.0 * kai.sc   # rotations of the whole body (flips, rolls) pivot around the belly, not the feet
def pose_kai(t):
    pos, h, P, face, sword, lant, rootrot = kai_state(t)
    R = Euler((rootrot[0], rootrot[1], h), 'XYZ').to_matrix(); c = Vector((0, 0, KAI_CZ))
    pos = Vector(pos) + c - R @ c
    kai.pose(pos, h, P, P.get('hz', 0.0)); kai.root.rotation_euler = (rootrot[0], rootrot[1], h)
    bpy.context.view_layer.update()
    aim_sword(kai, R, P.get('sw', DEF_SW))
    return pos, h, P, face, sword, lant, rootrot
def aim_sword(ch, R, sw):
    sw = Vector(sw); sw = sw.normalized() if sw.length > 1e-3 else Vector(DEF_SW).normalized()
    Q = (R @ sw).to_track_quat('Z', 'Y').to_matrix(); W = ch.J['wrR'].matrix_world.to_3x3().normalized()
    ch.sword.rotation_euler = (W.inverted() @ Q).to_euler(); bpy.context.view_layer.update()
def pose_kn(t):
    r = knight_state(t); kp, kh, KP = r[0], r[1], r[2]
    kn.pose(kp, kh, KP, KP.get('hz', 0.0)); bpy.context.view_layer.update()
    if 'sw' in KP: aim_sword(kn, Euler((0, 0, kh), 'XYZ').to_matrix(), KP['sw'])
    return r
def kai_vel(t):
    return (kai_state(t + .05)[0] - kai_state(t - .05)[0]) / .1
def scarf_geo(t, side, ln, n=14):
    """one cloth tail in the waist's local frame: hangs with gravity, streams in the relative wind, travelling waves"""
    k = kai.sc; Mw = kai.J['waist'].matrix_world.to_3x3().normalized(); inv = Mw.inverted()
    wind = Vector((.9, 1.6, .1)) * (1.4 + .6 * nz(t * .7, 3)); air = inv @ (wind - kai_vel(t)); down = inv @ Vector((0, 0, -1))
    am = min(1.0, air.length / 6)
    d0 = (down + air * .3).normalized()
    e1 = d0.cross(Vector((1, 0, 0))); e1 = e1.normalized() if e1.length > .1 else d0.cross(Vector((0, 1, 0))).normalized(); e2 = d0.cross(e1)
    w0 = .16 * k; L = ln * k / n; om = 2 * PI * 1.9
    p = Vector((.17 + .08 * side, .31, .58)) * k; pts = [p.copy()]; dirs = []
    for i in range(n):
        f = (i + 1) / n; A = .22 + .55 * am
        th = A * math.sin(om * t - .75 * i + side * 1.7) * f
        ps = .45 * A * math.sin(om * .61 * t - .5 * i + side * 2.3) * f
        d = (d0 + e1 * th + e2 * ps).normalized()
        if i < 2: d = d.lerp(Vector((.15, .45, -1)).normalized(), .6 - .3 * i).normalized()   # first bit lies on the back
        p = p + d * L; p.y = max(p.y, .3 * k); pts.append(p.copy()); dirs.append(d)
    dirs.append(dirs[-1])
    vs, uvs, fs = [], [], []
    for i, (q, d) in enumerate(zip(pts, dirs)):
        X = Vector((1, 0, 0)); wv = (X - d * X.dot(d)); wv = wv.normalized() if wv.length > 1e-3 else Vector((0, 1, 0))
        tw = .35 * math.sin(om * .5 * t - .4 * i + side); wv = (wv * math.cos(tw) + d.cross(wv) * math.sin(tw)).normalized()
        w = w0 * (1 - .25 * i / n); vs += [q - wv * w / 2, q + wv * w / 2]; uvs += [(0, i / n), (1, i / n)]
        if i: j = len(vs) - 4; fs.append((j, j + 1, j + 3, j + 2))
    # fringe: little strands at the end
    q, d = pts[-1], dirs[-1]; X = Vector((1, 0, 0)); wv = (X - d * X.dot(d)).normalized()
    for f_ in range(5):
        a = q + wv * w0 * .75 * (f_ / 4 - .5); b = a + (d + e1 * .3 * math.sin(om * t + f_)).normalized() * .07 * k; sw_ = wv * .012 * k
        j = len(vs); vs += [a - sw_, a + sw_, b + sw_, b - sw_]; uvs += [(0, .99)] * 4; fs.append((j, j + 1, j + 2, j + 3))
    return vs, fs, uvs
TRAIL_N, TRAIL_DT = 12, 1 / 110
def blade_pts(ch):
    M = ch.sword.matrix_world; L = 1.35 * kai.sc if ch is kai else 1.9 * kn.sc
    return M @ Vector((0, 0, .3 * L)), M @ Vector((0, 0, 1.05 * L))
def trail_geo(samples):
    """samples: newest first, list of (base, tip). Ribbon fading out with age and with low speed."""
    vs, fs, fade = [], [], []
    for i, (b, tp) in enumerate(samples):
        sp = (tp - samples[i + 1][1]).length / TRAIL_DT if i + 1 < len(samples) else (tp - samples[i - 1][1]).length / TRAIL_DT
        a = (1 - i / (len(samples) - 1)) ** 1.3 * min(1, max(0, (sp - 3) / 6))
        vs += [b, tp]; fade += [a * .2, a * .85]
        if i: j = len(vs) - 4; fs.append((j, j + 1, j + 3, j + 2))
    return vs, fs, fade
def sample_trails(t):
    """re-poses both fighters a few times in the recent past to get the blade sweep"""
    kb, rb = [], []
    want_k = T_PULL + .4 < t < 40.0; want_r = 24.0 < t < 34.5
    if not (want_k or want_r): return None, None
    for i in range(TRAIL_N, -1, -1):
        tt = t - i * TRAIL_DT
        if want_k: pose_kai(tt); kb.append(blade_pts(kai))
        if want_r:
            pose_kn(tt); rb.append(blade_pts(kn))
    return (kb[::-1] if want_k else None), (rb[::-1] if want_r else None)

# clash sparks sit where Kai's blade actually is at each hit
for t0, big in [(CL1, 1.4)] + [(c, 1.0) for c in CLS]:
    pose_kai(t0); b_, tp_ = blade_pts(kai); clash(t0, b_.lerp(tp_, .75), big)

# ------------------------------------------------------------------ cameras: (t0, t1, fn(t) -> (pos, target, lens))
def C(t, a, b, pa, pb, ta, tb, la, lb=None, f=ease):
    k = f(seg(t, a, b)); return lv(pa, pb, k), lv(ta, tb, k), lerp(la, la if lb is None else lb, k)
def head_of(ch, up=.0):
    return ch.J['neck'].matrix_world.translation + Vector((0, 0, .36 * ch.sc + up))
SHOTS = []
def shot(t0, t1):
    def deco(fn): SHOTS.append((t0, t1, fn)); return fn
    return deco
@shot(0, 5.5)
def s1(t): return C(t, 0, 5.5, (34, 40, 1), (24, 31, 8), (0, 2, -3), (0, 4, 1.5), 22, 24)
@shot(5.5, 9.0)
def s2(t):
    p, tg, l = C(t, 5.5, 9.0, (1.4, 23.2, 1.55), (1.15, 22.6, 1.65), (.35, 19.4, 1.62), (.35, 19.4, 1.62), 34, 40); return p, tg, l
@shot(9.0, 13.0)
def s3(t): return C(t, 9.0, 13.0, (1.6, 21.6, 1.2), (1.6, 21.9, 1.0), (.2, 10, 8), (0, 2, 19), 20, 18)
@shot(13.0, 16.5)
def s4(t):
    if t < 14.6: return C(t, 13.0, 14.6, (3.4, -.4, .8), (3.5, -.2, .9), (0, -6.5, 7), (0, -6.5, 1.4), 20)
    return C(t, 14.6, 16.5, (1.7, -2.4, .8), (1.0, -3.4, 1.0), (0, -6.5, 1.2), (0, -6.5, 2.1), 26, 30)
@shot(16.5, 20.5)
def s5(t):
    pos = kai_state(t)[0]
    if t < 18.6: return pos + Vector((-3.6, -1.6, 1.1)), pos + Vector((0, -.8, 1.0)), 26
    return C(t, 18.6, 20.5, (3.6, 4.6, .9), (3.2, 3.4, 1.0), pos + Vector((0, 0, 1.2)), pos + Vector((0, 0, 1.3)), 22, 24)
@shot(20.5, 24.0)
def s6(t):
    if t < 21.9: return C(t, 20.5, 21.9, (1.9, -1.2, 2.3), (1.6, -1.0, 2.3), (0, .6, 2.0), (0, .7, 2.05), 30, 34)
    return C(t, 21.9, 24.0, (-1.2, -2.3, 1.3), (-1.4, -2.8, 1.1), (0, .7, 2.5), (0, .7, 2.8), 24, 22)
@shot(24.0, 26.6)
def s7a(t): return C(t, 24.0, 26.6, (4.4, -1.0, 1.8), (3.8, -1.6, 1.9), (0, -3.0, 1.9), (0, -4.4, 2.0), 24, 28)
@shot(26.6, 29.0)
def s7b(t): return C(t, 26.6, 29.0, (6.2, -2.4, .8), (6.0, -2.9, .9), (0, -3.6, 2.1), (0, -3.6, 1.7), 22, 22)
@shot(29.0, 31.6)
def s7c(t):
    if t < 30.3: return C(t, 29.0, 30.3, (5.6, -4.3, 2.0), (5.6, -4.0, 2.0), (0, -4.8, 1.6), (0, -4.8, 1.6), 26)
    return C(t, 30.3, 31.6, (-1.3, -1.2, 1.9), (-1.5, -1.0, 1.9), (0, -5.6, 2.0), (0, -5.7, 2.0), 28)
@shot(31.6, 34.2)
def s7d(t): return C(t, 31.6, 34.2, (8.5, -9.5, 3.6), (8.0, -8.0, 3.0), (0, -4.6, 1.0), (0, -3.0, 1.0), 24)
@shot(34.2, 37.0)
def s7e(t): return C(t, 34.2, 37.0, (-2.2, -4.0, .5), (-1.4, -3.0, .7), (0, -1.0, 2.3), (0, -1.0, 2.9), 22, 26)
@shot(37.0, 40.0)
def s7f(t):
    if t < 37.6: return C(t, 37.0, 37.6, (7.5, -3.5, 1.5), (7.5, -4.0, 1.5), (0, -3.0, 1.4), (0, -5.2, 1.4), 24)
    return C(t, 37.6, 40.0, (2.0, -3.6, 1.6), (1.7, -4.2, 1.6), (0, -8.2, 1.2), (0, -8.4, 1.3), 28, 32)
@shot(40.0, 46.4)
def s8(t):
    if t < 42.9: return C(t, 40.0, 42.9, (3.4, -5.4, 1.5), (3.0, -5.9, 1.5), (0, -7.6, 1.1), (0, -8.2, 1.4), 26, 32)
    if t < 44.6: return C(t, 42.9, 44.6, (.35, -6.6, 1.65), (.3, -6.9, 1.68), (0, -8.4, 1.75), (0, -8.4, 1.75), 30, 34)
    return C(t, 44.6, 46.4, (-.4, -7.9, 1.35), (-.35, -7.7, 1.4), (0, -6.4, 1.5), (0, -6.4, 1.5), 32, 36)
@shot(46.4, 50.6)
def s9(t):
    if t < 48.4: return C(t, 46.4, 48.4, (.3, -6.9, 1.65), (.28, -7.1, 1.68), (0, -8.4, 1.75), (0, -8.4, 1.75), 34, 38)
    return C(t, 48.4, 50.6, (4.2, -7.4, 1.3), (3.8, -7.4, 1.5), (0, -7.4, 1.1), (0, -7.2, 1.2), 26)
@shot(50.6, 54.6)
def s10(t):
    if t < 52.7: return C(t, 50.6, 52.7, (1.3, -10.6, 1.5), (1.2, -10.2, 1.55), (0, -6.4, 1.45), (0, -6.4, 1.55), 50, 62)
    return C(t, 52.7, 54.6, (2.6, -9.6, .5), (2.3, -9.2, .5), (0, -6.4, 2.2), (0, -4.0, 14), 20, 22)
@shot(54.6, 56.01)
def s11(t): return C(t, 54.6, 56.0, (22, 34, 7), (24, 37, 8), (0, 2, 12), (0, 2, 14), 22)

def look(p, tg, lens):
    cam.location = p; d = Vector(tg) - Vector(p); cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens

# ------------------------------------------------------------------ apply(t)
LAMPS = V['lamps']; CRATES = V['crates']; CRATE0 = [(c.location.copy(), c.rotation_euler.copy()) for c in CRATES]
def apply(t):
    s.frame_current = int(round(t * FPS))
    # --- Kai
    kt, rt = sample_trails(t)
    for nm, sm in (('trail_b', kt), ('trail_r', rt)):
        if sm: v_, f_, a_ = trail_geo(sm); set_mesh(F[nm], v_, f_, fade=a_)
        else: set_mesh(F[nm], [], [])
    pos, h, P, face, sword, lant, rootrot = pose_kai(t)
    if not sword or t >= T_ARMOR: set_mesh(F['trail_b'], [], [])
    for i, (o, ln) in enumerate(zip(kai.tails, (.95, .8))):
        v_, f_, u_ = scarf_geo(t, i, ln); set_mesh(o, v_, f_, uvs=u_, smooth=True)
    kai.set_face(face); kai.hide(t >= T_ARMOR)
    for o in [c for c in kai.sword.children_recursive]: o.hide_render = not sword or t >= T_ARMOR
    for o in kai.lantern.children_recursive: o.hide_render = not lant
    stone_sword.hide_render = False
    for o in stone_sword.children_recursive: o.hide_render = t >= T_PULL
    if T_PULL - 1.6 < t < T_PULL:  # the stone sword trembles
        stone_sword.location = (math.sin(t * 60) * .01 * seg(t, 21.0, T_PULL), 0, 1.95 + .05 * seg(t, 21.6, T_PULL))
    glow = 6 + (40 * math.exp(-max(0, t - T_PULL) * 2) if t >= T_PULL else 0) + (60 * seg(t, T_ZAP, T_ZAP + .1) * (1 - .6 * seg(t, T_ZAP + .3, 37.0)) if T_ZAP <= t < 37.8 else 0)
    kai.blade_mat.node_tree.nodes['em'].inputs['Strength'].default_value = glow
    # --- knight
    kp, kh, KP, kface, kvis, helm, eyes, ksword = pose_kn(t)
    kn.set_face(kface); kn.hide(not kvis)
    if kvis:
        for o in kn.sword.children_recursive: o.hide_render = not ksword
        dt = t - T_HELM
        for i, (o, (l0, r0)) in enumerate(zip(kn.helm, kn.helm_rest)):
            if dt <= 0: o.location, o.rotation_euler = l0, r0; o.hide_render = False
            else:
                rr = random.Random(i * 31); dirv = (l0 - Vector((0, 0, .36 * kn.sc))).normalized() + Vector((rr.uniform(-.3, .3), -.4, .6))
                o.location = l0 + dirv * 2.4 * dt + Vector((0, 0, -4.9 * dt * dt)); o.rotation_euler = (r0.x + dt * rr.uniform(-6, 6), r0.y + dt * rr.uniform(-6, 6), r0.z)
                o.hide_render = dt > .9
        for o in kn.hair: o.hide_render = t < T_HELM
        bpy.data.materials['knight_eyes'].node_tree.nodes['Emission'].inputs['Strength'].default_value = 30 * eyes
        # turning to ash, feet first
        if t > T_ASH:
            k = seg(t, T_ASH, T_ASH + 1.5)
            for o in kn.all_objs():
                z = o.matrix_world.translation.z; kk = max(0, min(1, k * 2.4 - z * .55))
                o.scale = (1 - kk,) * 3
                if kk >= 1: o.hide_render = True
        else:
            for o in kn.all_objs(): o.scale = (1, 1, 1)
        KP2 = add(KP, wind_tail(t, 5, .15, .12, 3, 'cape'))
        if t < T_LAND: KP2 = add(KP, {f'cape{i}': (.5 + .1 * i, 0, 0) for i in range(5)})
        for j, v in KP2.items():
            if j.startswith('cape'): kn.J[j].rotation_euler = v
    # --- the dark knight (Kai's fate)
    dp, dh, DP, dvis, dsc = dark_state(t)
    dk.pose(dp, dh, DP, DP.get('hz', 0.0), dsc); dk.hide(not dvis)
    bpy.data.materials['dk_eyes'].node_tree.nodes['Emission'].inputs['Strength'].default_value = 40 * seg(t, T_ARMOR + .3, T_ARMOR + .6)
    for j, v in wind_tail(t, 5, .3, .3, 8, 'cape').items(): dk.J[j].rotation_euler = v
    # --- crates blasted by the landing
    for i, (c, (l0, r0)) in enumerate(zip(CRATES, CRATE0)):
        dt = t - T_LAND; d = (l0 - LAND); d.z = 0
        if dt > 0 and d.length < 8:
            rr = random.Random(i); v = d.normalized() * (9 / max(1.5, d.length)) * 1.6 + Vector((0, 0, rr.uniform(2.5, 4)))
            hz0 = c.dimensions.z / 2; tl = (v.z + math.sqrt(v.z ** 2 + 19.6 * max(0, l0.z - hz0))) / 9.8
            te = min(dt, tl); p = l0 + v * te + Vector((0, 0, -4.9 * te * te)); wx, wy = rr.uniform(3, 6), rr.uniform(-4, 4)
            if dt > tl:
                p.z = hz0; p += Vector((v.x, v.y, 0)) * .2 * (1 - math.exp(-(dt - tl) * 3))
                c.rotation_euler = (r0.x + round(tl * wx / 1.5708) * 1.5708, r0.y, r0.z + tl * 3)
            else:
                c.rotation_euler = (r0.x + te * wx, r0.y + te * wy, r0.z + te * 3)
            c.location = p
        else: c.location, c.rotation_euler = l0, r0
    # --- lanterns swing (more after the landing)
    for i, (g, hang, li) in enumerate(LAMPS):
        a = .04 * math.sin(t * 1.7 + i) + (.35 * math.exp(-(t - T_LAND) * 1.2) * math.sin((t - T_LAND) * 6 + i) if t > T_LAND else 0)
        hang.rotation_euler = (a * .6, a, 0); li.data.energy = 90 * (1 if not (T_LAND < t < T_LAND + .6) else flick(t, i))
    # --- portal
    op = 9.0 * eo(seg(t, 9.8, 12.4)) * (1 - ei(seg(t, T_CLOSE - .4, T_CLOSE)))
    if t < 9.8: op = .001
    pn = F['portal_mat'].node_tree.nodes; pn['open'].outputs[0].default_value = max(.001, op * 1.5 + .3 * math.sin(t * 3) * (op > 1))
    pn['time'].outputs[0].default_value = t * 1.8; pn['pem'].inputs['Strength'].default_value = 10 + 6 * seg(t, T_ARMOR, 54.5)
    F['portal'].hide_render = op < .01
    F['portal_light'].data.energy = 900 * (op / 9) * (1 + .3 * math.sin(t * 7))
    # --- clouds
    cl = bpy.data.materials['clouds'].node_tree.nodes; cl['nz'].inputs['W'].default_value = t * .03 + .9 * eo(seg(t, 9.6, 13))
    cl['drift'].inputs['Rotation'].default_value = (0, 0, t * .01 + .25 * eo(seg(t, 9.6, 16)) + .02 * max(0, t - 16))
    # --- lightning
    vs, fs, mx = bolts_geo(t); set_mesh(F['bolt'], vs, fs)
    F['flash'].data.energy = 4 * mx; cl['cem'].inputs['Strength'].default_value = .5 + 2.5 * mx
    # --- particles
    pp = particles(t)
    for k in ('spark', 'bspark', 'rspark'):
        v_, f_ = streak_geo(pp[k]); set_mesh(F[k], v_, f_)
    v_, f_ = cube_geo(pp['debris']); set_mesh(F['debris'], v_, f_)
    v_, f_ = blob_geo(pp['dust']); set_mesh(F['dust'], v_, f_)
    v_, f_ = blob_geo(pp['smoke']); set_mesh(F['smoke'], v_, f_)
    # --- shockwaves
    for nm in ('wave_b', 'wave_r', 'wave_w'): F[nm].hide_render = True
    for t0, nm, p, r0, r1, dur, zs in WAVES:
        if t0 <= t < t0 + dur:
            k = (t - t0) / dur; o = F[nm]; o.hide_render = False; o.location = p; r = lerp(r0, r1, eo(k)); o.scale = (r, r, (1 + 4 * k) * zs)
            F[nm + '_mat'].node_tree.nodes['fade'].inputs[0].default_value = (1 - k) ** 1.5
    # --- energy column when the sword comes out
    kb = seg(t, T_PULL, T_PULL + .15) * (1 - seg(t, T_PULL + .25, T_PULL + .9))
    F['beam'].hide_render = kb <= 0; F['beam'].location = (0, .1, 1.6); F['beam'].scale = (.6 + 1.6 * (1 - kb), .6 + 1.6 * (1 - kb), 1)
    F['beam_mat'].node_tree.nodes['fade'].inputs[0].default_value = kb
    # --- glow lights
    gb = F['glow_b']; tip = kai.sword.matrix_world @ Vector((0, 0, 1.0))
    gb.location = tip; gb.data.energy = (0 if t < T_PULL or t >= T_ARMOR else 30 + 2500 * math.exp(-(t - T_PULL) * 2.5) + (3000 * (1 - seg(t, T_ZAP + .4, 37.2)) if T_ZAP <= t < 37.3 else 0)
                                         + (6000 * math.exp(-(t - T_STRIKE) * 3) if t >= T_STRIKE else 0))
    gr = F['glow_r']; gr.location = kn.J['neck'].matrix_world.translation + Vector((0, -.6, 0))
    gr.data.energy = (40 * eyes if kvis else 0) + (8000 * math.exp(-(t - T_LAND) * 3) if t >= T_LAND else 0) + (5000 * math.exp(-(t - T_SLAM) * 3) if t >= T_SLAM else 0)
    if t >= T_LAND and t < T_LAND + 2: gr.location = LAND + Vector((0, 0, 1))
    if t >= T_SLAM and t < T_SLAM + 1.5: gr.location = Vector((0, -5.2, .8))
    if t >= T_ARMOR: gr.location = dk.J['neck'].matrix_world.translation + Vector((0, -.6, 0)); gr.data.energy = 150 + 1200 * math.exp(-(t - T_ARMOR) * 3)
    gw = F['glow_w']; e = 0
    for c in [CL1] + CLS:
        if c <= t < c + .5: e = max(e, 2500 * (1 - (t - c) / .5) ** 2); gw.location = (0, -4.7, 2.1)
    gw.data.energy = e
    # --- cracks after the slam
    ck = eo(seg(t, T_SLAM, T_SLAM + .5)) * (1 - seg(t, 38.0, 40.0))
    if ck > 0:
        vs, fs = [], []; rr = random.Random(5)
        for j in range(9):
            a = rr.uniform(0, 6.28); p = Vector((0, -5.0, .03)); L = rr.uniform(2.5, 5.5) * ck
            for st in range(8):
                a += rr.gauss(0, .35); q = p + Vector((math.cos(a), math.sin(a), 0)) * L / 8; side = Vector((-math.sin(a), math.cos(a), 0)) * .05 * (1 - st / 8)
                i = len(vs); vs += [p - side, p + side, q + side, q - side]; fs.append((i, i + 1, i + 2, i + 3)); p = q
        set_mesh(F['crack'], vs, fs)
        F['crack_mat'].node_tree.nodes['fade'].inputs[0].default_value = min(1, ck * 1.3) * (.6 + .4 * math.sin(t * 9))
    else: set_mesh(F['crack'], [], [])
    # --- camera
    for t0, t1, fn in SHOTS:
        if t0 <= t < t1: p, tg, lens = fn(t); break
    a = shake_at(t)
    if a:
        p = Vector(p) + Vector((nz(t * 9, 1), nz(t * 9, 2), nz(t * 9, 3))) * .08 * a
        tg = Vector(tg) + Vector((nz(t * 11, 4), nz(t * 11, 5), nz(t * 11, 6))) * .12 * a
    look(p, tg, lens)

# ------------------------------------------------------------------ entry points
if __name__ == '__main__' or True:
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if argv and argv[0] == 'still':
        out = argv[1]; ts = [float(x) for x in argv[2].split(',')]; sc = float(argv[3]) if len(argv) > 3 else .4; spp = int(argv[4]) if len(argv) > 4 else 16
        s.render.resolution_percentage = int(sc * 100); s.cycles.samples = spp
        for t in ts:
            apply(t); s.render.filepath = out.replace('#', f'{t:05.2f}'); t0 = time.time(); bpy.ops.render.render(write_still=True); print('STILL', t, round(time.time() - t0, 1), flush=True)
    elif argv and argv[0] == 'render':
        out = argv[1]; sc = float(argv[2]) if len(argv) > 2 else .4; spp = int(argv[3]) if len(argv) > 3 else 16
        f0 = int(argv[4]) if len(argv) > 4 else 0; f1 = int(argv[5]) if len(argv) > 5 else NF - 1
        s.render.resolution_percentage = int(sc * 100); s.cycles.samples = spp; os.makedirs(out, exist_ok=True)
        for f in range(f0, f1 + 1):
            p = f'{out}/f_{f:05d}.jpg'
            if os.path.exists(p) and os.path.getsize(p) > 0: continue
            apply(f / FPS); s.render.filepath = p; t0 = time.time()
            bpy.ops.render.render(write_still=True); print('FRAME', f, round(time.time() - t0, 1), flush=True)
    elif argv and argv[0] == 'save':
        apply(float(argv[2]) if len(argv) > 2 else 0); bpy.ops.wm.save_as_mainfile(filepath=argv[1])
