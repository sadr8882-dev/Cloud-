"""blender -b -P inspect_asset.py -- <gltf path> <out.png>  : import, print stats, render a preview."""
import bpy, sys, math
from mathutils import Vector
path, out = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
objs = [o for o in bpy.context.scene.objects]
mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
for o in objs:
    if o.type == "MESH":
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
print("STATS meshes", sum(o.type == "MESH" for o in objs), "armatures", [o.name for o in objs if o.type == "ARMATURE"],
      "actions", [a.name for a in bpy.data.actions][:20], "dims", tuple(round(v, 2) for v in mx - mn), "min", tuple(round(v, 2) for v in mn),
      "mats", len(bpy.data.materials), "imgs", len(bpy.data.images))
for o in objs:
    if o.type == "ARMATURE":
        print("BONES", [b.name for b in o.data.bones][:40])
c = (mn + mx) / 2; r = (mx - mn).length
s = bpy.context.scene
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s.collection.objects.link(cam); s.camera = cam
cam.location = c + Vector((0.8, -1.4, 0.7)).normalized() * r * 1.1
cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.clip_end = r * 10
bpy.ops.object.light_add(type="SUN", rotation=(0.8, 0.2, 0.6)); bpy.context.object.data.energy = 3
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
s.render.engine = "BLENDER_EEVEE_NEXT"; s.eevee.taa_render_samples = 8
s.render.resolution_x = s.render.resolution_y = 480
s.view_settings.view_transform = "AgX"
s.render.filepath = out
bpy.ops.render.render(write_still=True)
