# Download the CC0 Poly Haven textures and HDRI used by THE GATE.  usage: python3 tools/fetch_assets.py  (from gate/)
import json, os, urllib.request
UA = {'User-Agent': 'film-asset-fetch/1.0'}
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
TEX = ['leafy_grass', 'cliff_side', 'cobblestone_floor_04', 'brown_planks_05', 'clay_roof_tiles_02',
       'castle_wall_slates', 'plastered_wall_04', 'dark_rock', 'rock_face']
HDRI = ['kloppenheim_02_puresky']
def get(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0: return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA)) as r, open(path, 'wb') as f: f.write(r.read())
def api(i): return json.load(urllib.request.urlopen(urllib.request.Request(f'https://api.polyhaven.com/files/{i}', headers=UA)))
for t in TEX:
    d = api(t)
    for k, short in [('Diffuse', 'diff'), ('nor_gl', 'nor'), ('Rough', 'rough')]:
        if k in d: get(d[k]['1k']['jpg']['url'], f'{A}/tex/{t}/{short}.jpg')
    print('tex', t)
for h in HDRI:
    get(api(h)['hdri']['2k']['hdr']['url'], f'{A}/hdri/{h}.hdr'); print('hdri', h)
