"""Procedural rainy Japanese alley generator for Blender 4.x (tested on 4.5 LTS).

Run (from any folder):
  blender -b --python blender_scene.py -- --seed 17 --out ./episode_017

Outputs in --out:
  01_model.png .. 05_rain.png   build-stage stills (clay -> textures -> lights -> sky -> rain)
  frames/0001.png ..            final animated camera move (PNG sequence, resumable)
  scene.blend                   the generated scene, for manual tweaking
Then assemble the short with build_video.sh.
"""
import argparse
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector


# ---------------------------------------------------------------- arguments
def parse_args():
    av = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument('--seed', type=int, default=17)
    p.add_argument('--out', default='./output')
    p.add_argument('--frames', type=int, default=192, help='final shot length at 24 fps (192 = 8 s)')
    p.add_argument('--samples', type=int, default=20, help='Cycles max samples (denoised)')
    p.add_argument('--res', type=int, default=100, help='resolution percentage of 1080x1920')
    p.add_argument('--device', default='CPU', choices=['CPU', 'GPU'])
    p.add_argument('--font', default='', help='TTF/OTF with Japanese glyphs (auto-detected if empty)')
    p.add_argument('--skip-stages', action='store_true', help='do not render the 5 stage stills')
    p.add_argument('--skip-anim', action='store_true', help='do not render the animation')
    p.add_argument('--volumetric', action='store_true', help='true volumetric fog (slow) instead of compositor mist')
    p.add_argument('--still', type=int, default=0, help='render only this frame to test.png and exit')
    return p.parse_args(av)


A = parse_args()
rng = random.Random(A.seed)
OUT = os.path.abspath(A.out)
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- scene setup
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
cy = scene.cycles
cy.device = A.device
cy.samples = A.samples
cy.use_adaptive_sampling = True
cy.adaptive_threshold = 0.04
cy.use_denoising = True
cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 6
cy.diffuse_bounces = 2
cy.glossy_bounces = 3
cy.transmission_bounces = 4
cy.transparent_max_bounces = 8
cy.volume_bounces = 0
cy.volume_step_rate = 4.0
cy.sample_clamp_indirect = 6.0
cy.blur_glossy = 0.5
scene.render.use_persistent_data = True
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = A.res
scene.render.fps = 24
scene.render.use_motion_blur = True
scene.render.motion_blur_shutter = 0.5
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Punchy'
scene.view_settings.exposure = -0.6
scene.render.film_transparent = False

if A.device == 'GPU':
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for backend in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            if any(d.type != 'CPU' for d in prefs.devices):
                for d in prefs.devices:
                    d.use = True
                break
        except TypeError:
            continue

COL = {}
for n in ['01_MODEL', '02_TEXTURES', '03_LIGHTS', '04_SKY', '05_RAIN', 'CAMERA']:
    c = bpy.data.collections.new(n)
    scene.collection.children.link(c)
    COL[n] = c


def link(obj, cname):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    COL[cname].objects.link(obj)
    return obj


# ---------------------------------------------------------------- per-episode look
PALETTES = [
    # name, sky horizon, sky zenith, fog color, sign colors (weights by repetition)
    ('violet dusk', (0.55, 0.22, 0.30), (0.03, 0.04, 0.12), (0.45, 0.42, 0.60), ['warm', 'warm', 'red', 'cyan', 'pink']),
    ('blue hour', (0.20, 0.32, 0.55), (0.01, 0.03, 0.09), (0.40, 0.50, 0.70), ['cyan', 'warm', 'warm', 'red', 'green']),
    ('neon night', (0.12, 0.06, 0.16), (0.005, 0.006, 0.02), (0.55, 0.40, 0.60), ['pink', 'cyan', 'red', 'warm', 'green']),
    ('amber storm', (0.45, 0.25, 0.10), (0.03, 0.03, 0.05), (0.60, 0.48, 0.36), ['warm', 'warm', 'red', 'cyan']),
]
PAL = PALETTES[A.seed % len(PALETTES)]
SIGN_RGB = {
    'warm': (1.0, 0.42, 0.08), 'red': (1.0, 0.06, 0.03), 'cyan': (0.05, 0.55, 1.0),
    'pink': (1.0, 0.10, 0.45), 'green': (0.15, 1.0, 0.35),
}
print(f'[alley] seed={A.seed} palette={PAL[0]}')


# ---------------------------------------------------------------- materials
def principled(name, color, rough=0.7, metallic=0.0, emission=None, strength=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (*color, 1)
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metallic
    bs.inputs['Alpha'].default_value = alpha
    if emission:
        bs.inputs['Emission Color'].default_value = (*emission, 1)
        bs.inputs['Emission Strength'].default_value = strength
    m.diffuse_color = (*color, 1)
    return m, bs


def grimy(name, color, rough=0.85, scale=3.0, dark=0.55):
    """Base colour broken up by noise so walls do not look flat."""
    m, bs = principled(name, color, rough)
    nt = m.node_tree
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = scale
    nz.inputs['Detail'].default_value = 8
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*[c * dark for c in color], 1)
    ramp.color_ramp.elements[1].color = (*color, 1)
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bs.inputs['Base Color'])
    return m


def wet_asphalt():
    m, bs = principled('wet asphalt', (0.03, 0.035, 0.04), 0.2, 0.0)
    nt = m.node_tree
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 0.6
    nz.inputs['Detail'].default_value = 6
    ramp = nt.nodes.new('ShaderNodeValToRGB')       # puddle mask -> roughness
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[0].color = (0.03, 0.03, 0.03, 1)
    ramp.color_ramp.elements[1].position = 0.6
    ramp.color_ramp.elements[1].color = (0.32, 0.32, 0.32, 1)
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bs.inputs['Roughness'])
    bump_n = nt.nodes.new('ShaderNodeTexNoise')
    bump_n.inputs['Scale'].default_value = 60
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.08
    nt.links.new(tc.outputs['Object'], bump_n.inputs['Vector'])
    nt.links.new(bump_n.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], bs.inputs['Normal'])
    return m


M = {
    'concrete': grimy('aged concrete', (0.26, 0.27, 0.27)),
    'plaster': grimy('warm plaster', (0.38, 0.33, 0.27)),
    'tile': grimy('dark tile', (0.12, 0.13, 0.15), 0.5, 12.0, 0.7),
    'wood': grimy('dark wood', (0.12, 0.06, 0.03), 0.6, 20.0, 0.6),
    'road': wet_asphalt(),
    'curb': grimy('curb stone', (0.2, 0.2, 0.21), 0.5),
    'metal': principled('painted metal', (0.05, 0.055, 0.06), 0.4, 0.7)[0],
    'glass': principled('dark glass', (0.01, 0.015, 0.02), 0.05, 0.3)[0],
    'paint': principled('road paint', (0.38, 0.38, 0.36), 0.45)[0],
    'puddle': principled('puddle', (0.01, 0.012, 0.015), 0.02, 0.0)[0],
    'cable': principled('cable', (0.01, 0.01, 0.01), 0.5)[0],
    'ac': principled('ac unit', (0.55, 0.56, 0.54), 0.5)[0],
}
for key, (lo, hi) in {'win_warm': ((1.0, 0.42, 0.12), 0.9), 'win_cool': ((0.35, 0.55, 1.0), 0.6)}.items():
    M[key] = principled(key, (0.05, 0.05, 0.05), 0.1, 0, lo, hi)[0]
M['lamp'] = principled('lamp bulb', (1, 0.8, 0.5), 0.3, 0, (1.0, 0.6, 0.28), 25)[0]
M['vend'] = principled('vending glow', (0.9, 0.95, 1), 0.3, 0, (0.85, 0.92, 1.0), 6)[0]
SIGN_M = {}
for k, rgb in SIGN_RGB.items():
    SIGN_M[k] = principled('sign ' + k, rgb, 0.4, 0, rgb, 9)[0]
    SIGN_M[k + '_panel'] = principled('panel ' + k, [c * 0.3 for c in rgb], 0.4, 0, rgb, 1.2)[0]
SIGN_M['white_text'] = principled('sign white text', (1, 1, 1), 0.4, 0, (1, 0.95, 0.88), 7)[0]
M['rain'] = principled('rain streaks', (0.7, 0.8, 0.9), 0.1, 0, (0.55, 0.65, 0.8), 0.35, alpha=0.18)[0]

CLAY = principled('clay override', (0.62, 0.6, 0.58), 0.8)[0]


# ---------------------------------------------------------------- geometry helpers
def box(name, loc, dims, material, cname='01_MODEL', bevel=0.0):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * dims[0], v.co.y * dims[1], v.co.z * dims[2]))
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    COL[cname].objects.link(ob)
    ob.location = loc
    if material:
        me.materials.append(material)
    if bevel:
        mod = ob.modifiers.new('bevel', 'BEVEL')
        mod.width = bevel
        mod.segments = 2
        mod.limit_method = 'ANGLE'
    return ob


def curve(name, pts, bevel, material, cname='01_MODEL', smooth=True):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = bevel
    cu.bevel_resolution = 1
    sp = cu.splines.new('NURBS' if smooth else 'POLY')
    sp.points.add(len(pts) - 1)
    for p, co in zip(sp.points, pts):
        p.co = (*co, 1)
    if smooth:
        sp.use_endpoint_u = True
        sp.order_u = min(4, len(pts))
    ob = bpy.data.objects.new(name, cu)
    COL[cname].objects.link(ob)
    cu.materials.append(material)
    return ob


def find_font():
    if A.font and os.path.exists(A.font):
        return A.font
    for p in ['/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf',
              '/usr/share/fonts/truetype/fonts-japanese-gothic.ttf',
              '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',
              '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',
              'C:/Windows/Fonts/msgothic.ttc', 'C:/Windows/Fonts/YuGothB.ttc',
              '/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc', '/Library/Fonts/Arial Unicode.ttf']:
        if os.path.exists(p):
            return p
    print('[alley] WARNING: no Japanese font found, signs will be blank. Pass --font')
    return None


FONT_PATH = find_font()
FONT = bpy.data.fonts.load(FONT_PATH) if FONT_PATH else None


def text(body, loc, size, material, rot, vertical=True):
    cu = bpy.data.curves.new('lettering', 'FONT')
    cu.body = '\n'.join(body) if vertical else body
    cu.size = size
    cu.space_line = 0.92
    cu.extrude = 0.004
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    if FONT:
        cu.font = FONT
    ob = bpy.data.objects.new('sign text ' + body, cu)
    COL['01_MODEL'].objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    cu.materials.append(material)
    return ob


def point_light(name, loc, energy, color, radius=0.25, cname='03_LIGHTS'):
    ld = bpy.data.lights.new(name, 'POINT')
    ld.energy = energy
    ld.color = color
    ld.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, ld)
    COL[cname].objects.link(ob)
    ob.location = loc
    return ob


WORDS = ['ラーメン', '居酒屋', '喫茶', '寿司', '酒場', '焼鳥', 'バー', '餃子', '食堂', '薬局',
         '本屋', '旅館', 'カラオケ', 'うどん', '珈琲', '銭湯', '屋台', '定食']

# ---------------------------------------------------------------- street
Y0, Y1 = -26.0, 26.0
L = Y1 - Y0
HALF_ROAD = 3.0
box('road', (0, 0, -0.15), (2 * HALF_ROAD + 0.2, L, 0.3), M['road'], '02_TEXTURES')
for side in (-1, 1):
    box('sidewalk', (side * (HALF_ROAD + 0.75), 0, -0.05), (1.5, L, 0.3), M['curb'])
    box('curb edge', (side * (HALF_ROAD + 0.03), 0, 0.0), (0.12, L, 0.2), M['curb'])
    box('gutter line', (side * (HALF_ROAD - 0.25), 0, 0.003), (0.08, L, 0.01), M['paint'], '02_TEXTURES')
for y in range(int(Y0), int(Y1), 9):
    # crossing stripes 止まれ style
    for i in range(6):
        box('crossing stripe', (-2.4 + i * 0.95, y, 0.004), (0.45, 2.2, 0.01), M['paint'], '02_TEXTURES')
for i in range(30):
    x = rng.uniform(-2.7, 2.7)
    y = rng.uniform(Y0 + 2, Y1 - 6)
    me = bpy.data.meshes.new('puddle')
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=24, radius=1.0)
    for v in bm.verts:
        v.co.x *= rng.uniform(0.3, 0.9)
        v.co.y *= rng.uniform(0.5, 1.6)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new('puddle', me)
    COL['02_TEXTURES'].objects.link(ob)
    ob.location = (x, y, 0.004)
    ob.rotation_euler.z = rng.uniform(0, math.pi)
    me.materials.append(M['puddle'])

# ---------------------------------------------------------------- buildings
FACADE_X = HALF_ROAD + 1.5
sign_lights = []
for side in (-1, 1):
    y = Y0
    while y < Y1:
        width = rng.uniform(3.0, 4.6)
        depth = rng.uniform(5.0, 7.0)
        height = rng.uniform(6.5, 14.5)
        cy_ = y + width / 2
        cx = side * (FACADE_X + depth / 2)
        face = side * FACADE_X              # facade plane x, faces the road
        out = -side                         # direction from facade toward road
        wall = rng.choice([M['plaster'], M['concrete'], M['tile'], M['concrete']])
        box('building', (cx, cy_, height / 2), (depth, width - 0.06, height), wall)
        # cornice / roof parapet
        box('parapet', (cx + out * 0.05, cy_, height + 0.15), (depth + 0.1, width, 0.3), M['concrete'])
        # upper floor windows
        floors = int((height - 3.2) // 2.9)
        cols = 2 if width < 3.8 else 3
        for f in range(floors):
            z = 3.9 + f * 2.9
            for c in range(cols):
                wy = cy_ + (c - (cols - 1) / 2) * (width / cols)
                lit = rng.random()
                gm = M['win_warm'] if lit < 0.38 else (M['win_cool'] if lit < 0.5 else M['glass'])
                box('window frame', (face + out * 0.04, wy, z), (0.08, 0.95, 1.3), M['metal'])
                box('window pane', (face + out * 0.085, wy, z), (0.02, 0.8, 1.12), gm, '02_TEXTURES')
                if rng.random() < 0.25:   # air conditioner unit
                    box('ac unit', (face + out * 0.3, wy + 0.65 * rng.choice([-1, 1]), z - 0.45),
                        (0.45, 0.7, 0.5), M['ac'], bevel=0.02)
        # ground floor shop
        shop_lit = rng.random() < 0.7
        box('shop front', (face + out * 0.05, cy_, 1.2), (0.06, width * 0.8, 2.0),
            M['win_warm'] if shop_lit else M['glass'], '02_TEXTURES')
        box('shop frame', (face + out * 0.03, cy_, 2.3), (0.1, width * 0.86, 0.25), M['wood'])
        box('awning', (face + out * 0.5, cy_, 2.65), (1.0, width * 0.9, 0.08), M['metal'])
        if shop_lit:
            point_light('shop spill', (face + out * 0.9, cy_, 1.6), 120, (1.0, 0.62, 0.35), 0.8)
        # noren / lanterns
        if rng.random() < 0.45:
            for k in (-0.6, 0.6):
                lan = bpy.data.meshes.new('lantern')
                bm = bmesh.new()
                bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.22)
                for v in bm.verts:
                    v.co.z *= 1.35
                bm.to_mesh(lan)
                bm.free()
                ob = bpy.data.objects.new('paper lantern', lan)
                COL['03_LIGHTS'].objects.link(ob)
                ob.location = (face + out * 0.55, cy_ + k, 2.25)
                lan.materials.append(SIGN_M['red_panel'] if rng.random() < 0.7 else SIGN_M['warm_panel'])
                for poly in lan.polygons:
                    poly.use_smooth = True
        # projecting vertical blade sign (faces the camera, -Y)
        if rng.random() < 0.85:
            ck = rng.choice(PAL[4])
            word = rng.choice(WORDS)
            sh = 0.42 * len(word) + 0.5
            sz = rng.uniform(3.4, min(height - sh / 2 - 0.4, 7.5)) if height > sh + 4 else 3.6
            sx = face + out * 0.62
            sy = cy_ + rng.uniform(-0.8, 0.8)
            dark_panel = rng.random() < 0.5
            box('blade sign', (sx, sy, sz), (0.9, 0.14, sh),
                M['metal'] if dark_panel else SIGN_M[ck + '_panel'], '01_MODEL', 0.015)
            box('blade bracket', (face + out * 0.1, sy, sz + sh / 2 - 0.1), (0.25, 0.05, 0.05), M['metal'])
            tmat = SIGN_M[ck] if dark_panel else SIGN_M['white_text']
            for dy in (-0.075, 0.075):
                rot = (math.pi / 2, 0, 0) if dy < 0 else (math.pi / 2, 0, math.pi)
                text(word, (sx, sy + dy, sz), 0.36, tmat, rot)
            sign_lights.append(point_light('sign glow', (sx + out * 0.4, sy - 0.6, sz),
                                           140, SIGN_RGB[ck], 0.5))
        # flat wall sign facing the road
        if rng.random() < 0.4 and height > 7:
            ck = rng.choice(PAL[4])
            word = rng.choice(WORDS)
            wz = rng.uniform(5.2, height - 1.0)
            box('wall sign', (face + out * 0.06, cy_, wz), (0.08, min(width * 0.8, 0.5 * len(word) + 0.6), 0.75),
                SIGN_M[ck + '_panel'])
            text(word, (face + out * 0.11, cy_, wz), 0.42, SIGN_M['white_text'],
                 (math.pi / 2, 0, -side * math.pi / 2), vertical=False)
        # roof tanks / clutter
        if rng.random() < 0.6:
            box('roof tank', (cx + rng.uniform(-1, 1), cy_, height + 0.9), (1.2, 1.2, 1.2), M['metal'], bevel=0.05)
        y += width
    # vending machines on sidewalk
    for vy in rng.sample(range(int(Y0) + 4, 4, 3), 3):
        vx = side * (FACADE_X - 0.45)
        box('vending machine', (vx, vy, 0.95), (0.75, 1.0, 1.85), M['metal'], bevel=0.03)
        box('vending front', (vx - side * 0.385, vy, 1.1), (0.02, 0.85, 1.35), M['vend'], '03_LIGHTS')
        point_light('vending spill', (vx - side * 0.9, vy, 1.2), 60, (0.8, 0.9, 1.0), 0.6)

# backdrop building closing the street
box('backdrop block', (0, Y1 + 4, 12), (16, 6, 24), M['concrete'])
for r in range(7):
    for c in range(5):
        if rng.random() < 0.45:
            box('far window', (-4 + c * 2, Y1 + 0.95, 3 + r * 2.8), (1.0, 0.05, 1.2),
                rng.choice([M['win_warm'], M['win_cool']]), '02_TEXTURES')

# ---------------------------------------------------------------- poles, lamps, cables
pole_tops = {-1: [], 1: []}
for side in (-1, 1):
    for py in range(int(Y0) + 3, int(Y1), 10):
        py += rng.uniform(-1, 1) + (5 if side > 0 else 0)
        px = side * (HALF_ROAD + 0.35)
        box('utility pole', (px, py, 5.5), (0.24, 0.24, 11), M['concrete'], bevel=0.02)
        for z in (8.6, 9.4):
            box('crossarm', (px, py, z), (1.4, 0.1, 0.1), M['metal'])
        box('transformer', (px - side * 0.3, py, 7.6), (0.4, 0.4, 0.7), M['metal'], bevel=0.03)
        pole_tops[side].append((px, py))
        # street lamp
        lx = px - side * 1.1
        curve('lamp arm', [(px, py, 6.6), (px - side * 0.6, py, 6.9), (lx, py, 6.8)], 0.04, M['metal'], smooth=False)
        box('lamp head', (lx, py, 6.72), (0.5, 0.25, 0.12), M['lamp'], '03_LIGHTS')
        point_light('street lamp', (lx, py, 6.45), 450, (1.0, 0.66, 0.38), 0.35)
# sagging cables between poles along each side and across the street
for side in (-1, 1):
    tops = pole_tops[side]
    for (ax, ay), (bx, by) in zip(tops, tops[1:]):
        for z in (8.6, 9.0, 9.4):
            sag = rng.uniform(0.3, 0.7)
            curve('cable', [(ax, ay, z), ((ax + bx) / 2, (ay + by) / 2, z - sag), (bx, by, z)], 0.012, M['cable'])
for (ax, ay), (bx, by) in zip(pole_tops[-1], pole_tops[1]):
    for z in (9.0, 9.6):
        curve('cross cable', [(ax, ay, z), (0, (ay + by) / 2, z - rng.uniform(0.6, 1.2)), (bx, by, z)], 0.012, M['cable'])

# ---------------------------------------------------------------- worlds (studio for early stages, night sky later)
def make_studio_world():
    w = bpy.data.worlds.new('studio')
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs[0].default_value = (0.55, 0.58, 0.62, 1)
    bg.inputs[1].default_value = 1.1
    return w


def make_sky_world(with_sky):
    w = bpy.data.worlds.new('night sky' if with_sky else 'night flat')
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes['Background']
    if not with_sky:
        bg.inputs[0].default_value = (0.02, 0.022, 0.03, 1)
        bg.inputs[1].default_value = 0.5
        return w
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    e0, e1 = ramp.color_ramp.elements
    e0.position, e0.color = 0.0, (*PAL[1], 1)
    e1.position, e1.color = 0.35, (*PAL[2], 1)
    mid = ramp.color_ramp.elements.new(0.08)
    mid.color = (*[(a + b) / 2 for a, b in zip(PAL[1], PAL[2])], 1)
    nt.links.new(tc.outputs['Generated'], sep.inputs['Vector'])
    nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
    bg.inputs[1].default_value = 0.7
    return w


W_STUDIO = make_studio_world()
W_FLAT = make_sky_world(False)
W_SKY = make_sky_world(True)

# moonlight / sky fill so the alley never goes pitch black
sun_d = bpy.data.lights.new('sky fill', 'SUN')
sun_d.energy = 0.25
sun_d.color = (0.6, 0.7, 1.0)
sun_d.angle = math.radians(8)
sun = bpy.data.objects.new('sky fill', sun_d)
COL['04_SKY'].objects.link(sun)
sun.rotation_euler = (math.radians(55), math.radians(15), math.radians(160))

# atmospheric fog volume
fogm = bpy.data.materials.new('alley mist')
fogm.use_nodes = True
nt = fogm.node_tree
nt.nodes.clear()
o = nt.nodes.new('ShaderNodeOutputMaterial')
v = nt.nodes.new('ShaderNodeVolumePrincipled')
v.inputs['Color'].default_value = (*PAL[3], 1)
v.inputs['Density'].default_value = 0.018 + 0.01 * rng.random()
v.inputs['Anisotropy'].default_value = 0.35
nt.links.new(v.outputs['Volume'], o.inputs['Volume'])
if A.volumetric:
    box('mist volume', (0, -2, 8), (2 * FACADE_X, 44, 16), fogm, '04_SKY')

# compositor: depth mist + glow (cheap stand-in for volumetrics, also adds bloom to neon)
vl0 = scene.view_layers[0]
vl0.use_pass_mist = True
scene.world = W_SKY
W_SKY.mist_settings.start = 4
W_SKY.mist_settings.depth = 60
W_SKY.mist_settings.falloff = 'QUADRATIC'
scene.use_nodes = True
ct = scene.node_tree
ct.nodes.clear()
rl = ct.nodes.new('CompositorNodeRLayers')
comp = ct.nodes.new('CompositorNodeComposite')
glare = ct.nodes.new('CompositorNodeGlare')
glare.glare_type = 'FOG_GLOW'
glare.quality = 'HIGH'
glare.size = 8
glare.mix = 0.0
try:
    glare.threshold = 0.8
except AttributeError:
    pass
mix = ct.nodes.new('CompositorNodeMixRGB')
mix.blend_type = 'MIX'
mist_mul = ct.nodes.new('CompositorNodeMath')
mist_mul.operation = 'MULTIPLY'
mist_mul.inputs[1].default_value = 0.0      # set per stage (0 = no mist)
mix.inputs[2].default_value = (*[c * 0.22 for c in PAL[3]], 1)
ct.links.new(rl.outputs['Image'], glare.inputs['Image'])
ct.links.new(rl.outputs['Mist'], mist_mul.inputs[0])
ct.links.new(mist_mul.outputs[0], mix.inputs['Fac'])
ct.links.new(glare.outputs['Image'], mix.inputs[1])
ct.links.new(mix.outputs['Image'], comp.inputs['Image'])
MIST_AMOUNT = 0.55 + 0.25 * rng.random()

# ---------------------------------------------------------------- rain (falling, looping)
RAIN_H = 12.0
me = bpy.data.meshes.new('rain')
verts, faces = [], []
for i in range(3800):
    x = rng.uniform(-FACADE_X + 0.3, FACADE_X - 0.3)
    y = rng.uniform(-20, 8)
    z = rng.uniform(0, 2 * RAIN_H)
    ln = rng.uniform(0.18, 0.5)
    w = 0.0035
    tilt = 0.06
    b = len(verts)
    verts += [(x - w, y, z), (x + w, y, z), (x + w + tilt, y, z + ln), (x - w + tilt, y, z + ln)]
    faces.append((b, b + 1, b + 2, b + 3))
me.from_pydata(verts, [], faces)
me.materials.append(M['rain'])
rain = bpy.data.objects.new('rain sheet', me)
COL['05_RAIN'].objects.link(rain)
rain.visible_shadow = False
FALL_FRAMES = 30                      # RAIN_H metres in 30 frames = ~9.6 m/s
rain.location.z = 0
rain.keyframe_insert('location', index=2, frame=0)
rain.location.z = -RAIN_H
rain.keyframe_insert('location', index=2, frame=FALL_FRAMES)


def make_linear_cyclic(obj):
    ad = obj.animation_data
    if ad is None or ad.action is None:
        return
    fcs = getattr(ad.action, 'fcurves', None)
    if fcs is None:  # Blender 4.4+ layered actions
        fcs = [fc for layer in ad.action.layers for strip in layer.strips
               for bag in strip.channelbags for fc in bag.fcurves]
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
        fc.modifiers.new('CYCLES')


make_linear_cyclic(rain)

# ripple splashes: small emissive rings that pulse on the ground are expensive to animate;
# the bump noise on the asphalt plus motion-blurred streaks sell the rain at this distance.

# ---------------------------------------------------------------- camera
target = bpy.data.objects.new('camera target', None)
COL['CAMERA'].objects.link(target)
cam_d = bpy.data.cameras.new('alley camera')
cam = bpy.data.objects.new('alley camera', cam_d)
COL['CAMERA'].objects.link(cam)
scene.camera = cam
cam_d.lens = 26
cam_d.sensor_fit = 'VERTICAL'
cam_d.sensor_height = 24
cam_d.clip_end = 300
cam_d.dof.use_dof = True
cam_d.dof.focus_object = target
cam_d.dof.aperture_fstop = 2.8
tc_ = cam.constraints.new('TRACK_TO')
tc_.target = target
tc_.track_axis = 'TRACK_NEGATIVE_Z'
tc_.up_axis = 'UP_Y'

F = A.frames
drift = rng.uniform(-0.6, 0.6)
for frame, (cl, tl) in {
    1: ((drift, -19.0, 1.45), (0.0, 4.0, 4.6)),
    F: ((-drift * 0.5, -9.5, 1.9), (0.3, 12.0, 4.2)),
}.items():
    cam.location = cl
    target.location = tl
    cam.keyframe_insert('location', frame=frame)
    target.keyframe_insert('location', frame=frame)
# gentle handheld sway
for obj, strength in ((cam, 0.025), (target, 0.06)):
    ad = obj.animation_data
    fcs = getattr(ad.action, 'fcurves', None)
    if fcs is None:
        fcs = [fc for layer in ad.action.layers for strip in layer.strips
               for bag in strip.channelbags for fc in bag.fcurves]
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation = 'BEZIER'
            kp.easing = 'EASE_IN_OUT'
        n = fc.modifiers.new('NOISE')
        n.scale = 60
        n.strength = strength
        n.phase = rng.uniform(0, 100)

scene.frame_start = 1
scene.frame_end = F

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'scene.blend'))

# ---------------------------------------------------------------- rendering
vl = scene.view_layers[0]


def show(cnames, world, clay=False):
    for name, c in COL.items():
        on = name in cnames or name == 'CAMERA'
        for ob in c.objects:
            ob.hide_render = not on
    scene.world = world
    vl.material_override = CLAY if clay else None
    sky_on = '04_SKY' in cnames
    mist_mul.inputs[1].default_value = MIST_AMOUNT if sky_on else 0.0
    glare.mix = 0.0 if not clay and '03_LIGHTS' in cnames else -1.0


STAGES = [
    ('01_model', ['01_MODEL'], W_STUDIO, True),
    ('02_texture', ['01_MODEL', '02_TEXTURES'], W_STUDIO, False),
    ('03_lighting', ['01_MODEL', '02_TEXTURES', '03_LIGHTS'], W_FLAT, False),
    ('04_sky', ['01_MODEL', '02_TEXTURES', '03_LIGHTS', '04_SKY'], W_SKY, False),
    ('05_rain', list(COL), W_SKY, False),
]

scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'

if A.still:
    show(list(COL), W_SKY)
    scene.frame_set(A.still)
    scene.render.filepath = os.path.join(OUT, 'test.png')
    bpy.ops.render.render(write_still=True)
    print('[alley] still written', scene.render.filepath)
    sys.exit(0)

if not A.skip_stages:
    scene.frame_set(1)
    for label, cnames, world, clay in STAGES:
        path = os.path.join(OUT, label + '.png')
        if os.path.exists(path):
            continue
        show(cnames, world, clay)
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print('[alley] stage', label)

if not A.skip_anim:
    show(list(COL), W_SKY)
    os.makedirs(os.path.join(OUT, 'frames'), exist_ok=True)
    scene.render.filepath = os.path.join(OUT, 'frames', '####')
    scene.render.use_overwrite = False      # resumable: existing frames are skipped
    scene.render.use_placeholder = True
    bpy.ops.render.render(animation=True)

print('[alley] DONE. Outputs in', OUT)
