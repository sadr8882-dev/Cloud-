"""Episode 5, Part 1: "At This Desert Motel, Nobody Ever Checks Out".

Run:  TL=<timeline.json> OUT=<frames dir> FACES=<faces dir> TEX=<textures dir> blender -b -P desert_motel.py -- <f0> <f1> [scale%]
      STILLS="f,f,f" renders only those frames.  SCOUT="name|x,y,z|tx,ty,tz|lens|mode;;..." renders layout views.
      PHOTO=<name> renders one polaroid picture into TEX (run once per picture before the animation).
All motion is a function of time t (frame_change_pre handler), timed to the narration in timeline.json.
Ready assets (Sketchfab, credits in <ASSETS>/credits.json): motel row with parking lot, Mojave motel sign, swimming pool,
pool chairs, '84 station wagon, old bus stop, cacti and desert rocks, dry grass, a 1940s private-eye office (the motel
office), corkboard, window blind, bed / dresser / old TV, cap / cowboy hat / cat-eye glasses, R15 block rig + hair pack.
Poly Haven (CC0): Goegap desert and Rogland night HDRIs, scanned dry ground, gravelly sand and asphalt textures.
"""
import json, math, os, random, sys

import bpy
from mathutils import Vector, Matrix, noise

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assets_lib as L

TL = json.load(open(os.environ["TL"]))
OUT = os.environ.get("OUT", "/tmp/frames")
FACES = L.face_paths(os.environ["FACES"])
TEX = os.environ.get("TEX", os.path.join(os.path.dirname(os.environ["TL"]), "tex"))
FPS = 30
SC = [(s["st"], s["en"]) for s in TL["scenes"]]
LINES = TL["lines"]
CAPS = TL["caps"]
PH = os.path.join(L.ASSETS, "polyhaven")
DUR = TL["dur"]
MODE = os.environ.get("MODE", "")


def LT(scene, k=0):
    return [l for l in LINES if l["scene"] == scene][k]["t"]


def LE(scene, k=0):
    l = [l for l in LINES if l["scene"] == scene][k]
    return l["t"] + l["d"]


def WORD_END(word, after=0.0):
    for a, b, txt in CAPS:
        if a >= after - 0.05 and word in txt:
            return b
    raise KeyError(word)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(x):
    x = clamp(x)
    return x * x * x * (x * (6 * x - 15) + 10)


def lerp(a, b, u):
    return a + (b - a) * u


def vlerp(a, b, u):
    return Vector(a).lerp(Vector(b), u)


random.seed(5)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
VL = bpy.context.view_layer


def asset_root(key, name, size, axis=2, loc=(0, 0, 0), rotz=0.0, drop=None, keep=None):
    roots, new = L.import_asset(key)
    for o in list(new):
        if o.type == "MESH" and ((drop and any(d in o.name for d in drop)) or (keep and not any(k in o.name for k in keep))):
            bpy.data.objects.remove(o, do_unlink=True)
            new.remove(o)
    root, _ = L.bake_into_root(new, name)
    root.location = (0, 0, 0)
    VL.update()
    k = L.fit(root, size, axis) if size else 1.0
    root.scale = (k, k, k)
    root.rotation_euler = (0, 0, rotz)
    root.location = loc
    VL.update()
    return root, new


def meshes_of(root):
    return [o for o in root.children_recursive if o.type == "MESH"]


def empty(name, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None)
    scene.collection.objects.link(o)
    o.location = loc
    return o


def ph_mat(name, tex, scale, rough_k=1.0, tint=None, disp=0.0, coord="Object"):
    """Scanned Poly Haven PBR texture (col / nor / rough), tiled every `scale` metres."""
    d = os.path.join(PH, tex)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / scale,) * 3
    nt.links.new(tc.outputs[coord], mp.inputs["Vector"])
    col = L._img(nt, os.path.join(d, "col.jpg"))
    nt.links.new(mp.outputs[0], col.inputs[0])
    out = col.outputs["Color"]
    if tint:
        hs = nt.nodes.new("ShaderNodeHueSaturation")
        hs.inputs["Hue"].default_value, hs.inputs["Saturation"].default_value, hs.inputs["Value"].default_value = tint
        nt.links.new(out, hs.inputs["Color"])
        out = hs.outputs[0]
    nt.links.new(out, b.inputs["Base Color"])
    ro = L._img(nt, os.path.join(d, "rough.jpg"), non_color=True)
    nt.links.new(mp.outputs[0], ro.inputs[0])
    rk = nt.nodes.new("ShaderNodeMath")
    rk.operation = "MULTIPLY"
    rk.inputs[1].default_value = rough_k
    nt.links.new(ro.outputs["Color"], rk.inputs[0])
    nt.links.new(rk.outputs[0], b.inputs["Roughness"])
    no = L._img(nt, os.path.join(d, "nor.jpg"), non_color=True)
    nt.links.new(mp.outputs[0], no.inputs[0])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = 1.0
    nt.links.new(no.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs[0], b.inputs["Normal"])
    b.inputs["Specular IOR Level"].default_value = 0.35
    return m


def emit_mat(name, rgb, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Emission Color"].default_value = (*rgb, 1)
    b.inputs["Emission Strength"].default_value = strength
    return m


# ================================================================== the desert
bpy.ops.mesh.primitive_grid_add(x_subdivisions=400, y_subdivisions=400, size=6000, location=(0, 0, 0))
desert = bpy.context.object
desert.name = "desert"
# keep the motel lot, the road and a ring around them flat: dune displacement fades in with distance
vg = desert.vertex_groups.new(name="far")
FLAT_R0, FLAT_R1 = 230.0, 560.0
for v in desert.data.vertices:
    d_ = Vector((v.co.x, v.co.y - 10.0)).length
    vg.add([v.index], smooth((d_ - FLAT_R0) / (FLAT_R1 - FLAT_R0)), "REPLACE")
dsp = desert.modifiers.new("dunes", "DISPLACE")
dtex = bpy.data.textures.new("dunes", "CLOUDS")
dtex.noise_scale = 260.0
dsp.texture = dtex
dsp.texture_coords = "GLOBAL"
dsp.strength = 40.0
dsp.mid_level = 0.35
dsp.vertex_group = "far"
sub = desert.modifiers.new("sub", "SUBSURF")
sub.levels = sub.render_levels = 1
bpy.ops.object.shade_smooth()
desert_mat = ph_mat("desert", "gravelly_sand", 2.4, rough_k=1.0, tint=(0.5, 1.05, 0.95))
desert.data.materials.append(desert_mat)

# asphalt highway along X (south of the motel)
ROAD_Y = -25.0
ROAD_W = 9.0
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, ROAD_Y, 0.03))
road = bpy.context.object
road.name = "highway"
road.scale = (6000, ROAD_W, 1)
bpy.ops.object.transform_apply(scale=True)
road.data.materials.append(ph_mat("asphalt", "asphalt_04", 4.0, rough_k=1.0, tint=(0.5, 0.75, 0.42)))
# faded yellow centre line and white edge lines (paint on the asphalt)
for nm_, yy, w_, rgb in (("centre", ROAD_Y, 0.14, (0.75, 0.6, 0.22)), ("edge_n", ROAD_Y + ROAD_W / 2 - 0.35, 0.12, (0.8, 0.8, 0.76)),
                         ("edge_s", ROAD_Y - ROAD_W / 2 + 0.35, 0.12, (0.8, 0.8, 0.76))):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, yy, 0.035))
    ln_ = bpy.context.object
    ln_.name = "line_" + nm_
    ln_.scale = (6000, w_, 1)
    ln_.data.materials.append(L.pbr("paint_" + nm_, rgb, rough=0.6))
    ln_["noground"] = 1


def ground(x, y, skip=(), top=60.0):
    """Floor height under (x, y): first hit from above that is not a character, sign or prop."""
    o_ = Vector((x, y, top))
    for _ in range(64):
        hit, loc, nrm, idx, ob, mtx = scene.ray_cast(VL.depsgraph, o_, Vector((0, 0, -1)))
        if not hit:
            return 0.0
        if ob.get("noground") or ob in skip:
            o_ = loc + Vector((0, 0, -0.01))
            continue
        return loc.z
    return 0.0


# ================================================================== the motel
# Modular Motel (metric, PBR): reception cabin with the MOTEL canopy + one two-room cabin, repeated into a row.
_mr, motel_new = L.import_asset("motel_mod")
VL.update()
CABIN_DX = 11.0
N_CABINS = 4
ROOM_FIRST = 1                       # cabin k holds rooms 2k+1 (left door) and 2k+2 (right door)
MOTEL_MESH = [o for o in motel_new if o.type == "MESH"]
for o in MOTEL_MESH:
    o["motel"] = 1
_cabin = [o for o in MOTEL_MESH if not o.name.startswith(("Reception", "motelSign", "baseBoardDecal_Moss", "baseBoarddecal"))
          and L.world_bbox([o])[0].x > -6.0]
for k in range(1, N_CABINS):
    for o in _cabin:
        c_ = o.copy()
        scene.collection.objects.link(c_)
        mw = o.matrix_world.copy()
        c_.parent = None
        c_.matrix_world = Matrix.Translation((CABIN_DX * k, 0, 0)) @ mw
        c_["motel"] = 1
        MOTEL_MESH.append(c_)
VL.update()
DOOR_X = (-1.96 + 0.47, 2.77 + 0.47)          # door centres in cabin 0
DOOR_Y = -3.5


def door_pos(room):
    k, side = divmod(room - 1, 2)
    return Vector((DOOR_X[side] + CABIN_DX * k, DOOR_Y, 0.0))


ROOM7 = door_pos(7)
_mmn, _mmx = L.world_bbox(MOTEL_MESH)
print("MOTEL bbox", tuple(round(v, 2) for v in _mmn), tuple(round(v, 2) for v in _mmx), "room7", tuple(ROOM7))
# concrete walkway along the doors and an asphalt lot in front of the row
bpy.ops.mesh.primitive_cube_add(size=1, location=((-18 + 41) / 2, -4.6, 0.06))
walk = bpy.context.object
walk.name = "walkway"
walk.scale = (41 + 18, 2.2, 0.12)
walk.data.materials.append(L.pbr("concrete_walk", (0.55, 0.52, 0.48), rough=0.85))
bpy.ops.mesh.primitive_plane_add(size=1, location=(0.5, -11.0, 0.025))
lot = bpy.context.object
lot.name = "lot"
lot.scale = (37, 10.6, 1)
lot.data.materials.append(ph_mat("lot_asphalt", "asphalt_04", 3.0, rough_k=1.0, tint=(0.5, 0.7, 0.55)))
for i in range(0, 4):
    dp = door_pos(i + 1)
    for dx in (-1.6, 1.6):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(dp.x + dx, -10.5, 0.03))
        st_ = bpy.context.object
        st_.scale = (0.1, 5.0, 1)
        st_.data.materials.append(L.pbr("stall_paint", (0.8, 0.78, 0.7), rough=0.7))
        st_["noground"] = 1

# the sign by the road: MOTEL tower + a pink VACANCY box that buzzes
SIGN_P = Vector((float(os.environ.get("SGX", "-13.5")), ROAD_Y + ROAD_W / 2 + 2.2))
sign, _ = asset_root("motel_sign", "sign", 10.0, 2, (SIGN_P.x, SIGN_P.y, 0), rotz=math.radians(90))
for o in meshes_of(sign):
    o["noground"] = 1


def text_obj(name, body, size, loc, rot, mat, extrude=0.02, font=None):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.extrude = extrude
    if font:
        cu.font = bpy.data.fonts.load(font)
    o = bpy.data.objects.new(name, cu)
    scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    o.data.materials.append(mat)
    o["noground"] = 1
    return o


NEON_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SERIF_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
num_mat = L.pbr("brass", (0.8, 0.58, 0.26), rough=0.28, metal=1.0)
ROOM_NUMS = {}
for i in range(N_CABINS * 2):
    dp = door_pos(i + 1)
    ROOM_NUMS[i + 1] = text_obj(f"room{i + 1}", str(i + 1), 0.16, (dp.x, DOOR_Y - 0.11, 1.62), (math.radians(90), 0, 0),
                                num_mat, extrude=0.008, font=SERIF_FONT)
vac_mat = emit_mat("vacancy", (1.0, 0.16, 0.42), 18.0)
VAC_E = vac_mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
vac_box = None
VAC_Z = float(os.environ.get("VACZ", "1.85"))
bpy.ops.mesh.primitive_cube_add(size=1, location=(SIGN_P.x, SIGN_P.y, VAC_Z))
vac_box = bpy.context.object
vac_box.name = "vacancy_box"
vac_box.scale = (0.22, 3.0, 0.62)
vac_box.data.materials.append(L.pbr("vac_box", (0.05, 0.05, 0.06), rough=0.5, metal=0.4))
vac_box["noground"] = 1
vacancy = text_obj("vacancy", "VACANCY", 0.5, (SIGN_P.x - 0.13, SIGN_P.y, VAC_Z), (math.radians(90), 0, math.radians(-90)), vac_mat, font=NEON_FONT)
vacancy2 = text_obj("vacancy2", "VACANCY", 0.5, (SIGN_P.x + 0.13, SIGN_P.y, VAC_Z), (math.radians(90), 0, math.radians(90)), vac_mat, font=NEON_FONT)
bpy.ops.object.light_add(type="POINT", location=(SIGN_P.x - 0.8, SIGN_P.y, VAC_Z))
vac_light = bpy.context.object
vac_light.data.color = (1.0, 0.2, 0.45)
vac_light.data.energy = 0.0
vac_light.data.shadow_soft_size = 1.2


def prop(key, name, size, axis, loc, rotz=0.0, **kw):
    root, new = asset_root(key, name, size, axis=axis, rotz=rotz, **kw)
    root.location = loc
    VL.update()
    for o in meshes_of(root):
        o["noground"] = 1
    return root


# pool between the lot and the road, chairs around it facing the highway
POOL = Vector((float(os.environ.get("PLX", "30.5")), float(os.environ.get("PLY", "-12.3"))))
pool = prop("swim_pool", "pool", 0, 2, (POOL.x, POOL.y, -1.46), drop=None)
WAGON_PARK = Vector((float(os.environ.get("WPX", "14.24")), float(os.environ.get("WPY", "-9.4"))))
wagon = prop("wagon", "wagon", 4.6, 0, (WAGON_PARK.x, WAGON_PARK.y, 0.0), rotz=math.radians(90))
BUS = Vector((float(os.environ.get("BSX", "-34.0")), ROAD_Y + ROAD_W / 2 + 1.9))
bus_stop = prop("bus_stop", "bus_stop", 2.7, 2, (BUS.x, BUS.y, 0.0), rotz=math.radians(-90))

# cacti dotted around the lot: one import of the cactus pack, then linked copies of single cacti
_cr, _cnew = asset_root("cacti", "cacti_src", 0)
CACTI = [o for o in _cnew if o.type == "MESH"]
for o in CACTI:
    o.hide_render = True
    o.hide_viewport = True
for i in range(46):
    src = random.choice(CACTI)
    for _ in range(20):
        a = random.uniform(0, 2 * math.pi)
        rr = random.uniform(30, 260)
        p_ = Vector((math.cos(a) * rr, 6 + math.sin(a) * rr))
        if abs(p_.y - ROAD_Y) > 9 and not (-26 < p_.x < 48 and -20 < p_.y < 10):
            break
    c_ = bpy.data.objects.new(f"cactus{i}", src.data)
    scene.collection.objects.link(c_)
    k_ = random.uniform(0.7, 1.4)
    c_.scale = (k_, k_, k_)
    c_.rotation_euler = (0, 0, random.uniform(0, 6.28))
    mn_, mx_ = L.world_bbox([src])
    off = Vector(((mn_.x + mx_.x) / 2, (mn_.y + mx_.y) / 2, 0))
    c_.location = Vector((p_.x, p_.y, -0.05)) - (Matrix.Rotation(c_.rotation_euler.z, 3, "Z") @ (off * k_))
    c_["noground"] = 1
# dry grass tufts
_gr, _gnew = asset_root("dry_grass", "grass_src", 0)
GRASS = [o for o in _gnew if o.type == "MESH"]
for o in GRASS:
    o.hide_render = True
    o.hide_viewport = True
for i in range(160):
    a = random.uniform(0, 2 * math.pi)
    rr = random.uniform(9, 200)
    p_ = Vector((math.cos(a) * rr, 4 + math.sin(a) * rr))
    if abs(p_.y - ROAD_Y) < 6.5 or (-24 < p_.x < 46 and -18 < p_.y < 8):
        continue
    for src in GRASS:
        g_ = bpy.data.objects.new(f"grass{i}", src.data)
        scene.collection.objects.link(g_)
        k_ = random.uniform(0.12, 0.3)
        g_.scale = (k_, k_, k_ * random.uniform(0.8, 1.3))
        g_.rotation_euler = (0, 0, random.uniform(0, 6.28))
        g_.location = (p_.x, p_.y, -0.02)
        g_["noground"] = 1


# pool loungers in a row between the pool and the road, all facing the road (-Y)
_lr, _lnew = asset_root("pool_chairs", "lounger_src", 0)
LOUNGER = [o for o in _lnew if o.type == "MESH" and ("Blue" in o.name)]
for o in _lnew:
    if o.type == "MESH":
        o.hide_render = True
        o.hide_viewport = True
N_GUESTS = 8
GUEST_X = [POOL.x - 7.0 + 2.0 * i for i in range(N_GUESTS)]
LOUNGE_Y = POOL.y - 5.9                     # lounger centre (head end toward the pool)
_lmn, _lmx = L.world_bbox(LOUNGER)
_lc = Vector(((_lmn.x + _lmx.x) / 2, (_lmn.y + _lmx.y) / 2, _lmn.z))
LROT = math.radians(float(os.environ.get("LROT", "0")))   # backrest toward the pool, behind the guests
LOUNGERS = []
for i, gx in enumerate(GUEST_X):
    for src in LOUNGER:
        c_ = bpy.data.objects.new(f"lounger{i}", src.data)
        scene.collection.objects.link(c_)
        c_.matrix_world = Matrix.Translation((gx, LOUNGE_Y, 0.02)) @ Matrix.Rotation(LROT, 4, "Z") @ Matrix.Translation(-_lc) @ src.matrix_world
        c_["noground"] = 1
        LOUNGERS.append(c_)
LOUNGE_TOP = _lmx.z - _lmn.z

# turquoise light under the water at night
bpy.ops.object.light_add(type="AREA", location=(POOL.x + 1.2, POOL.y, -0.6))
pool_l = bpy.context.object
pool_l.data.shape = "RECTANGLE"
pool_l.data.size, pool_l.data.size_y = 5.5, 3.6
pool_l.rotation_euler = (math.pi, 0, 0)
pool_l.data.color = (0.25, 0.85, 1.0)
pool_l.data.energy = 0.0
POOL_SURF = [o for o in meshes_of(pool)]
_pmn, _pmx = L.world_bbox(POOL_SURF)
bpy.ops.mesh.primitive_plane_add(size=1, location=(POOL.x + 1.2, POOL.y, 0.004))
pool_glow = bpy.context.object
pool_glow.name = "pool_glow"
pool_glow.scale = (7.4, 5.4, 1)
pool_glow_m = emit_mat("pool_glow", (0.08, 0.62, 0.78), 0.0)
POOL_E = pool_glow_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
pool_glow.data.materials.append(pool_glow_m)
pool_glow["noground"] = 1
print("POOL bbox", tuple(round(v, 2) for v in _pmn), tuple(round(v, 2) for v in _pmx))

# ---- the office (reception interior, kept away from the lot and hidden outside its shots)
OFF = Vector((-150.0, 120.0, 0.0))
_or, off_new = L.import_asset("det_office")
_DROP = ("BezierCurve", "board", "map", "sticky_note", "thumb_tack", "evidence_box", "Cube_evidence", "Cube.017",
         "Plane.0", "Cube.004_window", "Cube.015_window")
for o in list(off_new):
    if o.type == "MESH" and o.name.startswith(_DROP):
        bpy.data.objects.remove(o, do_unlink=True)
        off_new.remove(o)
for o in off_new:
    if o.parent is None:
        o.location += OFF
OFFICE = [o for o in off_new if o.type == "MESH"]
for o in OFFICE:
    o["noground"] = 1
    if o.name.startswith("door_door_window"):          # the detective's name on the glass -> plain frosted glass
        o.data.materials.clear()
        o.data.materials.append(L.pbr("frosted", (0.75, 0.78, 0.76), rough=0.35))
# warm lamps (the model's ceiling panels glow) + daylight through the east windows
bpy.ops.object.light_add(type="AREA", location=(OFF.x - 1.0, OFF.y, 2.95))
off_l = bpy.context.object
off_l.data.size = 4.0
off_l.data.color = (1.0, 0.86, 0.68)
off_l.data.energy = 0.0
bpy.ops.object.light_add(type="AREA", location=(OFF.x + 6.0, OFF.y - 0.6, 1.8))
off_win = bpy.context.object
off_win.data.size = 3.0
off_win.rotation_euler = (0, math.radians(-90), 0)
off_win.data.color = (1.0, 0.92, 0.8)
off_win.data.energy = 0.0
# the key board from the motel props on the wall beside the desk
_kr, key_new = L.import_asset("motel_props")
for o in list(key_new):
    if o.type == "MESH" and o.name != "Object_8":
        bpy.data.objects.remove(o, do_unlink=True)
        key_new.remove(o)
keyboard = next(o for o in key_new if o.type == "MESH")
VL.update()
_kmn, _kmx = L.world_bbox([keyboard])
for o in key_new:
    if o.parent is None:
        o.location += Vector((OFF.x + 3.0, OFF.y + 3.0, 1.25)) - Vector(((_kmn.x + _kmx.x) / 2, _kmx.y, _kmn.z))
keyboard["noground"] = 1
OFFICE += [keyboard]
DESK_TOP = 0.93
OWNER_SPOT = Vector((OFF.x + 2.55, OFF.y + 0.05))
GUEST_SPOT = Vector((OFF.x - 0.25, OFF.y + 0.35))
MIA_SPOT = Vector((OFF.x - 0.35, OFF.y - 0.55))
WALL_Y = OFF.y - 3.0                               # the polaroid wall (south wall of the office)

# ---- room 7's window blind (Mia's view onto the pool at night)
_k7 = 3
R7_WIN = Vector((-0.40 + 0.955 + CABIN_DX * _k7, -3.48, 1.55))
# two halves of the blind with a gap at eye height: Mia peeks between the slats
GAP_LO, GAP_HI = 1.47, 1.6
BLIND_Y = R7_WIN.y - 0.42
BLINDS = []
for half in ("lo", "hi"):
    b_ = prop("blind", f"blind_{half}", 1.0, 2, (0, 0, 0))
    _bmn, _bmx = L.world_bbox(meshes_of(b_))
    b_.scale = b_.scale * (1.15 / max(1e-6, _bmx.z - _bmn.z))
    VL.update()
    _bmn, _bmx = L.world_bbox(meshes_of(b_))
    zt = (GAP_LO - _bmx.z) if half == "lo" else (GAP_HI - _bmn.z)
    b_.location += Vector((R7_WIN.x - (_bmn.x + _bmx.x) / 2, BLIND_Y - (_bmn.y + _bmx.y) / 2, zt))
    BLINDS.append(b_)
VL.update()
BLIND_MESH = [o for b_ in BLINDS for o in meshes_of(b_)]

# ---- the bus stop: sand drifted over the bench, a sun-bleached timetable
sand_m = ph_mat("drift_sand", "gravelly_sand", 1.6, tint=(0.5, 1.05, 1.0))
DRIFTS = []
for i, (dx, dy, sx, sy, sz) in enumerate([(-0.5, 0.35, 1.7, 0.75, 0.62), (0.7, 0.4, 1.5, 0.7, 0.55), (-1.7, -0.3, 1.1, 1.2, 0.42),
                                          (1.9, -0.6, 1.4, 1.1, 0.34), (0.1, -1.2, 2.6, 1.1, 0.26), (-2.6, 0.9, 1.3, 1.6, 0.5)]):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, location=(BUS.x + dx, BUS.y + dy, 0.0))
    d_ = bpy.context.object
    d_.name = f"drift{i}"
    d_.scale = (sx, sy, sz)
    bpy.ops.object.shade_smooth()
    nd = d_.modifiers.new("n", "DISPLACE")
    nt_ = bpy.data.textures.new(f"drift{i}", "CLOUDS")
    nt_.noise_scale = 0.35
    nd.texture = nt_
    nd.texture_coords = "GLOBAL"
    nd.strength = 0.16
    d_.data.materials.append(sand_m)
    d_["noground"] = 1
    DRIFTS.append(d_)
os.makedirs(TEX, exist_ok=True)
SCHED = os.path.join(TEX, "schedule.png")
if os.path.exists(SCHED):
    _sp = bpy.data.images.load(SCHED)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(BUS.x - 0.55, BUS.y + 0.745, 1.45))
    sched = bpy.context.object
    sched.name = "schedule"
    sched.scale = (0.5, 0.5 * _sp.size[1] / _sp.size[0], 1)
    sched.rotation_euler = (math.pi / 2, 0, math.pi)
    sched.data.materials.append(L.image_mat("schedule_m", SCHED))
    sched["noground"] = 1
for o in meshes_of(bus_stop):
    o["noground"] = 1

# ---- tire tracks: from the family's stall, back out and away into the dunes (shown when the car is gone)
TRACK_PTS = [Vector(p) for p in [(14.24, -8.0), (14.24, -11.5), (13.0, -13.6), (9.0, -15.0), (0.0, -15.6), (-12.0, -15.2),
                                  (-24.0, -12.0), (-40.0, -4.0), (-62.0, 9.0), (-90.0, 26.0), (-130.0, 46.0), (-180.0, 70.0)]]


def polyline(pts, step=0.25):
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        n = max(1, int((b - a).length / step))
        out += [a.lerp(b, (k + 1) / n) for k in range(n)]
    sm = out[:]
    for _ in range(40):                                   # round the corners
        sm = [sm[0]] + [(sm[k - 1] + sm[k] * 2 + sm[k + 1]) / 4 for k in range(1, len(sm) - 1)] + [sm[-1]]
    return sm


TRACK_PATH = polyline(TRACK_PTS)
track_m = ph_mat("track", "dry_ground_01", 0.8, tint=(0.5, 0.95, 0.42))
TRACKS = []
for side in (-0.78, 0.78):
    me = bpy.data.meshes.new(f"track{side}")
    vs, fs = [], []
    for k, p_ in enumerate(TRACK_PATH):
        a_ = TRACK_PATH[min(k + 1, len(TRACK_PATH) - 1)] - TRACK_PATH[max(k - 1, 0)]
        a_.normalize()
        nrm = Vector((-a_.y, a_.x))
        c_ = p_ + nrm * side
        for w_ in (-0.11, 0.11):
            q = c_ + nrm * w_
            vs.append((q.x, q.y, 0.04))
        if k:
            fs.append((2 * k - 2, 2 * k - 1, 2 * k + 1, 2 * k))
    me.from_pydata(vs, [], fs)
    o = bpy.data.objects.new(f"track{side}", me)
    scene.collection.objects.link(o)
    o.data.materials.append(track_m)
    o["noground"] = 1
    TRACKS.append(o)


def sit_on_terrain():
    """Tracks hug the dunes once they leave the flat lot."""
    VL.update()
    for o in TRACKS:
        for v in o.data.vertices:
            v.co.z = ground(v.co.x, v.co.y, skip=TRACKS) + 0.03


# ---- steam from the hot engine (volume puffs)
steam_m = bpy.data.materials.new("steam")
steam_m.use_nodes = True
_snt = steam_m.node_tree
_snt.nodes.remove(_snt.nodes["Principled BSDF"])
_pv = _snt.nodes.new("ShaderNodeVolumePrincipled")
_pv.inputs["Color"].default_value = (0.92, 0.92, 0.92, 1)
STEAM_D = _pv.inputs["Density"]
STEAM_D.default_value = 0.0
_snt.links.new(_pv.outputs[0], _snt.nodes["Material Output"].inputs["Volume"])
STEAM = []
for i in range(7):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.35, location=(0, 0, -60))
    o = bpy.context.object
    o.name = f"steam{i}"
    o.data.materials.append(steam_m)
    o["noground"] = 1
    STEAM.append((o, random.uniform(0, 1), random.uniform(-0.25, 0.25)))


# ================================================================== cast (all new for this motel)
ARMS_DOWN = 0.42


def lin(c):
    return tuple(v ** 2.2 for v in c)


def char(name, **kw):
    kw.setdefault("faces", FACES)
    for k in ("skin", "shirt", "pants", "sleeves"):
        if kw.get(k):
            kw[k] = lin(kw[k])
    return L.Character(name, **kw)


def tint_acc(acc, rgb=None, rough=None):
    for o in [acc] + list(acc.children_recursive):
        if o.type != "MESH":
            continue
        for sl in o.material_slots:
            m2 = sl.material.copy()
            sl.link = "OBJECT"
            sl.material = m2
            b_ = next(n for n in m2.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            if rgb:
                lk = b_.inputs["Base Color"].links
                hs = m2.node_tree.nodes.new("ShaderNodeMixRGB")
                hs.blend_type = "MULTIPLY"
                hs.inputs["Fac"].default_value = 1.0
                hs.inputs["Color2"].default_value = (*lin(rgb), 1)
                if lk:
                    m2.node_tree.links.new(lk[0].from_socket, hs.inputs["Color1"])
                else:
                    hs.inputs["Color1"].default_value = (1, 1, 1, 1)
                m2.node_tree.links.new(hs.outputs[0], b_.inputs["Base Color"])
            if rough is not None:
                for l_ in list(b_.inputs["Roughness"].links):
                    m2.node_tree.links.remove(l_)
                b_.inputs["Roughness"].default_value = rough


def hat(c, key, width_k, z_k, y_k=0.0, rgb=None, rough=None, rot=None):
    acc = c._fit_on_head(L.import_asset(key)[1], width_k, z_k, y_k, rot=rot)
    if rgb or rough is not None:
        tint_acc(acc, rgb, rough)
    return acc


CAPW, CAPZ, CAPY = [float(v) for v in os.environ.get("CAPFIT", "1.18,0.74,-0.08").split(",")]
mia = char("mia", skin=(0.9, 0.68, 0.54), shirt=(0.36, 0.48, 0.68), pants=(0.22, 0.22, 0.26), hair="pack:brown",
           hair_color=(0.5, 0.9, 0.7), height=1.36, face="content", shirt_tex="denim_fabric", pants_tex="denim_fabric")
mia_cap = hat(mia, "cap", CAPW, CAPZ, CAPY, rgb=(0.85, 0.16, 0.14), rot=(0, 0, math.radians(float(os.environ.get("CAPROT", "0")))))
mom = char("mom", skin=(0.85, 0.63, 0.5), shirt=(0.86, 0.68, 0.3), pants=(0.3, 0.36, 0.5), hair="pack:blond_long",
           hair_color=(0.5, 0.75, 0.8), height=1.7, face="content", shirt_tex="knitted_fleece", pants_tex="denim_fabric")
dad = char("dad", skin=(0.78, 0.56, 0.42), shirt=(0.48, 0.25, 0.22), pants=(0.44, 0.38, 0.3), hair="pack:brown",
           height=1.88, face="content", shirt_tex="caban", pants_tex="ribbed_corduroy")
GLW, GLZ, GLY = [float(v) for v in os.environ.get("GLFIT", "1.06,0.5,-0.55").split(",")]
owner = char("owner", skin=(0.92, 0.75, 0.66), shirt=(0.92, 0.58, 0.68), pants=(0.42, 0.3, 0.36), hair="pack:bacon_girl",
             hair_color=(0.5, 0.0, 1.9), height=1.62, face="smile", shirt_tex="knitted_fleece", pants_tex="caban")
owner_gl = hat(owner, "cat_glasses", GLW, GLZ, GLY, rot=(0, 0, math.radians(float(os.environ.get("GLROT", "0")))))

SUIT = tuple(float(v) for v in os.environ.get("SUIT", "0.2,0.12,0.07").split(","))   # dark chocolate suit
GUEST_SPECS = [      # 1984 first: the man in the cowboy hat and the brown suit
    dict(skin=(0.82, 0.6, 0.46), shirt=SUIT, pants=SUIT, hair=None, shirt_tex="caban", pants_tex="caban", height=1.86, year="1984"),
    dict(skin=(0.6, 0.42, 0.3), shirt=(0.88, 0.42, 0.5), pants=(0.25, 0.25, 0.3), hair="pack:blond_long", hair_color=(0.5, 0.2, 0.55), shirt_tex="cotton_jersey", height=1.68, year="1989"),
    dict(skin=(0.95, 0.78, 0.66), shirt=(0.3, 0.55, 0.62), pants=(0.85, 0.82, 0.72), hair="pack:blond", shirt_tex="jersey_melange", height=1.78, year="1993"),
    dict(skin=(0.72, 0.5, 0.36), shirt=(0.62, 0.6, 0.25), pants=(0.3, 0.27, 0.24), hair="pack:bacon", hair_color=(0.5, 0.7, 0.5), shirt_tex="knitted_fleece", height=1.82, year="1998"),
    dict(skin=(0.88, 0.66, 0.52), shirt=(0.7, 0.2, 0.18), pants=(0.2, 0.22, 0.3), hair="pack:red_pony", shirt_tex="cotton_jersey", height=1.64, year="2003"),
    dict(skin=(0.5, 0.34, 0.24), shirt=(0.9, 0.86, 0.78), pants=(0.36, 0.42, 0.55), hair="pack:hood", hair_color=(0.6, 0.0, 0.4), shirt_tex="caban", height=1.76, year="2009"),
    dict(skin=(0.9, 0.7, 0.56), shirt=(0.45, 0.35, 0.6), pants=(0.25, 0.25, 0.25), hair="pack:bacon_girl", hair_color=(0.5, 0.6, 0.55), shirt_tex="knitted_fleece", height=1.6, year="2014"),
    dict(skin=(0.78, 0.55, 0.4), shirt=(0.22, 0.4, 0.3), pants=(0.6, 0.52, 0.4), hair="pack:blue", hair_color=(0.55, 0.0, 0.35), shirt_tex="jersey_melange", height=1.8, year="2020"),
]
GUESTS = []
for i, sp in enumerate(GUEST_SPECS):
    sp = dict(sp)
    sp.pop("year")
    GUESTS.append(char(f"guest{i}", face="creepy", **sp))
man84 = GUESTS[0]
HATW, HATZ, HATY = [float(v) for v in os.environ.get("HATFIT", "1.75,0.72,0.0").split(",")]
man84_hat = hat(man84, "cowboy_hat", HATW, HATZ, HATY)
CAST = [mia, mom, dad, owner] + GUESTS
VL.update()
HEIGHT = {c: L.size_of(c.root).z for c in CAST}
BASE_SCALE = {c: c.root.scale.copy() for c in CAST}
CAR_K = {"mia": 0.92, "dad": 0.74, "mom": 0.78}
for _c in CAST:
    for _o in [_c.root] + list(_c.root.children_recursive):
        _o["noground"] = 1


def place(c, xy, face_to=None, rotz=None, z=None):
    zz = ground(xy[0], xy[1]) if z is None else z
    c.root.location = (xy[0], xy[1], zz)
    if face_to is not None:
        d = Vector(face_to).xy - Vector(xy).xy
        c.root.rotation_euler = (0, 0, math.atan2(d.x, -d.y))      # rig faces -Y
    elif rotz is not None:
        c.root.rotation_euler = (0, 0, rotz)


def hide(c):
    c.root.location = (0, 0, -80)


def p_stand(c, t=0.0, look_y=0.0, nod=0.0, breathe=1.0, arms=None, still=False):
    b_ = 0.0 if still else breathe
    kw = dict(LeftArm=(ARMS_DOWN, 0, 0.05), RightArm=(ARMS_DOWN, 0, -0.05),
              Head=(nod + 0.02 * math.sin(t * 1.1) * b_, look_y + 0.03 * math.sin(t * 0.7) * b_, 0),
              Spine=(0.015 * math.sin(t * 1.6) * b_, 0, 0))
    if arms:
        kw.update(arms)
    c.pose(**kw)


def p_walk(c, ph, amp=0.5, nod=0.0, look_y=0.0, arms=None):
    s_ = math.sin(ph)
    kw = dict(LeftUpLeg=(amp * s_, 0, 0), RightUpLeg=(-amp * s_, 0, 0),
              LeftLeg=(-0.5 * max(0.0, -s_), 0, 0), RightLeg=(-0.5 * max(0.0, s_), 0, 0),
              LeftArm=(ARMS_DOWN, 0, -0.6 * amp * s_), RightArm=(ARMS_DOWN, 0, -0.6 * amp * s_),
              Spine=(0, 0.05 * s_, 0), Head=(nod, look_y, 0))
    if arms:
        kw.update(arms)
    c.pose(**kw)


SIT_UP = float(os.environ.get("SITUP", "1.45"))       # thigh swing for sitting (sign found on a probe)
SIT_KNEE = float(os.environ.get("SITKNEE", "-1.45"))


def p_sit(c, t=0.0, look_y=0.0, nod=0.0, still=True, arms=None, lean=0.0, knee=None):
    b_ = 0.0 if still else 1.0
    kn = SIT_KNEE if knee is None else knee
    kw = dict(LeftUpLeg=(SIT_UP, 0, 0.06), RightUpLeg=(SIT_UP, 0, -0.06), LeftLeg=(kn, 0, 0), RightLeg=(kn, 0, 0),
              LeftArm=(ARMS_DOWN - 0.15, 0, 0.35), RightArm=(ARMS_DOWN - 0.15, 0, -0.35),
              Spine=(lean, 0, 0), Head=(nod + 0.02 * math.sin(t * 1.1) * b_, look_y, 0))
    if arms:
        kw.update(arms)
    c.pose(**kw)


HOLD = dict(LeftArm=(ARMS_DOWN - 0.25, -0.5, 1.15), RightArm=(ARMS_DOWN - 0.25, 0.5, -1.15))
OFFER = dict(RightArm=(ARMS_DOWN - 0.15, 0.25, -1.45))          # right arm reaching forward (holding out the key)


def hand(c, side="Right"):
    VL.update()
    a = c.arm.matrix_world
    k = f"{side}Hand" if f"{side}Hand" in c.bones else f"{side}Arm"
    return a @ c.bones[k].tail


def head_of(c):
    mn, mx = c._head_box()
    return (mn + mx) / 2


def fwd_of(c):
    yaw = c.root.rotation_euler.z
    return Vector((math.sin(yaw), -math.cos(yaw), 0))


# ---- the key to room seven (a ready key model; its blank tag gets a painted 7)
_kyr, key_new = asset_root("room_key", "room_key", 0.22, 1)
KEY = _kyr
for o in meshes_of(KEY):
    o["noground"] = 1
_kmn, _kmx = L.world_bbox([o for o in meshes_of(KEY) if "KeyTag" in o.name])
key_num = text_obj("key7", "7", 0.05, ((_kmn.x + _kmx.x) / 2, (_kmn.y + _kmx.y) / 2, _kmx.z + 0.002), (0, 0, 0),
                   L.pbr("tag_ink", (0.05, 0.04, 0.04), rough=0.6), extrude=0.0005, font=SERIF_FONT)
key_num.parent = KEY
key_num.matrix_parent_inverse = KEY.matrix_world.inverted()
KEY.location = (0, 0, -60)


# ================================================================== sky: Goegap desert by day, Rogland night
world = bpy.data.worlds.new("sky")
scene.world = world
world.use_nodes = True
wn = world.node_tree
for n_ in list(wn.nodes):
    wn.nodes.remove(n_)
w_out = wn.nodes.new("ShaderNodeOutputWorld")
w_tc = wn.nodes.new("ShaderNodeTexCoord")
w_mp = wn.nodes.new("ShaderNodeMapping")
WROT = math.radians(float(os.environ.get("WROT", "0")))
w_mp.inputs["Rotation"].default_value = (0, 0, WROT)
wn.links.new(w_tc.outputs["Generated"], w_mp.inputs["Vector"])
w_day_env = wn.nodes.new("ShaderNodeTexEnvironment")
w_day_env.image = bpy.data.images.load(os.path.join(PH, "goegap_2k.hdr"))
wn.links.new(w_mp.outputs[0], w_day_env.inputs["Vector"])
w_night_env = wn.nodes.new("ShaderNodeTexEnvironment")
w_night_env.image = bpy.data.images.load(os.path.join(PH, "rogland_clear_night_2k.hdr"))
wn.links.new(w_mp.outputs[0], w_night_env.inputs["Vector"])
w_dusk_env = wn.nodes.new("ShaderNodeTexSky")
w_dusk_env.sky_type = "NISHITA"
w_dusk_env.sun_elevation = math.radians(float(os.environ.get("DUSKEL", "3.0")))
w_dusk_env.sun_rotation = math.radians(250 - 90)
w_dusk_env.air_density = 1.0
w_dusk_env.dust_density = 1.6
w_dusk_env.ozone_density = 2.0
w_dusk_env.sun_intensity = 0.6
w_day = wn.nodes.new("ShaderNodeBackground")
wn.links.new(w_day_env.outputs[0], w_day.inputs["Color"])
DAY_S = w_day.inputs["Strength"]
w_night = wn.nodes.new("ShaderNodeBackground")
wn.links.new(w_night_env.outputs[0], w_night.inputs["Color"])
NIGHT_S = w_night.inputs["Strength"]
w_dusk = wn.nodes.new("ShaderNodeBackground")
wn.links.new(w_dusk_env.outputs[0], w_dusk.inputs["Color"])
DUSK_S = w_dusk.inputs["Strength"]
w_add1 = wn.nodes.new("ShaderNodeAddShader")
w_add2 = wn.nodes.new("ShaderNodeAddShader")
wn.links.new(w_day.outputs[0], w_add1.inputs[0])
wn.links.new(w_night.outputs[0], w_add1.inputs[1])
wn.links.new(w_add1.outputs[0], w_add2.inputs[0])
wn.links.new(w_dusk.outputs[0], w_add2.inputs[1])
wn.links.new(w_add2.outputs[0], w_out.inputs["Surface"])

bpy.ops.object.light_add(type="SUN")
sun = bpy.context.object
sun.data.angle = math.radians(1.0)


def set_sun(az_deg, el_deg, energy, rgb):
    a, e = math.radians(az_deg), math.radians(el_deg)
    d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
    sun.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sun.data.energy = energy
    sun.data.color = rgb


LOOKS = {   # sky strengths, sun (azimuth from +Y clockwise, elevation, energy, colour)
    "dusk": dict(day=0.0, night=0.0, dusk=float(os.environ.get("DUSKS", "0.5")), sun=(250, 3, 3.0, (1.0, 0.5, 0.25))),
    "night": dict(day=0.0, night=float(os.environ.get("NIGHTS", "0.12")), dusk=0.0, sun=(170, 32, float(os.environ.get("MOONE", "0.35")), (0.55, 0.68, 1.0))),
    "morning": dict(day=float(os.environ.get("DAYS", "1.0")), night=0.0, dusk=0.0, sun=(110, 24, 4.0, (1.0, 0.9, 0.76))),
    "inside": dict(day=0.25, night=0.0, dusk=0.0, sun=(110, 24, 0.0, (1, 1, 1))),
}


def set_look(name):
    lk = LOOKS[name]
    DAY_S.default_value, NIGHT_S.default_value, DUSK_S.default_value = lk["day"], lk["night"], lk["dusk"]
    set_sun(*lk["sun"])


# ================================================================== render setup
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
cy.glossy_bounces = 3
cy.transmission_bounces = 6
cy.transparent_max_bounces = int(os.environ.get("TRANSP", "8"))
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
r.use_overwrite = os.environ.get("OVERWRITE", "0") == "1"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = float(os.environ.get("EXPOSURE", "0.0"))
EXPO = scene.view_settings.exposure

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.lens = 28
cam.data.clip_start = 0.02
cam.data.clip_end = 6000
cam.data.sensor_width = 36


def look(pos, tgt, lens=None, roll=0.0):
    cam.location = Vector(pos)
    d = Vector(tgt) - Vector(pos)
    q = d.to_track_quat("-Z", "Y")
    cam.rotation_euler = (q @ Matrix.Rotation(roll, 4, "Z").to_quaternion() if roll else q).to_euler()
    if lens:
        cam.data.lens = lens


# ================================================================== compositor: soft bloom on neon, lamps and the pool
scene.use_nodes = True
cnt = scene.node_tree
for n_ in list(cnt.nodes):
    cnt.nodes.remove(n_)
rl = cnt.nodes.new("CompositorNodeRLayers")
comp = cnt.nodes.new("CompositorNodeComposite")
gl = cnt.nodes.new("CompositorNodeGlare")
gl.glare_type = "BLOOM" if "BLOOM" in [i.identifier for i in gl.bl_rna.properties["glare_type"].enum_items] else "FOG_GLOW"
gl.quality = "HIGH"
gl.mix = -0.7
gl.threshold = 1.0
gl.size = 8
cnt.links.new(rl.outputs["Image"], gl.inputs["Image"])
cnt.links.new(gl.outputs["Image"], comp.inputs["Image"])


# ================================================================== polaroids (pictures rendered by PHOTO mode, framed by polaroid.py)
def tex_mat(name, path, rough=0.6):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t_ = nt.nodes.new("ShaderNodeTexImage")
    t_.image = bpy.data.images.load(path, check_existing=True)
    t_.interpolation = "Cubic"
    nt.links.new(t_.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.6
    return m


def photo_plane(name, path, width):
    im = bpy.data.images.load(path, check_existing=True)
    w, h = im.size
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=6, y_subdivisions=8, size=1.0)
    o = bpy.context.object
    o.name = name
    o.scale = (width, width * h / w, 1)
    bpy.ops.object.transform_apply(scale=True)
    for v in o.data.vertices:                       # photos curl a little off the wall
        v.co.z += 0.004 * (v.co.y / (width * h / w) + 0.5) ** 2
    for pg in o.data.polygons:
        pg.use_smooth = True
    o.data.materials.append(tex_mat(name + "_m", path, rough=0.35))
    sol = o.modifiers.new("thick", "SOLIDIFY")
    sol.thickness = 0.0015
    o["noground"] = 1
    return o


PHOTOS = [f"guest{i}" for i in range(N_GUESTS)] + ["family"]
POL_W = 0.2
WALL_X0 = OFF.x - 1.5
POL_SLOTS = []      # wall position per photo (row-major, 3 x 3), the family's photo goes in last
for r_ in range(3):
    for c_ in range(3):
        POL_SLOTS.append(Vector((WALL_X0 + 0.34 * c_ + 0.03 * math.sin(r_ * 2.1 + c_), WALL_Y + 0.012,
                                 1.86 - 0.36 * r_ + 0.02 * math.cos(c_ * 1.7 + r_))))
POLS = {}
pin_m = L.pbr("pin", (0.75, 0.08, 0.06), rough=0.3, coat=0.5)
for i, nm in enumerate(PHOTOS):
    pth = os.path.join(TEX, f"pol_{nm}.png")
    if not os.path.exists(pth):
        continue
    o = photo_plane(f"pol_{nm}", pth, POL_W)
    o.location = POL_SLOTS[i]
    o.rotation_euler = (math.pi / 2, math.radians(3.5 * math.sin(i * 2.7)), math.pi)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.009, location=POL_SLOTS[i] + Vector((0, 0.008, 0.11)))
    pin = bpy.context.object
    pin.data.materials.append(pin_m)
    pin["noground"] = 1
    POLS[nm] = (o, pin)
    OFFICE += [o, pin]


# ================================================================== timing (all from the narration)
def WORD_START(word, after=0.0):
    for a, b, txt in CAPS:
        if a >= after - 0.05 and word in txt:
            return a
    raise KeyError(word)


T_PARK = SC[1][1] - 0.35                          # the wagon stops in its stall
T_SLIDE = LT(2) + 0.5                             # the key slides across the desk
T_TURN = SC[4][0] + 0.1                           # the man's head turns toward Mia's window
T_MAN = WORD_START("MAN", LT(5, 1))               # cut to the man by the pool
T_1984 = WORD_START("1984", LT(5, 1))
T_OWNER2 = LT(6, 1)
T_LAST = LT(7, 1)
T_SMILE = LT(9, 1)
print("TIMES park", round(T_PARK, 2), "slide", round(T_SLIDE, 2), "man", round(T_MAN, 2), "1984", round(T_1984, 2))
json.dump({"park": T_PARK, "slide": T_SLIDE, "turn": T_TURN, "man": T_MAN},
          open(os.path.join(os.path.dirname(os.environ["TL"]), "events.json"), "w"))

# ================================================================== the wagon's drive: highway -> lot, slowing to a stop
DRIVE_PTS = [Vector(p) for p in [(120.0, ROAD_Y + 2.25), (27.0, ROAD_Y + 2.25), (19.5, ROAD_Y + 4.5), (15.2, -15.5),
                                 (WAGON_PARK.x, WAGON_PARK.y)]]
DRIVE = polyline(DRIVE_PTS, step=0.2)
_acc = [0.0]
for a, b in zip(DRIVE, DRIVE[1:]):
    _acc.append(_acc[-1] + (b - a).length)
DRIVE_L = _acc[-1]
DRIVE_D = 2 * DRIVE_L / 21.0                      # enters the frame at ~75 km/h, constant braking to the stall


def wagon_at(t):
    rem = DRIVE_L * clamp((T_PARK - t) / DRIVE_D) ** 2
    s_ = DRIVE_L - rem
    k = max(0, min(len(_acc) - 2, next((i for i, a in enumerate(_acc) if a > s_), len(_acc) - 1) - 1))
    u = (s_ - _acc[k]) / max(1e-6, _acc[k + 1] - _acc[k])
    p = DRIVE[k].lerp(DRIVE[k + 1], u)
    k2 = min(len(DRIVE) - 1, k + 6)
    d = DRIVE[k2] - DRIVE[max(0, k2 - 7)]
    return p, math.atan2(d.y, d.x), s_


WAGON_SIZE = 4.6
_wmn, _wmx = L.world_bbox(meshes_of(wagon))
WAGON_Z = wagon.location.z
WHEELS = [o for o in meshes_of(wagon) if "WheelStock" in o.name]
# headlights
HEADS = []
for side in (-0.55, 0.55):
    bpy.ops.object.light_add(type="SPOT", location=(0, 0, -50))
    hl = bpy.context.object
    hl.data.spot_size = math.radians(60)
    hl.data.spot_blend = 0.9
    hl.data.color = (1.0, 0.88, 0.7)
    hl.data.energy = 0.0
    hl.data.shadow_soft_size = 0.05
    HEADS.append((hl, side))


def place_wagon(t, gone=False):
    if gone:
        wagon.location = (0, 0, -70)
        for hl, _s in HEADS:
            hl.data.energy = 0.0
        return
    p, h, s_ = wagon_at(t)
    wagon.location = (p.x, p.y, WAGON_Z)
    wagon.rotation_euler = (0, 0, h)
    fw = Vector((math.cos(h), math.sin(h), 0))
    lf = Vector((-fw.y, fw.x, 0))
    for hl, side in HEADS:
        hl.location = Vector((p.x, p.y, 0.68)) + fw * 2.35 + lf * side
        hl.rotation_euler = (fw + Vector((0, 0, -0.08))).to_track_quat("-Z", "Y").to_euler()


def sit_z(c, seat_top):
    return seat_top - L.Character.BELT * HEIGHT[c]


def seat(c, t, local, face=None):
    """Seat a character in the wagon (local: forward, left, seat height above the car's floor line)."""
    p, h, _s = wagon_at(t)
    fw = Vector((math.cos(h), math.sin(h), 0))
    lf = Vector((-fw.y, fw.x, 0))
    pos = Vector((p.x, p.y, WAGON_Z)) + fw * local[0] + lf * local[1] + Vector((0, 0, local[2]))
    k_ = CAR_K.get(c.root.name, 1.0)
    c.root.scale = BASE_SCALE[c] * k_
    place(c, pos.xy, rotz=math.atan2(fw.x, -fw.y), z=pos.z - L.Character.BELT * HEIGHT[c] * k_)


# ================================================================== spots
R7_GLASS = [o for o in MOTEL_MESH if "otelWindows" in o.name and abs(L.world_bbox([o])[0].x - (R7_WIN.x - 0.955)) < 0.3]
print("R7 glass", [o.name for o in R7_GLASS])
LOUNGE_SLOT = [5, 0, 1, 2, 3, 4, 6, 7]            # man84 takes the lounger right in front of room 7's window
GUEST_SEAT = [Vector((GUEST_X[LOUNGE_SLOT[i]], LOUNGE_Y + 0.25)) for i in range(N_GUESTS)]
SEAT_TOP = float(os.environ.get("SEATTOP", "0.52"))
CAR_SEAT = float(os.environ.get("CARSEAT", "0.5"))
MIA_WALL = Vector((OFF.x - 1.18, WALL_Y + 1.25))
BUS_MIA = Vector((BUS.x + 0.4, BUS.y + 4.2))
STALL = Vector((WAGON_PARK.x, WAGON_PARK.y))
for i in range(N_CABINS * 2):                     # porch lamps over every door (night)
    pass
bpy.ops.object.light_add(type="AREA", location=(R7_WIN.x, R7_WIN.y - 1.2, 1.9))
win_l = bpy.context.object                         # warm room light spilling out of room 7 onto the man
win_l.data.size = 1.0
win_l.data.color = (1.0, 0.75, 0.5)
win_l.data.energy = 0.0
win_l.rotation_euler = (Vector((GUEST_X[5], LOUNGE_Y, 1.0)) - win_l.location).to_track_quat("-Z", "Y").to_euler()
PORCH = []
for i in range(N_CABINS * 2):
    dp = door_pos(i + 1)
    bpy.ops.object.light_add(type="POINT", location=(dp.x + 0.75, DOOR_Y - 0.45, 2.45))
    pl_ = bpy.context.object
    pl_.data.color = (1.0, 0.72, 0.42)
    pl_.data.shadow_soft_size = 0.1
    pl_.data.energy = 0.0
    PORCH.append(pl_)


# ================================================================== camera per shot -> pos, target, lens
def pol_pos(nm):
    return POLS[nm][0].matrix_world.translation if nm in POLS else POL_SLOTS[PHOTOS.index(nm)]


def camera(t):
    if t < SC[1][0]:                                         # 0: dusk highway, low, rising onto the buzzing VACANCY
        u = smooth(t / SC[1][0])
        return vlerp((SIGN_P.x - 34, ROAD_Y - 2.0, 0.45), (SIGN_P.x - 17, ROAD_Y - 0.6, 1.3), u), \
            vlerp((SIGN_P.x + 4, SIGN_P.y, 3.2), (SIGN_P.x, SIGN_P.y, 5.0), u), lerp(24, 28, u)
    if t < SC[2][0]:                                         # 1: the wagon pulls in, steaming; Mia at the back window
        p, h, _s = wagon_at(t)
        u = smooth((t - SC[1][0]) / (SC[2][0] - SC[1][0]))
        tg = Vector((p.x, p.y, 1.0)).lerp(head_of(mia), 0.35 + 0.5 * u)
        return vlerp((5.0, -15.8, 1.35), (8.6, -12.9, 1.3), u), tg, lerp(30, 42, u)
    if t < SC[3][0]:                                         # 2: office, over Mia's shoulder onto the owner + the key
        u = smooth((t - SC[2][0]) / (SC[3][0] - SC[2][0]))
        h = head_of(owner)
        return Vector((OFF.x - 1.05, OFF.y - 1.75, 1.62)).lerp(Vector((OFF.x - 0.75, OFF.y - 1.45, 1.56)), u), \
            h.lerp(Vector((OFF.x + 1.4, OFF.y + 0.05, DESK_TOP)), 0.3), 30
    if t < LT(3, 1):                                         # 3: night, the guests around the glowing pool
        u = smooth((t - SC[3][0]) / (LT(3, 1) - SC[3][0]))
        return vlerp((POOL.x - 9.5, LOUNGE_Y - 7.8, 2.0), (POOL.x - 7.5, LOUNGE_Y - 6.4, 1.7), u), \
            Vector((POOL.x + 0.5, LOUNGE_Y + 1.2, 0.9)), 26
    if t < SC[4][0]:                                         # 3b: dolly along the same smiles
        u = smooth((t - LT(3, 1)) / (SC[4][0] - LT(3, 1)))
        x = lerp(GUEST_X[0] - 0.5, GUEST_X[4] + 0.5, u)
        return Vector((x, LOUNGE_Y - 2.9, 1.15)), Vector((x + 1.4, LOUNGE_Y + 0.2, 1.0)), 30
    if t < SC[5][0]:                                         # 4: Mia's view through the blind; the man turns his head
        u = smooth((t - SC[4][0]) / (SC[5][0] - SC[4][0]))
        h = head_of(man84)
        return Vector((R7_WIN.x - 0.05, R7_WIN.y - 0.12, 1.535)), h.lerp(Vector((h.x, h.y, h.z - 0.15)), u), lerp(62, 78, u)
    if t < T_1984:                                           # 5: morning office, the wall of guests
        u = smooth((t - SC[5][0]) / (T_1984 - SC[5][0]))
        wc = Vector((WALL_X0 + 0.34, WALL_Y, 1.5))
        return Vector((MIA_WALL.x + 0.8, MIA_WALL.y + 1.15, 1.7)).lerp(Vector((MIA_WALL.x + 0.6, MIA_WALL.y + 0.8, 1.64)), u), wc, 30
    if t < T_MAN:                                            # 5b: push in on 1984
        u = smooth((t - T_1984) / (T_MAN - T_1984))
        pc = pol_pos("guest0")
        return pc + vlerp((0.25, 0.9, 0.05), (0.06, 0.36, 0.01), u), pc + Vector((0, 0, -0.005)), 40
    if t < SC[6][0]:                                         # 5c: ...still sitting by the pool, morning
        u = smooth((t - T_MAN) / (SC[6][0] - T_MAN))
        h = head_of(man84)
        return h + vlerp((1.0, -4.4, 0.25), (0.6, -3.1, 0.12), u), h + Vector((0, 0, -0.3)), lerp(44, 52, u)
    if t < T_OWNER2:                                         # 6: dad holds out the key
        u = smooth((t - SC[6][0]) / (T_OWNER2 - SC[6][0]))
        return Vector((OFF.x + 3.35, OFF.y - 0.75, 1.62)).lerp(Vector((OFF.x + 3.15, OFF.y - 0.6, 1.58)), u), \
            Vector((OFF.x + 0.45, OFF.y + 0.45, 1.2)), 28
    if t < SC[7][0]:                                         # 6b: the owner smiles, doesn't take it
        u = smooth((t - T_OWNER2) / (SC[7][0] - T_OWNER2))
        h = head_of(owner)
        return h + vlerp((-1.9, -0.75, -0.05), (-1.4, -0.55, -0.05), u), h + Vector((0, 0, -0.1)), 38
    if t < T_LAST:                                           # 7: the bus stop under the sand
        u = smooth((t - SC[7][0]) / (T_LAST - SC[7][0]))
        return vlerp((BUS.x + 2.6, BUS.y + 7.6, 1.7), (BUS.x + 1.9, BUS.y + 6.6, 1.6), u), Vector((BUS.x, BUS.y, 0.9)), 30
    if t < SC[8][0]:                                         # 7b: the timetable
        u = smooth((t - T_LAST) / (SC[8][0] - T_LAST))
        sc_ = SCHED_POS
        return sc_ + vlerp((0.0, 1.5, 0.08), (0.0, 0.8, 0.03), u), sc_, 40
    if t < SC[9][0]:                                         # 8: the empty stall, tracks into the desert
        u = smooth((t - SC[8][0]) / (SC[9][0] - SC[8][0]))
        return vlerp((STALL.x + 1.2, STALL.y + 1.5, 1.0), (STALL.x + 1.0, STALL.y + 1.1, 0.95), u), \
            Vector((STALL.x - 5.0, STALL.y - 6.5, 0.3)), 24
    if t < T_SMILE:                                          # 9: a new photo on the wall
        u = smooth((t - SC[9][0]) / (T_SMILE - SC[9][0]))
        pc = pol_pos("family")
        return pc + vlerp((-0.4, 1.4, 0.1), (-0.1, 0.62, 0.02), u), pc, 34
    if t < SC[10][0]:                                        # 9b: Mia's smile in it
        u = smooth((t - T_SMILE) / (SC[10][0] - T_SMILE))
        pc = pol_pos("family") + Vector((FAM_MIA_DX, 0, 0.03))
        return pc + vlerp((0.0, 0.3, 0.0), (0.0, 0.17, 0.0), u), pc, 40
    u = smooth((t - SC[10][0]) / (DUR - SC[10][0]))         # 10: the sign keeps saying VACANCY
    return vlerp((SIGN_P.x - 7.5, SIGN_P.y - 4.0, 1.6), (SIGN_P.x - 6.2, SIGN_P.y - 3.2, 2.0), u), \
        Vector((SIGN_P.x, SIGN_P.y, 3.3)), 30


LEAN = float(os.environ.get("LEAN", "0.0"))
FAM_MIA_DX = float(os.environ.get("FAMDX", "0.0"))
SCHED_POS = Vector((BUS.x - 0.55, BUS.y + 0.76, 1.45))


# ================================================================== looks per section
def section(t):
    if t < SC[2][0]:
        return "dusk"
    if t < SC[3][0]:
        return "office_dusk"
    if t < SC[5][0]:
        return "night"
    if SC[5][0] <= t < T_MAN or SC[6][0] <= t < SC[7][0] or SC[9][0] <= t < SC[10][0]:
        return "office_day"
    return "morning"


def apply_look(sec, t):
    in_off = sec.startswith("office")
    for o in OFFICE:
        o.hide_render = not in_off
    set_look({"dusk": "dusk", "office_dusk": "dusk", "night": "night", "office_day": "morning", "morning": "morning"}[sec])
    night = sec == "night"
    off_l.data.energy = 220.0 if sec == "office_dusk" else (90.0 if sec == "office_day" else 0.0)
    off_win.data.energy = 900.0 if sec == "office_day" else (120.0 if sec == "office_dusk" else 0.0)
    pool_l.data.energy = float(os.environ.get("POOLE", "900")) if night else 0.0
    POOL_E.default_value = float(os.environ.get("POOLGLOW", "0.3")) if night else 0.0
    pool_glow.hide_render = not night
    for pl_ in PORCH:
        pl_.data.energy = 30.0 if night else (6.0 if sec == "dusk" else 0.0)
    buzz = 1.0
    if sec in ("dusk", "night"):
        buzz = 0.25 if (noise.noise(Vector((t * 7.0, 0.3, 0))) > 0.42) else 1.0
    elif t >= SC[10][0]:
        buzz = 0.15 if noise.noise(Vector((t * 6.0, 2.0, 0))) > 0.3 else 1.0
    else:
        buzz = 0.35
    VAC_E.default_value = 18.0 * buzz
    vac_light.data.energy = (80.0 if sec in ("dusk", "night") else 0.0) * buzz
    for hl, _s in HEADS:
        hl.data.energy = 45.0 if sec == "dusk" else 0.0
    STEAM_D.default_value = 0.0
    ev = {"dusk": float(os.environ.get("DUSKEV", "0.6")), "office_dusk": 0.0, "night": float(os.environ.get("NIGHTEV", "1.3")),
          "office_day": 0.0, "morning": 0.0}[sec]
    return ev


# ================================================================== per-frame update
def update(scn, *_):
    t = (scn.frame_current + scn.frame_subframe) / FPS
    sec = section(t)
    ev = apply_look(sec, t)
    for c in CAST:
        hide(c)
        c.root.scale = BASE_SCALE[c]
    KEY.location = (0, 0, -60)
    gone = t >= SC[8][0]
    pov = SC[4][0] <= t < SC[5][0]
    for o in R7_GLASS:
        o.hide_render = pov
    for o in BLIND_MESH:
        o.hide_render = not pov
    cam.data.dof.use_dof = pov
    win_l.data.energy = 220.0 if pov else 0.0
    if pov:
        cam.data.dof.focus_distance = (head_of(man84) - cam.location).length if man84.root.location.z > -10 else 15.0
        cam.data.dof.aperture_fstop = 2.0
    for o in TRACKS:
        o.hide_render = not gone
    place_wagon(t, gone=gone)
    for o, ph, dx in STEAM:
        o.location = (0, 0, -60)

    if t < SC[2][0]:                                         # arrival: family in the car
        seat(dad, t, (0.25, 0.36, CAR_SEAT))
        seat(mom, t, (0.25, -0.36, CAR_SEAT))
        seat(mia, t, (-0.85, 0.33, CAR_SEAT))
        for c in (dad, mom, mia):
            p_sit(c, t)
        p_sit(mia, t, look_y=lerp(0.0, 0.9, smooth((t - SC[1][0] - 0.8) / 1.0)))     # turns to look out of the window
        mia.set_face("worried")
        if SC[1][0] - 0.3 <= t:
            p, h, _s = wagon_at(t)
            fw = Vector((math.cos(h), math.sin(h), 0))
            heat = smooth((t - SC[1][0] + 0.3) / 0.8)
            for o, ph, dx in STEAM:
                k = (t * 0.9 + ph) % 1.0
                o.location = Vector((p.x, p.y, 0.95 + 1.3 * k)) + fw * (1.7 - 0.5 * k) + Vector((-fw.y, fw.x, 0)) * dx
                o.scale = (0.35 + 1.1 * k,) * 3
            STEAM_D.default_value = float(os.environ.get("STEAMD", "0.0")) * heat
    elif t < SC[3][0]:                                       # office at dusk: the key
        place(owner, OWNER_SPOT, face_to=GUEST_SPOT, z=0.0)
        place(dad, GUEST_SPOT, face_to=OWNER_SPOT, z=0.0)
        place(mia, MIA_SPOT, face_to=OWNER_SPOT + Vector((0, 0.3)), z=0.0)
        place(mom, Vector((OFF.x - 0.9, OFF.y + 1.05)), face_to=OWNER_SPOT, z=0.0)
        su = smooth((t - T_SLIDE) / 1.1)
        p_stand(owner, t, nod=0.1, arms=dict(RightArm=(ARMS_DOWN - 0.25 * (1 - abs(2 * su - 1)), 0.2, -1.3)))
        owner.set_face("smile")
        p_stand(dad, t)
        p_stand(mia, t, nod=-0.06)
        p_stand(mom, t)
        for c in (dad, mia, mom):
            c.set_face("content")
        KEY.location = Vector((lerp(OWNER_SPOT.x - 0.7, OWNER_SPOT.x - 1.55, su), OFF.y + 0.15, DESK_TOP + 0.005))
        KEY.rotation_euler = (0, 0, math.radians(70 + 25 * su))
    elif t < SC[5][0]:                                       # night by the pool
        for i, g in enumerate(GUESTS):
            sp = GUEST_SEAT[i]
            place(g, sp, rotz=0.0, z=sit_z(g, SEAT_TOP))
            turn = 0.0
            if g is man84 and t >= T_TURN:
                turn = math.pi * 0.92 * smooth((t - T_TURN) / 0.95)
            p_sit(g, t, look_y=turn, knee=0.0, lean=LEAN)
            g.set_face("creepy")
    elif SC[9][0] <= t < SC[10][0]:                         # the new photo: nobody in the room
        pass
    elif t < T_MAN:                                          # the polaroid wall (morning)
        place(mia, MIA_WALL, face_to=(MIA_WALL.x, WALL_Y), z=0.0)
        p_stand(mia, t, nod=-0.05)
        mia.set_face("worried")
    elif t < SC[6][0]:                                       # man84 still by the pool, morning
        for i, g in enumerate(GUESTS):
            place(g, GUEST_SEAT[i], rotz=0.0, z=sit_z(g, SEAT_TOP))
            p_sit(g, t, knee=0.0, lean=LEAN)
            g.set_face("creepy")
    elif t < SC[7][0]:                                       # check-out: dad holds out the key
        place(owner, OWNER_SPOT, face_to=GUEST_SPOT, z=0.0)
        place(dad, GUEST_SPOT + Vector((0.35, 0)), face_to=OWNER_SPOT, z=0.0)
        place(mia, MIA_SPOT, face_to=OWNER_SPOT, z=0.0)
        place(mom, Vector((OFF.x - 0.9, OFF.y + 1.05)), face_to=OWNER_SPOT, z=0.0)
        ou = smooth((t - SC[6][0] - 0.2) / 0.6)
        p_stand(dad, t, arms=dict(RightArm=(ARMS_DOWN - 0.15 * ou, 0.25 * ou, -1.45 * ou)))
        dad.set_face("content")
        p_stand(owner, t, nod=0.08, breathe=0.3)
        owner.set_face("smile" if t < T_OWNER2 + 0.9 else "creepy")
        p_stand(mia, t)
        mia.set_face("worried")
        p_stand(mom, t)
        mom.set_face("worried")
        KEY.location = hand(dad) + Vector((0, 0, -0.06))
        KEY.rotation_euler = (math.radians(80), 0, dad.root.rotation_euler.z)
    elif t < SC[8][0]:                                       # the bus stop
        place(mia, BUS_MIA, face_to=BUS, z=None)
        p_stand(mia, t, nod=-0.08)
        mia.set_face("worried")
    elif t < SC[9][0]:                                       # the empty stall
        place(dad, STALL + Vector((-0.9, -0.6)), face_to=STALL + Vector((-3, -6)))
        place(mom, STALL + Vector((0.6, -0.9)), face_to=STALL + Vector((-3, -6)))
        place(mia, STALL + Vector((-0.1, -1.7)), face_to=STALL + Vector((-3, -6)))
        for c in (dad, mom, mia):
            p_stand(c, t)
            c.set_face("shock")
    for pol in ("family",):
        if pol in POLS:
            o, pin = POLS[pol]
            vis = t >= SC[9][0]
            o.hide_render = pin.hide_render = not (vis and not o.hide_render)
    # ---- camera
    VL.update()
    pos, tgt, lens = camera(t)
    if not os.environ.get("CAM"):
        look(pos, tgt, lens)
    fade_in = clamp(t / 0.35)
    fade_out = 1.0 - clamp((t - (DUR - 0.7)) / 0.7)
    scene.view_settings.exposure = EXPO + ev + math.log2(max(fade_in * fade_out, 1e-3)) + (0.15 if pov else 0.0)


bpy.app.handlers.frame_change_pre.append(update)


# ================================================================== PHOTO mode: the polaroid pictures (rendered once)
if os.environ.get("PHOTO"):
    bpy.app.handlers.frame_change_pre.remove(update)
    r.use_overwrite = True
    r.resolution_x, r.resolution_y, r.resolution_percentage = 900, 900, 100
    for o in OFFICE:
        o.hide_render = True
    place_wagon(0, gone=True)
    which = os.environ["PHOTO"].split(",")
    for nm in PHOTOS:
        if which != ["all"] and nm not in which:
            continue
        for c in CAST:
            hide(c)
        KEY.location = (0, 0, -60)
        if nm == "family":
            set_look("night")
            dp = door_pos(7)
            group = [(dad, -0.62), (mia, 0.0), (mom, 0.62)]
        else:
            i = int(nm[5:])
            set_look("morning" if i % 2 == 0 else "night")
            dp = door_pos(1 + (i * 3) % 8)
            group = [(GUESTS[i], 0.0)]
        for pl_ in PORCH:
            pl_.data.energy = 30.0
        base = Vector((dp.x, dp.y - 1.05))
        camp = Vector((dp.x, dp.y - 3.6))
        for c, dx in group:
            place(c, base + Vector((dx, 0.12 * abs(dx))), face_to=camp + Vector((dx * 0.5, 0)), z=0.0)
            p_stand(c, 0.4, nod=0.04, arms=HOLD if (c is mia or nm != "family") else None)
            c.set_face("creepy")
        holder = mia if nm == "family" else group[0][0]
        VL.update()
        VL.update()
        a_ = holder.arm.matrix_world
        hm = (a_ @ holder.bones["LeftHand" if "LeftHand" in holder.bones else "LeftArm"].tail + a_ @ holder.bones["RightHand" if "RightHand" in holder.bones else "RightArm"].tail) / 2
        KEY.location = hm + Vector((0, -0.09, 0.02))
        KEY.rotation_euler = (math.radians(80), 0, 0)
        # camera flash
        bpy.ops.object.light_add(type="AREA", location=(camp.x + 0.15, camp.y, 1.45))
        fl = bpy.context.object
        fl.data.size = 0.25
        fl.data.energy = 260.0
        fl.rotation_euler = (math.radians(90), 0, 0)
        if nm == "family":
            look(Vector((camp.x, camp.y + 0.6, 1.3)), Vector((base.x, base.y, 1.12)), 30)
            scene.view_settings.exposure = 0.0
        else:
            hz = head_of(group[0][0]).z
            look(Vector((camp.x, camp.y + 0.55, hz - 0.05)), Vector((base.x, base.y, hz - 0.33)), 46)
            scene.view_settings.exposure = -0.7 if i % 2 == 0 else -0.2
        r.filepath = os.path.join(TEX, f"ph_{nm}.png")
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(fl, do_unlink=True)
    sys.exit(0)


# ================================================================== layout scouting
if os.environ.get("SCOUT"):
    r.resolution_percentage = pct
    r.use_overwrite = True
    for item in os.environ["SCOUT"].split(";;"):
        nm, p_, t_, ln, lk = (item.split("|") + ["morning"])[:5]
        set_look(lk)
        vac_light.data.energy = 60.0 if lk != "morning" else 0.0
        look([float(v) for v in p_.split(",")], [float(v) for v in t_.split(",")], float(ln))
        r.filepath = os.path.join(OUT, f"sc_{nm}.png")
        bpy.ops.render.render(write_still=True)
    sys.exit(0)


sit_on_terrain()
scene.frame_start, scene.frame_end = f0, f1
scene.frame_step = int(os.environ.get("STEP", "1"))
if os.environ.get("NO_RENDER") == "1":
    pass
elif os.environ.get("STILLS"):
    r.use_overwrite = True
    for f in [int(x) for x in os.environ["STILLS"].split(",")]:
        scene.frame_set(f)
        r.filepath = os.path.join(OUT, f"s_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
if os.environ.get("PROBE"):
    exec(open(os.environ["PROBE"]).read())
