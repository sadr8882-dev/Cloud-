# Draws the Roblox-style face decals (transparent PNGs) for Kai, old Kai and the knight.  usage: python3 tools/faces.py
import os, math
from PIL import Image, ImageDraw
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'faces'); os.makedirs(OUT, exist_ok=True)
S = 512
INK = (22, 18, 20, 255)

def eyes(d, kind, col=INK, dy=0, glow=None):
    for sx in (-1, 1):
        cx, cy = S / 2 + sx * 92, 210 + dy
        if kind == 'oval':
            d.ellipse([cx - 30, cy - 46, cx + 30, cy + 46], fill=col)
            d.ellipse([cx - 16 + sx * 4, cy - 34, cx + 2 + sx * 4, cy - 12], fill=(255, 255, 255, 255))
        elif kind == 'wide':   # white eye with a small pupil
            d.ellipse([cx - 44, cy - 54, cx + 44, cy + 54], fill=(255, 255, 255, 255), outline=col, width=9)
            d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=col)
        elif kind == 'narrow':  # focused, slightly squinted
            d.ellipse([cx - 30, cy - 30, cx + 30, cy + 36], fill=col)
            d.ellipse([cx - 14 + sx * 4, cy - 20, cx + 2 + sx * 4, cy - 4], fill=(255, 255, 255, 255))
            d.polygon([(cx - 40, cy - 40), (cx + 40, cy - 40), (cx + 40, cy - 16 - sx * 14), (cx - 40, cy - 16 + sx * 14)], fill=(0, 0, 0, 0))
        elif kind == 'closed':
            d.arc([cx - 34, cy - 20, cx + 34, cy + 30], 200, 340, fill=col, width=12)
        elif kind == 'tired':
            d.ellipse([cx - 28, cy - 30, cx + 28, cy + 38], fill=col)
            d.rectangle([cx - 40, cy - 40, cx + 40, cy - 6], fill=(0, 0, 0, 0))
            d.line([(cx - 34, cy - 6), (cx + 34, cy - 6)], fill=col, width=9)
        elif kind == 'red':
            d.ellipse([cx - 32, cy - 40, cx + 32, cy + 40], fill=glow)
            d.ellipse([cx - 10, cy - 24, cx + 10, cy + 24], fill=(255, 235, 200, 255))

def brows(d, a, dy=0, col=INK, w=16):
    """a > 0: angry (inner ends down); a < 0: worried (inner ends up)"""
    for sx in (-1, 1):
        cx, cy = S / 2 + sx * 92, 128 + dy
        x0, x1 = cx - sx * 44, cx + sx * 44          # inner -> outer
        d.line([(x0, cy + a * 22), (x1, cy - a * 22)], fill=col, width=w)

def mouth(d, kind, col=INK):
    cx, cy = S / 2, 360
    if kind == 'smile':  d.arc([cx - 70, cy - 60, cx + 70, cy + 30], 20, 160, fill=col, width=12)
    if kind == 'grin':
        d.chord([cx - 80, cy - 50, cx + 80, cy + 60], 0, 180, fill=col); d.rectangle([cx - 62, cy + 5, cx + 62, cy + 22], fill=(255, 255, 255, 255))
    if kind == 'flat':   d.line([(cx - 50, cy), (cx + 50, cy)], fill=col, width=12)
    if kind == 'frown':  d.arc([cx - 60, cy, cx + 60, cy + 70], 200, 340, fill=col, width=12)
    if kind == 'o':      d.ellipse([cx - 30, cy - 30, cx + 30, cy + 40], fill=col)
    if kind == 'gasp':
        d.ellipse([cx - 44, cy - 34, cx + 44, cy + 56], fill=col); d.rectangle([cx - 30, cy - 30, cx + 30, cy - 18], fill=(255, 255, 255, 255))
    if kind == 'teeth':  # gritted
        d.rounded_rectangle([cx - 70, cy - 26, cx + 70, cy + 26], 10, fill=(255, 255, 255, 255), outline=col, width=9)
        for x in (-35, 0, 35): d.line([(cx + x, cy - 24), (cx + x, cy + 24)], fill=col, width=5)
        d.line([(cx - 68, cy), (cx + 68, cy)], fill=col, width=5)
    if kind == 'yell':
        d.chord([cx - 80, cy - 70, cx + 80, cy + 90], 0, 180, fill=col)
        d.rectangle([cx - 66, cy + 6, cx + 66, cy + 22], fill=(255, 255, 255, 255))
        d.chord([cx - 40, cy + 50, cx + 40, cy + 86], 180, 360, fill=(200, 70, 80, 255))
    if kind == 'weak':   d.arc([cx - 50, cy - 30, cx + 50, cy + 20], 25, 155, fill=col, width=10)

def old_marks(d):
    d.line([(S / 2 + 60, 120), (S / 2 + 130, 300)], fill=(150, 60, 55, 230), width=12)          # scar across the right eye
    import random; R = random.Random(3)
    for i in range(500):                                                                      # stubble on the jaw
        x, y = R.uniform(70, S - 70), R.uniform(300, 500)
        if ((x - S / 2) / 190) ** 2 + ((y - 300) / 200) ** 2 < 1 and abs(x - S / 2) + (360 - y) * 1.5 > 70:
            d.ellipse([x - 2.5, y - 2.5, x + 2.5, y + 2.5], fill=(80, 75, 75, 140))
    d.line([(S / 2 - 150, 300), (S / 2 - 120, 320)], fill=(120, 80, 60, 120), width=5)        # wrinkles
    d.line([(S / 2 + 150, 300), (S / 2 + 120, 320)], fill=(120, 80, 60, 120), width=5)

FACES = {
    'neutral':    dict(e='oval', b=0.0, m='smile'),
    'blink':      dict(e='closed', b=0.0, m='smile'),
    'worried':    dict(e='oval', b=-.7, m='frown'),
    'shock':      dict(e='wide', b=-1.0, m='gasp', bdy=-14),
    'scared':     dict(e='wide', b=-.9, m='o'),
    'determined': dict(e='narrow', b=.9, m='flat'),
    'grit':       dict(e='narrow', b=1.0, m='teeth'),
    'yell':       dict(e='narrow', b=1.1, m='yell'),
    'hurt':       dict(e='closed', b=-.8, m='teeth'),
}
OLD = {
    'old_tired':  dict(e='tired', b=-.4, m='weak'),
    'old_pain':   dict(e='closed', b=-.9, m='teeth'),
    'old_smile':  dict(e='tired', b=-.6, m='weak'),
}
def draw(name, f, old=False, glow=None):
    im = Image.new('RGBA', (S, S)); d = ImageDraw.Draw(im)
    if old: old_marks(d)
    eyes(d, f['e'], glow=glow); brows(d, f['b'], f.get('bdy', 0), col=(200, 200, 200, 255) if old else INK); mouth(d, f['m'])
    im.save(f'{OUT}/{name}.png')
for k, f in FACES.items(): draw(k, f)
for k, f in OLD.items(): draw(k, f, old=True)
draw('evil', dict(e='red', b=1.2, m='flat'), glow=(255, 40, 30, 255))
print('faces', len(os.listdir(OUT)))
