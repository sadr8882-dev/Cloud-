"""Episode 2: "In This Town, Gravity Turns Off Every Tuesday" (blocky 3D style).

Run:  TL=<timeline.json> OUT=<frames dir> blender -b -P gravity_town.py -- <first_frame> <last_frame> [scale%]
All animation is a function of time (frame_change_pre handler), timed to the narration in timeline.json.
"""
import json, math, os, random, sys

import bpy
from mathutils import Vector

TL = json.load(open(os.environ["TL"]))
OUT = os.environ.get("OUT", "/tmp/frames")
FPS = 30
SC = [(s["st"], s["en"]) for s in TL["scenes"]]
LINES = TL["lines"]


def LT(scene, k=0):
    return [l for l in LINES if l["scene"] == scene][k]["t"]


def LE(scene, k=0):
    l = [l for l in LINES if l["scene"] == scene][k]
    return l["t"] + l["d"]


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(x):
    x = clamp(x)
    return x * x * x * (x * (6 * x - 15) + 10)


def lerp(a, b, u):
    return a + (b - a) * u


def vlerp(a, b, u):
    return Vector(a).lerp(Vector(b), u)


random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ------------------------------------------------------------------ building blocks
_mats = {}


def mat(rgb, rough=0.42, emit=0.0, name=None):
    key = (tuple(round(c, 3) for c in rgb), rough, emit)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(name or f"m{len(_mats)}")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*rgb, 1)
    m.roughness = rough
    _mats[key] = m
    return m


def _finish(o, col, parent, loc, rot, bev, smooth_shade=False, rough=0.42, emit=0.0):
    if bev:
        m = o.modifiers.new("bev", "BEVEL")
        m.width = bev
        m.segments = 2
        m.limit_method = "ANGLE"
    if col is not None:
        o.data.materials.append(col if isinstance(col, bpy.types.Material) else mat(col, rough, emit))
    if smooth_shade:
        for p in o.data.polygons:
            p.use_smooth = True
    o.parent = parent
    o.location = loc
    o.rotation_euler = rot
    return o


def box(dims, loc=(0, 0, 0), col=(0.8, 0.8, 0.8), parent=None, rot=(0, 0, 0), bev=0.04, **kw):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.scale = dims
    bpy.ops.object.transform_apply(scale=True)
    return _finish(o, col, parent, loc, rot, bev, **kw)


def cyl(r, depth, loc=(0, 0, 0), col=(0.8, 0.8, 0.8), parent=None, rot=(0, 0, 0), verts=24, bev=0.02, **kw):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, vertices=verts)
    return _finish(bpy.context.object, col, parent, loc, rot, bev, **kw)


def cone(r1, r2, depth, loc=(0, 0, 0), col=(0.8, 0.8, 0.8), parent=None, rot=(0, 0, 0), verts=4, bev=0.0, **kw):
    bpy.ops.mesh.primitive_cone_add(radius1=r1, radius2=r2, depth=depth, vertices=verts)
    return _finish(bpy.context.object, col, parent, loc, rot, bev, **kw)


def sph(r, loc=(0, 0, 0), col=(0.8, 0.8, 0.8), parent=None, seg=32, **kw):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=seg // 2)
    return _finish(bpy.context.object, col, parent, loc, (0, 0, 0), 0, smooth_shade=True, **kw)


def empty(loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    o = bpy.data.objects.new("e", None)
    scene.collection.objects.link(o)
    o.parent = parent
    o.location = loc
    o.rotation_euler = rot
    return o


BLACK = (0.02, 0.02, 0.025)


def character(loc, shirt, pants, skin=(0.96, 0.78, 0.55), hair=None, hat=False, parent=None, scale=1.0, rotz=0.0):
    root = empty(loc, parent, (0, 0, rotz))
    root.scale = (scale,) * 3
    hips = empty((0, 0, 1.0), root)
    box((1.0, 0.5, 1.0), (0, 0, 0.5), shirt, hips, bev=0.06)
    neck = empty((0, 0, 1.0), hips)
    head = empty((0, 0, 0.33), neck)
    box((0.62, 0.62, 0.62), (0, 0, 0), skin, head, bev=0.13)
    for sx in (-1, 1):
        box((0.08, 0.03, 0.13), (0.12 * sx, -0.31, 0.06), BLACK, head, bev=0.02)
        box((0.07, 0.03, 0.05), (0.13 * sx, -0.31, -0.1), BLACK, head, rot=(0, -0.5 * sx, 0), bev=0.0)
    box((0.16, 0.03, 0.05), (0, -0.31, -0.135), BLACK, head, bev=0.0)
    if hair:
        box((0.68, 0.68, 0.2), (0, 0.02, 0.27), hair, head, bev=0.06)
        box((0.68, 0.18, 0.4), (0, 0.27, 0.1), hair, head, bev=0.05)
    if hat:
        cyl(0.42, 0.06, (0, 0, 0.33), BLACK, head)
        cyl(0.27, 0.5, (0, 0, 0.6), BLACK, head)
        cyl(0.275, 0.08, (0, 0, 0.42), (0.7, 0.1, 0.1), head)
    arms, legs = [], []
    for sx in (-1, 1):
        sh = empty((0.75 * sx, 0, 0.95), hips)
        box((0.48, 0.48, 1.0), (0, 0, -0.45), skin if shirt == skin else shirt, sh, bev=0.06)
        box((0.46, 0.46, 0.25), (0, 0, -0.85), skin, sh, bev=0.06)
        arms.append(sh)
        hp = empty((0.25 * sx, 0, 0.0), hips)
        box((0.48, 0.5, 1.0), (0, 0, -0.5), pants, hp, bev=0.05)
        legs.append(hp)
    return dict(root=root, hips=hips, head=head, neck=neck, arms=arms, legs=legs)


def walk(c, ph, amp=0.7):
    s = math.sin(ph)
    c["legs"][0].rotation_euler = (amp * s, 0, 0)
    c["legs"][1].rotation_euler = (-amp * s, 0, 0)
    c["arms"][0].rotation_euler = (-amp * s, 0, 0)
    c["arms"][1].rotation_euler = (amp * s, 0, 0)
    c["hips"].location.z = 1.0 + 0.06 * abs(math.cos(ph))


def flail(c, t, k=1.0):
    for i, a in enumerate(c["arms"]):
        a.rotation_euler = (math.pi * 0.9 + 0.5 * math.sin(t * 9 * k + i * 2), 0, (0.4 + 0.3 * math.sin(t * 7 + i)) * (1 if i else -1))
    for i, l in enumerate(c["legs"]):
        l.rotation_euler = (0.7 * math.sin(t * 8 * k + i * math.pi), 0, 0)


def rest(c):
    for a in c["arms"] + c["legs"]:
        a.rotation_euler = (0, 0, 0)
    c["hips"].location.z = 1.0


# ------------------------------------------------------------------ world
town = empty()                                   # everything that flies away later
GRASS, STONE, ROAD = (0.3, 0.62, 0.22), (0.55, 0.55, 0.53), (0.2, 0.2, 0.23)
outer = box((900, 900, 0.1), (0, 0, -0.12), (0.33, 0.62, 0.26), bev=0)
box((70, 70, 0.3), (0, 0, -0.15), GRASS, town, bev=0.1)
box((70, 70, 5.7), (0, 0, -3.15), (0.45, 0.3, 0.18), town, bev=0.3)
cone(48, 2, 26, (0, 0, -18.5), (0.4, 0.27, 0.16), town, rot=(math.pi, 0, math.pi / 4), verts=8, bev=0)
box((26, 26, 0.12), (0, 1, 0.02), STONE, town, bev=0.05)
for x in (-14, 14):
    box((5, 70, 0.1), (x, 0, 0.02), ROAD, town, bev=0)
box((70, 5, 0.1), (0, -16, 0.025), ROAD, town, bev=0)

# clock tower
TOWER_Y = 13
box((5, 5, 15), (0, TOWER_Y, 7.5), (0.93, 0.85, 0.66), town, bev=0.15)
box((5.6, 5.6, 0.6), (0, TOWER_Y, 15.2), (0.62, 0.28, 0.2), town, bev=0.1)
cone(4.3, 0, 4, (0, TOWER_Y, 17.5), (0.7, 0.22, 0.2), town, rot=(0, 0, math.pi / 4))
box((1.6, 0.3, 2.6), (0, TOWER_Y - 2.55, 1.3), (0.45, 0.28, 0.15), town, bev=0.05)
FACE = Vector((0, TOWER_Y - 2.62, 11.2))
cyl(1.9, 0.3, FACE + Vector((0, 0.05, 0)), (0.62, 0.28, 0.2), town, rot=(math.pi / 2, 0, 0), verts=48)
cyl(1.7, 0.3, FACE, (0.98, 0.97, 0.92), town, rot=(math.pi / 2, 0, 0), verts=48)
for k in range(12):
    a = k * math.pi / 6
    box((0.12, 0.05, 0.35 if k % 3 == 0 else 0.2), FACE + Vector((1.4 * math.sin(a), -0.17, 1.4 * math.cos(a))),
        BLACK, town, rot=(0, a, 0), bev=0)
hands = empty(FACE + Vector((0, -0.2, 0)), town)
hour_p = empty((0, 0, 0), hands)
min_p = empty((0, -0.05, 0), hands)
box((0.16, 0.05, 0.9), (0, 0, 0.4), BLACK, hour_p, bev=0)
box((0.1, 0.05, 1.35), (0, 0, 0.6), BLACK, min_p, bev=0)
cyl(0.14, 0.12, (0, -0.1, 0), BLACK, hands, rot=(math.pi / 2, 0, 0))

# houses with rooftop trampolines
HOUSE_COLS = [(0.85, 0.35, 0.3), (0.3, 0.55, 0.85), (0.95, 0.75, 0.3), (0.55, 0.8, 0.45),
              (0.9, 0.55, 0.7), (0.95, 0.6, 0.3), (0.6, 0.5, 0.85), (0.4, 0.75, 0.75)]
houses = []


def house(x, y, w, d, h, col, face=-1):
    box((w, d, h), (x, y, h / 2), col, town, bev=0.12)
    box((w + 0.5, d + 0.5, 0.4), (x, y, h + 0.2), tuple(c * 0.6 for c in col), town, bev=0.08)
    fy = y + face * (d / 2 + 0.02)
    box((1.2, 0.12, 2.1), (x, fy, 1.05), (0.4, 0.25, 0.14), town, bev=0.03)
    for wx in (-w / 3.2, w / 3.2):
        for wz in ([h * 0.62] if h < 6 else [h * 0.42, h * 0.75]):
            box((1.0, 0.12, 1.0), (x + wx, fy, wz), (0.6, 0.85, 1.0), town, bev=0.03, rough=0.1)
    tr = min(w, d) * 0.33
    top = h + 0.4
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        cyl(0.07, 0.5, (x + tr * 0.8 * math.cos(a), y + tr * 0.8 * math.sin(a), top + 0.25), BLACK, town, verts=8)
    cyl(tr, 0.14, (x, y, top + 0.55), (0.15, 0.45, 0.95), town, verts=32)
    cyl(tr * 0.82, 0.16, (x, y, top + 0.56), (0.06, 0.06, 0.08), town, verts=32)
    houses.append((x, y, top + 0.64, tr))


k = 0
for x in (-22, -8.5, 8.5, 22):
    for y in (-26, 26):
        if abs(x) < 10 and y > 0:
            continue
        house(x, y + random.uniform(-1, 1), random.uniform(7, 9), random.uniform(6, 8), random.choice([5, 6.5, 8]),
              HOUSE_COLS[k % 8], face=1 if y < 0 else -1)
        k += 1
for y in (-6, 8):
    for x in (-24, 24):
        house(x, y, 7, 8, random.choice([5, 6.5]), HOUSE_COLS[k % 8], face=-1)
        k += 1
house(-24, 20, 7, 7, 6.5, HOUSE_COLS[k % 8], face=-1)
house(24, 20, 7, 7, 8, HOUSE_COLS[(k + 1) % 8], face=-1)

# trees
for (x, y) in [(-10, -11), (10, -11), (-10, 11), (10, 11), (-30, 0), (30, -14), (-30, -20), (17, 30), (-17, 31)]:
    box((0.6, 0.6, 2.2), (x, y, 1.1), (0.45, 0.28, 0.15), town, bev=0.05)
    box((2.6, 2.6, 2.4), (x, y, 3.2), (0.25, 0.6, 0.25), town, bev=0.2)
    box((1.8, 1.8, 1.2), (x, y, 4.8), (0.3, 0.68, 0.3), town, bev=0.18)

# plaza props
LAMP = Vector((3.2, 1.6, 0))
cyl(0.13, 4.2, LAMP + Vector((0, 0, 2.1)), (0.15, 0.17, 0.2), town, verts=12)
box((0.6, 0.6, 0.6), LAMP + Vector((0, 0, 4.4)), (1.0, 0.92, 0.6), town, bev=0.08, emit=1.5)
box((2.4, 0.7, 0.15), (-5, 3, 0.55), (0.55, 0.35, 0.2), town, bev=0.03)
box((2.4, 0.15, 0.6), (-5, 3.3, 0.85), (0.55, 0.35, 0.2), town, bev=0.03)
POOL = Vector((-12, -5, 0))
box((7, 4.6, 0.5), POOL + Vector((0, 0, 0.25)), (0.95, 0.95, 0.95), town, bev=0.08)
water = box((6.3, 3.9, 0.3), POOL + Vector((0, 0, 0.36)), (0.2, 0.6, 1.0), town, bev=0.02, rough=0.08)
WATER_M = water.data.materials[0]

# cars
floaters = []      # dict(obj, base, height, spin, phase, land_rot)


def car(pos, col, rotz):
    root = empty(pos, town, (0, 0, rotz))
    box((1.9, 3.8, 0.8), (0, 0, 0.75), col, root, bev=0.15)
    box((1.7, 2.0, 0.7), (0, 0.2, 1.45), (0.6, 0.85, 1.0), root, bev=0.12, rough=0.1)
    box((1.75, 2.05, 0.12), (0, 0.2, 1.84), col, root, bev=0.05)
    for sx in (-1, 1):
        for sy in (-1.2, 1.2):
            cyl(0.42, 0.36, (0.88 * sx, sy, 0.42), BLACK, root, rot=(0, math.pi / 2, 0), verts=16)
    return root


floaters.append(dict(o=car((9, -9, 0), (0.95, 0.2, 0.2), 0.3), h=9, spin=(0.5, 0.9, 0.2), land=(math.pi / 2, 0, 0.3)))
floaters.append(dict(o=car((-7, -11, 0), (0.2, 0.45, 0.95), -0.9), h=12, spin=(-0.7, 0.4, 0.5), land=(0, math.pi, -0.9)))
floaters.append(dict(o=car((14, 3, 0), (0.98, 0.8, 0.15), 0), h=7, spin=(0.3, -0.6, 0.8), land=(0, math.pi / 2, 0)))

# dog
dog = empty((-3, -6, 0), town, (0, 0, 0.6))
DB = (0.62, 0.42, 0.22)
box((0.55, 1.1, 0.5), (0, 0, 0.7), DB, dog, bev=0.08)
box((0.5, 0.5, 0.45), (0, -0.7, 1.05), DB, dog, bev=0.08)
box((0.25, 0.25, 0.2), (0, -1.0, 0.95), (0.4, 0.25, 0.12), dog, bev=0.04)
for sx in (-1, 1):
    box((0.12, 0.12, 0.25), (0.18 * sx, -0.95, 1.12), BLACK, dog, bev=0)
    box((0.12, 0.2, 0.25), (0.2 * sx, -0.65, 1.33), (0.4, 0.25, 0.12), dog, bev=0.02)
dog_legs = []
for sx in (-1, 1):
    for sy in (-0.35, 0.35):
        p = empty((0.17 * sx, sy, 0.5), dog)
        box((0.16, 0.16, 0.5), (0, 0, -0.25), DB, p, bev=0.03)
        dog_legs.append(p)
tail = empty((0, 0.55, 0.85), dog)
box((0.1, 0.1, 0.45), (0, 0.1, 0.2), DB, tail, rot=(-0.6, 0, 0), bev=0.02)
floaters.append(dict(o=dog, h=6, spin=(0.4, 0.2, 1.1), land=(math.pi, 0, 0.6)))

# people
grandpa = character((0.2, 0.6, 0), (0.55, 0.45, 0.35), (0.3, 0.3, 0.35), skin=(0.9, 0.72, 0.55), hair=(0.85, 0.85, 0.85))
ball = sph(0.34, (0, -0.62, 1.15), (0.25, 0.12, 0.4), grandpa["root"], rough=0.15)
mayor_grip = empty(LAMP + Vector((-0.38, 0, 1.75)), town)
mayor = character((0, 0, -1.75), (0.15, 0.15, 0.2), (0.15, 0.15, 0.2), skin=(0.98, 0.82, 0.68), hat=True,
                  parent=mayor_grip, rotz=math.pi / 2)
mayor["root"].location = (0.0, 0.0, -1.75)
extras = [
    character((-7, -1, 0), (0.2, 0.7, 0.4), (0.25, 0.25, 0.6), skin=(0.55, 0.38, 0.25), hair=(0.1, 0.07, 0.05)),
    character((7, 0, 0), (0.95, 0.85, 0.2), (0.35, 0.2, 0.5), skin=(0.98, 0.82, 0.68), hair=(0.85, 0.55, 0.2)),
    character((-3.5, 6, 0), (0.9, 0.4, 0.75), (0.2, 0.2, 0.25), skin=(0.8, 0.6, 0.42), hair=(0.25, 0.12, 0.05)),
]
EX_BASE = [Vector(e["root"].location) for e in extras]
for e in extras:
    e["root"].parent = town
grandpa["root"].parent = town
hero = character((0, 0, 0), (0.92, 0.18, 0.18), (0.15, 0.2, 0.45), skin=(0.96, 0.78, 0.55), hair=(0.2, 0.12, 0.06))
hero["root"].parent = town
HERO_HOUSE = max(houses, key=lambda hh: (hh[0] > 0) * 100 - abs(hh[1] - 8) - abs(hh[0] - 24))

# floating pool blob + puddle
blob = sph(1.6, POOL + Vector((0, 0, 0.4)), WATER_M, town)
puddle = cyl(2.6, 0.06, POOL + Vector((3.6, -2.0, 0.05)), WATER_M, town, verts=32)

# clouds with bouncing kids
CLOUD = Vector((-4, 2, 30))
cloud = empty(CLOUD, town)
for (x, y, z, r) in [(0, 0, 0, 2.6), (2.6, 0.4, -0.3, 2.1), (-2.6, -0.2, -0.4, 2.0), (1.0, 1.6, 0.4, 1.9),
                     (-1.2, 1.4, 0.2, 1.8), (4.4, 0.9, -0.6, 1.4), (-4.3, 0.6, -0.7, 1.3)]:
    sph(r, (x, y, z), (1, 1, 1), cloud, seg=24, rough=0.9)
kids = [character((-1.2, -0.6, 2.2), (0.25, 0.75, 0.95), (0.95, 0.6, 0.2), parent=cloud, scale=0.7, hair=(0.95, 0.8, 0.3)),
        character((1.6, -0.2, 2.0), (0.6, 0.85, 0.3), (0.3, 0.3, 0.7), parent=cloud, scale=0.7, skin=(0.55, 0.38, 0.25),
                  hair=(0.1, 0.07, 0.05))]
for (x, y, z, r) in [(16, 30, 28, 2.2), (-22, 40, 34, 2.8), (30, -10, 36, 2.4)]:
    c = empty((x, y, z))
    for k2 in range(4):
        sph(r * random.uniform(0.7, 1.1), (k2 * r * 0.9 - r * 1.4, random.uniform(-1, 1), random.uniform(-0.5, 0.5)),
            (1, 1, 1), c, seg=20, rough=0.9)

# space
stars_mesh = bpy.data.meshes.new("stars")
verts, faces = [], []
for i in range(900):
    v = Vector((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized() * 700
    s = random.uniform(0.6, 1.8)
    base = len(verts)
    verts += [v + Vector((s, 0, 0)), v + Vector((0, s, 0)), v + Vector((-s, 0, 0)), v + Vector((0, -s, 0)),
              v + Vector((0, 0, s)), v + Vector((0, 0, -s))]
    faces += [(base, base + 1, base + 4), (base + 1, base + 2, base + 4), (base + 2, base + 3, base + 4),
              (base + 3, base, base + 4), (base + 1, base, base + 5), (base + 2, base + 1, base + 5),
              (base + 3, base + 2, base + 5), (base, base + 3, base + 5)]
stars_mesh.from_pydata([tuple(v) for v in verts], [], faces)
stars = bpy.data.objects.new("stars", stars_mesh)
scene.collection.objects.link(stars)
star_m = bpy.data.materials.new("star")
star_m.use_nodes = True
nt = star_m.node_tree
nt.nodes.remove(nt.nodes["Principled BSDF"])
em = nt.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (1, 1, 1, 1)
nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0])
stars.data.materials.append(star_m)
STAR_EM = em.inputs["Strength"]

earth = sph(70, (0, 0, -2000), None, seg=64)
em_ = bpy.data.materials.new("earth")
em_.use_nodes = True
n2 = em_.node_tree
bs = n2.nodes["Principled BSDF"]
noise = n2.nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 2.2
noise.inputs["Detail"].default_value = 6
ramp = n2.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position = 0.52
ramp.color_ramp.elements[0].color = (0.05, 0.25, 0.75, 1)
ramp.color_ramp.elements[1].position = 0.55
ramp.color_ramp.elements[1].color = (0.25, 0.6, 0.2, 1)
n2.links.new(noise.outputs["Fac"], ramp.inputs[0])
n2.links.new(ramp.outputs[0], bs.inputs["Base Color"])
bs.inputs["Roughness"].default_value = 0.6
earth.data.materials.append(em_)

# lights & world
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(48), math.radians(8), math.radians(35)))
sun = bpy.context.object
sun.data.energy = 3.6
sun.data.angle = math.radians(4)
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(180 - 30), 0, 0))
fill = bpy.context.object                         # soft bounce from below, keeps the island's underside readable
fill.data.energy = 0.9
fill.data.color = (0.75, 0.85, 1.0)
fill.data.use_shadow = False
world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
wn = world.node_tree
BG = wn.nodes["Background"]                      # what the camera sees
BG_L = wn.nodes.new("ShaderNodeBackground")      # what lights the scene (dimmer, so colours stay rich)
lp = wn.nodes.new("ShaderNodeLightPath")
mix = wn.nodes.new("ShaderNodeMixShader")
wn.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
wn.links.new(BG_L.outputs[0], mix.inputs[1])
wn.links.new(BG.outputs[0], mix.inputs[2])
wn.links.new(mix.outputs[0], wn.nodes["World Output"].inputs[0])
SKY = (0.2, 0.5, 1.0)

# camera
cam_data = bpy.data.cameras.new("cam")
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
target = empty()
tc = cam.constraints.new("TRACK_TO")
tc.target = target
tc.track_axis = "TRACK_NEGATIVE_Z"
tc.up_axis = "UP_Y"
cam_data.clip_end = 3000

# ------------------------------------------------------------------ timing
T_STRIKE = LE(2) - 0.35                 # "...strikes twelve."
T_FLOAT = SC[3][0]
T_FALL = LT(4, 1) + 0.1                 # "Everything falls."
FALL_D = 0.5
T_LAND = T_FALL + FALL_D
T_LIFT = LT(6, 1)                       # "Gravity turned off... and never came back."
T_SPACE = LT(6, 2)


def gravity_off(t):
    return T_FLOAT <= t < T_LAND


def float_h(t, h):
    if t < T_FLOAT:
        return 0.0
    u = clamp((t - T_FLOAT) / 6.5)
    up = h * (1 - (1 - u) ** 2) + 0.4 * math.sin(t * 1.7 + h)
    if t < T_FALL:
        return up
    k = clamp((t - T_FALL) / FALL_D)
    return up * (1 - k * k)


def town_z(t):
    if t < T_LIFT:
        return 0.0
    x = t - T_LIFT
    return 1.2 * x ** 2.6


def shake(t):
    s = Vector((0, 0, 0))
    for te, a in ((T_STRIKE, 0.35), (T_LAND, 0.9)):
        if t >= te:
            d = a * math.exp(-(t - te) * 5)
            s += Vector((math.sin(t * 61) * d, math.cos(t * 53) * d * 0.5, math.sin(t * 71 + 1) * d))
    return s


def camera(t):
    """Return (pos, look, lens) in TOWN space (town_z is added afterwards)."""
    if t < SC[1][0]:                                          # establishing fly-in to the tower
        u = smooth((t - 0.0) / (SC[1][0]))
        return vlerp((34, -52, 30), (10, -20, 13), u), vlerp((0, 0, 2), (0, TOWER_Y, 9), u), 28
    if t < LT(1, 1):                                          # plaza wide: everyone grabs something
        u = smooth((t - SC[1][0]) / (LT(1, 1) - SC[1][0]))
        return vlerp((1, -15, 4.5), (0.5, -12, 3.6), u), vlerp((0, 0, 1.5), (0.5, 1, 1.6), u), 30
    if t < SC[2][0]:                                          # grandpa + mayor
        u = smooth((t - LT(1, 1)) / (SC[2][0] - LT(1, 1)))
        return vlerp((0.6, -8.5, 2.3), (2.0, -7.6, 2.2), u), vlerp((1.4, 1, 1.6), (1.6, 1.2, 1.8), u), 26
    if t < SC[3][0]:                                          # clock close-up
        u = smooth((t - SC[2][0]) / (SC[3][0] - SC[2][0]))
        return vlerp((1.5, FACE.y - 9, FACE.z - 1.5), (0.4, FACE.y - 6.5, FACE.z - 0.6), u), FACE, 35
    if t < LT(3, 1):                                          # everything floats: low wide
        u = smooth((t - SC[3][0]) / (LT(3, 1) - SC[3][0]))
        return vlerp((2, -20.5, 1.3), (-1, -21.5, 2.4), u), vlerp((-2, -4, 3), (-3, -4, 8), u), 22
    if t < SC[4][0]:                                          # kids on the cloud
        u = smooth((t - LT(3, 1)) / (SC[4][0] - LT(3, 1)))
        return vlerp((4, -12, CLOUD.z + 2.5), (2.5, -10, CLOUD.z + 3.5), u), CLOUD + Vector((0, 0, 2.2)), 30
    if t < SC[5][0]:                                          # gravity returns
        u = smooth((t - SC[4][0]) / (SC[5][0] - SC[4][0]))
        return vlerp((7, -20, 5), (6, -19, 3.5), u), vlerp((-3, -3, 4.5), (-3, -3, 1.5), u), 24
    if t < SC[6][0]:                                          # rooftop trampoline
        hx, hy, hz, _ = HERO_HOUSE
        u = smooth((t - SC[5][0]) / (SC[6][0] - SC[5][0]))
        return vlerp((hx - 9, hy - 9, hz + 1.5), (hx - 8, hy - 7.5, hz + 3), u), Vector((hx, hy, hz + 2.6)), 30
    if t < T_LIFT:                                            # something went wrong
        u = smooth((t - SC[6][0]) / (T_LIFT - SC[6][0]))
        return vlerp((-4, -10, 2.0), (-3, -8, 2.6), u), vlerp((0, TOWER_Y, 9), (0, TOWER_Y, 11), u), 26
    if t < SC[7][0]:                                          # the whole town lifts off (camera stays on Earth)
        return None
    edge = Vector((0, -34.4, 0))                              # space: hero on the edge, Earth below
    u = smooth((t - SC[7][0]) / (SC[7][1] - SC[7][0]))
    return vlerp((5.0, -31.0, 2.6), (4.3, -31.8, 2.1), u), edge + vlerp((-5, -20, -9), (-6, -22, -11), u), 24


# ------------------------------------------------------------------ per-frame update
def update(scn, *_):
    t = scn.frame_current / FPS
    tz = town_z(t)
    town.location.z = tz

    # clock: 11:58 -> 12:00 at the strike, spins wildly when things go wrong
    m = -2.0 + 2.0 * smooth((t - SC[2][0]) / (T_STRIKE - SC[2][0])) if t < T_STRIKE else 0.0
    if t > SC[6][0]:
        m += (t - SC[6][0]) ** 2 * 8
    min_p.rotation_euler = (0, m * math.pi / 30, 0)
    hour_p.rotation_euler = (0, m * math.pi / 360, 0)

    # floaters (cars, dog)
    for f in floaters:
        o = f["o"]
        o.location.z = float_h(t, f["h"])
        base_rz = f.get("rz0")
        if base_rz is None:
            f["rz0"] = base_rz = o.rotation_euler.z
        if T_FLOAT <= t < T_LAND:
            d = t - T_FLOAT
            o.rotation_euler = (f["spin"][0] * d, f["spin"][1] * d, base_rz + f["spin"][2] * d)
        elif t >= T_LAND:
            o.rotation_euler = f["land"]
            if f["land"][0] == math.pi or f["land"][1] == math.pi:
                o.location.z = 1.4 if o is not dog else 1.25
            elif f["land"][0] == math.pi / 2 or f["land"][1] == math.pi / 2:
                o.location.z = 0.95
        else:
            o.rotation_euler = (0, 0, base_rz)
    for i, p in enumerate(dog_legs):
        p.rotation_euler = (0.8 * math.sin(t * 12 + i * 1.6) if gravity_off(t) else 0, 0, 0)
    tail.rotation_euler = (0, 0.6 * math.sin(t * 14), 0)

    # people
    for i, e in enumerate(extras):
        b = EX_BASE[i]
        r = e["root"]
        if t < T_FLOAT:
            a = t * 1.3 + i * 2.1
            r.location = b + Vector((1.6 * math.cos(a), 1.6 * math.sin(a), 0))
            r.rotation_euler = (0, 0, a + math.pi)
            walk(e, t * 11 + i, 0.8)
        elif t < T_LAND:
            d = t - T_FLOAT
            r.location = b + Vector((0, 0, float_h(t, 5 + 2.5 * i)))
            r.rotation_euler = (0.3 * math.sin(d * 1.3 + i), 0.5 * d * (1 if i % 2 else -1), d * 0.6 + i)
            flail(e, t, 1 + 0.2 * i)
        else:
            r.location = b + Vector((0, 0, 0.27))
            r.rotation_euler = (-math.pi / 2, 0, i * 1.3)
            rest(e)
            e["arms"][0].rotation_euler = (math.pi, 0, -0.3)
            e["arms"][1].rotation_euler = (math.pi, 0, 0.3)

    # grandpa holds the ball and never moves
    for a in grandpa["arms"]:
        a.rotation_euler = (-1.15, 0, 0)
    grandpa["arms"][0].rotation_euler = (-1.15, 0, -0.25)
    grandpa["arms"][1].rotation_euler = (-1.15, 0, 0.25)
    grandpa["head"].rotation_euler = (0, 0, 0.25 * math.sin(t * 2.0)) if gravity_off(t) else (0, 0, 0)

    # mayor hugs the lamp post: horizontal like a flag while gravity is off
    for i, a in enumerate(mayor["arms"]):
        a.rotation_euler = (-1.6, 0, 0.55 if i == 0 else -0.55)
    if gravity_off(t):
        d = t - T_FLOAT
        ang = math.radians(95) * smooth(d / 2.0) + 0.12 * math.sin(t * 3)
        if t > T_FALL:
            ang *= 1 - clamp((t - T_FALL) / 0.25)
        mayor_grip.rotation_euler = (0, ang, 0)
        for i, l in enumerate(mayor["legs"]):
            l.rotation_euler = (0.6 * math.sin(t * 9 + i * math.pi), 0, 0)
    else:
        mayor_grip.rotation_euler = (0, 0, 0)
        rest(mayor)
        for i, a in enumerate(mayor["arms"]):
            a.rotation_euler = (-1.6, 0, 0.55 if i == 0 else -0.55)

    # pool blob
    if t < T_FLOAT:
        blob.hide_render = True
        puddle.hide_render = True
        water.location.z = 0.36
    else:
        water.location.z = -0.2
        if t < T_LAND:
            blob.hide_render = False
            puddle.hide_render = True
            h = float_h(t, 10)
            blob.location = POOL + Vector((1.5 * math.sin((t - T_FLOAT) * 0.6), 0, 1.6 + h))
            w = 0.12 * math.sin(t * 5)
            g = smooth((t - T_FLOAT) / 0.8)
            blob.scale = ((1 + w) * g, (1 - w) * g, (1 - w * 1.5) * g)
        else:
            blob.hide_render = True
            puddle.hide_render = False

    # kids bounce on the cloud
    for i, kd in enumerate(kids):
        ph = t * 3.2 + i * 1.7
        kd["root"].location.z = 2.0 + 2.2 * abs(math.sin(ph))
        up = abs(math.sin(ph)) > 0.2
        for a in kd["arms"]:
            a.rotation_euler = (math.pi * (0.85 if up else 0.2), 0, 0)
        for l in kd["legs"]:
            l.rotation_euler = (0.3 * math.sin(ph * 2), 0, 0)

    # hero: rooftop trampoline, then sitting on the edge of the town in space
    if t < SC[7][0]:
        hx, hy, hz, _ = HERO_HOUSE
        ph = t * 3.0
        hero["root"].location = (hx, hy, hz + 3.2 * abs(math.sin(ph)))
        hero["root"].rotation_euler = (0, 0, math.pi * 1.25)
        for a in hero["arms"]:
            a.rotation_euler = (math.pi * 0.9 if abs(math.sin(ph)) > 0.25 else 0.4, 0, 0)
        for i, l in enumerate(hero["legs"]):
            l.rotation_euler = (0.25 * math.sin(ph * 2 + i), 0, 0)
    else:
        hero["root"].location = (0, -34.6, -0.95)
        hero["root"].rotation_euler = (0, 0, 0)
        for l in hero["legs"]:
            l.rotation_euler = (-math.pi / 2 + 0.25 * math.sin(t * 3 + l.location.x * 4), 0, 0)
        hero["arms"][0].rotation_euler = (0.3, 0, 0)
        wave = clamp((t - SC[7][0] - 1.2) / 0.3)
        hero["arms"][1].rotation_euler = (math.pi * 0.85 * wave, 0, 0.3 * math.sin(t * 10) * wave)
        hero["head"].rotation_euler = (-0.2, 0, 0.35 * smooth((t - SC[7][0]) / 1.0) - 0.15)

    # sky -> space
    sp = smooth((t - T_SPACE) / 2.0)
    col = vlerp(SKY, (0.0, 0.0, 0.01), sp)
    BG.inputs["Color"].default_value = (*col, 1)
    BG.inputs["Strength"].default_value = lerp(1.0, 0.05, sp)
    BG_L.inputs["Color"].default_value = (*col, 1)
    BG_L.inputs["Strength"].default_value = lerp(0.3, 0.03, sp)
    world.color = col
    STAR_EM.default_value = lerp(0.0, 6.0, sp)
    stars.hide_render = sp <= 0
    outer.hide_render = sp > 0
    earth.hide_render = t < T_SPACE + 1.0
    earth.location = Vector((-30, -260, tz - 140))
    sun.data.energy = lerp(3.6, 4.5, sp)

    # camera
    c = camera(t)
    if c is None:                                             # watching the town take off from the ground
        u = smooth((t - T_LIFT) / (SC[7][0] - T_LIFT))
        pos = vlerp((0, -92, 4), (0, -105, 6), u) + Vector((0, 0, tz * smooth((t - T_LIFT) / 1.6) * 0.85))
        look = Vector((0, 0, tz + 4 - 6 * u))
        lens = lerp(30, 24, u)
    else:
        pos, look, lens = Vector(c[0]), Vector(c[1]), c[2]
        pos.z += tz
        look = look + Vector((0, 0, tz))
    if t >= SC[7][0]:                                         # in space: key light from behind the camera
        d = (look - pos).normalized() + Vector((0.3, 0, -0.5))
        sun.rotation_euler = d.normalized().to_track_quat("-Z", "Y").to_euler()
    else:
        sun.rotation_euler = (math.radians(48), math.radians(8), math.radians(35))
    cam.location = pos + shake(t)
    target.location = look
    cam_data.lens = lens


bpy.app.handlers.frame_change_pre.append(update)

# ------------------------------------------------------------------ render settings
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
f0, f1 = (int(argv[0]), int(argv[1])) if len(argv) >= 2 else (0, TL["frames"] - 1)
pct = int(argv[2]) if len(argv) >= 3 else 100
r = scene.render
r.engine = os.environ.get("ENGINE", "BLENDER_EEVEE_NEXT")
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, pct
r.fps = FPS
r.image_settings.file_format = "PNG"
r.filepath = os.path.join(OUT, "f_")
r.use_lock_interface = True
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Punchy"
scene.view_settings.exposure = 0.0
if r.engine == "BLENDER_EEVEE_NEXT":
    scene.eevee.taa_render_samples = int(os.environ.get("SAMPLES", "12"))
    scene.eevee.use_shadows = True
    scene.eevee.shadow_ray_count = 1
    scene.eevee.shadow_step_count = 4
if r.engine == "BLENDER_WORKBENCH":
    sh = scene.display.shading
    sh.light = "STUDIO"
    sh.color_type = "MATERIAL"
    sh.show_shadows = True
    sh.shadow_intensity = 0.45
    sh.show_cavity = True
    sh.cavity_type = "WORLD"
    sh.cavity_ridge_factor = 0.6
    sh.cavity_valley_factor = 0.8
    sh.show_object_outline = False
    sh.show_specular_highlight = True
    scene.display.render_aa = "8"
    scene.display.light_direction = (0.45, -0.35, 0.82)
scene.frame_start, scene.frame_end = f0, f1
if os.environ.get("NO_RENDER") != "1":
    bpy.ops.render.render(animation=True)
