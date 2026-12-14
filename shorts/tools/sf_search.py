"""Search Sketchfab (downloadable models) and build a labelled thumbnail sheet.
usage: python sf_search.py "<query>" out.jpg [count] [extra query params]"""
import io, json, sys, urllib.parse, urllib.request
from PIL import Image, ImageDraw, ImageFont

q, out = sys.argv[1], sys.argv[2]
count = int(sys.argv[3]) if len(sys.argv) > 3 else 12
extra = sys.argv[4] if len(sys.argv) > 4 else ""
url = f"https://api.sketchfab.com/v3/search?type=models&downloadable=true&count={count}&q={urllib.parse.quote(q)}&sort_by=-likeCount{extra}"
d = json.load(urllib.request.urlopen(url))
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
cells = []
for m in d.get("results", []):
    th = sorted(m["thumbnails"]["images"], key=lambda i: abs(i["width"] - 320))[0]["url"]
    try:
        im = Image.open(io.BytesIO(urllib.request.urlopen(th).read())).convert("RGB").resize((320, 180))
    except Exception:
        im = Image.new("RGB", (320, 180))
    c = Image.new("RGB", (320, 230), (20, 20, 20))
    c.paste(im, (0, 0))
    dr = ImageDraw.Draw(c)
    lic = (m.get("license") or {}).get("label", "?")
    dr.text((4, 183), f"{len(cells)}: {m['name'][:38]}", font=font, fill=(255, 255, 255))
    dr.text((4, 200), f"{lic[:16]} | {m.get('faceCount')}f | anim {m.get('animationCount')}", font=font, fill=(180, 220, 255))
    dr.text((4, 215), m["uid"], font=font, fill=(150, 150, 150))
    cells.append(c)
    print(len(cells) - 1, m["uid"], m["name"], "|", lic, "|", m.get("faceCount"), "| anim", m.get("animationCount"))
cols = 4
rows = (len(cells) + cols - 1) // cols
sheet = Image.new("RGB", (320 * cols, 230 * max(rows, 1)))
for i, c in enumerate(cells):
    sheet.paste(c, ((i % cols) * 320, (i // cols) * 230))
sheet.save(out, quality=85)
