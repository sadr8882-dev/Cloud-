# REFLECTION — the timeline. Builds the scene (build.py), then computes every frame in python and bakes it to keyframes.
# usage: blender -b -P shots.py -- [out.blend]
import bpy, math, sys, os, random
from mathutils import Vector, Quaternion, Euler
__file__ = os.path.abspath(__file__) if '__file__' in dir() else '/home/user/Cloud-/reflection/shots.py'
HERE = os.path.dirname(__file__)
exec(open(HERE + '/build.py').read().split("if __name__ == '__main__':")[0])

END = 54.0                      # last rendered second (title card and black are added in post)
NF = int(END * FPS)
LOOP0, LOOPL = 10, 359          # seamless loop inside the source walk
VT = {1: 1.0, 2: 13.6, 3: 27.2, 4: 55.6}   # narration starts (seconds; mirrored in audio/mix.py)

def seg(t, a, b): return 0.0 if t <= a else 1.0 if t >= b else (t - a) / (b - a)
def ease(x): return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k
def lv(a, b, k): return Vector(a).lerp(Vector(b), k)
def nz(t, sd): return math.sin(t * 1.13 + sd * 3.1) * .5 + math.sin(t * .71 + sd * 7.7) * .3 + math.sin(t * 2.33 + sd * 1.9) * .2
def wrap(ph): return LOOP0 + (ph - LOOP0) % LOOPL
QX = lambda a: Quaternion((1, 0, 0), a); QY = lambda a: Quaternion((0, 1, 0), a); QZ = lambda a: Quaternion((0, 0, 1), a)

# ------------------------------------------------------------------ her path: piecewise segments (t0, t1, p0, p1, rate)
PATH = []
def walk_to(t0, p0, p1, speed):
    d = (Vector(p1) - Vector(p0)).length; t1 = t0 + d / speed; PATH.append((t0, t1, Vector(p0), Vector(p1), speed / WALK_SPEED)); return t1
t = walk_to(0.0, (1.4, 26.0), (1.4, 17.1), .71)          # S1-S3: walking past the shop window
STOP1 = t                                                 # ~12.5 s she stops
t = walk_to(15.0, (1.4, 17.1), (.5, 12.0), .92)           # S4: walks on, over the puddle P1
P1_T = t
t = walk_to(t, (.5, 12.0), (-1.9, 7.6), .92)              # to the dark glass on the left
ARRIVE2 = t
RUN0 = 31.9
t = walk_to(RUN0, (-1.5, 7.6), (.2, -.85), 1.45)          # S6: running to the end of the street
TRIP = t

def real_state(t):
    """position (x, y, z), heading (rad, 0 = facing -y), walk rate"""
    for t0, t1, p0, p1, rate in PATH:
        if t0 <= t < t1:
            k = (t - t0) / (t1 - t0); p = p0.lerp(p1, k); d = p1 - p0
            return Vector((p.x, p.y, 0)), math.atan2(d.x, -d.y), rate
    if t < 15.0: return Vector((1.4, 17.1, 0)), 0.0, 0.0
    if t < 30.6:   # at the glass: turn to face it (-x)
        h = lerp(math.atan2(-2.4, 4.4), -math.pi / 2, ease(seg(t, ARRIVE2, ARRIVE2 + .6)))
        return Vector((-1.9, 7.6, 0)), h, 0.0
    if t < RUN0:   # backs away, turns to run
        k = ease(seg(t, 30.6, 31.3)); h = lerp(-math.pi / 2, 0, ease(seg(t, 31.2, 31.9)))
        return Vector((lerp(-1.9, -1.5, k), 7.6, 0)), h, (-.9 if t < 31.3 else 0.0)
    return Vector((.2, -.85, 0)), 0.0, 0.0

def facing(h): return Vector((math.sin(h), -math.cos(h), 0))
def right_of(h): f = facing(h); return Vector((-f.y, f.x, 0)) * -1   # her right-hand side
def head_yaw_to(pos, h, target, lim=1.2):
    d = Vector(target) - (pos + Vector((0, 0, 1.55))); d.z = 0; f = facing(h); r = right_of(h)
    return max(-lim, min(lim, math.atan2(d.dot(r), d.dot(f))))

# ------------------------------------------------------------------ shots: (t0, t1, name, camera fn)
def cam_S1(t):  k = ease(seg(t, 0, 5)); return lv((.2, 15.5, 1.55), (.3, 16.4, 1.5), k), Vector((1.1, 24, 1.25)), 32
def cam_S2(t):  p, h, r = real_state(t); return Vector((-1.2, p.y - .9, 1.45)), Vector((1.7, p.y + .4, 1.2)), 28
def cam_S3(t):  k = ease(seg(t, 9, 15)); return lv((-.6, 14.0, 1.5), (-.2, 14.7, 1.5), k), Vector((2.7, 17.2, 1.3)), 22
def cam_S4(t):  k = ease(seg(t, 15, 22)); return lv((.95, 9.5, .2), (.95, 9.7, .22), k), Vector((.45, 13.6, .55)), 24
def cam_S5a(t): p, h, r = real_state(t); return Vector((p.x + 1.4, p.y + 2.4, 1.65)), Vector((-2.3, 7.4, 1.25)), 26
def cam_S5b(t): k = ease(seg(t, ARRIVE2 + .6, 30.6)); return lv((-.55, 8.35, 1.62), (-.95, 8.05, 1.6), k), Vector((-2.98, 7.35, 1.45)), 34
def cam_S5c(t): k = ease(seg(t, 30.6, 32.5)); return lv((-3.7, 7.62, 1.5), (-3.5, 7.6, 1.5), k), Vector((-1.7, 7.6, 1.48)), 40
def cam_S6a(t): p, h, r = real_state(t); return Vector((p.x + .25, p.y - 1.7, 1.55)), Vector((p.x, p.y, 1.42)), 28
def cam_S6b(t): p, h, r = real_state(t); return Vector((p.x + .45, p.y + 2.4, .5)), Vector((0, -9, .9)), 22
def cam_S6c(t): return Vector((.55, .9, .17)), Vector((.15, -6.0, .25)), 22
def cam_S7a(t): return Vector((.7, -2.8, .14)), Vector((.2, -1.0, .45)), 24
def cam_S7b(t): k = ease(seg(t, TRIP + 1.1, 43.5)); return lv((.3, -3.35, .32), (.28, -3.1, .36), k), Vector((.2, -1.05, 1.0)), 34
def cam_S7c(t): k = ease(seg(t, 43.5, 47.0)); return lv((.66, -3.65, .3), (.5, -3.2, .26), k), lv((.24, -1.6, .08), (.23, -1.58, -.8), k), lerp(27, 58, k)
def cam_S8(t):  k = ease(seg(t, 47, 52.5)); return lv((1.25, -3.35, .42), (1.12, -3.1, .45), k), Vector((.22, -1.45, .55)), 28
def cam_S9(t):
    if t < 53.25: return Vector((.85, -1.2, 1.05)), Vector((.25, -2.1, .1)), 26
    return Vector((0, -6.6, 1.52)), Vector((0, -5.0, 1.52)), 35
SHOTS = [(0, 5, 'S1', cam_S1), (5, 9, 'S2', cam_S2), (9, 15, 'S3', cam_S3), (15, 22, 'S4', cam_S4), (22, ARRIVE2 + .6, 'S5a', cam_S5a),
         (ARRIVE2 + .6, 30.6, 'S5b', cam_S5b), (30.6, 32.5, 'S5c', cam_S5c), (32.5, 34.8, 'S6a', cam_S6a), (34.8, 37.0, 'S6b', cam_S6b),
         (37.0, TRIP, 'S6c', cam_S6c), (TRIP, TRIP + 1.1, 'S7a', cam_S7a), (TRIP + 1.1, 43.5, 'S7b', cam_S7b), (43.5, 47.0, 'S7c', cam_S7c),
         (47.0, 52.5, 'S8', cam_S8), (52.5, END + 1, 'S9', cam_S9)]
def shot_at(t):
    for t0, t1, n, fn in SHOTS:
        if t0 <= t < t1: return n, fn, t0
    return SHOTS[-1][2], SHOTS[-1][3], SHOTS[-1][0]
SHAKE = {'S6a': .035, 'S6b': .03, 'S6c': .01, 'S7a': .02, 'S8': .006, 'S9': .02}

# ------------------------------------------------------------------ faces
BLINK = ('target_16', 'target_28')
def blink(t, sd):
    c = (t + sd) % 3.4; return max(0.0, 1 - abs(c - .1) / .09) if c < .2 else 0.0
FEAR = lambda a: {'target_8': 1.3 * a, 'target_9': 1.3 * a, 'target_10': 1.3 * a, 'target_11': 1.3 * a, 'target_20': 2.0 * a, 'target_26': 2.0 * a, 'target_72': .9 * a, 'target_73': .9 * a}
UNEASE = lambda a: {'target_8': .35 * a, 'target_10': .35 * a, 'target_20': .25 * a, 'target_26': .25 * a}
SMILE = lambda a: {'target_66': 1.6 * a, 'target_67': 1.6 * a, 'target_68': 1.0 * a, 'target_69': 1.0 * a, 'target_20': 1.2 * a, 'target_26': 1.2 * a, 'target_12': .6 * a, 'target_13': .6 * a}
def addx(*ds):
    o = {}
    for d in ds:
        for k, v in d.items(): o[k] = o.get(k, 0) + v
    return o

# ------------------------------------------------------------------ build
def main(out):
    s = reset(); make_materials(); build_street(); build_shop(); build_windows(); build_props(); build_world(); build_lights(); rain = build_rain()
    puddle('P1', .5, 12.0, 1.1, 1); puddle('P2', .2, -2.0, 1.3, 2)
    render_settings(s, (540, 960), 14); s.render.use_persistent_data = True
    s.frame_start, s.frame_end = 0, NF - 1
    real = load_woman('real'); mirror = load_woman('mirror'); ghost = load_woman('ghost')
    set_visibility(real, camera=True, glossy=False); set_visibility(mirror, camera=False, glossy=True, shadow=False); set_visibility(ghost, camera=True, glossy=False)
    # extra lights: a cold bounce from the water for the finale, and a light under the ghost's face
    def area(name, loc, rot, energy, col, size):
        l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.color = col; l.size = size
        o = bpy.data.objects.new(name, l); o.location = loc; o.rotation_euler = rot; s.collection.objects.link(o); return o
    bounce = area('bounce', (.2, -2.3, .05), (math.radians(145), 0, 0), 0, (.45, .6, 1.0), 1.4)
    under = area('under', (0, -5.9, .6), (math.radians(160), 0, 0), 0, (.5, .7, 1.0), .6)
    # sparks burst for the dying lamp at y=30
    em = box('spark_emitter', (.1, .1, .1), (-W + .45, 30, 3.45)); em.hide_render = False
    sp = bpy.data.materials.new('spark'); nt = nodes(sp); e = node(nt, 'ShaderNodeEmission'); e.inputs['Color'].default_value = (1, .55, .2, 1); e.inputs['Strength'].default_value = 60
    o = node(nt, 'ShaderNodeOutputMaterial'); link(nt, e.outputs[0], o.inputs[0])
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.012, location=(0, -60, -60), segments=6, ring_count=4); dot = bpy.context.object; dot.data.materials.append(sp); dot.scale = (3.5, 1, 1)
    em.data.materials.append(sp)
    ps = em.modifiers.new('sparks', 'PARTICLE_SYSTEM').particle_system; st = ps.settings
    T_SPARK = 21.3
    st.count = 160; st.frame_start = T_SPARK * FPS; st.frame_end = T_SPARK * FPS + 3; st.lifetime = 24; st.normal_factor = 2.5; st.factor_random = 2.0
    st.render_type = 'OBJECT'; st.instance_object = dot; st.use_rotations = True; st.rotation_mode = 'VEL'; st.effector_weights.gravity = 1.0
    em.show_instancer_for_render = False
    # camera
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam
    cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36; cam.data.clip_start = .03

    frames = list(range(NF)); T = [f / FPS for f in frames]
    # ---------------- her
    phase = []; ph = 30.0
    rl, rr, rtw, rex = [], [], [], []
    for t in T:
        p, h, rate = real_state(t); ph += rate; phase.append(wrap(ph))
        tw = {}; z = 0.0; pitch = 0.0
        yaw = 0.0
        if 13.2 <= t < 15.0: yaw = -.75 * ease(seg(t, 13.2, 13.9)) * (1 - ease(seg(t, 14.6, 15.0)))       # looks at the shop glass
        if 5.6 <= t < 7.4: yaw = -.45 * math.sin(math.pi * seg(t, 5.6, 7.4))                                 # a glance in S2
        if 22.5 <= t < 24.5: yaw = .35 * math.sin(math.pi * seg(t, 22.5, 24.5))
        if 34.8 <= t < 36.4: yaw = .7 * math.sin(math.pi * seg(t, 34.8, 36.4))                               # looks back while running
        tw['Head'] = QY(yaw) @ QX(.06 * math.sin(t * 1.9))
        breath = 1.0 + (2.2 if t > 26.6 else 0) + (1.5 if t > RUN0 else 0)
        tw['Spine02'] = QX(.012 * breath * math.sin(t * 2.4 * min(breath, 2.4)))
        if RUN0 <= t < TRIP: tw['Spine01'] = QX(.22); tw['Head'] = tw['Head'] @ QX(-.12)
        ex = UNEASE(seg(t, 13.6, 14.2))
        if t >= 26.6: ex = addx(UNEASE(1), FEAR(ease(seg(t, 28.4, 29.4))))
        if t >= RUN0: ex = FEAR(1)
        if t >= TRIP:   # fallen: kneeling over the puddle, leaning down (legs stay out of frame)
            k = ease(seg(t, TRIP + .1, TRIP + .45)); z = -.42 * k; pitch = 0.0
            lean = .45 * k; phase[-1] = 31.0   # kneeling: knees down, shins behind
            tw['L_Thigh_'] = QX(.3 * k); tw['R_Thigh_'] = QX(.3 * k); tw['L_Calf_'] = QX(-1.75 * k); tw['R_Calf_'] = QX(-1.75 * k); tw['Waist'] = QX(.2 * k)
            if t > 49.3: lean -= .5 * ease(seg(t, 49.3, 49.9)); pitch -= .25 * ease(seg(t, 49.3, 49.9))   # recoils from the hand
            tw['Spine01'] = QX(lean); tw['Head'] = QX(.5 * k - (.35 * ease(seg(t, 49.3, 49.9)) if t > 49.3 else 0)) @ QZ(.04 * math.sin(t * 7) * k)
            ex = FEAR(1)
        for b in BLINK: ex[b] = ex.get(b, 0) + blink(t, .3)
        rl.append((p.x, p.y, z)); rr.append((pitch, 0, h)); rtw.append(tw); rex.append(ex)
    bake_object(real['ctrl'], frames, rl, rr); bake_body(real, frames, phase, rtw); bake_face(real, frames, rex)

    # ---------------- the reflection (visible only in mirrors and puddles)
    D = 15   # frames of delay in S3
    ml, mr, mph, mtw, mex = [], [], [], [], []
    stand_end = (0.0, -9.5)
    for f, t in enumerate(T):
        src = f
        if 9.0 <= t < 15.0: src = max(0, f - D)
        p = Vector(rl[src]); h = rr[src][2]; ph_ = phase[src]; tw = dict(rtw[src]); ex = dict(rex[src]); pitch = rr[src][0]
        if 20.6 <= t < 22.0:      # it stays behind in the puddle P1, frozen mid-step, and slowly turns its head to the camera
            fz = int(20.6 * FPS); p = Vector(rl[fz]); h = rr[fz][2]; ph_ = phase[fz]; tw = {'Head': QY(head_yaw_to(p, h, (.95, 9.5, .2)) * ease(seg(t, 20.8, 21.8)))}; ex = SMILE(ease(seg(t, 21.2, 21.9)))
        if ARRIVE2 + .6 <= t < 32.5:  # at the dark glass: it turns its head to the camera's mirror image and smiles, she does not
            c, _, _ = cam_S5b(t); cm = Vector((2 * (-W + .04) - c.x, c.y, c.z))
            p = Vector((-1.9, 7.6, 0)); h = -math.pi / 2; ph_ = phase[int(ARRIVE2 * FPS) + 20]
            tw = {'Head': QY(head_yaw_to(p, h, cm, 1.3) * ease(seg(t, 27.4, 28.7))) @ QZ(-.12 * ease(seg(t, 28.7, 29.6)))}
            ex = SMILE(ease(seg(t, 28.6, 29.3)))
        if 32.5 <= t < TRIP:      # it waits at the end of the street, facing her
            p = Vector((stand_end[0], stand_end[1], 0)); h = math.pi; ph_ = phase[int(25.0 * FPS)]; tw = {'Head': QX(-.05)}; ex = SMILE(1)
        if TRIP <= t < 47.0:      # in the puddle under her face: the same pose, but smiling
            ex = SMILE(ease(seg(t, 44.6, 45.4))); tw['Head'] = tw.get('Head', Quaternion()) @ QZ(-.18 * ease(seg(t, 44.6, 45.6)))
            for b in BLINK: ex[b] = 0
        if t >= 47.0: p = Vector((0, -40, -5))
        ml.append((p.x, p.y, p.z if len(p) > 2 else 0)); mr.append((pitch, 0, h)); mph.append(ph_); mtw.append(tw); mex.append(ex)
    bake_object(mirror['ctrl'], frames, ml, mr); bake_body(mirror, frames, mph, mtw); bake_face(mirror, frames, mex)

    # ---------------- the ghost: the hand from the puddle and the face (camera visible)
    gl, gr, gph, gtw, gex, ghide = [], [], [], [], [], []
    for t in T:
        tw = {}; ex = SMILE(1); hide = 1.0; p = (0, -40, -5); h = 0.0
        if 48.2 <= t < 53.25:
            rise = ease(seg(t, 48.8, 51.6)); lunge = ease(seg(t, 52.6, 53.2))
            p = (.28, -2.05, -2.42 + .62 * rise + .9 * lunge); h = math.pi; hide = 0.0
            tw = {'R_Upperarm': QZ(-2.75), 'R_Forearm': QZ(-.25 + .2 * math.sin(t * 3)), 'R_Hand': QX(.3 * math.sin(t * 2.2))}
        if 53.25 <= t < 54.0:
            k = ease(seg(t, 53.25, 53.85)); p = (0, lerp(-4.2, -5.75, k), 0); h = 0.0; hide = 0.0
            tw = {'Head': QX(-.08) @ QZ(-.2)}
        gl.append(p); gr.append((0, 0, h)); gph.append(LOOP0 + 20); gtw.append(tw); gex.append(ex); ghide.append(hide)
    bake_object(ghost['ctrl'], frames, gl, gr); bake_body(ghost, frames, gph, gtw); bake_face(ghost, frames, gex)
    for o in ghost['meshes'] + ghost['clothes']:
        if not o.hide_render: bake_object(o, frames, extra=[('hide_render', 0, ghide)])

    # ---------------- camera, lights, puddles, glass, rain
    cl, cr, lens = [], [], []
    for t in T:
        name, fn, t0 = shot_at(t); loc, tgt, ln = fn(t); loc = Vector(loc); tgt = Vector(tgt)
        a = SHAKE.get(name, .004)
        loc += Vector((nz(t * 6, 1), nz(t * 6, 2), nz(t * 6, 3))) * a
        q = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
        q.x += nz(t * 1.3, 4) * .004; q.y += nz(t * 1.1, 5) * (.006 + a * .3)
        cl.append(tuple(loc)); cr.append(tuple(q)); lens.append(ln)
    bake_object(cam, frames, cl, cr)
    cb = channelbag(cam.data, 'lens'); write_fc(cb, 'lens', 0, frames, lens)
    # lamps: y=44 and y=30 die behind her in S4 (sparks on the second), y=16 flickers and dies when she runs, y=2 stutters at the end
    def lamp_level(y, t):
        if y == 44: return 0.0 if t > 20.8 else 1.0
        if y == 30: return 0.0 if t > T_SPARK + .08 else (3.0 if t > T_SPARK - .05 else (0.15 if 21.0 < t < 21.15 else 1.0))
        if y == 16: return 0.0 if t > 32.0 else (.2 + .8 * (math.sin(t * 37) > -.2) if 26.6 < t < 32 else 1.0)
        if y == 2:
            if 47.0 < t < 54: return .25 + .75 * (math.sin(t * 23) * math.sin(t * 7.1) > -.15)
            return 1.0
        return 1.0
    for l, e, base, cone in LAMPS:
        y = int(l.name.split('_')[1]) if l.name.split('_')[1].lstrip('-').isdigit() else 0
        lv_ = [lamp_level(y, t) for t in T]
        cb = channelbag(l, 'lamp_' + l.name); write_fc(cb, 'energy', 0, frames, [base * v for v in lv_])
        mt = e.id_data; cb = channelbag(mt, 'bulb_' + l.name.replace('.', '_')); write_fc(cb, f'nodes["{e.name}"].inputs[1].default_value', 0, frames, [40 * v for v in lv_])
        bake_object(cone, frames, extra=[('hide_render', 0, [1.0 if v < .05 else 0.0 for v in lv_])])
    cb = channelbag(bounce.data, 'bounce'); write_fc(cb, 'energy', 0, frames, [230.0 * seg(t, TRIP + 1.0, TRIP + 1.2) for t in T])
    cb = channelbag(under.data, 'under'); write_fc(cb, 'energy', 0, frames, [60.0 if t >= 53.25 else 0.0 for t in T])
    P2 = PUDDLES['P2']; mt = P2['mat'].node_tree; cb = channelbag(mt, 'p2')
    write_fc(cb, f'nodes["{P2["disturb"].name}"].outputs[0].default_value', 0, frames, [(.15 * seg(t, TRIP, TRIP + .3) * (1 - seg(t, TRIP + .3, TRIP + 2)) + 1.2 * ease(seg(t, 47.4, 49.0))) for t in T])
    # the left glass is hidden for the reverse shot from inside the empty shop
    bake_object(SHOP['glass2'], frames, extra=[('hide_render', 0, [1.0 if 30.6 <= t < 32.5 else 0.0 for t in T])])
    s.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print('SAVED', out, 'frames', NF, 'STOP1', STOP1, 'P1_T', P1_T, 'ARRIVE2', ARRIVE2, 'TRIP', TRIP)

if __name__ == '__main__':
    main(sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else HERE + '/film.blend')
