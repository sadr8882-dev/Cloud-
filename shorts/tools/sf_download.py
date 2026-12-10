"""Download Sketchfab models as glTF and record their licence/author for credits.
usage: python sf_download.py <assets_dir> <uid> [<uid> ...]"""
import io, json, os, sys, urllib.request, zipfile

root = sys.argv[1]
os.makedirs(root, exist_ok=True)
credits_path = os.path.join(root, "credits.json")
credits = json.load(open(credits_path)) if os.path.exists(credits_path) else {}
for uid in sys.argv[2:]:
    out = os.path.join(root, uid)
    if os.path.isdir(out) and any(f.endswith((".gltf", ".glb")) for _, _, fs in os.walk(out) for f in fs):
        print("have", uid)
        continue
    info = json.load(urllib.request.urlopen(f"https://api.sketchfab.com/v3/models/{uid}"))
    dl = json.load(urllib.request.urlopen(f"https://api.sketchfab.com/v3/models/{uid}/download"))
    pick = dl.get("gltf") or dl.get("glb") or dl.get("source")     # some models only offer their source archive
    data = urllib.request.urlopen(pick["url"]).read()
    os.makedirs(out, exist_ok=True)
    if data[:2] == b"PK":
        zipfile.ZipFile(io.BytesIO(data)).extractall(out)
        for d, _, fs in list(os.walk(out)):                          # source archives often nest another zip
            for f in fs:
                if f.endswith(".zip"):
                    zipfile.ZipFile(os.path.join(d, f)).extractall(os.path.join(d, f[:-4]))
    else:
        open(os.path.join(out, "scene.glb"), "wb").write(data)
    if not any(f.endswith((".gltf", ".glb")) for _, _, fs in os.walk(out) for f in fs):
        print("WARNING no gltf/glb in", uid, "(source format needs another importer)")
    credits[uid] = dict(name=info["name"], author=info["user"]["displayName"], username=info["user"]["username"],
                        license=(info.get("license") or {}).get("label"), url=info["viewerUrl"])
    json.dump(credits, open(credits_path, "w"), indent=1)
    print("ok", uid, info["name"], "|", credits[uid]["license"], "|", round(len(data) / 1e6, 1), "MB")
