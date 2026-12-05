# Download the CC0 Poly Haven textures/models and the CC BY Sketchfab character used by the film.
# usage: python3 tools/fetch_assets.py   (run from reflection/)
import json, os, urllib.request, subprocess
urllib.request.install_opener(urllib.request.build_opener())
UA = {'User-Agent': 'film-asset-fetch/1.0'}
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
TEX = {  # id: resolution
    'dark_brick_wall': '2k', 'brick_wall_08': '2k', 'red_brick_03': '2k', 'asphalt_03': '2k',
    'concrete_wall_006': '2k', 'concrete_pavement': '2k', 'rusty_metal_02': '1k', 'plastered_wall_04': '1k',
}
MOD = ['street_lamp_01', 'street_lamp_02', 'metal_trash_can', 'trashbag', 'fire_hydrant', 'rollershutter_door',
       'rollershutter_window_01', 'utility_box_01', 'power_box_01', 'industrial_wall_lamp', 'cardboard_box_01',
       'wooden_crate_01', 'modular_pipes', 'street_rat', 'old_tyre', 'barrel_03', 'plastic_crate_01']
HDRI = ['modern_buildings_night']

def get(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0: return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA)) as r, open(path, 'wb') as f: f.write(r.read())

def api(i): return json.load(urllib.request.urlopen(urllib.request.Request(f'https://api.polyhaven.com/files/{i}', headers=UA)))

for t, res in TEX.items():
    d = api(t)
    for k, short in [('Diffuse', 'diff'), ('nor_gl', 'nor'), ('Rough', 'rough'), ('Displacement', 'disp')]:
        if k in d: get(d[k][res]['jpg']['url'], f'{A}/tex/{t}/{short}.jpg')
    print('tex', t)
for m in MOD:
    g = api(m)['gltf']['1k']['gltf']
    get(g['url'], f'{A}/mod/{m}/{m}.gltf')
    for rel, f in g.get('include', {}).items(): get(f['url'], f'{A}/mod/{m}/{rel}')
    print('mod', m)
for h in HDRI:
    get(api(h)['hdri']['1k']['hdr']['url'], f'{A}/hdri/{h}.hdr'); print('hdri', h)

# character (Sketchfab, CC BY 4.0): "Realistic woman walking (animated)" by jungle_jim
w = f'{A}/woman.glb'
if not os.path.exists(w):
    url = json.loads(subprocess.run(['curl', '-s', 'https://api.sketchfab.com/v3/models/d1ce2b8009b8401481408aeecea903d0/download'],
                                    capture_output=True, text=True).stdout)['glb']['url']
    get(url, w)
print('ok')
