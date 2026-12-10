"""Episode 2 remake: "In This Town, Gravity Turns Off Every Tuesday", built from ready Sketchfab assets.

Run:  TL=<timeline.json> OUT=<frames dir> FACES=<faces dir> blender -b -P gravity_town_v2.py -- <f0> <f1> [scale%]
      STILLS="f,f,f" renders only those frames (quick framing checks).
All motion is a function of time t (frame_change_pre handler), timed to the narration in timeline.json.
Assets (see assets_lib.UID, credits in <ASSETS>/credits.json): city tile, Big Ben, toon cars, rigged dog,
pool, duck float, trampoline, clouds, PSX Earth, bowling ball, top hat, floating rock, R15 rig + hair.
"""
import json, math, os, random, sys

import bpy
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assets_lib as L

TL = json.load(open(os.environ["TL"]))
OUT = os.environ.get("OUT", "/tmp/frames")
FACES = L.face_paths(os.environ["FACES"])
CLOCK_PNG = os.path.join(os.environ["FACES"], "clock.png")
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
VL = bpy.context.view_layer


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    scene.collection.objects.link(o)
    o.parent = parent
    o.location = loc
    return o


def parent_keep(o, p):
    VL.update()
    mw = o.matrix_world.copy()
    o.parent = p
    o.matrix_parent_inverse = p.matrix_world.inverted() if p else Matrix()
    o.matrix_world = mw


def asset_root(key, name, size, axis=2, loc=(0, 0, 0), rotz=0.0, parent=None):
    """Import an asset, bake it under one root (floor centre at origin), scale its bbox along `axis` to `size`."""
    roots, new = L.import_asset(key)
    root, _ = L.bake_into_root(new, name)
    root.location = (0, 0, 0)
    VL.update()
    k = L.fit(root, size, axis)
    root.scale = (k, k, k)
    root.rotation_euler = (0, 0, rotz)
    root.location = loc
    if parent:
        parent_keep(root, parent)
    return root, new


def ray_down(x, y, top=80.0, ignore=()):
    dg = bpy.context.evaluated_depsgraph_get()
    o = Vector((x, y, top))
    for _ in range(8):
        hit, loc, nrm, idx, obj, mw = scene.ray_cast(dg, o, Vector((0, 0, -1)))
        if not hit:
            return None
        if obj.name not in ignore:
            return loc.z
        o = loc - Vector((0, 0, 0.01))
    return None


# ------------------------------------------------------------------ the town tile (+8 neighbour instances)
town = empty("town")                       # everything that flies away is parented here
city_roots, city_objs = L.import_asset("city", "city_src")
CITY_COL = bpy.data.collections["city_src"]


def drop_bad_normal_maps(objs):
    """Some city textures ship 'normal' maps that are tilted on average (mean ~(0.70,0.70,0.91) instead of
    (0.5,0.5,1)): every pixel's normal leans away from the sun and whole sunlit facades render black."""
    import numpy as np
    seen, bad = set(), []
    for o in objs:
        for sl in getattr(o, "material_slots", []):
            m = sl.material
            if not m or not m.use_nodes or m.name in seen:
                continue
            seen.add(m.name)
            for nm in [n for n in m.node_tree.nodes if n.bl_idname == "ShaderNodeNormalMap"]:
                src = nm.inputs["Color"].links[0].from_node if nm.inputs["Color"].links else None
                if not (src and src.bl_idname == "ShaderNodeTexImage" and src.image):
                    continue
                img = src.image
                px = np.empty(len(img.pixels), dtype=np.float32)
                img.pixels.foreach_get(px)
                mu = px.reshape(-1, img.channels)[:, :3].mean(axis=0)
                if abs(mu[0] - 0.5) > 0.1 or abs(mu[1] - 0.5) > 0.1:
                    for l in list(nm.outputs["Normal"].links):
                        m.node_tree.links.remove(l)
                    bad.append((m.name, [round(float(x), 2) for x in mu]))
    print("DROPPED_NORMALS", len(bad), bad[:12])


drop_bad_normal_maps(city_objs)

# the inner court behind the tower sits under a 10 m overhang: no sun, little sky. A soft warm bounce card
# (what a film crew would use) lifts it from pure black to a readable shaded wall.
bpy.ops.object.light_add(type="AREA", location=(11.0, -16.5, 5.0))
court_fill = bpy.context.object
court_fill.name = "court_fill"
court_fill.data.shape = "RECTANGLE"
court_fill.data.size, court_fill.data.size_y = 9.0, 9.0
court_fill.data.energy = float(os.environ.get("COURT", "650"))
court_fill.data.color = (1.0, 0.9, 0.78)
court_fill.rotation_euler = (math.radians(-90), 0, 0)       # facing -Y, into the court
court_fill.visible_glossy = False
court_fill.parent = town
VL.update()
CMN, CMX = L.world_bbox(city_objs)
TILE_C = Vector(((CMN.x + CMX.x) / 2, (CMN.y + CMX.y) / 2, 0))
TILE_W, TILE_D = CMX.x - CMN.x, CMX.y - CMN.y

# lamp post the mayor hugs: the single-arm street light nearest the plaza corner
lamp_objs = [o for o in city_objs if o.type == "MESH" and o.data.materials and o.data.materials[0]
             and o.data.materials[0].name == "streetLightslightColors.048_1"]
lamp = min(lamp_objs, key=lambda o: (L.world_bbox([o])[0].xy + L.world_bbox([o])[1].xy - Vector((19.6, -19.8))).length)
_lv = [lamp.matrix_world @ v.co for v in lamp.data.vertices]
_low = [v for v in _lv if v.z < 0.6] or _lv
LAMP = Vector((sum(v.x for v in _low) / len(_low), sum(v.y for v in _low) / len(_low), 0))

# roofs for trampolines (ray cast while the source tile is still a real, renderable collection)
ROOF_CANDIDATES = [(-2.0, -15.6), (-4.0, 2.0), (-8.0, 14.0), (-16.0, -12.0), (-16.0, 12.0), (-6.0, -4.0)]
ROOFS = []
for (x, y) in ROOF_CANDIDATES:
    zs = [ray_down(x + dx, y + dy) for dx, dy in ((0, 0), (-0.7, 0), (0.7, 0), (0, -0.7), (0, 0.7))]
    if None not in zs and max(zs) - min(zs) < 0.3 and min(zs) > 3.0:
        ROOFS.append(Vector((x, y, max(zs))))
print("ROOFS", [tuple(round(c, 2) for c in r) for r in ROOFS], "LAMP", tuple(LAMP), "TILE", TILE_C, TILE_W, TILE_D)

# clear street clutter (barriers with signs, cones) off the plaza where the action happens
for o in city_objs:
    if o.type == "MESH":
        a, b = L.world_bbox([o])
        c = (a + b) / 2
        if 2.0 < c.x < 9.4 and -14.5 < c.y < -9.9 and b.z < 1.7 and max(b.x - a.x, b.y - a.y) < 2.6 and o is not lamp:
            o.hide_render = True
            print("HIDE", o.name, tuple(round(v, 1) for v in c))

for lc in VL.layer_collection.children:
    if lc.collection == CITY_COL:
        lc.exclude = True


def tile_instance(name, off, rot, parent=None):
    e = bpy.data.objects.new(name, None)
    e.instance_type = "COLLECTION"
    e.instance_collection = CITY_COL
    scene.collection.objects.link(e)
    R = Matrix.Rotation(rot, 4, "Z")
    e.matrix_world = Matrix.Translation(TILE_C + Vector(off) - (R @ TILE_C)) @ R
    if parent:
        parent_keep(e, parent)
    return e


tile_instance("tile_center", (0, 0, 0), 0.0, town)
for ix in (-1, 0, 1):
    for iy in (-1, 0, 1):
        if ix or iy:
            tile_instance(f"tile_{ix}_{iy}", (ix * TILE_W, iy * TILE_D, 0), math.pi if (ix + iy) % 2 else 0.0)

# ------------------------------------------------------------------ ground: grass around, a pit under the town
def grass_mat():
    """Scanned CC0 grass (Poly Haven leafy_grass) tiled every 2.5 m, broken up by a large-scale tint noise."""
    m = bpy.data.materials.new("grass")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    d = os.path.join(L.ASSETS, "polyhaven", "leafy_grass")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.4, 0.4, 0.4)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    def img(fn, nc):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(d, fn))
        if nc:
            t.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs[0], t.inputs[0])
        return t
    col, nor, rgh = img("col.jpg", False), img("nor.jpg", True), img("rough.jpg", True)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.05
    nz.inputs["Detail"].default_value = 4
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.42, 0.8, 0.3, 1)
    ramp.color_ramp.elements[1].color = (0.6, 1.0, 0.42, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs[0])
    mul = nt.nodes.new("ShaderNodeMixRGB")
    mul.blend_type = "MULTIPLY"
    mul.inputs["Fac"].default_value = 1.0
    nt.links.new(col.outputs[0], mul.inputs[1])
    nt.links.new(ramp.outputs[0], mul.inputs[2])
    nt.links.new(mul.outputs[0], b.inputs["Base Color"])
    nt.links.new(rgh.outputs[0], b.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = 1.0
    nt.links.new(nor.outputs[0], nm.inputs["Color"])
    nt.links.new(nm.outputs[0], b.inputs["Normal"])
    m.diffuse_color = (0.2, 0.4, 0.1, 1)
    return m


def plane(name, x0, x1, y0, y1, z, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)])
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    o.data.materials.append(mat)
    return o


GRASS = grass_mat()
DIRT = L.pbr("dirt", (0.22, 0.14, 0.08), 0.95)
gx0, gx1 = CMN.x, CMX.x
gy0, gy1 = CMN.y, CMX.y
FAR = 3000
ground = [plane("g_s", -FAR, FAR, -FAR, gy0, -0.05, GRASS), plane("g_n", -FAR, FAR, gy1, FAR, -0.05, GRASS),
          plane("g_w", -FAR, gx0, gy0, gy1, -0.05, GRASS), plane("g_e", gx1, FAR, gy0, gy1, -0.05, GRASS)]
pit = []
bpy.ops.mesh.primitive_cube_add(size=1)
pit_box = bpy.context.object
pit_box.scale = (TILE_W, TILE_D, 9)
pit_box.location = (TILE_C.x, TILE_C.y, -4.55)
bpy.ops.object.transform_apply(scale=True)
import bmesh
_bm = bmesh.new()
_bm.from_mesh(pit_box.data)
bmesh.ops.delete(_bm, geom=[f for f in _bm.faces if f.normal.z > 0.5], context="FACES")   # open-topped crater
bmesh.ops.reverse_faces(_bm, faces=list(_bm.faces))                                        # seen from inside
_bm.to_mesh(pit_box.data)
_bm.free()
pit_box.data.materials.append(DIRT)
pit_box.name = "pit"

# soil slab + floating rock under the town
bpy.ops.mesh.primitive_cube_add(size=1)
slab = bpy.context.object
slab.name = "soil_slab"
slab.scale = (TILE_W * 0.995, TILE_D * 0.995, 1.6)
slab.location = (TILE_C.x, TILE_C.y, -0.86)
bpy.ops.object.transform_apply(scale=True)
bv = slab.modifiers.new("bev", "BEVEL")
bv.width = 0.25
bv.segments = 3
slab.data.materials.append(DIRT)
slab.parent = town
rock, _ = L.import_asset("island")
rock_root, rsz = L.bake_into_root(_, "island_rock")
rock_root.location = (0, 0, 0)
VL.update()
rsz = L.size_of(rock_root)
rock_root.scale = (TILE_W * 0.97 / rsz.x, TILE_D * 0.97 / rsz.y, 26 / rsz.z)
VL.update()
rmn, rmx = L.world_bbox([rock_root] + list(rock_root.children_recursive))
rock_root.location = (TILE_C.x - (rmn.x + rmx.x) / 2, TILE_C.y - (rmn.y + rmx.y) / 2, -1.4 - rmx.z)
parent_keep(rock_root, town)

# ------------------------------------------------------------------ clock tower (Big Ben) + animated dial
TOWER = Vector((12.5, -14.7, 0))
TOWER_H = 18.0
tower, tower_objs = asset_root("bigben", "tower", TOWER_H, 2, TOWER, 0.0, town)
VL.update()
DIAL_Z = (0.5 + 0.040) * TOWER_H
DIAL_R = 0.058 * TOWER_H
tw_mesh = [o for o in tower_objs if o.type == "MESH"]
def ray_objs(objs, origin, direction):
    best = None
    for ob in objs:
        inv = ob.matrix_world.inverted()
        lo = inv @ origin
        ld = (inv.to_3x3() @ direction).normalized()
        hit, loc, nrm, idx = ob.ray_cast(lo, ld)
        if hit:
            w = ob.matrix_world @ loc
            dd = (w - origin).length
            if best is None or dd < best[0]:
                best = (dd, w)
    return best[1] if best else None


dials = []          # (hour pivot, minute pivot)
dial_mat = L.image_mat("dial", CLOCK_PNG)
dial_mat.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, 0.97, 0.88, 1)
dial_mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.15
IRON = L.pbr("iron", (0.03, 0.03, 0.035), 0.35, metal=0.8)
for k in range(4):
    a = k * math.pi / 2
    out = Vector((math.sin(a), -math.cos(a), 0))          # k=0 faces -Y (south), k=2 faces +Y (north)
    o = TOWER + out * 12 + Vector((0, 0, DIAL_Z))
    loc = ray_objs(tw_mesh, o, -out)
    front = (loc if loc else TOWER + out * 1.6 + Vector((0, 0, DIAL_Z))) + out * 0.03
    piv = empty(f"dial_{k}", front)
    piv.rotation_euler = (math.pi / 2, 0, a)
    parent_keep(piv, town)
    bpy.ops.mesh.primitive_circle_add(vertices=64, radius=DIAL_R, fill_type="NGON")
    disc = bpy.context.object
    disc.data.materials.append(dial_mat)
    me = disc.data
    uv = me.uv_layers.new(name="uv")
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (0.5 + v.x / (2 * DIAL_R), 0.5 + v.y / (2 * DIAL_R))
    disc.parent = piv
    disc.location = (0, 0, 0)
    disc.rotation_euler = (0, 0, 0)
    hp = empty(f"hour_{k}", (0, 0, 0.03), piv)
    mp = empty(f"min_{k}", (0, 0, 0.06), piv)
    for pv, ln, wd in ((hp, 0.55, 0.075), (mp, 0.82, 0.05)):
        bpy.ops.mesh.primitive_cube_add(size=1)
        h = bpy.context.object
        h.scale = (wd * DIAL_R, ln * DIAL_R, 0.02)
        h.location = (0, ln * DIAL_R * 0.42, 0)
        h.data.materials.append(IRON)
        h.parent = pv
    bpy.ops.mesh.primitive_cylinder_add(radius=0.07 * DIAL_R, depth=0.06, vertices=24)
    cap = bpy.context.object
    cap.data.materials.append(IRON)
    cap.parent = piv
    cap.location = (0, 0, 0.08)
    dials.append((hp, mp))

# ------------------------------------------------------------------ props
POOL = Vector((5.0, -15.2, 0))
pool, pool_objs = asset_root("pool", "pool", 7.0, 1, POOL + Vector((0, 0, -0.55)), math.pi / 2, town)
pool_water = next(o for o in pool_objs if o.type == "MESH" and o.data.materials[0].name == "Material.001")
WATER = bpy.data.materials.new("water")
WATER.use_nodes = True
_b = WATER.node_tree.nodes["Principled BSDF"]
_b.inputs["Base Color"].default_value = (0.12, 0.55, 0.9, 1)
_b.inputs["Transmission Weight"].default_value = 0.55
_b.inputs["Roughness"].default_value = 0.03
_b.inputs["IOR"].default_value = 1.33
_nz = WATER.node_tree.nodes.new("ShaderNodeTexNoise")
_nz.inputs["Scale"].default_value = 3.0
_bp = WATER.node_tree.nodes.new("ShaderNodeBump")
_bp.inputs["Strength"].default_value = 0.15
WATER.node_tree.links.new(_nz.outputs["Fac"], _bp.inputs["Height"])
WATER.node_tree.links.new(_bp.outputs["Normal"], _b.inputs["Normal"])
WATER.diffuse_color = (0.3, 0.7, 1.0, 1)
pool_water.data.materials[0] = WATER
VL.update()
_pw0 = pool_water.location.copy()

# the floating water blob (+ a duck float riding it)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1.7)
blob = bpy.context.object
blob.name = "blob"
for p in blob.data.polygons:
    p.use_smooth = True
blob_tex = bpy.data.textures.new("blobn", "CLOUDS")
blob_tex.noise_scale = 0.9
disp = blob.modifiers.new("disp", "DISPLACE")
disp.texture = blob_tex
disp.texture_coords = "OBJECT"
disp.strength = 0.55
disp.mid_level = 0.5
blob_tc = empty("blob_tc")
disp.texture_coords_object = blob_tc
blob.data.materials.append(WATER)
blob.parent = town
duck, _ = asset_root("duck", "duck", 1.5, 0, (0, 0, 0), 0.0)
duck.parent = town

# cars (four toon cars from one pack, split into separate roots)
car_roots, car_new = L.import_asset("cars")
CARS = {}
for o in car_new:
    if o.name.startswith("SHTV_Prefab_Car_"):
        kind = o.name.split("_")[-1].split(".")[0]
        kids = [o] + list(o.children_recursive)
        r, _ = L.bake_into_root(kids, f"car_{kind}")
        CARS[kind] = r
for o in car_new:
    if o.type == "EMPTY" and not o.name.startswith("SHTV") and not o.children:
        pass
CAR_K = 2.15
CAR_SPOTS = {"Police": ((-2.2, -8.7), math.pi / 2), "Sedan": ((12.6, -8.2), -math.pi / 2),
             "Hatchback": ((16.6, -2.5), 0.0), "Ambilance": ((16.6, -12.8), math.pi)}
floaters = []
for kind, ((x, y), rz) in CAR_SPOTS.items():
    r = CARS.get(kind)
    if not r:
        continue
    parent_keep(r, None)
    r.scale = (CAR_K,) * 3
    r.location = (x, y, 0)
    r.rotation_euler = (0, 0, rz)
    r.parent = town
    floaters.append(dict(o=r, h=random.uniform(6, 11), spin=(random.uniform(-0.8, 0.8), random.uniform(-0.6, 0.6),
                                                             random.uniform(-0.5, 0.5)), rz=rz, base=Vector((x, y, 0))))

# dog (rigged, plays its own actions)
dog, dog_objs = asset_root("dog", "dog", 1.25, 1, (4.6, -12.3, 0), math.pi / 2, town)
dog_arm = next(o for o in dog_objs if o.type == "ARMATURE")
if dog_arm.animation_data:
    dog_arm.animation_data.action = None
DOG_ACT = {a.name: a for a in bpy.data.actions if a.name in ("WalkCycle", "RunCycle", "IdleLieDown", "Jump", "IdleSit")}
DOG_BASE = Vector((4.6, -12.3, 0))

# trampolines on rooftops
tramps = []
for i, r in enumerate(ROOFS[:5]):
    t_root, t_objs = asset_root("trampoline", f"tramp{i}", 2.6 if i else 3.0, 0, (0, 0, 0), random.uniform(0, 6.28))
    for o in t_objs:
        if o.name.startswith("beachBall"):
            o.hide_render = True
    VL.update()
    t_root.location = r
    t_root.parent = town
    tr = t_root
    if tr.animation_data:
        tr.animation_data.action = None
    tramps.append((t_root, r))
HERO_ROOF = ROOFS[0] if ROOFS else Vector((-3.5, -14.0, 8.0))

# clouds: one low cloud for the kids, big ones around the horizon
CLOUD = Vector((5.0, -3.0, 26.0))
cloud, cl_objs = asset_root("clouds", "cloud_kids", 13.0, 1, CLOUD, 0.4, town)
cloud_mesh = [o for o in cl_objs if o.type == "MESH"]
CLOUD_MAT = L.pbr("cloudm", (1, 1, 1), 0.85, sss=0.3)
for o in cloud_mesh:
    o.data.materials.clear()
    o.data.materials.append(CLOUD_MAT)
    o.visible_shadow = False
VL.update()
for (x, y, z, s, rz) in [(-90, 160, 55, 46, 0.3), (120, 140, 70, 52, 1.9), (-160, -40, 60, 40, 2.6),
                         (170, -120, 50, 44, 4.0), (30, 260, 85, 60, 5.1), (-60, -230, 65, 48, 0.9)]:
    def deep_copy(o, par):
        cc = o.copy()
        scene.collection.objects.link(cc)
        cc.parent = par
        for ch in o.children:
            deep_copy(ch, cc)
        return cc
    c = deep_copy(cloud, None)
    c.matrix_parent_inverse = Matrix()
    c.location = (x, y, z)
    c.scale = Vector(cloud.scale) * (s / 13.0)
    c.rotation_euler = (0, 0, rz)

# Earth for the ending
earth, _ = asset_root("earth", "earth", 380.0, 2, (0, 0, -5000), 0.0)
EARTH_SPIN = earth.rotation_euler.copy()

# ------------------------------------------------------------------ characters
def char(name, **kw):
    c = L.Character(name, faces=FACES, **kw)
    c.root.parent = town
    return c


grandpa = char("grandpa", skin=(0.78, 0.5, 0.34), shirt=(0.1, 0.3, 0.17), pants=(0.22, 0.15, 0.1),
               hair="pack:blond", hair_color=(0.5, 0.0, 1.15), face="content", height=1.8,
               shirt_tex="knitted_fleece", pants_tex="ribbed_corduroy")
mayor = char("mayor", skin=(0.86, 0.56, 0.4), shirt=(0.035, 0.035, 0.045), pants=(0.035, 0.035, 0.045), hat="tophat",
             face="smile", height=1.9, shirt_tex="caban", pants_tex="caban")
hero = char("hero", skin=(0.82, 0.52, 0.32), shirt=(0.9, 0.16, 0.14), pants=(0.14, 0.2, 0.45), hair="pack:brown",
            face="smile", height=1.85)
ex1 = char("ex1", skin=(0.5, 0.33, 0.21), shirt=(0.18, 0.62, 0.36), pants=(0.22, 0.22, 0.5), hair="hair_spiky",
           hair_color=(0.08, 0.05, 0.03), face="smile", height=1.8)
ex2 = char("ex2", skin=(0.86, 0.58, 0.42), shirt=(0.95, 0.78, 0.18), pants=(0.32, 0.18, 0.45), hair="pack:blond",
           face="laugh", height=1.75)
ex3 = char("ex3", skin=(0.7, 0.45, 0.3), shirt=(0.85, 0.35, 0.65), pants=(0.18, 0.18, 0.22), hair="pack:blond_long",
           face="smile", height=1.78, shirt_tex="jersey_melange")
kid1 = char("kid1", skin=(0.82, 0.55, 0.36), shirt=(0.2, 0.6, 0.95), pants=(0.95, 0.6, 0.2), hair="pack:blue",
            face="laugh", height=1.35)
kid2 = char("kid2", skin=(0.48, 0.31, 0.2), shirt=(0.55, 0.85, 0.3), pants=(0.3, 0.3, 0.7), hair="pack:bacon_girl",
            face="laugh", height=1.3)
EXTRAS = [ex1, ex2, ex3]
EX_PATH = [(Vector((3.2, -10.6, 0)), Vector((7.6, -10.6, 0))), (Vector((7.2, -12.3, 0)), Vector((2.6, -12.0, 0))),
           (Vector((1.6, -9.9, 0)), Vector((1.6, -12.8, 0)))]

# bowling ball in grandpa's hands, mayor's grip on the lamp post
ball, _ = asset_root("bowling", "ball", 0.27, 2, (0, 0, 0), 0.0)
ball.parent = grandpa.root
GR = Vector((8.85, -11.3, 0))
mayor_grip = empty("mayor_grip", LAMP + Vector((0, 0, 1.25)), town)
mayor.root.parent = mayor_grip

# ------------------------------------------------------------------ poses (angles in radians on top of the R15 rest pose)
# measured on this rig: arms raise sideways with -X; left arm swings forward with +Z, right arm with -Z;
# legs swing forward with +X; knees bend with -X; head turns with Y and nods with +X.
ARMS_DOWN = 0.42


def p_stand(c, t=0.0, look=0.0):
    c.pose(LeftArm=(ARMS_DOWN, 0, 0.05), RightArm=(ARMS_DOWN, 0, -0.05), Head=(0, look + 0.05 * math.sin(t * 1.3), 0))


def p_walk(c, ph, amp=0.55):
    s = math.sin(ph)
    c.pose(LeftUpLeg=(amp * s, 0, 0), RightUpLeg=(-amp * s, 0, 0),
           LeftLeg=(-0.5 * max(0.0, -s), 0, 0), RightLeg=(-0.5 * max(0.0, s), 0, 0),
           LeftArm=(ARMS_DOWN, 0, -0.7 * amp * s), RightArm=(ARMS_DOWN, 0, -0.7 * amp * s),
           Spine=(0, 0.06 * s, 0))


def p_flail(c, t, k=1.0):
    a = 0.5 * math.sin(t * 9 * k)
    b = 0.5 * math.sin(t * 9 * k + 2)
    c.pose(LeftArm=(-1.9 + a, 0, 0.3 * b), RightArm=(-1.9 + b, 0, 0.3 * a),
           LeftForeArm=(0, 0, 0.4 * a), RightForeArm=(0, 0, -0.4 * b),
           LeftUpLeg=(0.6 * math.sin(t * 8 * k), 0, 0.15), RightUpLeg=(-0.6 * math.sin(t * 8 * k), 0, -0.15),
           LeftLeg=(-0.4 - 0.3 * math.sin(t * 8 * k), 0, 0), RightLeg=(-0.4 + 0.3 * math.sin(t * 8 * k), 0, 0))


def p_hold_front(c, t=0.0):
    c.pose(LeftArm=(0.75, 0, 1.0), RightArm=(0.75, 0, -1.0), LeftForeArm=(0, 0, 0.55), RightForeArm=(0, 0, -0.55),
           Spine=(-0.06, 0, 0), Head=(0.12, 0.25 * math.sin(t * 1.6), 0))


def p_hug(c, t=0.0, legs=0.0):
    c.pose(LeftArm=(0.55, 0, 1.25), RightArm=(0.55, 0, -1.25), LeftForeArm=(0, 0, 1.0), RightForeArm=(0, 0, -1.0),
           LeftUpLeg=(legs * math.sin(t * 9), 0, 0.1), RightUpLeg=(-legs * math.sin(t * 9), 0, -0.1),
           LeftLeg=(-legs * 0.8 * (1 + math.sin(t * 9)) / 2, 0, 0), RightLeg=(-legs * 0.8 * (1 - math.sin(t * 9)) / 2, 0, 0))


def p_bounce(c, ph):
    up = abs(math.sin(ph))
    arm = ARMS_DOWN - 2.75 * smooth(up * 1.4)
    c.pose(LeftArm=(arm, 0, 0.2), RightArm=(arm, 0, -0.2),
           LeftUpLeg=(0.25 * (1 - up), 0, 0.12), RightUpLeg=(0.25 * (1 - up), 0, -0.12),
           LeftLeg=(-0.5 * (1 - up), 0, 0), RightLeg=(-0.5 * (1 - up), 0, 0))


def p_sit_edge(c, t, wave=0.0):
    sw = 0.25 * math.sin(t * 3)
    c.pose(LeftUpLeg=(1.55, 0, 0.1), RightUpLeg=(1.55, 0, -0.1), LeftLeg=(-1.4 + sw, 0, 0), RightLeg=(-1.4 - sw, 0, 0),
           LeftArm=(0.15, 0, -0.35), RightArm=(0.15 - 2.2 * wave, 0, -0.2 * wave),
           RightForeArm=(0, 0, -0.5 * wave * (1 + math.sin(t * 10)) / 2), Head=(-0.15, 0, 0))


def p_lie(c):
    c.pose(LeftArm=(-2.4, 0, 0), RightArm=(-2.4, 0, 0), LeftUpLeg=(0, 0, 0.2), RightUpLeg=(0, 0, -0.2))


# ------------------------------------------------------------------ lights, sky, space
SUN_AZ_POS = math.radians(60)                     # direction TO the sun (from +X, counter-clockwise)
SUN_EL = math.radians(47.8)
bpy.ops.object.light_add(type="SUN")
sun = bpy.context.object
sun.data.energy = float(os.environ.get("SUN", "3.6"))
sun.data.angle = math.radians(0.6)
sun.data.color = (1.0, 0.95, 0.86)
_sd = Vector((math.cos(SUN_AZ_POS) * math.cos(SUN_EL), math.sin(SUN_AZ_POS) * math.cos(SUN_EL), math.sin(SUN_EL)))
SUN_ROT = (-_sd).to_track_quat("-Z", "Y").to_euler()
sun.rotation_euler = SUN_ROT

world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
wn = world.node_tree
wn.nodes.clear()
w_out = wn.nodes.new("ShaderNodeOutputWorld")
# a real photographed sunny sky (Poly Haven HDRI, CC0), rotated so its sun matches the sun lamp
HDR_SUN_AZ, HDR_SUN_EL = math.radians(145.7), math.radians(47.8)
SKY_ROT = HDR_SUN_AZ - SUN_AZ_POS
tcw = wn.nodes.new("ShaderNodeTexCoord")
mapw = wn.nodes.new("ShaderNodeMapping")
mapw.inputs["Rotation"].default_value = (0, 0, SKY_ROT)
wn.links.new(tcw.outputs["Generated"], mapw.inputs["Vector"])
envt = wn.nodes.new("ShaderNodeTexEnvironment")
envt.image = bpy.data.images.load(os.path.join(L.ASSETS, "polyhaven", "sky_4k.hdr"))
wn.links.new(mapw.outputs[0], envt.inputs["Vector"])
grad = None
vor = wn.nodes.new("ShaderNodeTexVoronoi")
vor.feature = "DISTANCE_TO_EDGE" if False else "F1"
vor.inputs["Scale"].default_value = 420.0
starp = wn.nodes.new("ShaderNodeMath")
starp.operation = "LESS_THAN"
starp.inputs[1].default_value = 0.035
wn.links.new(tcw.outputs["Generated"], vor.inputs["Vector"])
wn.links.new(vor.outputs["Distance"], starp.inputs[0])
sep_c = wn.nodes.new("ShaderNodeSeparateColor")
wn.links.new(vor.outputs["Color"], sep_c.inputs[0])
keep = wn.nodes.new("ShaderNodeMath")              # only ~7% of the cells hold a star, with varied brightness
keep.operation = "GREATER_THAN"
keep.inputs[1].default_value = 0.93
wn.links.new(sep_c.outputs[0], keep.inputs[0])
both = wn.nodes.new("ShaderNodeMath")
both.operation = "MULTIPLY"
wn.links.new(starp.outputs[0], both.inputs[0])
wn.links.new(keep.outputs[0], both.inputs[1])
bright = wn.nodes.new("ShaderNodeMath")
bright.operation = "MULTIPLY"
wn.links.new(both.outputs[0], bright.inputs[0])
wn.links.new(sep_c.outputs[1], bright.inputs[1])
star_amt = wn.nodes.new("ShaderNodeMath")
star_amt.operation = "MULTIPLY"
wn.links.new(bright.outputs[0], star_amt.inputs[0])
STAR_K = star_amt.inputs[1]
space_col = wn.nodes.new("ShaderNodeMixRGB")
space_col.inputs["Color1"].default_value = (0.0, 0.0, 0.004, 1)
space_col.inputs["Color2"].default_value = (1.0, 1.0, 1.0, 1)
wn.links.new(star_amt.outputs[0], space_col.inputs["Fac"])
day_night = wn.nodes.new("ShaderNodeMixRGB")
DAYNIGHT = day_night.inputs["Fac"]
wn.links.new(envt.outputs["Color"], day_night.inputs["Color1"])
wn.links.new(space_col.outputs[0], day_night.inputs["Color2"])
bg_cam = wn.nodes.new("ShaderNodeBackground")
wn.links.new(day_night.outputs[0], bg_cam.inputs[0])
BG_CAM_S = bg_cam.inputs[1]
BG_CAM_S.default_value = 1.0
bg_light = wn.nodes.new("ShaderNodeBackground")
wn.links.new(day_night.outputs[0], bg_light.inputs[0])
DAY_FILL = float(os.environ.get("FILL", "1.6"))   # sky light on shaded walls
bg_light.inputs[1].default_value = DAY_FILL
lp = wn.nodes.new("ShaderNodeLightPath")
mix = wn.nodes.new("ShaderNodeMixShader")
wn.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
wn.links.new(bg_light.outputs[0], mix.inputs[1])
wn.links.new(bg_cam.outputs[0], mix.inputs[2])
wn.links.new(mix.outputs[0], w_out.inputs[0])
BG_L_S = bg_light.inputs[1]

# camera
cam_data = bpy.data.cameras.new("cam")
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
target = empty("cam_target")
tc = cam.constraints.new("TRACK_TO")
tc.target = target
tc.track_axis = "TRACK_NEGATIVE_Z"
tc.up_axis = "UP_Y"
cam_data.clip_start = 0.05
cam_data.clip_end = 20000
cam_data.dof.use_dof = True
cam_data.sensor_width = 36

# ------------------------------------------------------------------ timing
T_STRIKE = LE(2) - 0.35                 # "...strikes twelve."
T_FLOAT = SC[3][0]
T_FALL = LT(4, 1) + 0.1                 # "Everything falls."
FALL_D = 0.55
T_LAND = T_FALL + FALL_D
T_LIFT = LT(6, 1)                       # "Gravity turned off... and never came back."
T_SPACE = LT(6, 2)


def gravity_off(t):
    return T_FLOAT <= t < T_LAND


def float_h(t, h, delay=0.0):
    if t < T_FLOAT + delay:
        return 0.0
    u = clamp((t - T_FLOAT - delay) / 6.0)
    up = h * (1 - (1 - u) ** 2) + 0.35 * math.sin(t * 1.7 + h)
    if t < T_FALL:
        return up
    k = clamp((t - T_FALL) / FALL_D)
    return up * (1 - k * k)


def town_z(t):
    if t < T_LIFT:
        return 0.0
    x = t - T_LIFT
    return 1.3 * x ** 2.7


def shake(t):
    s = Vector((0, 0, 0))
    for te, a in ((T_STRIKE, 0.18), (T_LAND, 0.45), (T_LIFT, 0.25)):
        if t >= te:
            d = a * math.exp(-(t - te) * 5)
            s += Vector((math.sin(t * 61) * d, math.cos(t * 53) * d * 0.5, math.sin(t * 71 + 1) * d))
    return s


def dial_pos(k):
    VL.update()
    return dials[k][0].parent.matrix_world.translation.copy()


DN = dial_pos(2)          # north dial (seen from the plaza)
HR = HERO_ROOF
EDGE = Vector((-2.6, CMN.y + 0.05, 0.0))   # where the hero sits at the end (south edge of the tile)


def camera(t):
    """Return (pos, look, lens, fstop) in TOWN space (town_z is added afterwards); None = ground camera."""
    if t < SC[1][0]:                                          # establishing fly-in towards the clock tower
        u = smooth(t / SC[1][0])
        return (vlerp((58, -92, 52), (17, -40, 19), u), vlerp((2, 2, 0), (12.5, -14.7, 10.5), u), lerp(30, 34, u), 16)
    if t < LT(1, 1):                                          # plaza: everyone grabs something heavy
        u = smooth((t - SC[1][0]) / (LT(1, 1) - SC[1][0]))
        return (vlerp((1.6, -6.6, 3.3), (2.4, -7.0, 2.9), u), vlerp((7.6, -12.6, 1.7), (8.0, -12.3, 1.6), u), 24, 8)
    if t < SC[2][0]:                                          # grandpa + mayor
        u = smooth((t - LT(1, 1)) / (SC[2][0] - LT(1, 1)))
        return (vlerp((8.0, -6.5, 1.8), (8.4, -7.0, 1.75), u), vlerp((9.45, -10.85, 1.4), (9.5, -10.8, 1.45), u), 30, 3.5)
    if t < SC[3][0]:                                          # clock close-up
        u = smooth((t - SC[2][0]) / (SC[3][0] - SC[2][0]))
        return (vlerp(DN + Vector((1.6, 9.0, -1.4)), DN + Vector((0.6, 6.2, -0.6)), u), DN, 38, 5.6)
    if t < LT(3, 1):                                          # everything floats: low wide
        u = smooth((t - SC[3][0]) / (LT(3, 1) - SC[3][0]))
        return (vlerp((3.6, -7.3, 0.9), (2.8, -7.6, 1.6), u), vlerp((6.5, -12.5, 2.5), (6.5, -12.5, 7.5), u), 17, 11)
    if t < SC[4][0]:                                          # kids on the cloud
        u = smooth((t - LT(3, 1)) / (SC[4][0] - LT(3, 1)))
        cz = CLOUD.z + KID_Z
        return (vlerp(CLOUD + Vector((2.4, 6.4, KID_Z + 1.3)), CLOUD + Vector((1.7, 5.0, KID_Z + 1.7)), u),
                Vector((CLOUD.x, CLOUD.y, cz + 1.0)), 30, 6)
    if t < SC[5][0]:                                          # gravity returns
        u = smooth((t - SC[4][0]) / (SC[5][0] - SC[4][0]))
        return (vlerp((10.6, -7.4, 4.2), (10.0, -7.7, 2.6), u), vlerp((5.6, -12.6, 5.0), (5.6, -12.6, 1.2), u), 20, 11)
    if t < SC[6][0]:                                          # rooftop trampoline
        u = smooth((t - SC[5][0]) / (SC[6][0] - SC[5][0]))
        return (vlerp(HR + Vector((6.5, 6.0, 2.2)), HR + Vector((5.2, 4.8, 3.4)), u), HR + Vector((0, 0, 2.6)), 26, 8)
    if t < T_LIFT:                                            # something went wrong: the clock goes crazy
        u = smooth((t - SC[6][0]) / (T_LIFT - SC[6][0]))
        return (vlerp((7.0, -7.2, 1.8), (7.6, -7.6, 2.2), u), vlerp(DN + Vector((0, 0, -1.5)), DN, u), 24, 11)
    if t < SC[7][0]:                                          # lift-off, seen from the ground
        return None
    u = smooth((t - SC[7][0]) / (SC[7][1] - SC[7][0]))     # space: hero on the edge, Earth below
    return (vlerp(EDGE + Vector((0.35, 2.5, 2.1)), EDGE + Vector((0.25, 2.0, 1.8)), u), EDGE + Vector((-0.4, -10, -4.6)), 24, 16)


KID_Z = 0.0
VL.update()
_kz = ray_down(CLOUD.x, CLOUD.y, CLOUD.z + 30)
KID_Z = (_kz - CLOUD.z) if _kz else 6.0
KID_POS = [Vector((-0.55, 0.1, 0)), Vector((0.75, -0.25, 0))]

# ------------------------------------------------------------------ per-frame update
def set_dog(action, t, speed=1.0):
    a = DOG_ACT.get(action)
    if not a:
        return
    f0, f1 = a.frame_range
    ft = f0 + ((t * FPS * speed) % max(1.0, f1 - f0))
    dog_arm.pose.apply_pose_from_action(a, evaluation_time=ft)


def update(scn, *_):
    t = (scn.frame_current + scn.frame_subframe) / FPS
    tz = town_z(t)
    town.location.z = tz

    # clock: 11:58 -> 12:00 at the strike, spins wildly when things go wrong
    m = -2.0 + 2.0 * smooth((t - SC[2][0]) / (T_STRIKE - SC[2][0])) if t < T_STRIKE else 0.0
    if t > SC[6][0]:
        m += (t - SC[6][0]) ** 2 * 9
    for hp, mp in dials:
        mp.rotation_euler = (0, 0, -m * math.pi / 30)
        hp.rotation_euler = (0, 0, -m * math.pi / 360)

    # floaters (cars)
    for f in floaters:
        o = f["o"]
        o.location = f["base"] + Vector((0, 0, float_h(t, f["h"])))
        if T_FLOAT <= t < T_LAND:
            d = t - T_FLOAT
            o.rotation_euler = (f["spin"][0] * d, f["spin"][1] * d, f["rz"] + f["spin"][2] * d)
            if t > T_FALL:
                k = smooth((t - T_FALL) / FALL_D)
                o.rotation_euler = (lerp(f["spin"][0] * d, 0, k), lerp(f["spin"][1] * d, 0, k), o.rotation_euler.z)
        elif t >= T_LAND:
            o.rotation_euler = (0, 0, f["rz"] + f["spin"][2] * (T_LAND - T_FLOAT))
        else:
            o.rotation_euler = (0, 0, f["rz"])

    # dog: walks, paddles in the air, lies flat after the fall
    if t < T_FLOAT:
        x = 4.6 + 1.6 * math.sin(t * 0.35)
        dirn = math.cos(t * 0.35)
        dog.location = Vector((x, DOG_BASE.y, 0))
        dog.rotation_euler = (0, 0, math.pi / 2 if dirn > 0 else -math.pi / 2)
        set_dog("WalkCycle", t)
    elif t < T_LAND:
        d = t - T_FLOAT
        dog.location = DOG_BASE + Vector((0.6 * math.sin(d), 0, float_h(t, 5.5, 0.15)))
        dog.rotation_euler = (0.35 * math.sin(d * 1.1), 0.5 * d, math.pi / 2 + 0.6 * d)
        set_dog("RunCycle", t, 1.4)
    else:
        dog.location = DOG_BASE + Vector((0.6 * math.sin(T_LAND - T_FLOAT), 0, 0))
        dog.rotation_euler = (0, 0, math.pi / 2 + 0.6 * (T_LAND - T_FLOAT))
        set_dog("IdleLieDown", t)

    # pool water -> blob -> puddle
    if t < T_FLOAT:
        blob.hide_render = True
        pool_water.hide_render = False
        duck.location = POOL + Vector((-1.6, 0.4, 0.45 + 0.03 * math.sin(t * 2)))
        duck.rotation_euler = (0, 0, t * 0.2)
    elif t < T_LAND:
        pool_water.hide_render = True
        blob.hide_render = False
        d = t - T_FLOAT
        h = float_h(t, 9.5, 0.3)
        g = smooth(d / 0.9)
        bc = POOL + Vector((1.2 * math.sin(d * 0.55), 0.3 * math.sin(d * 0.8), 0.6 + 1.5 * g + h))
        blob.location = bc
        w = 0.1 * math.sin(t * 4.5)
        blob.scale = ((1 + w) * (0.35 + 0.65 * g), (1 - w) * (0.35 + 0.65 * g), (1 - w * 1.4) * (0.35 + 0.65 * g))
        blob_tc.location = (t * 0.35, t * 0.22, t * 0.3)
        duck.location = bc + Vector((0.3 * math.sin(t), 0.2, 1.7 * blob.scale.z + 0.1))
        duck.rotation_euler = (0.3 * math.sin(t * 1.3), 0.25 * math.sin(t * 1.7), d * 0.8)
    else:
        blob.hide_render = True
        pool_water.hide_render = False                 # it splashes back in (the pool refills)
        duck.location = POOL + Vector((1.0, -0.3, 0.45))
        duck.rotation_euler = (0, 0, 2.0)

    # extras: stroll, float and flail, then flat on the ground
    for i, c in enumerate(EXTRAS):
        a, b = EX_PATH[i]
        r = c.root
        if t < T_FLOAT:
            span = (b - a).length
            s = (t * 1.1 + i * 2.3) % (2 * span)
            fwd = s < span
            pos = a.lerp(b, s / span if fwd else 2 - s / span)
            d = (b - a) if fwd else (a - b)
            r.location = pos
            r.rotation_euler = (0, 0, math.atan2(d.x, -d.y))
            p_walk(c, t * 7.5 + i)
            c.set_face("smile" if i != 1 else "laugh")
        elif t < T_LAND:
            dd = t - T_FLOAT
            base = EX_PATH[i][0].lerp(EX_PATH[i][1], 0.5)
            r.location = base + Vector((0, 0, float_h(t, 4.2 + 1.8 * i, 0.1 * i)))
            r.rotation_euler = (0.3 * math.sin(dd * 1.3 + i), 0.45 * dd * (1 if i % 2 else -1), dd * 0.5 + i)
            p_flail(c, t, 1 + 0.2 * i)
            c.set_face("shock" if i != 1 else "laugh")
        else:
            base = EX_PATH[i][0].lerp(EX_PATH[i][1], 0.5)
            r.location = base + Vector((0, 0, 0.22))
            r.rotation_euler = (-math.pi / 2, 0, i * 1.3 + 0.4)
            p_lie(c)
            c.set_face("worried")

    # grandpa holds the ball and never leaves the ground
    grandpa.root.location = GR
    grandpa.root.rotation_euler = (0, 0, math.pi * 0.92)
    p_hold_front(grandpa, t if gravity_off(t) else 0.0)
    grandpa.set_face("determined" if gravity_off(t) else "content")
    ball.location = (0, -0.36, 0.86)

    # mayor hugs the lamp post: horizontal like a flag while gravity is off
    mayor.root.location = (0.34, 0, -1.25)
    mayor.root.rotation_euler = (0, 0, -math.pi / 2)
    if gravity_off(t):
        d = t - T_FLOAT
        ang = math.radians(92) * smooth(d / 2.0) + 0.1 * math.sin(t * 3)
        if t > T_FALL:
            ang *= 1 - smooth((t - T_FALL) / 0.3)
        mayor_grip.rotation_euler = (0, -ang, 0)
        p_hug(mayor, t, 0.55)
        mayor.set_face("shock")
    else:
        mayor_grip.rotation_euler = (0, 0, 0)
        p_hug(mayor, t, 0.0)
        mayor.set_face("smile" if t < T_FLOAT else "worried")

    # kids bounce on the cloud
    for i, kd in enumerate((kid1, kid2)):
        ph = t * 3.1 + i * 1.7
        kd.root.location = Vector((CLOUD.x, CLOUD.y, CLOUD.z + KID_Z)) + KID_POS[i] + Vector((0, 0, 1.8 * abs(math.sin(ph))))
        kd.root.rotation_euler = (0, 0, math.pi * 0.85 + 0.3 * i)
        p_bounce(kd, ph)

    # hero: rooftop trampoline, then sitting on the edge of the town in space
    if t < SC[7][0]:
        ph = t * 3.0
        hero.root.location = HR + Vector((0, 0, 0.55 + 2.8 * abs(math.sin(ph))))
        hero.root.rotation_euler = (0, 0, math.pi * 0.78)
        p_bounce(hero, ph)
        hero.set_face("laugh" if t < SC[6][0] else "worried")
    else:
        hero.root.location = EDGE + Vector((0, 0.42, -0.62))
        hero.root.rotation_euler = (0, 0, 0)
        wave = smooth((t - SC[7][0] - 1.0) / 0.4)
        p_sit_edge(hero, t, wave)
        hero.set_face("smile")

    # sky -> space
    sp = smooth((t - T_SPACE) / 2.2)
    DAYNIGHT.default_value = sp
    STAR_K.default_value = lerp(0.0, 3.0, sp)
    BG_L_S.default_value = lerp(DAY_FILL, 0.07, sp)
    for g in ground:
        g.hide_render = sp > 0.6
    pit_box.hide_render = sp > 0.6
    for e in bpy.data.objects:
        if e.name.startswith("tile_") and e.name != "tile_center":
            e.hide_render = sp > 0.6
    earth.hide_render = t < T_SPACE + 0.8
    earth.location = Vector((-60, -900, tz - 470))
    earth.rotation_euler = (EARTH_SPIN.x + 0.4, EARTH_SPIN.y, EARTH_SPIN.z + t * 0.02)
    sun.data.energy = lerp(SUN_E, 5.0, sp)
    if HAZE_K is not None:
        HAZE_K.default_value = 0.8 * (1 - sp)

    # camera
    c = camera(t)
    if c is None:                                             # watching the town take off from the ground
        u = smooth((t - T_LIFT) / (SC[7][0] - T_LIFT))
        pos = vlerp((TILE_C.x + 6, -88, 6), (TILE_C.x + 8, -100, 9), u)
        look = Vector((TILE_C.x, TILE_C.y, tz * 0.9 + 6))
        lens, fstop = lerp(32, 24, u), 16
    else:
        pos, look, lens, fstop = Vector(c[0]), Vector(c[1]), c[2], c[3]
        pos.z += tz
        look = look + Vector((0, 0, tz))
    if t >= SC[7][0]:                                         # in space: key light from behind the camera
        sun.rotation_euler = Vector((-0.7, 0.55, -0.45)).normalized().to_track_quat("-Z", "Y").to_euler()
    else:
        sun.rotation_euler = SUN_ROT
    cam.location = pos + shake(t)
    target.location = look
    cam_data.lens = lens
    cam_data.dof.aperture_fstop = fstop
    cam_data.dof.focus_distance = (look - pos).length


HAZE_K = None
SUN_E = sun.data.energy
bpy.app.handlers.frame_change_pre.append(update)

# ------------------------------------------------------------------ render settings
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
f0, f1 = (int(argv[0]), int(argv[1])) if len(argv) >= 2 else (0, TL["frames"] - 1)
pct = int(argv[2]) if len(argv) >= 3 else 100
r = scene.render
r.engine = "CYCLES"
cy = scene.cycles
cy.device = "CPU"
cy.samples = int(os.environ.get("SPP", "32"))
cy.use_adaptive_sampling = True
cy.adaptive_threshold = float(os.environ.get("NOISE", "0.04"))
cy.use_denoising = True
cy.denoiser = "OPENIMAGEDENOISE"
cy.max_bounces = 6
cy.diffuse_bounces = 3
cy.glossy_bounces = 2
cy.transmission_bounces = 6
cy.transparent_max_bounces = 16
cy.sample_clamp_indirect = 6.0
cy.blur_glossy = 0.6
cy.caustics_reflective = False
cy.caustics_refractive = False
cy.texture_limit_render = os.environ.get("TEXLIM", "2048")
r.use_persistent_data = True
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, pct
r.fps = FPS
r.image_settings.file_format = "PNG"
r.filepath = os.path.join(OUT, "f_")
r.use_lock_interface = True
r.use_overwrite = os.environ.get("OVERWRITE", "0") == "1"   # resumable: existing frames are skipped
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Punchy"
scene.view_settings.exposure = float(os.environ.get("EXPOSURE", "0.0"))

# compositor: soft bloom + slight vignette-free contrast pop
scene.use_nodes = True
cnt = scene.node_tree
for n in list(cnt.nodes):
    cnt.nodes.remove(n)
VL.use_pass_mist = True
world.mist_settings.start = 45
world.mist_settings.depth = 700
world.mist_settings.falloff = "QUADRATIC"
rl = cnt.nodes.new("CompositorNodeRLayers")
comp = cnt.nodes.new("CompositorNodeComposite")
hk = cnt.nodes.new("CompositorNodeMath")              # aerial haze towards the horizon (off in space)
hk.operation = "MULTIPLY"
cnt.links.new(rl.outputs["Mist"], hk.inputs[0])
HAZE_K = hk.inputs[1]
HAZE_K.default_value = 0.8
VL.use_pass_environment = True                        # sky mask: the environment pass is non-zero only on bare sky
env_bw = cnt.nodes.new("CompositorNodeRGBToBW")
cnt.links.new(rl.outputs["Env"], env_bw.inputs[0])
is_sky = cnt.nodes.new("CompositorNodeMath")
is_sky.operation = "GREATER_THAN"
is_sky.inputs[1].default_value = 0.0005
cnt.links.new(env_bw.outputs[0], is_sky.inputs[0])
not_sky = cnt.nodes.new("CompositorNodeMath")
not_sky.operation = "SUBTRACT"
not_sky.inputs[0].default_value = 1.0
cnt.links.new(is_sky.outputs[0], not_sky.inputs[1])
hk2 = cnt.nodes.new("CompositorNodeMath")
hk2.operation = "MULTIPLY"
cnt.links.new(hk.outputs[0], hk2.inputs[0])
cnt.links.new(not_sky.outputs[0], hk2.inputs[1])
haze = cnt.nodes.new("CompositorNodeMixRGB")
cnt.links.new(hk2.outputs[0], haze.inputs["Fac"])
cnt.links.new(rl.outputs["Image"], haze.inputs[1])
haze.inputs[2].default_value = (0.72, 0.8, 0.9, 1)
IMG = haze.outputs[0]
try:
    gl = cnt.nodes.new("CompositorNodeGlare")
    gl.glare_type = "BLOOM" if "BLOOM" in [i.identifier for i in gl.bl_rna.properties["glare_type"].enum_items] else "FOG_GLOW"
    gl.quality = "MEDIUM"
    gl.mix = -0.82
    gl.threshold = 0.9
    gl.size = 7
    cnt.links.new(IMG, gl.inputs["Image"])
    cnt.links.new(gl.outputs["Image"], comp.inputs["Image"])
except Exception as ex:  # older/newer glare API
    print("GLARE", ex)
    cnt.links.new(IMG, comp.inputs["Image"])

# ------------------------------------------------------------------ look presets (LOOK env): A realistic, B toy plastic,
# C golden hour, D cartoon outline, E bright candy
LOOK = os.environ.get("LOOK", "A")
CHAR_MATS = [m for m in bpy.data.materials if any(m.name.startswith(n) for n in
             ("grandpa", "mayor", "hero", "ex1", "ex2", "ex3", "kid1", "kid2"))]


def each_bsdf(mats):
    for m in mats:
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    yield n


if LOOK == "B":                       # glossy toy plastic characters, crisp light
    for b in each_bsdf(CHAR_MATS):
        b.inputs["Coat Weight"].default_value = 0.6
        b.inputs["Coat Roughness"].default_value = 0.08
        b.inputs["Roughness"].default_value = 0.35
        b.inputs["Sheen Weight"].default_value = 0.0
    sun.data.angle = math.radians(1.0)
elif LOOK == "C":                     # golden hour: low warm sun, long shadows, warm grade
    SUN_EL = math.radians(14)
    SUN_ROT = (math.pi / 2 - SUN_EL, 0, math.radians(240))
    sun.data.color = (1.0, 0.72, 0.45)
    sun.data.energy = 5.5
    sky.sun_elevation = SUN_EL
    sky.sun_rotation = math.radians(240) + math.pi
    grad.color_ramp.elements[0].color = (1.0, 0.72, 0.5, 1)
    grad.color_ramp.elements[1].color = (0.18, 0.32, 0.7, 1)
    haze.inputs[2].default_value = (1.0, 0.75, 0.55, 1)
elif LOOK == "D":                     # cartoon: black outlines, flatter shading, saturated
    # outlines: edge-detect a character mask in the compositor (object index pass)
    for ch in (grandpa, mayor, hero, ex1, ex2, ex3, kid1, kid2):
        for ob in [ch.mesh] + [o for e in ch.extras for o in [e] + list(e.children_recursive) if o.type == "MESH"]:
            ob.pass_index = 1
    ball.pass_index = 1
    VL.use_pass_object_index = True
    VL.use_pass_normal = True
    idm = cnt.nodes.new("CompositorNodeIDMask")
    idm.index = 1
    idm.use_antialiasing = False
    cnt.links.new(rl.outputs["IndexOB"], idm.inputs[0])
    sob = cnt.nodes.new("CompositorNodeFilter")
    sob.filter_type = "SOBEL"
    cnt.links.new(idm.outputs[0], sob.inputs["Image"])
    nsob = cnt.nodes.new("CompositorNodeFilter")              # inner lines from normal breaks
    nsob.filter_type = "SOBEL"
    cnt.links.new(rl.outputs["Normal"], nsob.inputs["Image"])
    nbw = cnt.nodes.new("CompositorNodeRGBToBW")
    cnt.links.new(nsob.outputs[0], nbw.inputs[0])
    nth = cnt.nodes.new("CompositorNodeMath")
    nth.operation = "GREATER_THAN"
    nth.inputs[1].default_value = 0.9
    cnt.links.new(nbw.outputs[0], nth.inputs[0])
    nin = cnt.nodes.new("CompositorNodeMath")
    nin.operation = "MULTIPLY"
    cnt.links.new(nth.outputs[0], nin.inputs[0])
    cnt.links.new(idm.outputs[0], nin.inputs[1])
    sbw = cnt.nodes.new("CompositorNodeRGBToBW")
    cnt.links.new(sob.outputs[0], sbw.inputs[0])
    edge = cnt.nodes.new("CompositorNodeMath")
    edge.operation = "MAXIMUM"
    cnt.links.new(sbw.outputs[0], edge.inputs[0])
    cnt.links.new(nin.outputs[0], edge.inputs[1])
    ecl = cnt.nodes.new("CompositorNodeMath")
    ecl.operation = "MINIMUM"
    ecl.inputs[1].default_value = 1.0
    cnt.links.new(edge.outputs[0], ecl.inputs[0])
    eblur = cnt.nodes.new("CompositorNodeBlur")
    eblur.size_x = eblur.size_y = 1
    cnt.links.new(ecl.outputs[0], eblur.inputs[0])
    ink = cnt.nodes.new("CompositorNodeMixRGB")
    src = comp.inputs["Image"].links[0].from_socket
    cnt.links.new(eblur.outputs[0], ink.inputs["Fac"])
    cnt.links.new(src, ink.inputs[1])
    ink.inputs[2].default_value = (0.01, 0.01, 0.015, 1)
    cnt.links.new(ink.outputs[0], comp.inputs["Image"])
    for b in each_bsdf(CHAR_MATS):
        b.inputs["Roughness"].default_value = 0.9
        b.inputs["Sheen Weight"].default_value = 0.0
    scene.view_settings.look = "AgX - Very High Contrast"
    BG_L_S.default_value = 0.5
elif LOOK == "E":                     # bright candy: lifted exposure, strong saturation, soft shadows, more bloom
    sun.data.angle = math.radians(8)
    sun.data.energy = 4.0
    BG_L_S.default_value = 0.45
    scene.view_settings.exposure = 0.35
    scene.view_settings.look = "AgX - Punchy"
    for b in each_bsdf(CHAR_MATS):
        c = b.inputs["Base Color"].default_value
        h = max(c[0], c[1], c[2])
        b.inputs["Base Color"].default_value = tuple(min(1.0, h - (h - x) * 1.35) for x in c[:3]) + (1,)
    try:
        gl.mix = -0.6
    except Exception:
        pass
    sat = cnt.nodes.new("CompositorNodeHueSat")
    sat.inputs["Saturation"].default_value = 1.25
    src = comp.inputs["Image"].links[0].from_socket
    cnt.links.new(src, sat.inputs["Image"])
    cnt.links.new(sat.outputs["Image"], comp.inputs["Image"])

scene.frame_start, scene.frame_end = f0, f1
stills = os.environ.get("STILLS")
if stills:
    r.use_overwrite = True
    for f in [int(x) for x in stills.split(",")]:
        scene.frame_set(f)
        r.filepath = os.path.join(OUT, f"s_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
elif os.environ.get("NO_RENDER") != "1":
    bpy.ops.render.render(animation=True)
