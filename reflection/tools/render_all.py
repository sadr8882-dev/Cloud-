# full render, resumable: blender -b film.blend -P tools/render_all.py -- OUT_DIR [scale spp first last]
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]
out = a[0]; sc = float(a[1]) if len(a) > 1 else .8; spp = int(a[2]) if len(a) > 2 else 10
s = bpy.context.scene
f0 = int(a[3]) if len(a) > 3 else s.frame_start; f1 = int(a[4]) if len(a) > 4 else s.frame_end
s.render.resolution_percentage = int(sc * 100); s.cycles.samples = spp; s.render.use_persistent_data = True
os.makedirs(out, exist_ok=True)
for f in range(f0, f1 + 1):
    p = f'{out}/f_{f:05d}.jpg'
    if os.path.exists(p) and os.path.getsize(p) > 0: continue
    s.frame_set(f); s.render.filepath = p; t0 = time.time()
    bpy.ops.render.render(write_still=True); print('FRAME', f, round(time.time() - t0, 1), flush=True)
