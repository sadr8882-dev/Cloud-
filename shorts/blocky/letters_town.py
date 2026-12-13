"""Episode 4, Part 1: "In This Town, the Mail Brings Letters Nobody Has Written Yet".

Run:  TL=<timeline.json> OUT=<frames dir> FACES=<faces dir> TEX=<letter textures dir> blender -b -P letters_town.py -- <f0> <f1> [scale%]
      STILLS="f,f,f" renders only those frames.  CAM="x,y,z;tx,ty,tz;lens" overrides the camera (layout checks).
      PHOTO=1 renders the family portrait that hangs in the hallway (run once before the animation).
All motion is a function of time t (frame_change_pre handler), timed to the narration in timeline.json.
Ready assets (Sketchfab, credits in <ASSETS>/credits.json): Solo Town, a scanned old kitchen, a Victorian hallway,
an old wooden bridge, papers & envelopes, mailboxes, a photo frame, cap / hat / beanie / satchel, R15 block rig + hair pack.
Poly Haven (CC0): Alps HDRI, scanned grass / fabric textures.  Handwriting: Caveat and Homemade Apple fonts (OFL).
"""
import json, math, os, random, sys

import bpy
import bmesh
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


def LT(scene, k=0):
    return [l for l in LINES if l["scene"] == scene][k]["t"]


def LE(scene, k=0):
    l = [l for l in LINES if l["scene"] == scene][k]
    return l["t"] + l["d"]


def WORD_END(word, after=0.0):
    """End time of the first caption chunk at/after `after` that contains `word` (upper case)."""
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


random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
VL = bpy.context.view_layer


def asset_root(key, name, size, axis=2, loc=(0, 0, 0), rotz=0.0, drop=None):
    """Import an asset, bake it under one root (floor centre at origin), fit `size` along `axis`."""
    roots, new = L.import_asset(key)
    if drop:
        for o in list(new):
            if o.type == "MESH" and any(d in o.name for d in drop):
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


def tex_mat(name, path, rough=0.6, emission=0.0, alpha=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(path, check_existing=True)
    t.interpolation = "Cubic"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if emission:
        nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emission
    return m


def paper_plane(name, img, width, loc=(0, 0, 0), sheen=0.15, thick=0.0):
    """A sheet of paper with a handwritten texture (aspect from the image), slightly curled."""
    im = bpy.data.images.load(os.path.join(TEX, img), check_existing=True)
    w, h = im.size
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=12, y_subdivisions=16, size=1.0, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = (width, width * h / w, 1)
    bpy.ops.object.transform_apply(scale=True)
    for v in o.data.vertices:                      # gentle curl so it doesn't look like a flat card
        v.co.z += 0.012 * width * math.sin(v.co.x / width * math.pi + 1.4) + 0.006 * width * (v.co.y / (width * h / w)) ** 2
    for pg in o.data.polygons:                     # smooth: flat facets of the curl showed up as stripes
        pg.use_smooth = True
    m = tex_mat(name + "_m", os.path.join(TEX, img), rough=0.55)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Subsurface Weight"].default_value = 0.08                 # paper lets a little light through
    b.inputs["Subsurface Radius"].default_value = (1, 1, 1)
    b.inputs["Subsurface Scale"].default_value = 0.002
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Normal"], sep.inputs[0])
    back = nt.nodes.new("ShaderNodeMath")
    back.operation = "LESS_THAN"
    back.inputs[1].default_value = 0.0
    nt.links.new(sep.outputs["Z"], back.inputs[0])
    fac = nt.nodes.new("ShaderNodeMath")
    fac.operation = "MULTIPLY"
    fac.inputs[1].default_value = 0.85
    nt.links.new(back.outputs[0], fac.inputs[0])
    mx_ = nt.nodes.new("ShaderNodeMix")
    mx_.data_type = "RGBA"
    nt.links.new(fac.outputs[0], mx_.inputs["Factor"])
    tex_ = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
    nt.links.new(tex_.outputs["Color"], mx_.inputs[6])
    mx_.inputs[7].default_value = (0.71, 0.66, 0.55, 1)
    nt.links.new(mx_.outputs[2], b.inputs["Base Color"])
    o.data.materials.append(m)
    sol = o.modifiers.new("thick", "SOLIDIFY")
    sol.thickness = thick or 0.0006
    return o


def empty(name, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None)
    scene.collection.objects.link(o)
    o.location = loc
    return o


# ================================================================== the town (Solo Town, kept at its own coordinates)
TS = float(os.environ.get("TS", "0.62"))                  # town scale: its doors are oversized for our block people
_tr, town_new = L.import_asset("solo_town")
for o in list(town_new):
    if o.type == "MESH" and max(o.dimensions) > 500:     # the model's own sky sphere
        bpy.data.objects.remove(o, do_unlink=True)
        town_new.remove(o)
town = empty("town")
for o in _tr:
    if o.name in bpy.data.objects:
        o.parent = town
town.scale = (TS, TS, TS)
VL.update()
TOWN_MESH = [o for o in town.children_recursive if o.type == "MESH"]
_tmn, _tmx = L.world_bbox(TOWN_MESH)
print("TOWN box", _tmn, _tmx)


def T(x, y):
    """Town map coordinates (from the top-down survey) -> world."""
    return Vector((x * TS, y * TS))


_dg = None


def ground(x, y, skip=(), top=200.0):
    global _dg
    if _dg is None:
        _dg = bpy.context.evaluated_depsgraph_get()
    o = Vector((x, y, top))
    for _ in range(64):                       # a character's own hair, hat and body parts are skipped one by one
        h, l, n, i, ob, m = scene.ray_cast(_dg, o, Vector((0, 0, -1)))
        if not h:
            return 0.0
        if ob.name in skip or ob.get("noground"):
            o = l - Vector((0, 0, 0.01))
            continue
        return l.z
    return 0.0


# valley floor all around the town: scanned grass (tinted to the green of the Alps HDRI), fading into the mountains
GZ = 0.55 * TS
TOWN_C = (_tmn + _tmx) / 2


def meadow(nt, col_socket, coord_socket, gain_k=2.08):
    """Keep a grass scan's detail (luminance) but colour it with the meadow greens of the HDRI, in large soft patches."""
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(col_socket, bw.inputs[0])
    gain = nt.nodes.new("ShaderNodeMath")
    gain.operation = "MULTIPLY"
    gain.inputs[1].default_value = gain_k
    nt.links.new(bw.outputs[0], gain.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.012
    nz.inputs["Detail"].default_value = 3.0
    nt.links.new(coord_socket, nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.35, 0.65
    ramp.color_ramp.elements[0].color = (0.034, 0.078, 0.014, 1)
    ramp.color_ramp.elements[1].color = (0.062, 0.098, 0.020, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(ramp.outputs["Color"], mul.inputs[6])
    nt.links.new(gain.outputs[0], mul.inputs[7])
    return mul.outputs[2]


def grass_mat(name, scale, hsv=(0.53, 1.25, 0.8)):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale,) * 3
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ims = {}
    for fn in ("col", "nor", "rough"):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(PH, "grass_ground", fn + ".jpg"), check_existing=True)
        if fn != "col":
            t.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs[0], t.inputs[0])
        ims[fn] = t
    nt.links.new(meadow(nt, ims["col"].outputs[0], tc.outputs["Object"]), b.inputs["Base Color"])
    nt.links.new(ims["rough"].outputs[0], b.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(ims["nor"].outputs[0], nm.inputs["Color"])
    nt.links.new(nm.outputs[0], b.inputs["Normal"])
    return m


bpy.ops.mesh.primitive_plane_add(size=8000, location=(TOWN_C.x, TOWN_C.y, GZ - 0.02))
valley = bpy.context.object
valley.name = "valley"
valley.data.materials.append(grass_mat("valley", 0.3))
valley["noground"] = 1


# ================================================================== the river and the old bridge (east of the town)
RIV = Vector((0.0, -9000.0, 0.0))     # river crossing, outside the town
RIV_W = 14.0                                       # river width (x)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=160, y_subdivisions=160, size=120, location=(RIV.x, RIV.y, 0))
banks = bpy.context.object
banks.name = "banks"
for v in banks.data.vertices:
    wx, wy = v.co.x, v.co.y
    d = abs(wx) - RIV_W / 2
    h = 2.6 * smooth((d + 1.5) / 4.0) - 1.2                      # banks rise from the riverbed
    h += noise.noise(Vector((wx * 0.08, wy * 0.08, 1.3))) * 0.6 * smooth(d / 6.0)
    h += noise.noise(Vector((wx * 0.5, wy * 0.5, 2.1))) * 0.08
    v.co.z = h
banks.data.update()
bpy.ops.object.shade_smooth()
bm_ = bpy.data.materials.new("banks")
bm_.use_nodes = True
nt = bm_.node_tree
bb = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord")
mp = nt.nodes.new("ShaderNodeMapping")
mp.inputs["Scale"].default_value = (0.35, 0.35, 0.35)
nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
cols = []
for folder in ("grass_ground", "coast_sand_rocks_02"):
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(PH, folder, "col.jpg"), check_existing=True)
    nt.links.new(mp.outputs[0], t.inputs[0])
    if folder == "grass_ground":
        cols.append(meadow(nt, t.outputs[0], tc.outputs["Object"]))
        continue
    cols.append(t.outputs[0])
sep = nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(tc.outputs["Object"], sep.inputs[0])
mr = nt.nodes.new("ShaderNodeMapRange")
mr.inputs["From Min"].default_value = 0.2
mr.inputs["From Max"].default_value = 0.9
nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
mix = nt.nodes.new("ShaderNodeMixRGB")
nt.links.new(mr.outputs[0], mix.inputs["Fac"])
nt.links.new(cols[1], mix.inputs[1])
nt.links.new(cols[0], mix.inputs[2])
nt.links.new(mix.outputs[0], bb.inputs["Base Color"])
bb.inputs["Roughness"].default_value = 0.85
for fn in ("nor", "rough"):                       # same surface relief as the valley meadow, so the two read as one field
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(PH, "grass_ground", fn + ".jpg"), check_existing=True)
    t.image.colorspace_settings.name = "Non-Color"
    nt.links.new(mp.outputs[0], t.inputs[0])
    if fn == "nor":
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(t.outputs[0], nm.inputs["Color"])
        nt.links.new(nm.outputs[0], bb.inputs["Normal"])
    else:
        nt.links.new(t.outputs[0], bb.inputs["Roughness"])
banks.data.materials.append(bm_)

bpy.ops.mesh.primitive_plane_add(size=1, location=(RIV.x, RIV.y, -0.35))
water = bpy.context.object
water.name = "river"
water.scale = (RIV_W + 3, 120, 1)
bpy.ops.object.transform_apply(scale=True)
bpy.ops.object.modifier_add(type="SUBSURF")
water.modifiers[0].levels = water.modifiers[0].render_levels = 5
water.modifiers[0].subdivision_type = "SIMPLE"
wd = water.modifiers.new("ripple", "DISPLACE")
wtex = bpy.data.textures.new("ripple", "CLOUDS")
wtex.noise_scale = 1.6
wd.texture = wtex
wd.strength = 0.08
wd.texture_coords = "GLOBAL"
wm = bpy.data.materials.new("river")
wm.use_nodes = True
wb = wm.node_tree.nodes["Principled BSDF"]
wb.inputs["Base Color"].default_value = (0.05, 0.09, 0.08, 1)
wb.inputs["Roughness"].default_value = 0.04
wb.inputs["Transmission Weight"].default_value = 0.6
wb.inputs["IOR"].default_value = 1.33
water.data.materials.append(wm)
water["noground"] = 1
RIPPLE_EMPTY = empty("ripple_drift", (RIV.x, RIV.y, 0))
wd.texture_coords = "OBJECT"
wd.texture_coords_object = RIPPLE_EMPTY

# the bridge, split into a west half and an east half; the east half falls on Friday
br_root, br_new = asset_root("old_bridge", "bridge", RIV_W + 7.0, axis=1, loc=(RIV.x, RIV.y, 0.0), rotz=math.radians(90))
VL.update()
bmn, bmx = L.world_bbox(meshes_of(br_root))
print("BRIDGE box", bmn, bmx)
br_root.location.z += 1.25 - bmn.z            # deck ends rest on the bank tops
VL.update()
BR_MESH = meshes_of(br_root)
for o in BR_MESH:
    o["noground"] = 1
br_east = empty("bridge_east_pivot", (RIV.x + 0.2, RIV.y, 1.25))
_east = []
for o in list(BR_MESH):                         # split every mesh at x = RIV.x (world)
    mw = o.matrix_world.copy()
    o.parent = None
    o.matrix_world = mw
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    VL.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o2 = o.copy()
    o2.data = o.data.copy()
    scene.collection.objects.link(o2)
    for ob, keep_east in ((o, False), (o2, True)):
        bm2 = bmesh.new()
        bm2.from_mesh(ob.data)
        res = bmesh.ops.bisect_plane(bm2, geom=bm2.verts[:] + bm2.edges[:] + bm2.faces[:], plane_co=(RIV.x + 0.2, 0, 0),
                                     plane_no=(1, 0, 0), clear_inner=keep_east, clear_outer=not keep_east)
        bm2.to_mesh(ob.data)
        bm2.free()
    o2.parent = br_east
    o2.matrix_parent_inverse = br_east.matrix_world.inverted()
    _east.append(o2)
BR_WEST = BR_MESH
BR_EAST = _east

# scanned rocks along the river edges
rock_src, _ = asset_root("rocks_coast", "rock_src", 6.0, axis=0)
for o in [rock_src] + meshes_of(rock_src):
    o.hide_render = True
for k in range(26):
    side = -1 if k % 2 else 1
    y = RIV.y - 50 + k * 4.0 + random.uniform(-1, 1)
    for m_ in meshes_of(rock_src):
        c = m_.copy()
        scene.collection.objects.link(c)
        c.parent = None
        s = random.uniform(0.25, 0.55)
        c.matrix_world = Matrix.Translation((RIV.x + side * (RIV_W / 2 + random.uniform(-0.8, 0.6)), y, -0.9)) \
            @ Matrix.Rotation(random.uniform(0, 6.3), 4, "Z") @ Matrix.Diagonal((s, s, s, 1)) @ (rock_src.matrix_world.inverted() @ m_.matrix_world)
        c.hide_render = False
        c["noground"] = 1


# ================================================================== interiors (far away from the town)
KIT = Vector((-9000.0, 0.0, 0.0))
kit_root, kit_new = asset_root("serving_room", "kitchen", None, loc=KIT)
HALL = Vector((-9000.0, 80.0, 0.0))
hall_root, hall_new = asset_root("vic_hall", "hall", None, loc=HALL)
VL.update()
print("KITCHEN box", L.world_bbox(meshes_of(kit_root)))
print("HALL box", L.world_bbox(meshes_of(hall_root)))
_hmn, _hmx = L.world_bbox(meshes_of(hall_root))
HALL_C = (_hmn + _hmx) / 2
for o in list(meshes_of(hall_root)):
    if o.name.startswith("wall2_"):                 # south wall -> mirrored copy closes the open north side
        c = o.copy()
        scene.collection.objects.link(c)
        c.parent = None
        c.matrix_world = Matrix.Translation((0, 2 * HALL_C.y, 0)) @ Matrix.Diagonal((1, -1, 1, 1)) @ o.matrix_world
bpy.ops.mesh.primitive_plane_add(size=1, location=(HALL_C.x, HALL_C.y, _hmx.z - 0.01))
ceil = bpy.context.object
ceil.name = "hall_ceiling"
ceil.scale = (_hmx.x - _hmn.x, _hmx.y - _hmn.y, 1)
ceil.rotation_euler = (math.pi, 0, 0)
ceil.data.materials.append(L.pbr("plaster", (0.55, 0.52, 0.47), 0.9))
# dim rooms beyond the two archways: a dark shell around the whole hallway
bpy.ops.mesh.primitive_cube_add(size=1, location=(HALL_C.x, HALL_C.y, 1.6))
shell = bpy.context.object
shell.name = "hall_shell"
shell.scale = (7.0, 11.0, 3.3)
shell.data.materials.append(L.pbr("shell", (0.035, 0.03, 0.028), 0.9))
bpy.ops.object.transform_apply(scale=True)
for f_ in shell.data.polygons:
    f_.flip()
# warm wall lamp (the hallway model's sconce)
HALL_LAMP = Vector((_hmn.x + 0.25, 80.03 - 80.0 + HALL.y, 1.95))
bpy.ops.object.light_add(type="POINT", location=HALL_LAMP)
hall_lamp = bpy.context.object
hall_lamp.data.energy = float(os.environ.get("HLAMP", "60"))
hall_lamp.data.color = (1.0, 0.62, 0.32)
hall_lamp.data.shadow_soft_size = 0.12
for o in meshes_of(hall_root):
    print("HALLPART", o.name, [m.name for m in o.data.materials], tuple(round(v, 2) for v in L.world_bbox([o])[0]),
          tuple(round(v, 2) for v in L.world_bbox([o])[1]))


# ================================================================== world: Alps by day, rainy night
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
w_env = wn.nodes.new("ShaderNodeTexEnvironment")
w_env.image = bpy.data.images.load(os.path.join(PH, "alps_field_4k.hdr"))
wn.links.new(w_mp.outputs[0], w_env.inputs["Vector"])
w_day = wn.nodes.new("ShaderNodeBackground")
w_day.inputs["Strength"].default_value = float(os.environ.get("SKY", "0.9"))
wn.links.new(w_env.outputs[0], w_day.inputs["Color"])
w_night = wn.nodes.new("ShaderNodeBackground")
w_night.inputs["Color"].default_value = (0.010, 0.014, 0.024, 1)
w_night.inputs["Strength"].default_value = 1.0
w_mix = wn.nodes.new("ShaderNodeMixShader")
wn.links.new(w_day.outputs[0], w_mix.inputs[1])
wn.links.new(w_night.outputs[0], w_mix.inputs[2])
wn.links.new(w_mix.outputs[0], w_out.inputs["Surface"])
NIGHT = w_mix.inputs["Fac"]

# the sun of the HDRI (u = 0.598, elevation 41 deg), turned with the world rotation
_az = (0.598 - 0.5) * 2 * math.pi
_sd = Vector((-math.cos(_az), math.sin(_az), 0)) * math.cos(math.radians(41)) + Vector((0, 0, math.sin(math.radians(41))))
_sd = Matrix.Rotation(WROT, 3, "Z") @ _sd
bpy.ops.object.light_add(type="SUN")
sun = bpy.context.object
sun.data.energy = float(os.environ.get("SUN", "3.2"))
sun.data.angle = math.radians(1.2)
sun.data.color = (1.0, 0.95, 0.88)
sun.rotation_euler = (-_sd).to_track_quat("-Z", "Y").to_euler()
SUN_E = sun.data.energy


# ================================================================== town spots (world metres, measured on layout stills)
ST_Z = ground(93.0, 23.6)                                  # street level
PO_DOOR = Vector((float(os.environ.get("POX", "110.0")), float(os.environ.get("POY", "38.6"))))   # stone arcade = post office
HOME_DOOR = Vector((float(os.environ.get("HX", "71.8")), float(os.environ.get("HY", "38.24"))))    # red-brick house with the white door
print("STREET z", ST_Z)

# post office sign above the arcade
bpy.ops.mesh.primitive_plane_add(size=1, location=(PO_DOOR.x, PO_DOOR.y - 0.25, ST_Z + 4.1))
sign = bpy.context.object
sign.name = "po_sign"
sign.scale = (4.2, 4.2 * 400 / 2048, 1)
sign.rotation_euler = (math.radians(90), 0, 0)
sign.data.materials.append(tex_mat("po_sign", os.path.join(TEX, "sign_post.png"), rough=0.45))
sol_ = sign.modifiers.new("t", "SOLIDIFY")
sol_.thickness = 0.06


def prop(key, name, size, axis, loc, rotz=0.0):
    root, new = asset_root(key, name, size, axis=axis, rotz=rotz)
    root.location = loc
    VL.update()
    for o in meshes_of(root):
        o["noground"] = 1
    return root


po_box = prop("mailbox_old", "po_box", 1.25, 2, (PO_DOOR.x + 2.2, PO_DOOR.y - 1.3, ST_Z), math.radians(180))
home_box = prop("mailbox_home", "home_box", 1.25, 2, (HOME_DOOR.x + 2.6, HOME_DOOR.y - 3.55, ST_Z), math.radians(180))
satchel = prop("satchel", "satchel", 0.42, 0, (0, 0, -50))


# ================================================================== cast
ARMS_DOWN = 0.42


def lin(c):
    """Outfit colours are picked as display (sRGB) values; the shaders want linear albedo."""
    return tuple(v ** 2.2 for v in c)


def char(name, **kw):
    kw.setdefault("faces", FACES)
    for k in ("skin", "shirt", "pants", "sleeves"):
        if kw.get(k):
            kw[k] = lin(kw[k])
    if kw.get("hair_color") and not str(kw.get("hair", "")).startswith("pack:"):
        kw["hair_color"] = lin(kw["hair_color"])
    return L.Character(name, **kw)


def hat(c, key, width_k, z_k, y_k=0.0, rgb=None, rough=None):
    acc = c._fit_on_head(L.import_asset(key)[1], width_k, z_k, y_k)
    if rgb:
        for o in [acc] + list(acc.children_recursive):
            if o.type == "MESH":
                for sl in o.material_slots:
                    m2 = sl.material.copy()
                    sl.link = "OBJECT"
                    sl.material = m2
                    b_ = next(n for n in m2.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
                    lk = b_.inputs["Base Color"].links
                    hs = m2.node_tree.nodes.new("ShaderNodeMixRGB")
                    hs.blend_type = "MULTIPLY"
                    hs.inputs["Fac"].default_value = 1.0
                    hs.inputs["Color2"].default_value = (*lin(rgb), 1)
                    if lk:
                        m2.node_tree.links.new(lk[0].from_socket, hs.inputs["Color1"])
                    m2.node_tree.links.new(hs.outputs[0], b_.inputs["Base Color"])
                    if rough is not None:
                        for l_ in list(b_.inputs["Roughness"].links):
                            m2.node_tree.links.remove(l_)
                        b_.inputs["Roughness"].default_value = rough
    return acc


owen = char("owen", skin=(0.93, 0.72, 0.58), shirt=(0.86, 0.62, 0.2), pants=(0.32, 0.25, 0.2), hair="pack:blond",
            height=1.42, face="content", shirt_tex="knitted_fleece", pants_tex="ribbed_corduroy")
owen_pj = char("owen_pj", skin=(0.93, 0.72, 0.58), shirt=(0.62, 0.7, 0.86), pants=(0.62, 0.7, 0.86), hair="pack:blond",
               height=1.42, face="worried", shirt_tex="cotton_jersey", pants_tex="cotton_jersey")
mom = char("mom", skin=(0.86, 0.62, 0.48), shirt=(0.56, 0.64, 0.52), pants=(0.36, 0.3, 0.27), hair="pack:bacon_girl",
           hair_color=(0.55, 0.3, 0.22), height=1.72, face="smile", shirt_tex="knitted_fleece", pants_tex="caban")
dad = char("dad", skin=(0.8, 0.56, 0.42), shirt=(0.3, 0.27, 0.25), pants=(0.2, 0.2, 0.23), hair="pack:brown",
           height=1.92, face="smile", shirt_tex="caban", pants_tex="caban")
dad_hat = hat(dad, "fedora", 1.55, 0.72, rgb=(0.2, 0.18, 0.17))
mailman = char("mailman", skin=(0.74, 0.52, 0.4), shirt=(0.16, 0.24, 0.42), pants=(0.16, 0.21, 0.36), hair="pack:brown",
               hair_color=(0.5, 0.2, 1.4), height=1.86, face="content", shirt_tex="caban", pants_tex="caban")
hat(mailman, "flat_cap", 1.2, 0.74, -0.05, rgb=(0.55, 0.65, 0.95), rough=0.45)
pratt = char("pratt", skin=(0.9, 0.72, 0.62), shirt=(0.55, 0.32, 0.5), pants=(0.32, 0.28, 0.32), hair="pack:bacon_girl",
             hair_color=(0.5, 0.0, 1.25), height=1.58, face="worried", shirt_tex="knitted_fleece", pants_tex="caban")

VILL_SPECS = [   # the morning queue (all new faces for this town)
    dict(skin=(0.82, 0.6, 0.46), shirt=(0.62, 0.2, 0.18), pants=(0.25, 0.25, 0.3), hair="pack:brown", hair_color=(0.5, 0.5, 0.35), shirt_tex="caban", height=1.84),
    dict(skin=(0.6, 0.42, 0.3), shirt=(0.9, 0.82, 0.64), pants=(0.3, 0.3, 0.36), hair="pack:blond_long", hair_color=(0.5, 0.8, 0.75), shirt_tex="knitted_fleece", height=1.7),
    dict(skin=(0.95, 0.78, 0.66), shirt=(0.3, 0.48, 0.42), pants=(0.38, 0.34, 0.28), hair="pack:blue", hair_color=(0.55, 0.15, 0.6), shirt_tex="jersey_melange", height=1.78),
    dict(skin=(0.72, 0.5, 0.36), shirt=(0.58, 0.52, 0.68), pants=(0.22, 0.22, 0.22), hair="pack:hood", hair_color=(0.6, 0.6, 0.6), shirt_tex="knitted_fleece", height=1.66),
    dict(skin=(0.88, 0.66, 0.52), shirt=(0.78, 0.62, 0.3), pants=(0.25, 0.3, 0.4), hair="pack:bacon", hair_color=(0.5, 0.7, 0.45), shirt_tex="ribbed_corduroy", height=1.88),
    dict(skin=(0.5, 0.34, 0.24), shirt=(0.44, 0.44, 0.48), pants=(0.55, 0.47, 0.37), hair="pack:blond_long", hair_color=(0.46, 0.9, 0.12), shirt_tex="caban", height=1.68),
    dict(skin=(0.9, 0.7, 0.56), shirt=(0.25, 0.37, 0.6), pants=(0.3, 0.26, 0.22), hair="pack:brown", hair_color=(0.5, 0.9, 0.5), shirt_tex="cotton_jersey", height=1.5),
]
VILLAGERS = [char(f"vil{i}", face="content", **sp) for i, sp in enumerate(VILL_SPECS)]
reader = VILLAGERS[4]                                      # the man reading his letter in shot 1

CAST = [owen, owen_pj, mom, dad, mailman, pratt] + VILLAGERS
# Owen's night close-ups (letter in his hands): random-walk SSS through the rig's overlapping
# hand shells draws dark triangle lines on the skin. No SSS on the pyjama Owen only.
for _m in bpy.data.materials:
    if _m.name.startswith("owen_pj") and _m.use_nodes:
        for _n in _m.node_tree.nodes:
            if _n.type == "BSDF_PRINCIPLED":
                _n.inputs["Subsurface Weight"].default_value = 0.0
for _c in CAST:                                            # floor rays must never land on a character's head
    for _o in [_c.root] + list(_c.root.children_recursive):
        _o["noground"] = 1


def place(c, xy, face_to=None, rotz=None, z=None, top=200.0):
    zz = ground(xy[0], xy[1], top=top) if z is None else z
    c.root.location = (xy[0], xy[1], zz)
    if face_to is not None:
        d = Vector(face_to).xy - Vector(xy).xy
        c.root.rotation_euler = (0, 0, math.atan2(d.x, -d.y))      # rig faces -Y
    elif rotz is not None:
        c.root.rotation_euler = (0, 0, rotz)


def hide(c):
    c.root.location = (0, 0, -80)


def p_stand(c, t=0.0, look_y=0.0, nod=0.0, breathe=1.0, arms=None):
    kw = dict(LeftArm=(ARMS_DOWN, 0, 0.05), RightArm=(ARMS_DOWN, 0, -0.05),
              Head=(nod + 0.02 * math.sin(t * 1.1) * breathe, look_y + 0.03 * math.sin(t * 0.7) * breathe, 0),
              Spine=(0.015 * math.sin(t * 1.6) * breathe, 0, 0))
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


HOLD = dict(LeftArm=(ARMS_DOWN - 0.25, -0.5, 1.15), RightArm=(ARMS_DOWN - 0.25, 0.5, -1.15))     # both hands up at the chest


def hands_mid(c):
    VL.update()
    a = c.arm.matrix_world
    pts = [a @ c.bones[k].tail for k in ("LeftHand", "RightHand") if k in c.bones]
    if len(pts) < 2:
        pts = [a @ c.bones[k].tail for k in ("LeftArm", "RightArm")]
    return (pts[0] + pts[1]) / 2


# ================================================================== letters and envelopes
letter_vil = paper_plane("letter_vil", "letter_vil.png", 0.21, thick=0.002)
letter_pratt = paper_plane("letter_pratt", "letter_pratt.png", 0.21, thick=0.002)
letter_owen = paper_plane("letter_owen", "letter_owen.png", 0.21, thick=0.002)
env_owen = paper_plane("env_owen", "envelope_owen.png", 0.23, thick=0.003)
env_floor = paper_plane("env_floor", "envelope_owen.png", 0.23, thick=0.003)
for _p in (letter_owen, env_owen, env_floor):   # night close-ups: random-walk SSS drew the grid's triangles on the paper
    _p.active_material.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.0
QUEUE_LETTERS = [paper_plane(f"qenv{i}", "envelope_vil.png", 0.2, thick=0.003) for i in range(4)]
PAPERS = [letter_vil, letter_pratt, letter_owen, env_owen, env_floor] + QUEUE_LETTERS
for o in PAPERS:
    o["noground"] = 1
    o.location = (0, 0, -70)


def hold_paper(o, c, tilt=0.95, up=0.06, fwd=0.03, wob=0.0, t=0.0):
    """Put a sheet between the character's hands, facing their eyes."""
    m = hands_mid(c)
    yaw = c.root.rotation_euler.z
    f = Vector((math.sin(yaw), -math.cos(yaw), 0))          # character's forward
    o.location = m + Vector((0, 0, up)) + f * fwd
    o.rotation_euler = (tilt + wob * math.sin(t * 9.0), 0, yaw + math.pi)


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
cam.data.clip_end = 5000
cam.data.sensor_width = 36


def look(pos, tgt, lens=None, roll=0.0):
    cam.location = Vector(pos)
    d = Vector(tgt) - Vector(pos)
    q = d.to_track_quat("-Z", "Y")
    cam.rotation_euler = (q @ Matrix.Rotation(roll, 4, "Z").to_quaternion() if roll else q).to_euler()
    if lens:
        cam.data.lens = lens


if os.environ.get("CAM"):
    p_, t_, ln = os.environ["CAM"].split(";")
    look([float(v) for v in p_.split(",")], [float(v) for v in t_.split(",")], float(ln))


# compositor: valley haze with distance (day), soft bloom on lamps and windows
scene.use_nodes = True
cnt = scene.node_tree
for n_ in list(cnt.nodes):
    cnt.nodes.remove(n_)
VL.use_pass_mist = True
world.mist_settings.start = 80
world.mist_settings.depth = 2500
world.mist_settings.falloff = "QUADRATIC"
VL.use_pass_environment = True
rl = cnt.nodes.new("CompositorNodeRLayers")
comp = cnt.nodes.new("CompositorNodeComposite")
# haze only on geometry: the Env pass is black wherever a surface hides the sky
env_bw = cnt.nodes.new("CompositorNodeRGBToBW")
cnt.links.new(rl.outputs["Env"], env_bw.inputs[0])
is_geo = cnt.nodes.new("CompositorNodeMath")
is_geo.operation = "LESS_THAN"
is_geo.inputs[1].default_value = 1e-4
cnt.links.new(env_bw.outputs[0], is_geo.inputs[0])
mist_geo = cnt.nodes.new("CompositorNodeMath")
mist_geo.operation = "MULTIPLY"
cnt.links.new(rl.outputs["Mist"], mist_geo.inputs[0])
cnt.links.new(is_geo.outputs[0], mist_geo.inputs[1])
hk = cnt.nodes.new("CompositorNodeMath")
hk.operation = "MULTIPLY"
cnt.links.new(mist_geo.outputs[0], hk.inputs[0])
HAZE_K = hk.inputs[1]
HAZE_K.default_value = float(os.environ.get("HAZE", "0.75"))
haze = cnt.nodes.new("CompositorNodeMixRGB")
cnt.links.new(hk.outputs[0], haze.inputs["Fac"])
cnt.links.new(rl.outputs["Image"], haze.inputs[1])
HAZE_C = haze.inputs[2]
HAZE_C.default_value = (0.55, 0.64, 0.75, 1)
gl = cnt.nodes.new("CompositorNodeGlare")
gl.glare_type = "BLOOM" if "BLOOM" in [i.identifier for i in gl.bl_rna.properties["glare_type"].enum_items] else "FOG_GLOW"
gl.quality = "HIGH"
gl.mix = -0.75
gl.threshold = 1.0
gl.size = 8
cnt.links.new(haze.outputs[0], gl.inputs["Image"])
cnt.links.new(gl.outputs["Image"], comp.inputs["Image"])


# peephole vignette (round, soft edge), switched on by PEEP
ell = cnt.nodes.new("CompositorNodeEllipseMask")
ell.width = 0.98
ell.height = 0.98 * 1080 / 1920
blur = cnt.nodes.new("CompositorNodeBlur")
blur.filter_type = "FAST_GAUSS"
blur.size_x = blur.size_y = 40
cnt.links.new(ell.outputs[0], blur.inputs["Image"])
vig = cnt.nodes.new("CompositorNodeMixRGB")
vig.blend_type = "MULTIPLY"
vig.inputs["Fac"].default_value = 1.0
cnt.links.new(gl.outputs["Image"], vig.inputs[1])
cnt.links.new(blur.outputs[0], vig.inputs[2])
pmix = cnt.nodes.new("CompositorNodeMixRGB")
PEEP = pmix.inputs["Fac"]
PEEP.default_value = 0.0
cnt.links.new(gl.outputs["Image"], pmix.inputs[1])
cnt.links.new(vig.outputs[0], pmix.inputs[2])
cnt.links.new(pmix.outputs[0], comp.inputs["Image"])


# ================================================================== set pieces for the night
# hallway door on a hinge (opens inwards at the very end)
hall_door = next(o for o in meshes_of(hall_root) if o.name.startswith("door_"))
_dmn, _dmx = L.world_bbox([hall_door])
DOOR_X = _dmx.x
DOOR_Y0, DOOR_Y1 = _dmn.y, _dmx.y
door_pivot = empty("door_pivot", (DOOR_X, DOOR_Y0, 0))
VL.update()
_mw = hall_door.matrix_world.copy()
hall_door.parent = door_pivot
hall_door.matrix_parent_inverse.identity()
hall_door.matrix_basis = door_pivot.matrix_world.inverted() @ _mw
VL.update()
print("HALL DOOR after hinge", L.world_bbox([hall_door]))
print("HALL DOOR x", DOOR_X, "y", DOOR_Y0, DOOR_Y1)

# the asset's wall is solid behind its door: cut a real doorway so the door can open onto the dark
bpy.ops.mesh.primitive_cube_add(size=1, location=(DOOR_X, (DOOR_Y0 + DOOR_Y1) / 2, 1.27))
_cut = bpy.context.object
_cut.scale = (0.5, DOOR_Y1 - DOOR_Y0 - 0.02, 2.54)
VL.update()
for o in meshes_of(hall_root):
    if o is hall_door or o.name.startswith("doorframe") or o.name.startswith("floor"):
        continue
    mn_, mx_ = L.world_bbox([o])
    if mx_.x > DOOR_X - 0.2 and mn_.y < DOOR_Y1 and mx_.y > DOOR_Y0:
        bo = o.modifiers.new("doorway", "BOOLEAN")
        bo.operation = "DIFFERENCE"
        bo.solver = "EXACT"
        bo.object = _cut
        print("DOORWAY cut", o.name)
_cut.hide_render = True
_cut.hide_viewport = True

# cold street light leaking under the door, two shadows of feet on it during the knocking
bpy.ops.mesh.primitive_plane_add(size=1, location=(DOOR_X - 0.062, (DOOR_Y0 + DOOR_Y1) / 2, 0.004))   # thin glowing line on the floor at the door's foot
gap = bpy.context.object
gap.name = "door_gap"
gap.scale = (0.004, DOOR_Y1 - DOOR_Y0 - 0.06, 1)
gm = L.pbr("gap_light", (0, 0, 0), 1.0)
gb = gm.node_tree.nodes["Principled BSDF"]
gb.inputs["Emission Color"].default_value = (0.55, 0.68, 1.0, 1)
gb.inputs["Emission Strength"].default_value = 2.0
gap.data.materials.append(gm)
gap.scale = (0.016, DOOR_Y1 - DOOR_Y0 - 0.06, 1)
bpy.ops.object.light_add(type="AREA", location=(DOOR_X - 0.054, (DOOR_Y0 + DOOR_Y1) / 2, 0.012))
gap_light = bpy.context.object
gap_light.data.shape = "RECTANGLE"
gap_light.data.size, gap_light.data.size_y = 0.02, DOOR_Y1 - DOOR_Y0
gap_light.data.energy = 1.5
gap_light.data.color = (0.55, 0.68, 1.0)
gap_light.rotation_euler = (0, math.radians(90), 0)       # shine into the hall (-X)
FEET = []
for k, dy in enumerate((-0.17, 0.17)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(DOOR_X - 0.062, (DOOR_Y0 + DOOR_Y1) / 2 + dy, 0.012))
    ft = bpy.context.object                       # two dark breaks in the line of light: someone is standing outside
    ft.scale = (0.02, 0.13, 0.02)
    ft.data.materials.append(L.pbr("feet", (0, 0, 0), 1.0))
    FEET.append(ft)
# behind the door: cold night light that spills in when it opens
bpy.ops.object.light_add(type="AREA", location=(DOOR_X + 2.2, (DOOR_Y0 + DOOR_Y1) / 2, 1.6))
outside_light = bpy.context.object
outside_light.data.size = 1.2
outside_light.data.energy = 0.0
outside_light.data.color = (0.5, 0.62, 1.0)
outside_light.rotation_euler = (0, math.radians(-90), 0)

# family photo in a frame on the west wall
frame = prop("photo_frame", "frame", 0.62, 2, (0, 0, 0))
frame.location = (HALL.x - 1.5 + 0.03, 79.0 - 80.0 + HALL.y, 1.25)
frame.rotation_euler = (0, 0, math.radians(0))
VL.update()
_photo = os.path.join(TEX, "photo_family.png")
if os.path.exists(_photo):
    pm_ = tex_mat("photo", _photo, rough=0.25)
    pm_.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 0.6     # glass over the print
    inner = next(o for o in meshes_of(frame) if "#350" in o.name)
    print("PHOTO into", inner.name, [m.name for m in inner.data.materials])
    inner.data.materials.clear()
    inner.data.materials.append(pm_)

# rain (night porch): thin streaks recycled through a box around the door
RAIN = []
rain_m = L.pbr("rain", (0.8, 0.85, 0.95), 0.05)
rain_m.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.9
rain_m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.6, 0.7, 0.85, 1)
rain_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.02
bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.0016, depth=0.32)
rain_src = bpy.context.object
rain_src.data.materials.append(rain_m)
rain_src.location = (0, 0, -90)
rr = random.Random(9)
for k in range(int(os.environ.get("RAINN", "500"))):
    o = rain_src.copy()
    scene.collection.objects.link(o)
    o["noground"] = 1
    RAIN.append((o, rr.uniform(-5, 5), rr.uniform(-7.5, -0.9), rr.random()))

# porch lights at Owen's house (night)
PORCH_Z = ground(HOME_DOOR.x, HOME_DOOR.y - 0.6, top=ST_Z + 2.2)      # the doorstep (the canopy above is not the floor)
print("PORCH z", PORCH_Z, "street", ST_Z)
bpy.ops.object.light_add(type="POINT", location=(HOME_DOOR.x, HOME_DOOR.y - 0.75, PORCH_Z + 2.45))
porch = bpy.context.object
porch.data.energy = 0.0
porch.data.color = (1.0, 0.66, 0.36)
porch.data.shadow_soft_size = 0.1
bpy.ops.object.light_add(type="POINT", location=(70.0, 30.6, ST_Z + 3.45))     # the street lamp's lantern
street_l = bpy.context.object
street_l.data.energy = 0.0
street_l.data.color = (1.0, 0.6, 0.3)
street_l.data.shadow_soft_size = 0.15

# kitchen: morning light through the window
bpy.ops.object.light_add(type="AREA", location=(KIT.x, KIT.y + 3.6, 2.2))
kit_win = bpy.context.object
kit_win.data.size = 1.4
kit_win.data.energy = float(os.environ.get("KWIN", "350"))
kit_win.data.color = (1.0, 0.93, 0.82)
kit_win.rotation_euler = (math.radians(-80), 0, 0)
bpy.ops.object.light_add(type="AREA", location=(KIT.x, KIT.y - 2.6, 2.6))
kit_fill = bpy.context.object
kit_fill.data.size = 2.0
kit_fill.data.energy = 60
kit_fill.data.color = (0.85, 0.9, 1.0)
kit_fill.rotation_euler = (math.radians(60), 0, math.radians(180))

# splash drops when the bridge hits the river
SPLASH = []
drop_m = L.pbr("drop", (0.85, 0.9, 0.95), 0.02)
drop_m.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 1.0
for k in range(90):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1)
    d_ = bpy.context.object
    d_.data.materials.append(drop_m)
    d_["noground"] = 1
    a = random.uniform(0, 6.283)
    SPLASH.append((d_, Vector((math.cos(a) * random.uniform(0.5, 3.0), math.sin(a) * random.uniform(0.3, 2.0), random.uniform(3.0, 7.5))),
                   random.uniform(0.03, 0.09), Vector((random.uniform(1.0, 6.5), random.uniform(-3, 3)))))
    d_.location = (0, 0, -90)


# ================================================================== timing (all from the narration)
T_OPEN = LT(1) - 0.1                          # letter unfolds in the reader's hands
T_FALL = WORD_END("FELL", LT(2, 1)) - 0.35   # "...the bridge FELL into the river"
T_HIT = T_FALL + 1.05
K_END = WORD_END("KNOCKS.", LT(10))
KNOCKS = [K_END + 0.12, K_END + 0.62, K_END + 0.92]
T_SLIDE = LT(6) + 1.9                          # envelope slides in on "...slid under Owen's door"
T_DOOR = SC[12][0] + 0.15                     # the latch gives as the last line starts
print("TIMES open", round(T_OPEN, 2), "fall", round(T_FALL, 2), "knocks", [round(k, 2) for k in KNOCKS], "slide", round(T_SLIDE, 2))
json.dump({"knocks": KNOCKS, "fall": T_FALL, "hit": T_HIT, "slide": T_SLIDE, "door": T_DOOR, "under_door": LT(6)},
          open(os.path.join(os.path.dirname(os.environ["TL"]), "events.json"), "w"))

# ================================================================== spots
PX, PY = PO_DOOR
QUEUE = [Vector((PX - 1.4 - 1.05 * k, PY - 1.6 + 0.12 * math.sin(k * 1.7))) for k in range(7)]
HX_, HY_ = HOME_DOOR
OWEN_DAY = Vector((HX_ + 1.6, HY_ - 4.5))
READER = Vector((95.0, 29.8))
PRATT = Vector((RIV.x - RIV_W / 2 - 2.6, RIV.y - 5.0))
_kdg = bpy.context.evaluated_depsgraph_get()
KIT_Z = scene.ray_cast(_kdg, Vector((KIT.x, KIT.y, 1.5)), Vector((0, 0, -1)))[1].z
K_OWEN = Vector((KIT.x + 0.1, KIT.y + 0.9))
K_MOM = Vector((KIT.x - 0.55, KIT.y + 1.45))
H_OWEN = Vector((DOOR_X - 1.35, (DOOR_Y0 + DOOR_Y1) / 2 - 0.25))
DAD_PORCH = Vector((HX_, HY_ - 1.25))
DOOR_MID = Vector((DOOR_X, (DOOR_Y0 + DOOR_Y1) / 2))


def head_of(c):
    mn, mx = c._head_box()
    return (mn + mx) / 2


# ================================================================== camera per shot
def pov(c, paper, ahead=0.3, up=0.02):
    """From the character's eyes down onto the sheet in his hands (head kept out of frame)."""
    h = head_of(c)
    yaw = c.root.rotation_euler.z
    f = Vector((math.sin(yaw), -math.cos(yaw), 0))
    return h + f * ahead + Vector((0, 0, up)), paper.matrix_world.translation


def over_shoulder(c, paper, back=0.65, up=0.36, side=0.5):
    h = head_of(c)
    yaw = c.root.rotation_euler.z
    f = Vector((math.sin(yaw), -math.cos(yaw), 0))
    rgt = Vector((-f.y, f.x, 0))
    pc = paper.matrix_world.translation
    return h - f * back + Vector((0, 0, up)) + rgt * side, pc


def camera(t):
    """-> pos, target, lens, peephole(0..1)"""
    if t < SC[1][0]:                                         # 0: over the mountain town, down onto the main street
        u = smooth(t / SC[1][0])
        return vlerp((52, 14, 13), (58, 24, 6.5), u), vlerp((86, 40, 3.0), (72, 36.5, 1.6), u), 30, 0
    if t < LT(1, 1):                                         # 1: over the reader's shoulder onto the letter
        u = smooth((t - SC[1][0]) / (LT(1, 1) - SC[1][0]))
        p_, tg = pov(reader, letter_vil, ahead=lerp(0.32, 0.4, u))
        return p_, tg, 32, 0
    if t < SC[2][0]:                                         # 1b: his face: "...never wrong"
        h = head_of(reader)
        u = smooth((t - LT(1, 1)) / (SC[2][0] - LT(1, 1)))
        return h + vlerp((0.5, -2.2, -0.15), (0.4, -1.8, -0.12), u), h + Vector((0, 0, -0.2)), 45, 0
    if t < LT(2, 1):                                         # 2: Mrs Pratt on the bank, the old bridge behind her
        u = smooth((t - SC[2][0]) / (LT(2, 1) - SC[2][0]))
        h = Vector((PRATT.x, PRATT.y, ground(PRATT.x, PRATT.y)))
        tg = (h + Vector((0, 0, 1.2))).lerp(Vector((RIV.x, RIV.y, 1.9)), 0.42)
        return h + vlerp((-2.6, -3.6, 1.7), (-2.0, -2.9, 1.6), u), tg, 28, 0
    if t < SC[3][0]:                                         # 2b: Friday - the bridge falls into the river
        u = smooth((t - LT(2, 1)) / (SC[3][0] - LT(2, 1)))
        return vlerp((RIV.x - 6, RIV.y - 24, 1.6), (RIV.x - 5, RIV.y - 22, 1.4), u), Vector((RIV.x + 1.0, RIV.y, 1.2)), 35, 0
    if t < SC[4][0]:                                         # 3: the queue at the post office
        u = smooth((t - SC[3][0]) / (SC[4][0] - SC[3][0]))
        return vlerp((PX - 9.5, PY - 6.5, ST_Z + 2.2), (PX - 6.0, PY - 6.0, ST_Z + 1.9), u), \
            vlerp((PX - 3.0, PY - 1.0, ST_Z + 1.6), (PX - 0.5, PY - 0.5, ST_Z + 1.8), u), 28, 0
    if t < SC[5][0]:                                         # 4: Owen by his empty mailbox
        u = smooth((t - SC[4][0]) / (SC[5][0] - SC[4][0]))
        h = head_of(owen)
        return h + vlerp((-1.1, -2.55, 0.25), (-0.6, -1.95, 0.12), u), h + Vector((0.2, 0, -0.38)), lerp(26, 30, u), 0
    if t < SC[6][0]:                                         # 5: kitchen, mom and Owen
        u = smooth((t - SC[5][0]) / (SC[6][0] - SC[5][0]))
        d_ = (K_OWEN - K_MOM).normalized()                   # over Owen's shoulder onto Mom's face
        pp = Vector((d_.y, -d_.x))
        m = (K_OWEN + K_MOM) / 2
        return Vector((m.x + 0.9, m.y - 2.6, KIT_Z + 1.45)).lerp(Vector((m.x + 0.7, m.y - 2.15, KIT_Z + 1.4)), u), \
            Vector((m.x - 0.1, m.y, KIT_Z + 1.25)), 32, 0
    if t < SC[7][0]:                                         # 6: night, the envelope slides under the door
        u = smooth((t - SC[6][0]) / (SC[7][0] - SC[6][0]))
        return Vector((DOOR_X - 1.6, DOOR_MID.y - 0.35, 0.22)).lerp(Vector((DOOR_X - 1.15, DOOR_MID.y - 0.25, 0.16)), u), \
            Vector((DOOR_X, DOOR_MID.y, 0.05)), 32, 0
    if t < SC[8][0]:                                         # 7: Owen holds it - his name, his handwriting
        u = smooth((t - SC[7][0]) / (SC[8][0] - SC[7][0]))
        p_, tg = pov(owen_pj, env_owen, ahead=lerp(0.3, 0.36, u))
        return p_, tg, 30, 0
    if t < SC[9][0]:                                         # 8: the letter
        u = smooth((t - SC[8][0]) / (SC[9][0] - SC[8][0]))
        p_, tg = pov(owen_pj, letter_owen, ahead=lerp(0.3, 0.36, u))
        return p_, tg + Vector((0, 0, 0.02)), lerp(25, 28, u), 0
    if t < SC[10][0]:                                        # 9: the family photo, push in on Dad
        fc = frame.matrix_world.translation + Vector((0, 0, 0.31))
        u = smooth((t - SC[9][0]) / (SC[10][0] - SC[9][0]))
        return fc + vlerp((1.6, 0.05, 0.05), (0.75, 0.0, 0.05), u), fc + vlerp((0, 0, 0), (0, 0.06, 0.05), u), 40, 0
    if t < SC[11][0]:                                        # 10: the door, three knocks
        u = smooth((t - SC[10][0]) / (SC[11][0] - SC[10][0]))
        return Vector((DOOR_X - 2.75, DOOR_MID.y - 1.35, 1.3)).lerp(Vector((DOOR_X - 2.45, DOOR_MID.y - 1.15, 1.22)), u), \
            Vector((DOOR_X - 0.1, DOOR_MID.y + 0.05, 0.95)), 26, 0
    if t < SC[12][0]:                                        # 11: through the peephole - Dad in the rain
        u = smooth((t - SC[11][0]) / (SC[12][0] - SC[11][0]))
        p = Vector((HX_, HY_ - 0.5, PORCH_Z + 1.6))
        return p, p + Vector((0, -2.0, -0.12)), 0, 1
    u = smooth((t - SC[12][0]) / (DUR - SC[12][0]))         # 12: Owen backs away, the door opens a crack
    return Vector((DOOR_X - 2.9, DOOR_MID.y - 1.45, 1.25)).lerp(Vector((DOOR_X - 2.7, DOOR_MID.y - 1.35, 1.2)), u), \
        Vector((DOOR_X - 0.2, DOOR_MID.y + 0.05, 1.0)), 24, 0


# peephole: fisheye camera + round vignette in the compositor
def set_peep(on):
    if on:
        cam.data.type = "PANO"
        cam.data.panorama_type = "FISHEYE_EQUISOLID"
        cam.data.fisheye_lens = 7.0
        cam.data.fisheye_fov = math.radians(175)
    else:
        cam.data.type = "PERSP"
    PEEP.default_value = 0.0          # the fisheye itself draws the round peephole


# ================================================================== per-frame update
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(55), 0, math.radians(200)))
moon = bpy.context.object
moon.data.color = (0.62, 0.72, 1.0)
moon.data.energy = 0.0
moon.data.angle = math.radians(1.0)
bpy.ops.object.light_add(type="AREA", location=(DOOR_X - 0.054, DOOR_MID.y, 0.014))
under_l = bpy.context.object
under_l.data.shape = "RECTANGLE"
under_l.data.size, under_l.data.size_y = 0.04, DOOR_Y1 - DOOR_Y0 - 0.12
under_l.data.color = (0.55, 0.68, 1.0)
under_l.data.spread = math.radians(120)
under_l.rotation_euler = (0, math.radians(90), 0)          # area lights shine down local -Z: +90 about Y points it into the hall
under_l.data.energy = 0.0
bpy.ops.object.light_add(type="AREA", location=(HALL.x, HALL.y, 2.85))
hall_fill = bpy.context.object
hall_fill.data.size = 3.0
hall_fill.data.color = (0.55, 0.65, 1.0)
hall_fill.data.energy = 0.0


bpy.ops.object.light_add(type="AREA", location=(frame.location.x + 0.9, frame.location.y - 0.4, frame.location.z + 0.9))
frame_l = bpy.context.object
frame_l.data.size = 0.6
frame_l.data.color = (1.0, 0.78, 0.55)
frame_l.data.energy = 0.0
frame_l.rotation_euler = (Vector((frame.location.x, frame.location.y, frame.location.z + 0.3)) - frame_l.location).to_track_quat("-Z", "Y").to_euler()


def day_night(t):
    night = t >= SC[6][0] or (SC[5][0] <= t < SC[6][0] and False)
    NIGHT.default_value = 1.0 if night else 0.0
    sun.data.energy = 0.0 if night else SUN_E
    HAZE_K.default_value = 0.0 if night else float(os.environ.get("HAZE", "0.75"))
    porch.data.energy = 140.0 if night else 0.0
    moon.data.energy = float(os.environ.get("MOON", "0.35")) if night else 0.0
    hall_fill.data.energy = float(os.environ.get("HFILL", "40")) if night else 0.0
    under_l.data.energy = float(os.environ.get("UNDER", "1.2")) if night else 0.0
    street_l.data.energy = 400.0 if night else 0.0
    hall_lamp.data.energy = float(os.environ.get("HLAMP", "120")) if night else 0.0
    frame_l.data.energy = 9.0 if SC[9][0] - 0.1 <= t < SC[10][0] else 0.0
    return night


def update(scn, *_):
    t = (scn.frame_current + scn.frame_subframe) / FPS
    night = day_night(t)
    for c in CAST:
        hide(c)
    for o in PAPERS:
        o.location = (0, 0, -70)
    satchel.location = (0, 0, -50)

    # ---- day in town: mailman on his round, the post-office queue, the reader
    if t < SC[2][0]:
        k = clamp(t / SC[1][0])
        mp_ = Vector((66.0, 35.6)).lerp(Vector((73.0, 35.6)), k)
        place(mailman, mp_, rotz=math.radians(90), top=ST_Z + 1.2)
        p_walk(mailman, t * 6.2, amp=0.45)
        for i, v in enumerate(VILLAGERS[:3]):
            xy = Vector((72 + 6 * i, 31.5 - 1.5 * i)) + Vector((1.1, 0)) * t * (1 if i % 2 else -1)
            place(v, xy, rotz=math.radians(-90 if i % 2 else 90), top=ST_Z + 1.2)
            p_walk(v, t * 6.0 + i, amp=0.4)
        place(reader, READER, rotz=0.0)
        if t >= SC[1][0] - 0.2:
            u = smooth((t - T_OPEN) / 0.7)
            p_stand(reader, t, nod=-0.38 * u + 0.05 if t < LT(1, 1) else lerp(-0.3, 0.08, smooth((t - LT(1, 1)) / 0.6)),
                    arms=HOLD)
            hold_paper(letter_vil, reader, tilt=lerp(1.4, 1.0, u), up=0.15, fwd=0.06, wob=0.004, t=t)
            reader.set_face("worried" if t < LT(1, 1) else "content")
        else:
            p_stand(reader, t)
    elif t < SC[3][0]:                                       # river
        place(pratt, PRATT, face_to=(RIV.x + 2.0, RIV.y + 1.0))
        if t < T_FALL + 0.4:
            p_stand(pratt, t, nod=-0.2, arms=HOLD)
            hold_paper(letter_pratt, pratt, tilt=1.15, up=0.02, fwd=0.05, wob=0.006, t=t)
            pratt.set_face("worried")
        else:
            u = smooth((t - T_FALL - 0.4) / 0.35)
            p_stand(pratt, t, nod=lerp(-0.2, 0.12, u), arms=dict(LeftArm=(ARMS_DOWN, 0, 1.4 * u), RightArm=(ARMS_DOWN, 0, -1.4 * u)))
            pratt.set_face("shock")
    elif t < SC[4][0]:                                       # the queue
        place(mailman, (PX + 0.25, PY - 0.75), face_to=(PX - 2, PY - 1.8), top=ST_Z + 1.2)
        p_stand(mailman, t, arms=dict(RightArm=(ARMS_DOWN, 0, -1.0 - 0.3 * math.sin(t * 2.5))))
        mailman.set_face("content")
        for i, v in enumerate(VILLAGERS):
            q = QUEUE[i]
            step = 0.5 * smooth((t - SC[3][0] - 0.8 - 0.25 * i) / 0.8)          # the line shuffles forward
            xy = q + Vector((step, 0))
            place(v, xy, face_to=(PX + 1.0, PY - 1.2), top=ST_Z + 1.2)
            if 0.02 < step / 0.5 < 0.98:
                p_walk(v, t * 7 + i, amp=0.3)
            else:
                p_stand(v, t + i * 0.9, look_y=0.1 * math.sin(i))
            v.set_face("content" if i % 3 else "smile")
        e0 = QUEUE_LETTERS[0]
        hold_paper(e0, VILLAGERS[0], tilt=1.2, up=0.02, fwd=0.05)
        p_stand(VILLAGERS[0], t, nod=-0.3, arms=HOLD)
    elif t < SC[5][0]:                                       # Owen alone by the empty mailbox
        place(owen, OWEN_DAY, face_to=(OWEN_DAY.x - 0.6, OWEN_DAY.y - 4.0), z=min(ground(*OWEN_DAY), ST_Z + 0.2))
        lu = smooth((t - SC[4][0] - 2.2) / 0.8)
        p_stand(owen, t, nod=-0.18, look_y=lerp(-0.55, -0.15, lu), arms=dict(RightArm=(ARMS_DOWN - 0.3 * lu, 0, -0.9 * lu)))
        owen.set_face("sad")
        for i, v in enumerate(VILLAGERS[1:3]):                      # neighbours walk past behind him, reading theirs
            x0 = HX_ - 6.5 - 4.0 * i
            xy = Vector((x0 + 1.15 * (t - SC[4][0]), HY_ - 3.35))
            place(v, xy, rotz=math.radians(90), top=ST_Z + 1.2)
            p_walk(v, t * 5.5 + i, amp=0.35, nod=-0.25, arms=HOLD)
            hold_paper(QUEUE_LETTERS[1 + i], v, tilt=1.25, up=0.02, fwd=0.05)
            v.set_face("smile")
    elif t < SC[6][0]:                                       # kitchen
        place(owen, K_OWEN, face_to=K_MOM, z=KIT_Z)
        place(mom, K_MOM, face_to=K_OWEN, z=KIT_Z)
        ru = smooth((t - SC[5][0] - 0.3) / 0.6)
        p_stand(owen, t, nod=-0.25 + 0.15 * ru)
        owen.set_face("sad" if t < SC[5][0] + 1.6 else "content")
        p_stand(mom, t, nod=0.12, arms=dict(RightArm=(ARMS_DOWN - 0.6 * ru, 0, -1.15 * ru - 0.12 * ru * math.sin(t * 7))))
        mom.set_face("smile")
    else:                                                    # night
        if t < SC[11][0] or t >= SC[12][0]:
            place(owen_pj, H_OWEN, face_to=DOOR_MID, z=0.0)
        if SC[6][0] <= t < SC[7][0]:
            hide(owen_pj)
            u = smooth((t - T_SLIDE) / 0.9)
            env_floor.location = (DOOR_X + 0.15 - 0.5 * u, DOOR_MID.y - 0.05, 0.004)
            env_floor.rotation_euler = (0, 0, math.radians(90) + 0.15 * u)
        elif t < SC[9][0]:
            hold = env_owen if t < SC[8][0] else letter_owen
            p_stand(owen_pj, t, nod=-0.42, arms=HOLD)
            hold_paper(hold, owen_pj, tilt=1.0, up=0.085 if t < SC[8][0] else 0.19, fwd=0.05, wob=0.01 if t >= SC[8][0] else 0.004, t=t)
            owen_pj.set_face("worried" if t < LT(8, 1) else "scared")
        elif t < SC[10][0]:
            p_stand(owen_pj, t, look_y=-0.6)
            owen_pj.set_face("sad")
        elif t < SC[11][0]:
            p_stand(owen_pj, t, nod=0.04, breathe=2.0)
            owen_pj.set_face("scared")
        elif t >= SC[12][0]:
            u = smooth((t - SC[12][0]) / 2.0)
            p_walk(owen_pj, t * 5.0, amp=0.25 * (1 - u * 0.5))
            owen_pj.root.location.x -= 0.4 * u           # backs away, off the camera's line (never into the lens)
            owen_pj.root.location.y += 0.3 * u
            owen_pj.set_face("scared")
        if t >= T_DOOR - 0.2:
            place(dad, (DOOR_X + 0.75, DOOR_MID.y + 0.15), face_to=(DOOR_X - 2, DOOR_MID.y), z=0.0)
            p_stand(dad, t, nod=0.3, breathe=0.2)
            dad.set_face("blank")
        # dad on the porch (only seen through the peephole)
        if SC[11][0] <= t < SC[12][0]:
            place(dad, DAD_PORCH, face_to=(HX_, HY_ + 2), z=PORCH_Z)
            p_stand(dad, t, nod=0.34, breathe=0.3, arms=dict(RightArm=(ARMS_DOWN, 0, -0.25)))
            dad.set_face("blank")
        # knocks rattle the door; feet shadows under it
        kick = sum(math.exp(-((t - k) / 0.05) ** 2) for k in KNOCKS)
        door_pivot.rotation_euler = (0, 0, 0.004 * kick)
        for ft in FEET:
            ft.hide_render = not (KNOCKS[0] - 0.8 < t < SC[12][0] + 0.5)
        # the latch gives
        du = smooth((t - T_DOOR) / 1.5)
        door_pivot.rotation_euler.z += -math.radians(16) * du
        outside_light.data.energy = 120.0 * du
        gap.hide_render = gap_light.hide_render = not night

    # family photo mode never runs here
    # ---- rain: falls past the porch (only matters in the peephole shot)
    if SC[11][0] - 0.1 <= t < SC[12][0]:
        for o, dx, dy, ph in RAIN:
            z = 6.0 - ((t * 9.0 + ph * 6.0) % 6.0)
            o.location = (HX_ + dx, HY_ - 0.6 + dy, PORCH_Z + z - 0.5)
            o.rotation_euler = (0.08, 0.05, 0)
    else:
        for o, *_r in RAIN:
            o.location = (0, 0, -90)

    # ---- bridge
    fu = clamp((t - T_FALL) / (T_HIT - T_FALL))
    br_east.rotation_euler = (0, math.radians(38) * fu * fu, 0)
    br_east.location = (RIV.x + 0.2, RIV.y, 1.25 - 1.6 * fu * fu)
    for d_, v0, sz, off in SPLASH:
        st = t - T_HIT
        if 0 < st < 1.6 and SC[2][0] < t < SC[3][0]:
            p = Vector((RIV.x + off.x, RIV.y + off.y, -0.3)) + Vector((v0.x * st, v0.y * st, v0.z * st - 4.9 * st * st))
            d_.location = p
            d_.scale = (sz, sz, sz * 1.6)
            d_.hide_render = p.z < -0.35
        else:
            d_.location = (0, 0, -90)
    RIPPLE_EMPTY.location = (RIV.x + 0.3 * t, RIV.y + 1.1 * t, 0)

    # ---- camera
    VL.update()
    pos, tgt, lens, peep = camera(t)
    set_peep(peep > 0.5 and not os.environ.get("NOPEEP"))
    if not os.environ.get("CAM"):
        if peep > 0.5:
            look(pos, tgt)
        else:
            sh = Vector((0, 0, 0))
            if T_HIT - 0.05 < t < T_HIT + 0.7 and t >= LT(2, 1):
                sh = Vector((noise.noise(Vector((t * 9, 0, 0))), noise.noise(Vector((0, t * 9, 1))), 0)) * 0.12 * (1 - (t - T_HIT) / 0.7)
            for k in KNOCKS:
                if 0 < t - k < 0.25 and SC[10][0] <= t < SC[11][0]:
                    sh += Vector((0, 0, 0.012 * (1 - (t - k) / 0.25)))
            look(pos + sh, tgt, lens)
    scene.view_settings.exposure = EXPO + math.log2(max(1.0 - clamp((t - (DUR - 0.6)) / 0.6), 1e-3))
    scene.view_settings.exposure += float(os.environ.get("NEXP", "1.0")) if night and not (SC[11][0] <= t < SC[12][0]) else 0.0


bpy.app.handlers.frame_change_pre.append(update)



# ================================================================== the family photo (rendered once into a texture)
if os.environ.get("PHOTO"):
    bpy.app.handlers.frame_change_pre.remove(update)
    NIGHT.default_value = 0.0
    sun.data.energy = SUN_E
    for c in CAST:
        hide(c)
    base = Vector((RIV.x - RIV_W / 2 - 14.0, RIV.y - 28.0))
    cam_at = Vector((base.x, base.y + 5.2))
    place(dad, base + Vector((-0.55, 0)), face_to=cam_at + Vector((-0.4, 0)))
    place(mom, base + Vector((0.55, 0)), face_to=cam_at + Vector((0.4, 0)))
    place(owen, base + Vector((0.0, 0.35)), face_to=cam_at)
    owen.root.scale = owen.root.scale * 0.72          # three years younger
    for c in (dad, mom, owen):
        p_stand(c, 0.3, nod=0.05, arms=dict(RightArm=(ARMS_DOWN - 0.25, 0, -0.75)) if c is dad else None)
        c.set_face("laugh" if c is owen else "smile")
    g = ground(base.x, base.y)
    look(Vector((cam_at.x, cam_at.y, g + 1.35)), Vector((base.x, base.y, g + 1.15)), 42)
    r.resolution_x, r.resolution_y = int(os.environ.get("PW", "1000")), int(os.environ.get("PH", "1300"))
    r.resolution_percentage = 100
    r.use_overwrite = True
    HAZE_K.default_value = 0.2
    r.filepath = os.path.join(TEX, "photo_family_raw.png")
    bpy.ops.render.render(write_still=True)
    sys.exit(0)

# ================================================================== layout scouting (temporary)
if os.environ.get("SCOUT"):
    r.resolution_percentage = pct
    r.use_overwrite = True
    for item in os.environ["SCOUT"].split(";;"):
        nm, p_, t_, ln, night = (item.split("|") + ["0"])[:5]
        NIGHT.default_value = float(night)
        sun.data.energy = 0.0 if float(night) > 0.5 else SUN_E
        look([float(v) for v in p_.split(",")], [float(v) for v in t_.split(",")], float(ln))
        r.filepath = os.path.join(OUT, f"sc_{nm}.png")
        bpy.ops.render.render(write_still=True)
    sys.exit(0)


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

if os.environ.get("PROBE"):                  # layout probes (exec a helper script inside the built scene)
    exec(open(os.environ["PROBE"]).read())
