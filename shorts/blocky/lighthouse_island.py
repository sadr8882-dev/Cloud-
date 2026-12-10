"""Episode 3, Part 1: "On This Island, the Lighthouse Counts Everyone".

Run:  TL=<timeline.json> OUT=<frames dir> FACES=<faces dir> blender -b -P lighthouse_island.py -- <f0> <f1> [scale%]
      STILLS="f,f,f" renders only those frames.  CAM="x,y,z;tx,ty,tz;lens" overrides the camera (layout checks).
All motion is a function of time t (frame_change_pre handler), timed to the narration in timeline.json.
Ready assets (Sketchfab, credits in <ASSETS>/credits.json): lighthouse on a rock, four village houses,
scanned coastal rocks, bronze bell, rowing boat, rain hat, R15 block rig + block hair pack.
Poly Haven (CC0): night HDRI, scanned grass / cliff rock / coastal sand textures.
"""
import json, math, os, random, sys

import bpy
import bmesh
from mathutils import Vector, Matrix, Euler, noise

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assets_lib as L

TL = json.load(open(os.environ["TL"]))
OUT = os.environ.get("OUT", "/tmp/frames")
FACES = L.face_paths(os.environ["FACES"])
FPS = 30
SC = [(s["st"], s["en"]) for s in TL["scenes"]]
LINES = TL["lines"]
PH = os.path.join(L.ASSETS, "polyhaven")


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


random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
VL = bpy.context.view_layer


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    scene.collection.objects.link(o)
    o.parent = parent
    o.location = loc
    return o


def asset_root(key, name, size, axis=2, loc=(0, 0, 0), rotz=0.0, keep=None, drop=None):
    """Import an asset, optionally drop parts by name, bake it under one root (floor centre at origin), fit size."""
    roots, new = L.import_asset(key)
    if drop:
        for o in list(new):
            if o.type == "MESH" and any(d in o.name for d in drop):
                bpy.data.objects.remove(o, do_unlink=True)
                new.remove(o)
    root, _ = L.bake_into_root(new, name)
    root.location = (0, 0, 0)
    VL.update()
    k = L.fit(root, size, axis)
    root.scale = (k, k, k)
    root.rotation_euler = (0, 0, rotz)
    root.location = loc
    VL.update()
    return root, new


def meshes_of(root):
    return [o for o in root.children_recursive if o.type == "MESH"]


def tex_nodes(nt, folder, scale, coord="Object", box=True):
    """Scanned PBR set (col/nor/rough) on box-projected coordinates -> (color, normal, rough) sockets."""
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale,) * 3
    nt.links.new(tc.outputs[coord], mp.inputs["Vector"])
    out = []
    for fn, nc in (("col.jpg", False), ("nor.jpg", True), ("rough.jpg", True)):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(PH, folder, fn), check_existing=True)
        if nc:
            t.image.colorspace_settings.name = "Non-Color"
        if box:
            t.projection = "BOX"
            t.projection_blend = 0.3
        nt.links.new(mp.outputs[0], t.inputs[0])
        out.append(t)
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(out[1].outputs[0], nm.inputs["Color"])
    return out[0].outputs[0], nm.outputs[0], out[2].outputs[0], nm


# ------------------------------------------------------------------ layout (metres; sea level z = 0; north = +Y)
PLATEAU = 13.0
LH_XY = Vector((0.0, 62.0))          # lighthouse hill
HOME_XY = Vector((0.0, -44.0))       # Finn's house, last house before the southern cliffs
HARBOUR_XY = Vector((80.0, -2.0))    # the drowned old harbour, east of the island


def island_d(x, y):
    n = noise.noise(Vector((x * 0.035, y * 0.035, 0.7))) * 0.07 + noise.noise(Vector((x * 0.11, y * 0.11, 3.1))) * 0.025
    # rugged coves and headlands, calmer near Finn's house so the cliff stays where the story needs it
    calm = 1.0 - 0.8 * math.exp(-((x - HOME_XY.x) ** 2 + (y - HOME_XY.y) ** 2) / 500.0)
    n += (noise.noise(Vector((x * 0.022, y * 0.022, 6.3))) * 0.06 + noise.noise(Vector((x * 0.07, y * 0.07, 8.8))) * 0.03) * calm
    return math.sqrt((x / 62.0) ** 2 + ((y - 15.0) / 75.0) ** 2) + n


def sstep(a, b, x):
    u = clamp((x - a) / (b - a))
    return u * u * (3 - 2 * u)


def height(x, y):
    d = island_d(x, y)
    soft = 0.07 + 0.06 * (0.5 + 0.5 * noise.noise(Vector((x * 0.03, y * 0.03, 4.4))))
    land = 1.0 - sstep(0.80, 0.80 + soft, d)            # cliffs, steeper in places, gentler in others
    h = PLATEAU * land
    hill = 12.0 * math.exp(-((x - LH_XY.x) ** 2 + (y - LH_XY.y) ** 2) / (2 * 15.0 ** 2))
    h += hill * land
    h += noise.noise(Vector((x * 0.05, y * 0.05, 9.0))) * 0.9 * land * (1 - 0.8 * math.exp(-((x) ** 2 + (y + 5) ** 2) / 900))
    pad = (1 - sstep(9.0, 17.0, math.hypot(x - LH_XY.x, y - LH_XY.y))) * land   # flat top for the lighthouse
    h = h * (1 - pad) + (PLATEAU + 11.5) * pad
    h -= 13.0 * sstep(0.88, 1.45, d)                     # sea floor slopes away
    h += noise.noise(Vector((x * 0.2, y * 0.2, 5.0))) * 0.6 * (1 - land)   # rough rocky shelf
    return h


def make_terrain():
    size, n = 320.0, 360
    bm = bmesh.new()
    step = size / n
    vs = []
    for j in range(n + 1):
        row = []
        for i in range(n + 1):
            x = -size / 2 + i * step
            y = -size / 2 + 15 + j * step
            row.append(bm.verts.new((x, y, height(x, y))))
        vs.append(row)
    for j in range(n):
        for i in range(n):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    me = bpy.data.meshes.new("terrain")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new("terrain", me)
    scene.collection.objects.link(o)

    m = bpy.data.materials.new("terrain")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    gc, gn, gr, _ = tex_nodes(nt, "leafy_grass", 0.35)
    rc, rn, rr, rnm = tex_nodes(nt, "rock_face_03", 0.12)
    rnm.inputs["Strength"].default_value = 1.6
    sc_, sn, sr, _ = tex_nodes(nt, "coast_sand_rocks_02", 0.25)
    tint = nt.nodes.new("ShaderNodeMixRGB")                # scanned grass is yellowish: push it to a cold green
    tint.blend_type = "MULTIPLY"
    tint.inputs["Fac"].default_value = 1.0
    tint.inputs["Color2"].default_value = (0.42, 0.7, 0.36, 1)
    nt.links.new(gc, tint.inputs["Color1"])
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sepn = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sepn.inputs[0])
    seppos = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], seppos.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.6
    nz.inputs["Detail"].default_value = 5
    tcn = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tcn.outputs["Object"], nz.inputs["Vector"])
    # steep -> rock
    slope = nt.nodes.new("ShaderNodeMapRange")
    slope.inputs["From Min"].default_value = 0.93
    slope.inputs["From Max"].default_value = 0.78
    nt.links.new(sepn.outputs["Z"], slope.inputs["Value"])
    slope_n = nt.nodes.new("ShaderNodeMath")
    slope_n.operation = "ADD"
    nt.links.new(slope.outputs[0], slope_n.inputs[0])
    nzc = nt.nodes.new("ShaderNodeMath")
    nzc.operation = "MULTIPLY_ADD"
    nzc.inputs[1].default_value = 0.6
    nzc.inputs[2].default_value = -0.3
    nt.links.new(nz.outputs["Fac"], nzc.inputs[0])
    nt.links.new(nzc.outputs[0], slope_n.inputs[1])
    slope_c = nt.nodes.new("ShaderNodeClamp")
    nt.links.new(slope_n.outputs[0], slope_c.inputs[0])
    # low -> wet coastal sand/rocks
    low = nt.nodes.new("ShaderNodeMapRange")
    low.inputs["From Min"].default_value = 2.6
    low.inputs["From Max"].default_value = 0.6
    nt.links.new(seppos.outputs["Z"], low.inputs["Value"])

    def mix(a, b2, fac):
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        nt.links.new(fac, mx.inputs[0])
        nt.links.new(a, mx.inputs[6])
        nt.links.new(b2, mx.inputs[7])
        return mx.outputs[2]

    def mixv(a, b2, fac):
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "VECTOR"
        nt.links.new(fac, mx.inputs[0])
        nt.links.new(a, mx.inputs[4])
        nt.links.new(b2, mx.inputs[5])
        return mx.outputs[1]

    def mixf(a, b2, fac):
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "FLOAT"
        nt.links.new(fac, mx.inputs[0])
        nt.links.new(a, mx.inputs[2])
        nt.links.new(b2, mx.inputs[3])
        return mx.outputs[0]

    c1 = mix(tint.outputs[0], rc, slope_c.outputs[0])
    c2 = mix(c1, sc_, low.outputs[0])
    n1 = mixv(gn, rn, slope_c.outputs[0])
    n2 = mixv(n1, sn, low.outputs[0])
    r1 = mixf(gr, rr, slope_c.outputs[0])
    r2 = mixf(r1, sr, low.outputs[0])
    wet = nt.nodes.new("ShaderNodeMath")                  # wet rocks near the water are darker and shinier
    wet.operation = "MULTIPLY"
    wet.inputs[1].default_value = 0.45
    nt.links.new(r2, wet.inputs[0])
    rfin = mixf(r2, wet.outputs[0], low.outputs[0])
    nt.links.new(c2, b.inputs["Base Color"])
    nt.links.new(n2, b.inputs["Normal"])
    nt.links.new(rfin, b.inputs["Roughness"])
    o.data.materials.append(m)
    return o


TERRAIN = make_terrain()
VL.update()


def ground(x, y):
    """Terrain height only (the sea, houses etc. are ignored)."""
    inv = TERRAIN.matrix_world.inverted()
    hit, loc, *_ = TERRAIN.ray_cast(inv @ Vector((x, y, 200)), (inv.to_3x3() @ Vector((0, 0, -1))).normalized())
    return (TERRAIN.matrix_world @ loc).z if hit else height(x, y)


# ------------------------------------------------------------------ sea: ocean modifier surface + murky water volume
def make_sea():
    bpy.ops.mesh.primitive_plane_add(size=2)
    sea = bpy.context.object
    sea.name = "sea"
    oc = sea.modifiers.new("ocean", "OCEAN")
    oc.geometry_mode = "GENERATE"
    oc.size = 1.0
    oc.spatial_size = 160
    oc.resolution = int(os.environ.get("OCEAN_RES", "14"))
    oc.repeat_x = oc.repeat_y = 4
    oc.wave_scale = 0.9
    oc.choppiness = 1.1
    oc.wind_velocity = 9.0
    oc.wave_alignment = 0.3
    oc.wave_direction = 0.6
    oc.random_seed = 3
    sea.location = (-320, -305, 0)
    m = bpy.data.materials.new("sea")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.01, 0.04, 0.06, 1)
    b.inputs["Roughness"].default_value = 0.06
    b.inputs["IOR"].default_value = 1.333
    b.inputs["Transmission Weight"].default_value = 1.0
    bump = nt.nodes.new("ShaderNodeBump")                 # small ripples on top of the swell
    bump.inputs["Strength"].default_value = 0.12
    rn = nt.nodes.new("ShaderNodeTexNoise")
    rn.inputs["Scale"].default_value = 2.5
    rn.inputs["Detail"].default_value = 6
    nt.links.new(rn.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    sea.data.materials.append(m)
    for p in sea.data.polygons:
        p.use_smooth = True
    bpy.ops.mesh.primitive_plane_add(size=40000, location=(0, 0, -0.45))   # calm far sea out to the horizon
    far = bpy.context.object
    far.name = "far_sea"
    far.data.materials.append(m)

    bpy.ops.mesh.primitive_cube_add(size=1)
    vol = bpy.context.object
    vol.name = "sea_volume"
    vol.scale = (630, 630, 40)
    vol.location = (0, 15, -21.0)
    vm = bpy.data.materials.new("sea_vol")
    vm.use_nodes = True
    vt = vm.node_tree
    for n_ in list(vt.nodes):
        if n_.type == "BSDF_PRINCIPLED":
            vt.nodes.remove(n_)
    out = vt.nodes["Material Output"]
    va = vt.nodes.new("ShaderNodeVolumePrincipled")
    va.inputs["Color"].default_value = (0.05, 0.35, 0.4, 1)
    va.inputs["Density"].default_value = 0.05
    va.inputs["Absorption Color"].default_value = (0.02, 0.25, 0.3, 1)
    vt.links.new(va.outputs[0], out.inputs["Volume"])
    vol.data.materials.append(vm)
    vol.visible_shadow = False
    return sea, oc, vol, va


SEA, OCEAN, SEA_VOL, SEA_VOL_SH = make_sea()

# ------------------------------------------------------------------ lighthouse on its hill
lh_ground = ground(LH_XY.x, LH_XY.y)
lighthouse, lh_new = asset_root("lighthouse", "lighthouse", 30.0, axis=2,
                                drop=("clouds", "bird", "Ocean", "Shells"))
# the model is ~1600 units: tower 239 -> 933 (=694 u) should be 24 m tall
lighthouse.scale = (24.0 / 694.0,) * 3
VL.update()
_lm = [o for o in lh_new if o.type == "MESH" and "Rock" in o.name]
_rock_top = 232.6                                    # grass level in model units
_rk = lighthouse.scale.x
lighthouse.location = (LH_XY.x, LH_XY.y, lh_ground - (_rock_top - (-557.8)) * _rk - 0.5)
lighthouse.rotation_euler = (0, 0, math.radians(200))
VL.update()


# lantern centre (model units: glass cylinder centre ~ (0, 0, 729)), in world space
_glass = next(o for o in lh_new if "topLightGlass" in o.name and "058" in o.name)
_gmn, _gmx = L.world_bbox([_glass])
LANTERN = (_gmn + _gmx) / 2
for o in lh_new:                                      # glowing lantern glass
    if o.type == "MESH" and "topLightGlass" in o.name:
        gm = bpy.data.materials.new("lantern_glow")
        gm.use_nodes = True
        bb = gm.node_tree.nodes["Principled BSDF"]
        bb.inputs["Base Color"].default_value = (1, 0.9, 0.7, 1)
        bb.inputs["Emission Color"].default_value = (1.0, 0.86, 0.62, 1)
        bb.inputs["Emission Strength"].default_value = 40.0
        o.data.materials.clear()
        o.data.materials.append(gm)
        o.visible_shadow = False

# rotating beam: a long soft cone (emission over transparency) + a real spot light that lights what it touches
BEAM_LEN, BEAM_R = 190.0, 11.0
bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=BEAM_R, radius2=0.6, depth=BEAM_LEN, end_fill_type="NOTHING")
beam = bpy.context.object
beam.name = "beam"
beam.data.transform(Matrix.Translation((0, 0, BEAM_LEN / 2)) @ Matrix.Rotation(math.pi, 4, "X"))   # apex at origin -> +Z
beam.data.transform(Matrix.Rotation(-math.pi / 2, 4, "X"))      # now along +Y
for p in beam.data.polygons:
    p.use_smooth = True
bm_ = bpy.data.materials.new("beam")
bm_.use_nodes = True
bt = bm_.node_tree
for n_ in list(bt.nodes):
    if n_.type == "BSDF_PRINCIPLED":
        bt.nodes.remove(n_)
bo = bt.nodes["Material Output"]
tr = bt.nodes.new("ShaderNodeBsdfTransparent")
em = bt.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (1.0, 0.88, 0.66, 1)
add = bt.nodes.new("ShaderNodeAddShader")
lw = bt.nodes.new("ShaderNodeLayerWeight")           # soft edges: bright where we look through the cone's core
lw.inputs["Blend"].default_value = 0.5
inv = bt.nodes.new("ShaderNodeMath")                 # Facing is 0 where the surface faces us (core) -> 1 - Facing
inv.operation = "SUBTRACT"
inv.inputs[0].default_value = 1.0
bt.links.new(lw.outputs["Facing"], inv.inputs[1])
pw = bt.nodes.new("ShaderNodeMath")
pw.operation = "POWER"
pw.inputs[1].default_value = 3.0
bt.links.new(inv.outputs[0], pw.inputs[0])
tcb = bt.nodes.new("ShaderNodeTexCoord")
sepb = bt.nodes.new("ShaderNodeSeparateXYZ")
bt.links.new(tcb.outputs["Object"], sepb.inputs[0])
fall = bt.nodes.new("ShaderNodeMapRange")            # fades out along the beam
fall.inputs["From Min"].default_value = 0.0
fall.inputs["From Max"].default_value = BEAM_LEN
fall.inputs["To Min"].default_value = 1.0
fall.inputs["To Max"].default_value = 0.0
bt.links.new(sepb.outputs["Y"], fall.inputs["Value"])
fall2 = bt.nodes.new("ShaderNodeMath")
fall2.operation = "POWER"
fall2.inputs[1].default_value = 1.6
bt.links.new(fall.outputs[0], fall2.inputs[0])
mul = bt.nodes.new("ShaderNodeMath")
mul.operation = "MULTIPLY"
bt.links.new(pw.outputs[0], mul.inputs[0])
bt.links.new(fall2.outputs[0], mul.inputs[1])
k_ = bt.nodes.new("ShaderNodeMath")
k_.operation = "MULTIPLY"
k_.inputs[1].default_value = float(os.environ.get("BEAM_K", "0.35"))
bt.links.new(mul.outputs[0], k_.inputs[0])
BEAM_K = k_.inputs[1]
bt.links.new(k_.outputs[0], em.inputs["Strength"])
bt.links.new(tr.outputs[0], add.inputs[0])
bt.links.new(em.outputs[0], add.inputs[1])
bt.links.new(add.outputs[0], bo.inputs["Surface"])
beam.data.materials.append(bm_)
beam.visible_shadow = False
beam.visible_diffuse = False
beam.visible_glossy = False
beam.visible_transmission = False

bpy.ops.object.light_add(type="SPOT")
spot = bpy.context.object
spot.name = "beam_light"
spot.data.spot_size = math.radians(7.5)
spot.data.spot_blend = 0.5
spot.data.energy = float(os.environ.get("SPOT_W", "4000000"))
spot.data.color = (1.0, 0.86, 0.64)
spot.data.shadow_soft_size = 0.4
BEAM_TILT = math.radians(float(os.environ.get("BEAM_TILT", "8.5")))   # dips towards the village


def set_beam(ang):
    """ang: heading of the beam in the XY plane, radians from +Y (0 = north, pi = south over the village)."""
    rot = Euler((-BEAM_TILT, 0, ang), "ZXY")
    beam.location = LANTERN
    beam.rotation_euler = rot
    spot.location = LANTERN
    d = rot.to_matrix() @ Vector((0, 1, 0))
    spot.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def heading_to(p):
    d = Vector(p).xy - LANTERN.xy
    return math.atan2(-d.x, d.y)


set_beam(math.pi)

# bell hanging off the gallery on the village side
bell, bell_new = asset_root("bell", "bell", 2.1, axis=2)
_bmn, _bmx = L.world_bbox(meshes_of(bell))
bell_pivot = empty("bell_pivot")
_tower_top = next(o for o in lh_new if "TowerTop" in o.name)
_tmn, _tmx = L.world_bbox([_tower_top])
_south = Vector((0, -1, 0))
BELL_AT = Vector((LANTERN.x, LANTERN.y, _tmn.z + 0.2)) + Vector((-(_tmx.x - _tmn.x) / 2 - 0.9, 0, 0)).lerp(_south * ((_tmx.y - _tmn.y) / 2 + 1.0), 1.0)
bell_pivot.location = BELL_AT + Vector((0, 0, 0.0))
bell.parent = bell_pivot
bell.location = (0, 0, -(_bmx.z - _bmn.z))          # hang below the pivot (top of the beam at the pivot)
bell.rotation_euler = (0, 0, math.radians(90))


# ------------------------------------------------------------------ village
HOUSES = []      # (root, door_world, facing)


def place_house(key, name, h, xy, rotz, size_axis=2, sink=0.25):
    root, new = asset_root(key, name, h, axis=size_axis, rotz=rotz)
    VL.update()
    mn, mx = L.world_bbox(meshes_of(root))
    zs = [ground(xy[0] + dx, xy[1] + dy) for dx in (mn.x - root.location.x, mx.x - root.location.x)
          for dy in (mn.y - root.location.y, mx.y - root.location.y)]
    root.location = (xy[0], xy[1], min(zs) - sink)
    VL.update()
    HOUSES.append(root)
    return root, new


# Finn's house: the balcony (model +X side) faces north, towards the lighthouse
home, home_new = place_house("house_fish", "home", 11.7, HOME_XY, math.radians(90), sink=0.05)
home.scale = (1.0, 1.0, 1.0)
VL.update()
home.location.z = ground(HOME_XY.x, HOME_XY.y) - 0.05
VL.update()
_bal = next(o for o in home_new if o.type == "MESH" and o.data.materials and o.data.materials[0].name.startswith("Balcony")
            and "supports" not in o.data.materials[0].name.lower())
_bmn2, _bmx2 = L.world_bbox([_bal])
BALCONY = Vector(((_bmn2.x + _bmx2.x) / 2, (_bmn2.y + _bmx2.y) / 2, _bmx2.z))
BALCONY_SPAN = (_bmn2, _bmx2)
print("BALCONY", BALCONY, BALCONY_SPAN)

VILLAGE = [  # key, height, x, y, rot (deg)
    ("house_log", 7.5, -16, -30, 180), ("house_red", 6.0, 15, -28, 160), ("house_med", 11.0, -30, -12, 120),
    ("house_log", 7.0, 4, -14, 200), ("house_red", 6.5, 26, -8, 230), ("house_med", 10.5, -10, 4, 170),
    ("house_red", 6.0, -36, 14, 100), ("house_log", 7.5, 18, 12, 250), ("house_fish", 10.5, -2, 24, 90),
    ("house_red", 6.2, 34, 26, 210), ("house_log", 7.2, -24, 34, 140), ("house_red", 5.8, 10, 40, 185),
    ("house_med", 10.0, 26, -24, 200), ("house_log", 7.0, -30, -2, 80),
]
for i, (k, h, x, y, rz) in enumerate(VILLAGE):
    place_house(k, f"h{i}", h, (x, y), math.radians(rz))

# drowned harbour: houses standing on the sea floor, one roof peak breaking the surface
DROWNED = []
for i, (k, h, dx, dy, rz) in enumerate([("house_med", 11.0, 0, 0, 30), ("house_red", 6.5, -9, 8, 80),
                                         ("house_log", 7.5, 8, -9, 140), ("house_red", 6.0, 12, 7, 10)]):
    root, new = asset_root(k, f"drowned{i}", h, rotz=math.radians(rz))
    p = HARBOUR_XY + Vector((dx, dy))
    root.location = (p.x, p.y, ground(p.x, p.y) - 0.6)
    root.rotation_euler = (math.radians(random.uniform(-6, 6)), math.radians(random.uniform(-6, 6)), math.radians(rz))
    DROWNED.append(root)
VL.update()
print("DROWNED z", [round(r.location.z, 2) for r in DROWNED], "tops", [round(L.world_bbox(meshes_of(r))[1].z, 2) for r in DROWNED])

# scanned rocks along the shoreline
rock_src, rock_new = asset_root("rocks_coast", "rock_src", 11.8, axis=0)
rock_meshes = meshes_of(rock_src)
ROCKS = []
for k in range(46):
    a = k / 46 * 2 * math.pi + random.uniform(-0.04, 0.04)
    # walk outwards along the ray until the island edge (d ~ 0.9)
    for rr in [x * 0.5 for x in range(40, 200)]:
        x, y = math.sin(a) * rr * 0.83, 15 + math.cos(a) * rr
        if island_d(x, y) > 0.9:
            break
    for m_ in rock_meshes:
        c = m_.copy()
        scene.collection.objects.link(c)
        c.parent = None
        s = random.uniform(0.45, 1.1)
        c.matrix_world = Matrix.Translation((x, y, random.uniform(-1.6, -0.4))) @ Matrix.Rotation(random.uniform(0, 6.3), 4, "Z") \
            @ Matrix.Diagonal((s, s, s * random.uniform(0.9, 1.7), 1)) @ (rock_src.matrix_world.inverted() @ m_.matrix_world)
        ROCKS.append(c)
for o in [rock_src] + rock_meshes:
    o.hide_render = True
    o.hide_viewport = True

# rowing boats pulled up near the home cliff path and one floating by the harbour
boat_src, _ = asset_root("boat", "boat", 4.2, axis=0, loc=(12, -40, 0))
boat_src.location = (12, -40, ground(12, -40) - 0.1)
boat_src.rotation_euler = (0, math.radians(-8), math.radians(30))
boat2, _ = asset_root("boat", "boat2", 4.0, axis=0, loc=(HARBOUR_XY.x - 16, HARBOUR_XY.y + 12, 0.1))
boat2.rotation_euler = (0, 0, math.radians(70))

# porch lamps: warm points by every door + glowing windows
WARM = (1.0, 0.62, 0.32)
for root in HOUSES:
    mn, mx = L.world_bbox(meshes_of(root))
    c = (mn + mx) / 2
    to_lh = (LH_XY - c.xy).normalized()
    pos = Vector((c.x + to_lh.x * ((mx.x - mn.x) / 2 + 0.6), c.y + to_lh.y * ((mx.y - mn.y) / 2 + 0.6), root.location.z + 2.4))
    bpy.ops.object.light_add(type="POINT", location=pos)
    lp = bpy.context.object
    lp.data.energy = 120.0
    lp.data.color = WARM
    lp.data.shadow_soft_size = 0.25
for m in bpy.data.materials:
    if "glass" in m.name.lower() and m.use_nodes and "lantern" not in m.name and m.name != "sea":
        bb = next((n_ for n_ in m.node_tree.nodes if n_.type == "BSDF_PRINCIPLED"), None)
        if bb:
            bb.inputs["Emission Color"].default_value = (*WARM, 1)
            bb.inputs["Emission Strength"].default_value = 2.5

# ------------------------------------------------------------------ set dressing: scanned stone walls, lamps, fences, grass
def instancer(key, name, size, axis=2, drop=None):
    """Import once into a hidden collection; place copies as collection instances (cheap in Cycles)."""
    root, new = asset_root(key, name, size, axis=axis, drop=drop)
    col = bpy.data.collections.new(name + "_src")
    for o in [root] + list(root.children_recursive):
        for c_ in list(o.users_collection):
            c_.objects.unlink(o)
        col.objects.link(o)
    root.location = (0, 0, 0)
    VL.update()
    mn, mx = L.world_bbox([o for o in col.objects if o.type == "MESH"])
    return col, mn, mx


def grade(col, value=0.35, sat=0.8, hue=0.5, rough=None):
    """Night-grade a scanned asset: darker, less saturated albedo (scans are shot in daylight, bright and warm)."""
    for o in col.objects:
        if o.type != "MESH":
            continue
        for sl in o.material_slots:
            m_ = sl.material
            if not (m_ and m_.use_nodes) or m_.get("graded"):
                continue
            m_["graded"] = 1
            nt_ = m_.node_tree
            if not any(n.type == "BSDF_PRINCIPLED" for n in nt_.nodes):
                # KHR_materials_unlit scan: rebuild as a lit PBR surface from its colour texture
                img = next((n for n in nt_.nodes if n.type == "TEX_IMAGE"), None)
                outn = next(n for n in nt_.nodes if n.type == "OUTPUT_MATERIAL")
                nb = nt_.nodes.new("ShaderNodeBsdfPrincipled")
                nb.inputs["Roughness"].default_value = 0.9
                if img:
                    nt_.links.new(img.outputs["Color"], nb.inputs["Base Color"])
                nt_.links.new(nb.outputs["BSDF"], outn.inputs["Surface"])
            for b_ in [n for n in nt_.nodes if n.type == "BSDF_PRINCIPLED"]:
                b_.inputs["Emission Strength"].default_value = 0.0
                if rough is not None:
                    b_.inputs["Roughness"].default_value = rough
                sock = b_.inputs["Base Color"]
                hs = nt_.nodes.new("ShaderNodeHueSaturation")
                hs.inputs["Hue"].default_value = hue
                hs.inputs["Saturation"].default_value = sat
                hs.inputs["Value"].default_value = value
                if sock.links:
                    src = sock.links[0].from_socket
                    nt_.links.new(src, hs.inputs["Color"])
                else:
                    hs.inputs["Color"].default_value = sock.default_value
                nt_.links.new(hs.outputs["Color"], sock)


def inst(col, name, loc, rotz=0.0, s=1.0):
    e = bpy.data.objects.new(name, None)
    e.instance_type = "COLLECTION"
    e.instance_collection = col
    scene.collection.objects.link(e)
    e.location = loc
    e.rotation_euler = (0, 0, rotz)
    e.scale = (s, s, s)
    return e


HOUSE_BOXES = []
VL.update()
for h_ in HOUSES:
    mn_, mx_ = L.world_bbox(meshes_of(h_))
    HOUSE_BOXES.append((mn_.x - 0.8, mn_.y - 0.8, mx_.x + 0.8, mx_.y + 0.8))


def in_house(x, y):
    return any(a <= x <= c and b <= y <= d for a, b, c, d in HOUSE_BOXES)


# dry stone walls (photogrammetry, the grass skirt of the scan blends into the terrain)
WALL1, w1mn, w1mx = instancer("stonewall", "wall1", 17.0, axis=1)
WALL2, w2mn, w2mx = instancer("stonewall2", "wall2", 17.0, axis=0)
grade(WALL1, 0.42, 0.75)
grade(WALL2, 0.42, 0.75)
for i, (col, x, y, rz, sink) in enumerate([
        (WALL1, BALCONY.x - 10.5, BALCONY.y + 4.0, 0.0, 0.25),          # west edge of Finn's yard
        (WALL2, 9.0, -9.5, 0.0, 0.3),                                    # behind the villagers' square
        (WALL1, -43.0, 6.0, math.radians(15), 0.3),                      # western cliff top
        (WALL2, 8.0, 44.0, math.radians(70), 0.3),                       # lane up to the lighthouse
        (WALL1, 22.0, -36.0, math.radians(100), 0.3),
        (WALL2, -20.0, -40.0, math.radians(-12), 0.3)]):
    inst(col, f"wall_{i}", (x, y, ground(x, y) - sink), rz)

# street lamps with warm gas-light glow
LAMP, lmn, lmx = instancer("streetlamp", "lamp", 3.6)
for o in LAMP.objects:
    if o.type == "MESH":
        for sl in o.material_slots:
            m_ = sl.material
            if m_ and m_.use_nodes and any(k in m_.name.lower() for k in ("glass", "light", "lamp")):
                b_ = m_.node_tree.nodes.get("Principled BSDF")
                if b_:
                    b_.inputs["Emission Color"].default_value = (1.0, 0.62, 0.3, 1)
                    b_.inputs["Emission Strength"].default_value = 6.0
LAMPS = [(BALCONY.x + 5.5, BALCONY.y + 9.0), (13.0, -4.0), (-5.0, -8.0), (14.0, 24.0), (-15.0, 21.0), (-22.0, -22.0)]
for i, (x, y) in enumerate(LAMPS):
    z = ground(x, y)
    inst(LAMP, f"lamp_{i}", (x, y, z - 0.05), random.uniform(0, 6.28))
    bpy.ops.object.light_add(type="POINT", location=(x, y, z + 3.25))
    lp = bpy.context.object
    lp.data.energy = 90
    lp.data.color = (1.0, 0.62, 0.32)
    lp.data.shadow_soft_size = 0.12

# rustic withe fence along the east side of the yard
FENCE, fmn, fmx = instancer("withe_fence", "fence", 1.25)
f_len = (fmx - fmn).y
for i in range(6):
    x, y = BALCONY.x + 6.5, BALCONY.y + 1.0 + i * f_len * 0.97
    inst(FENCE, f"fence_{i}", (x, y, ground(x, y) - 0.08), math.radians(random.uniform(-3, 3)))

# scanned grass clumps: dense near the places the camera goes, sparse elsewhere
GRASS, gmn, gmx = instancer("grass_clumps", "grass", 0.5)
grade(GRASS, 0.3, 0.7, 0.52, rough=0.6)
rg = random.Random(11)
HOT = [(Vector((BALCONY.x - 0.5, BALCONY.y + 5.0)), 14.0, 60), (Vector((8.0, -1.0)), 12.0, 40),
       (Vector((-44.0, 8.0)), 12.0, 25), (Vector((3.0, 70.0)), 9.0, 18)]
pts = []
for c_, r_, n_ in HOT:
    for _ in range(n_):
        a_, d_ = rg.uniform(0, 6.283), r_ * math.sqrt(rg.random())
        pts.append((c_.x + d_ * math.cos(a_), c_.y + d_ * math.sin(a_)))
for _ in range(220):
    pts.append((rg.uniform(-55, 55), rg.uniform(-55, 80)))
ng = 0
for (x, y) in pts:
    if island_d(x, y) > 0.78 or in_house(x, y) or math.hypot(x - LH_XY.x, y - LH_XY.y) < 9:
        continue
    if any(math.hypot(x - sx, y - sy) < 1.6 for sx, sy in ((BALCONY.x - 2.0, BALCONY.y + 4.2), (BALCONY.x + 0.5, BALCONY.y + 4.2))):
        continue                                   # keep the family's feet clear
    inst(GRASS, f"grass_{ng}", (x, y, ground(x, y) - 0.03), rg.uniform(0, 6.283), rg.uniform(0.8, 1.4))
    ng += 1
print("DRESSING grass patches", ng)


# ------------------------------------------------------------------ night: starry HDRI, cold moon, moon disc
world = bpy.data.worlds.new("night")
scene.world = world
world.use_nodes = True
wn = world.node_tree
for n_ in list(wn.nodes):
    wn.nodes.remove(n_)
w_out = wn.nodes.new("ShaderNodeOutputWorld")
tcw = wn.nodes.new("ShaderNodeTexCoord")
sep_w = wn.nodes.new("ShaderNodeSeparateXYZ")
wn.links.new(tcw.outputs["Generated"], sep_w.inputs[0])
grad = wn.nodes.new("ShaderNodeValToRGB")                 # horizon glow -> deep navy zenith
grad.color_ramp.elements[0].position = 0.0
grad.color_ramp.elements[0].color = (0.055, 0.075, 0.12, 1)
grad.color_ramp.elements[1].position = 0.35
grad.color_ramp.elements[1].color = (0.006, 0.010, 0.028, 1)
e_ = grad.color_ramp.elements.new(0.06)
e_.color = (0.03, 0.045, 0.085, 1)
wn.links.new(sep_w.outputs["Z"], grad.inputs[0])
vor = wn.nodes.new("ShaderNodeTexVoronoi")                # stars
vor.inputs["Scale"].default_value = 380.0
vor.inputs["Randomness"].default_value = 1.0
wn.links.new(tcw.outputs["Generated"], vor.inputs["Vector"])
st = wn.nodes.new("ShaderNodeMapRange")
st.inputs["From Min"].default_value = 0.035
st.inputs["From Max"].default_value = 0.0
wn.links.new(vor.outputs["Distance"], st.inputs["Value"])
sepc = wn.nodes.new("ShaderNodeSeparateColor")
wn.links.new(vor.outputs["Color"], sepc.inputs[0])
bright = wn.nodes.new("ShaderNodeMath")                   # only some cells carry a star, with varied brightness
bright.operation = "GREATER_THAN"
bright.inputs[1].default_value = 0.72
wn.links.new(sepc.outputs[0], bright.inputs[0])
sm = wn.nodes.new("ShaderNodeMath")
sm.operation = "MULTIPLY"
wn.links.new(st.outputs[0], sm.inputs[0])
wn.links.new(bright.outputs[0], sm.inputs[1])
sm2 = wn.nodes.new("ShaderNodeMath")
sm2.operation = "MULTIPLY"
sm2.inputs[1].default_value = 2.5
wn.links.new(sm.outputs[0], sm2.inputs[0])
hz = wn.nodes.new("ShaderNodeMapRange")                   # stars fade into the horizon haze
hz.inputs["From Min"].default_value = 0.04
hz.inputs["From Max"].default_value = 0.18
wn.links.new(sep_w.outputs["Z"], hz.inputs["Value"])
sm3 = wn.nodes.new("ShaderNodeMath")
sm3.operation = "MULTIPLY"
wn.links.new(sm2.outputs[0], sm3.inputs[0])
wn.links.new(hz.outputs[0], sm3.inputs[1])
add_s = wn.nodes.new("ShaderNodeMixRGB")
add_s.blend_type = "ADD"
wn.links.new(sm3.outputs[0], add_s.inputs["Fac"])
wn.links.new(grad.outputs[0], add_s.inputs[1])
add_s.inputs[2].default_value = (0.8, 0.85, 1.0, 1)
bg = wn.nodes.new("ShaderNodeBackground")
wn.links.new(add_s.outputs[0], bg.inputs[0])
bg.inputs[1].default_value = float(os.environ.get("SKY", "1.0"))
WORLD_S = bg.inputs[1]
wn.links.new(bg.outputs[0], w_out.inputs[0])

MOON_DIR = Vector((-0.45, 0.75, 0.30)).normalized()   # moon over the north-west sea, behind the lighthouse
bpy.ops.object.light_add(type="SUN")
moon = bpy.context.object
moon.data.energy = float(os.environ.get("MOON", "0.35"))
moon.data.color = (0.62, 0.72, 1.0)
moon.data.angle = math.radians(0.6)
moon.rotation_euler = (-MOON_DIR).to_track_quat("-Z", "Y").to_euler()
bpy.ops.mesh.primitive_uv_sphere_add(radius=22, segments=48, ring_count=24, location=MOON_DIR * 1400)
moon_disc = bpy.context.object
mm = bpy.data.materials.new("moon_disc")
mm.use_nodes = True
mb = mm.node_tree.nodes["Principled BSDF"]
mb.inputs["Emission Color"].default_value = (0.85, 0.9, 1.0, 1)
mb.inputs["Emission Strength"].default_value = 6.0
moon_disc.data.materials.append(mm)
moon_disc.visible_shadow = False
moon_disc.visible_diffuse = False
moon_disc.visible_glossy = True



# ================================================================== cast
RAIN_Y = (0.95, 0.68, 0.04)


def restyle(prefix, rgb, rough, coat=0.0, spec_tint=None):
    """Turn the fabric of a character part (matched by its base colour) into glossy rubber / wet cloth."""
    for m in bpy.data.materials:
        if not m.name.startswith(prefix) or not m.use_nodes:
            continue
        for n_ in m.node_tree.nodes:
            if n_.type == "BSDF_PRINCIPLED" and not n_.inputs["Base Color"].links:
                c = n_.inputs["Base Color"].default_value
                if all(abs(c[i] - rgb[i]) < 0.02 for i in range(3)):
                    n_.inputs["Roughness"].default_value = rough
                    n_.inputs["Coat Weight"].default_value = coat
                    n_.inputs["Sheen Weight"].default_value = 0.0
                    for l in list(n_.inputs["Roughness"].links):
                        m.node_tree.links.remove(l)


def char(name, **kw):
    kw.setdefault("faces", FACES)
    c = L.Character(name, **kw)
    return c


finn = char("finn", skin=(0.86, 0.6, 0.44), shirt=RAIN_Y, pants=(0.1, 0.13, 0.2), hair="pack:brown",
            height=1.42, face="blank", shirt_tex=None)
restyle("finn", RAIN_Y, 0.28, 0.5)
TWIN_Y = (0.72, 0.5, 0.03)
twin = char("twin", skin=(0.6, 0.64, 0.66), shirt=TWIN_Y, pants=(0.05, 0.07, 0.11), hair="pack:brown",
            hair_color=(0.5, 0.9, 0.45), height=1.42, face="blank", shirt_tex=None)
restyle("twin", TWIN_Y, 0.05, 1.0)
restyle("twin", (0.05, 0.07, 0.11), 0.12, 0.6)
restyle("twin", (0.6, 0.64, 0.66), 0.18, 0.4)
for ex in twin.extras:                                  # wet, darker hat and hair
    for o in [ex] + list(ex.children_recursive):
        if o.type == "MESH":
            for sl in o.material_slots:
                if sl.material and sl.material.use_nodes:
                    m2 = sl.material.copy()
                    sl.link = "OBJECT"
                    sl.material = m2
                    for n_ in m2.node_tree.nodes:
                        if n_.type == "BSDF_PRINCIPLED":
                            n_.inputs["Roughness"].default_value = 0.06
                            n_.inputs["Coat Weight"].default_value = 1.0
mom = char("mom", skin=(0.88, 0.62, 0.48), shirt=(0.42, 0.1, 0.12), pants=(0.16, 0.16, 0.2), hair="pack:bacon_girl",
           hair_color=(0.5, 1.0, 0.55), height=1.74, face="worried", shirt_tex="knitted_fleece", pants_tex="caban")
dad = char("dad", skin=(0.78, 0.53, 0.39), shirt=(0.78, 0.72, 0.6), pants=(0.13, 0.13, 0.16), hair="pack:hood",
           hair_color=(0.79, 0.85, 0.45), height=1.93, face="worried", shirt_tex="knitted_fleece", pants_tex="caban")

VILL_SPECS = [
    dict(skin=(0.9, 0.66, 0.52), shirt=(0.2, 0.3, 0.42), pants=(0.15, 0.15, 0.17), hair="pack:blond", shirt_tex="knitted_fleece"),
    dict(skin=(0.55, 0.38, 0.27), shirt=(0.55, 0.45, 0.3), pants=(0.12, 0.12, 0.14), hair="hair_bob", hair_color=(0.08, 0.06, 0.05), shirt_tex="caban", height=1.7),
    dict(skin=(0.82, 0.58, 0.44), shirt=(0.3, 0.36, 0.22), pants=(0.2, 0.18, 0.15), hair="pack:red_pony", shirt_tex="jersey_melange", height=1.68),
    dict(skin=(0.95, 0.75, 0.62), shirt=(0.62, 0.62, 0.6), pants=(0.1, 0.12, 0.2), hair="pack:brown", hair_color=(0.5, 0.0, 1.6), shirt_tex="knitted_fleece", height=1.8),
    dict(skin=(0.7, 0.48, 0.34), shirt=(0.12, 0.2, 0.3), pants=(0.15, 0.15, 0.15), hair="pack:hood", hair_color=(0.2, 0.7, 0.4), shirt_tex="caban", height=1.88),
    dict(skin=(0.88, 0.64, 0.5), shirt=(0.5, 0.18, 0.1), pants=(0.14, 0.14, 0.18), hair="hair_bob", hair_color=(0.22, 0.07, 0.04), shirt_tex="ribbed_corduroy", height=1.66),
    dict(skin=(0.6, 0.42, 0.3), shirt=(0.25, 0.25, 0.28), pants=(0.12, 0.1, 0.08), hair="pack:bacon", shirt_tex="jersey_melange", height=1.5),
    dict(skin=(0.92, 0.7, 0.56), shirt=(0.68, 0.6, 0.42), pants=(0.18, 0.18, 0.22), hair="pack:blond_long", hair_color=(0.5, 0.0, 1.5), shirt_tex="knitted_fleece", height=1.7),
]
VILLAGERS = []
for i, sp in enumerate(VILL_SPECS):
    sp = dict(sp)
    sp.setdefault("height", 1.82)
    VILLAGERS.append(char(f"vil{i}", face="worried", **sp))

# measured on this rig: arms raise sideways with -X; left arm swings forward with +Z, right arm with -Z;
# legs swing forward with +X; knees bend with -X; head turns with Y and nods with +X.
ARMS_DOWN = 0.42


def p_stand(c, t=0.0, look_y=0.0, nod=0.0, breathe=1.0, hand=None):
    kw = dict(LeftArm=(ARMS_DOWN, 0, 0.05), RightArm=(ARMS_DOWN, 0, -0.05),
              Head=(nod + 0.02 * math.sin(t * 1.1) * breathe, look_y + 0.03 * math.sin(t * 0.7) * breathe, 0),
              Spine=(0.015 * math.sin(t * 1.6) * breathe, 0, 0))
    if hand:
        kw.update(hand)
    c.pose(**kw)


def p_walk(c, ph, amp=0.5, nod=0.0, look_y=0.0):
    s_ = math.sin(ph)
    c.pose(LeftUpLeg=(amp * s_, 0, 0), RightUpLeg=(-amp * s_, 0, 0),
           LeftLeg=(-0.5 * max(0.0, -s_), 0, 0), RightLeg=(-0.5 * max(0.0, s_), 0, 0),
           LeftArm=(ARMS_DOWN, 0, -0.6 * amp * s_), RightArm=(ARMS_DOWN, 0, -0.6 * amp * s_),
           Spine=(0, 0.05 * s_, 0), Head=(nod, look_y, 0))


def place(c, xy, face_to=None, rotz=None, dz=0.0):
    z = ground(xy[0], xy[1]) + dz
    c.root.location = (xy[0], xy[1], z)
    if face_to is not None:
        d = Vector(face_to).xy - Vector(xy)
        c.root.rotation_euler = (0, 0, math.atan2(d.x, -d.y))      # rig faces -Y
    elif rotz is not None:
        c.root.rotation_euler = (0, 0, rotz)


def yaw_to(c, tgt):
    d = Vector(tgt).xy - c.root.location.xy
    return math.atan2(d.x, -d.y)


# the family's spot: the open yard on the north side of the house
YARD_Y = BALCONY.y + 4.2
SPOTS = {"dad": Vector((BALCONY.x - 2.0, YARD_Y)), "mom": Vector((BALCONY.x - 0.9, YARD_Y + 0.15)),
         "finn": Vector((BALCONY.x + 0.15, YARD_Y + 0.1)), "twin": Vector((BALCONY.x + 0.95, YARD_Y + 0.05))}
FAMILY_FOCUS = Vector((BALCONY.x - 0.4, YARD_Y, ground(BALCONY.x, YARD_Y) + 1.3))

# puddle and drips for the twin
bpy.ops.mesh.primitive_circle_add(vertices=40, radius=0.42, fill_type="NGON")
puddle = bpy.context.object
puddle.name = "puddle"
pm = bpy.data.materials.new("puddle")
pm.use_nodes = True
pb = pm.node_tree.nodes["Principled BSDF"]
pb.inputs["Base Color"].default_value = (0.01, 0.012, 0.015, 1)
pb.inputs["Roughness"].default_value = 0.02
pb.inputs["Coat Weight"].default_value = 1.0
puddle.data.materials.append(pm)
DRIPS = []
for k in range(9):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.012, segments=12, ring_count=8)
    d_ = bpy.context.object
    d_.scale = (1, 1, 2.2)
    dm = bpy.data.materials.new("drip")
    dm.use_nodes = True
    db = dm.node_tree.nodes["Principled BSDF"]
    db.inputs["Base Color"].default_value = (0.8, 0.9, 1.0, 1)
    db.inputs["Roughness"].default_value = 0.0
    db.inputs["Transmission Weight"].default_value = 1.0
    d_.data.materials.append(dm)
    DRIPS.append((d_, random.uniform(0, 1), Vector((random.uniform(-0.22, 0.22), random.uniform(-0.12, 0.12))),
                  random.choice([1.42, 1.2, 0.75, 0.55])))

# underwater god rays (only in the drowned-harbour shot)
RAYS = []
for k in range(7):
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=random.uniform(1.0, 2.2), radius2=0.3, depth=16, end_fill_type="NOTHING")
    ry = bpy.context.object
    ry.data.materials.append(bm_)
    ry.location = HARBOUR_XY.to_3d() + Vector((random.uniform(-14, 10), random.uniform(-10, 12), -7))
    ry.rotation_euler = (math.radians(random.uniform(-14, -6)), math.radians(random.uniform(6, 14)), 0)
    ry.visible_shadow = False
    ry.hide_render = True
    RAYS.append(ry)
bpy.ops.object.light_add(type="AREA", location=(HARBOUR_XY.x - 4, HARBOUR_XY.y, -1.0))
uw_light = bpy.context.object
uw_light.data.size = 30
uw_light.data.energy = 9000
uw_light.data.color = (0.5, 0.8, 1.0)
uw_light.hide_render = True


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
cy.volume_bounces = 0
cy.transparent_max_bounces = int(os.environ.get("TRANSP", "8"))
cy.sample_clamp_indirect = 6.0
cy.blur_glossy = 0.6
cy.caustics_reflective = False
cy.caustics_refractive = False
cy.volume_step_rate = 4.0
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
scene.view_settings.exposure = float(os.environ.get("EXPOSURE", "1.0"))

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.lens = 28
cam.data.clip_start = 0.05
cam.data.clip_end = 3000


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

# compositor: blue sea mist with distance, soft bloom on the lantern / beam / windows
scene.use_nodes = True
cnt = scene.node_tree
for n_ in list(cnt.nodes):
    cnt.nodes.remove(n_)
VL.use_pass_mist = True
world.mist_settings.start = 30
world.mist_settings.depth = 600
world.mist_settings.falloff = "QUADRATIC"
rl = cnt.nodes.new("CompositorNodeRLayers")
comp = cnt.nodes.new("CompositorNodeComposite")
hk = cnt.nodes.new("CompositorNodeMath")
hk.operation = "MULTIPLY"
cnt.links.new(rl.outputs["Mist"], hk.inputs[0])
HAZE_K = hk.inputs[1]
HAZE_K.default_value = float(os.environ.get("HAZE", "0.55"))
haze = cnt.nodes.new("CompositorNodeMixRGB")
cnt.links.new(hk.outputs[0], haze.inputs["Fac"])
cnt.links.new(rl.outputs["Image"], haze.inputs[1])
haze.inputs[2].default_value = (0.05, 0.08, 0.13, 1)
gl = cnt.nodes.new("CompositorNodeGlare")
gl.glare_type = "BLOOM" if "BLOOM" in [i.identifier for i in gl.bl_rna.properties["glare_type"].enum_items] else "FOG_GLOW"
gl.quality = "HIGH"
gl.mix = -0.7
gl.threshold = 1.2
gl.size = 8
cnt.links.new(haze.outputs[0], gl.inputs["Image"])
cnt.links.new(gl.outputs["Image"], comp.inputs["Image"])


# ================================================================== timing (all from the narration)
DUR = TL["dur"]
OMEGA = 2 * math.pi / 9.0                         # one beam revolution every 9 s
A0 = float(os.environ.get("BEAM_A0", "-1.57"))
T_STOP = LT(8) + 1.75                             # "...The light stopped."
H_HOME = heading_to(FAMILY_FOCUS)
_SFXF = os.path.join(os.path.dirname(os.environ["TL"]), "sfx.json")
RINGS = [e[0] for e in json.load(open(_SFXF))["events"] if e[1] == "bigbell"]   # same times as the audio
T_SINK = (LT(4) + 0.9, LT(4) + 2.6)
UNDER = (LT(4, 1) - 0.25, SC[4][1])
T_TURN = LT(9) + 0.35                             # Finn turns to the boy next to him
T_GRIP = LT(10) + 0.4
T_GRIN = LT(11) + 0.55
print("TIMES stop", round(T_STOP, 2), "rings", [round(x, 2) for x in RINGS], "sink", T_SINK, "under", UNDER)


def beam_heading(t):
    if t >= T_STOP:
        return H_HOME
    a = H_HOME - OMEGA * (T_STOP - t)              # lands exactly on the house at T_STOP
    k = clamp((T_STOP - t) / 0.7)                  # the last 0.7 s: decelerate into the stop
    if k < 1.0:
        a = H_HOME - OMEGA * 0.35 * k * k              # ease-out: same speed at k = 1, zero speed at the stop
    return a


def beam_tilt(t):
    d = (FAMILY_FOCUS.xy - LANTERN.xy).length
    aim = math.atan2(LANTERN.z - FAMILY_FOCUS.z, d)
    return lerp(math.radians(10.5), aim, smooth((t - (T_STOP - 2.0)) / 2.0))


def bell_angle(t):
    a = 0.0
    for tr in RINGS:
        if t > tr - 0.25:
            u = t - (tr - 0.25)
            a += 0.38 * math.exp(-u * 1.1) * math.sin(2 * math.pi * u / 1.5)
    return a


# ================================================================== cameras: one shot table per scene
FX, FY, FZ = FAMILY_FOCUS
LX, LY, LZ = LANTERN
BX, BY, BZ = BELL_AT
HX, HY = HARBOUR_XY
zy = ground(FX, FY)
G2 = ground(8.0, -1.0)
DOOR = Vector((3.2, 67.4))
GD = ground(DOOR.x, DOOR.y)


_HEAD_OFF = {}
VL.update()
for _c in (finn, twin, mom, dad):
    _mn, _mx = _c._head_box()
    _M = _c.arm.matrix_world @ _c.bones["Head"].matrix
    _HEAD_OFF[_c.root.name] = _M.inverted() @ ((_mn + _mx) / 2)


def head_of(c):
    VL.update()
    return c.arm.matrix_world @ c.bones["Head"].matrix @ _HEAD_OFF[c.root.name]


SHOTS = [
    # (t0, t1, pos0, pos1, tgt0, tgt1, lens0, lens1)
    (0.0, SC[0][1], (112, -128, 46), (74, -86, 30), (0, 8, 16), (0, 6, 18), 28, 28),
    (SC[1][0], LT(1, 1) - 0.1, (26, -24, 24), (19, -13, 23), (-14, 10, 16), (-20, 18, 17), 24, 24),
    (LT(1, 1) - 0.1, SC[1][1], (BX + 2.4, BY - 3.0, BZ - 1.4), (BX + 1.9, BY - 2.5, BZ - 1.2), (BX, BY, BZ - 1.0), (BX, BY, BZ - 1.0), 32, 36),
    (SC[2][0], SC[2][1], (11.5, 9.5, G2 + 1.55), (10.8, 8.0, G2 + 1.5), (8.0, -1.2, G2 + 1.55), (8.0, -1.2, G2 + 1.5), 30, 32),
    (SC[3][0], SC[3][1], (FX + 6, FY + 10, zy + 3.4), (FX + 1.6, FY + 3.4, zy + 1.25), (FX + 0.5, FY, zy + 2.5), (FX + 0.55, FY, zy + 1.15), 30, 42),
    (SC[4][0], UNDER[0], (-88, -12, 3.4), (-85, -8, 3.4), (-55, 12, 3.5), (-55, 12, 3.5), 24, 24),
    (UNDER[0], SC[4][1], (HX - 15, HY - 16, -4.4), (HX - 11, HY - 11, -4.0), (HX, HY, -4.0), (HX, HY, -3.6), 22, 22),
    (SC[5][0], SC[5][1], (DOOR.x + 3.0, DOOR.y + 6.0, GD + 1.7), (DOOR.x + 0.9, DOOR.y + 2.6, GD + 1.35),
     (DOOR.x, DOOR.y, GD + 1.1), (DOOR.x, DOOR.y, GD + 1.05), 32, 40),
    (SC[6][0], LT(6, 1) - 0.1, (FX - 0.2, FY - 3.1, zy + 1.95), (FX - 0.1, FY - 2.7, zy + 1.85), (LX, LY, LZ - 6), (LX, LY, LZ - 4), 28, 28),
    (LT(6, 1) - 0.1, SC[6][1], (FX - 0.6, FY + 5.8, zy + 1.55), (FX - 0.75, FY + 5.0, zy + 1.5), (FX - 0.87, FY, zy + 1.2), (FX - 0.87, FY, zy + 1.2), 30, 32),
    (SC[7][0], SC[7][1], (BX - 2.1, BY - 2.4, BZ - 1.9), (BX - 1.7, BY - 2.0, BZ - 1.7), (BX, BY, BZ - 0.9), (BX, BY, BZ - 0.9), 38, 42),
    (SC[8][0], T_STOP + 0.7, (FX - 0.2, FY - 3.3, zy + 1.25), (FX - 0.1, FY - 2.6, zy + 1.2), (LX, LY, LZ - 4), (LX, LY, LZ - 3), 28, 33),
    (T_STOP + 0.7, SC[8][1], (FX + 7.5, FY + 11.0, zy + 6.5), (FX + 6.0, FY + 9.0, zy + 5.2), (FX, FY - 0.5, zy + 1.4), (FX, FY - 0.5, zy + 1.2), 40, 44),
    (SC[9][0], SC[9][1], (FX - 0.4, FY + 4.4, zy + 1.45), (FX + 1.5, FY + 3.1, zy + 1.3), (FX + 0.1, FY, zy + 1.15), (FX + 1.0, FY, zy + 1.05), 32, 38),
    (SC[10][0], SC[10][1], None, None, None, None, 29, 32),     # close on mom and Finn (computed from heads)
    (SC[11][0], DUR + 1, None, None, None, None, 35, 40),        # close on the twin
]


def camera(t):
    for (t0, t1, p0, p1, g0, g1, l0, l1) in SHOTS:
        if t0 <= t < t1:
            u = smooth((t - t0) / max(0.1, t1 - t0)) * 0.85 + 0.15 * clamp((t - t0) / max(0.1, t1 - t0))
            if p0 is None:
                if t0 == SC[10][0]:
                    hm, hf = head_of(mom), head_of(finn)
                    mid = (hm * 0.5 + hf * 0.5)
                    p0 = mid + Vector((0.35, 2.7, 0.02)); p1 = mid + Vector((0.3, 2.3, 0.0))
                    g0 = g1 = mid + Vector((0, 0, 0.1))
                else:
                    ht = head_of(twin)
                    p0 = ht + Vector((-0.25, 1.75, 0.02)); p1 = ht + Vector((-0.18, 1.35, 0.0))
                    g0 = g1 = ht + Vector((0, 0, 0.13))
            pos, tgt, lens = vlerp(p0, p1, u), vlerp(g0, g1, u), lerp(l0, l1, u)
            sh = 0.0
            if T_SINK[0] < t < T_SINK[1] + 0.6:
                sh = 0.12 * math.sin(math.pi * clamp((t - T_SINK[0]) / (T_SINK[1] + 0.6 - T_SINK[0])))
            if abs(t - RINGS[-1]) < 0.8 and t0 == SC[7][0]:
                sh = 0.03 * (1 - abs(t - RINGS[-1]) / 0.8)
            if sh:
                pos = pos + Vector((noise.noise(Vector((t * 7, 0, 0))), noise.noise(Vector((0, t * 7, 1))), noise.noise(Vector((0, 0, t * 7 + 2))))) * sh
            return pos, tgt, lens
    return SHOTS[0][2], SHOTS[0][4], 30


# ================================================================== per-frame update
SEA_Z0 = SEA.location.z
FAR = bpy.data.objects["far_sea"]
FAR_Z0 = FAR.location.z
VOL_Z0 = SEA_VOL.location.z
EXPO = scene.view_settings.exposure
ROW = [(5.6, -1.0), (7.9, 0.5), (10.3, -0.5), (6.7, -3.3), (9.3, -2.7), (12.0, 1.1)]
CROWD = [(-8.5, -27.5), (-5.0, -25.4), (2.8, -26.6), (6.4, -24.6), (-11.2, -23.8), (9.6, -28.4), (-1.6, -23.0), (12.4, -25.0)]


def update(scn, *_):
    t = (scn.frame_current + scn.frame_subframe) / FPS
    OCEAN.time = 2.0 + t
    # sea rises one metre in the "island sinks" shot
    rise = 1.0 * smooth((t - T_SINK[0]) / (T_SINK[1] - T_SINK[0])) if T_SINK[0] - 0.1 < t < UNDER[0] else 0.0
    SEA.location.z = SEA_Z0 + rise
    FAR.location.z = FAR_Z0 + rise
    SEA_VOL.location.z = VOL_Z0 + rise
    under = UNDER[0] <= t < UNDER[1]
    SEA_VOL_SH.inputs["Density"].default_value = 0.09 if under else 0.05
    for ry in RAYS:
        ry.hide_render = not under
    uw_light.hide_render = not under
    BEAM_K.default_value = float(os.environ.get("BEAM_K", "0.35")) * (0.25 if under else 1.0)

    # beam + bell
    global BEAM_TILT
    BEAM_TILT = beam_tilt(t)
    set_beam(beam_heading(t))
    bell_pivot.rotation_euler = (bell_angle(t), 0, 0)

    # family in the yard (facing north, towards the lighthouse)
    up = -0.28
    for c, nm in ((dad, "dad"), (mom, "mom"), (finn, "finn"), (twin, "twin")):
        place(c, SPOTS[nm], rotz=math.pi)
    # Finn's intro: he looks at the camera
    if SC[3][0] <= t < SC[3][1]:
        finn.root.rotation_euler.z = yaw_to(finn, camera(t)[0])
        p_stand(finn, t, nod=0.02)
        finn.set_face("content")
    elif t < SC[8][0]:
        p_stand(finn, t, nod=up)
        finn.set_face("blank" if t < SC[7][0] else "worried")
    elif t < T_TURN:
        p_stand(finn, t, nod=up * 0.6)
        finn.set_face("scared")
    else:
        k = smooth((t - T_TURN) / 0.6)
        hand = None
        if t > T_GRIP:
            g = smooth((t - T_GRIP) / 0.5)
            hand = dict(LeftArm=(ARMS_DOWN - 0.25 * g, 0, 0.05 + 0.35 * g))
        p_stand(finn, t, nod=lerp(up * 0.6, 0.0, k), look_y=-0.75 * k, breathe=0.4, hand=hand)
        finn.set_face("shock" if t < SC[10][0] else "scared")
    p_stand(dad, t + 1.3, nod=up * 0.9)
    dad.set_face("worried" if t < SC[8][0] else "scared")
    mom_hand = None
    if t > T_GRIP:
        g = smooth((t - T_GRIP) / 0.5)
        mom_hand = dict(RightArm=(ARMS_DOWN - 0.25 * g, 0, -0.05 - 0.45 * g))
    mom_look = 0.0 if t < SC[10][0] else -0.5 * smooth((t - SC[10][0]) / 0.8)    # turns to Finn
    p_stand(mom, t + 2.1, nod=up * 0.8 if t < SC[10][0] else 0.18, look_y=mom_look, hand=mom_hand)
    mom.set_face("worried" if t < SC[8][0] else ("scared" if t < SC[10][0] else "sad"))

    # the twin exists only once the light has stopped
    tw = t >= T_STOP + 0.7                  # he is there when we cut back to the yard
    if not tw:
        twin.root.location = (0, 0, -60)
    twin.set_face("creepy" if t > T_GRIN else "blank")
    puddle.hide_render = not tw
    tl_ = twin.root.location
    puddle.location = (tl_.x, tl_.y, ground(tl_.x, tl_.y) + 0.012)
    puddle.scale = (1.0 + 0.15 * smooth((t - T_STOP) / 6), 0.8 + 0.12 * smooth((t - T_STOP) / 6), 1)
    look_twin = 0.0
    if t >= SC[11][0]:
        look_twin = 0.9 * smooth((t - SC[11][0]) / 1.1)     # slowly turns his head to us
    elif t > T_TURN:
        look_twin = 0.35 * smooth((t - T_TURN) / 1.2)       # glances at Finn
    p_stand(twin, t, nod=0.05, look_y=look_twin, breathe=0.0)
    for d_, ph, off, hgt in DRIPS:
        d_.hide_render = not tw
        u = ((t * 1.3 + ph) % 1.0)
        z0 = tl_.z + hgt
        d_.location = (tl_.x + off.x, tl_.y + off.y, z0 - 4.9 * (u * 0.45) ** 2 * 6)
        if d_.location.z < tl_.z:
            d_.hide_render = True

    # villagers: a row looking up in scene 2, then a crowd staring at the house after the stop
    if t < SC[8][0]:
        for i, v in enumerate(VILLAGERS):
            if i < len(ROW):
                place(v, ROW[i], face_to=(LH_XY.x, LH_XY.y))
                v.root.rotation_euler.z += math.radians(random.Random(i).uniform(-12, 12))
                p_stand(v, t + i * 0.7, nod=-0.32, look_y=0.05 * math.sin(i))
                v.set_face("worried")
            else:
                v.root.location = (0, 0, -60)
    else:
        for i, v in enumerate(VILLAGERS):
            end = Vector(CROWD[i])
            start = end + (end - FAMILY_FOCUS.xy).normalized() * 5.0
            u = smooth((t - (SC[8][0] + 0.3 * i)) / 2.6)
            xy = start.lerp(end, u)
            place(v, xy, face_to=(FX, FY))
            if 0.02 < u < 0.98:
                p_walk(v, (t - SC[8][0]) * 7.5 + i, amp=0.45, nod=-0.05)
            else:
                p_stand(v, t + i, nod=-0.05)
            v.set_face("scared" if i % 2 else "shock")

    # camera + end fade
    pos, tgt, lens = camera(t)
    if not os.environ.get("CAM"):
        look(pos, tgt, lens)
    scene.view_settings.exposure = EXPO - 9.0 * smooth((t - (DUR - 0.75)) / 0.6)


bpy.app.handlers.frame_change_pre.append(update)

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
