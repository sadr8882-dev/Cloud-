#!/usr/bin/env python3
"""Draw the on-screen UI as transparent 1080x1920 PNGs (needs Pillow).

  python3 make_overlays.py <render_dir> <out_dir> [--cta-word FOLDER]

Writes: badge.png, stage_1.png .. stage_8.png, cta.png
Captions use the real numbers from <render_dir>/stats.json.
"""
import argparse
import json
import os
import subprocess

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
ORANGE = (217, 119, 87, 255)
PANEL = (24, 24, 27, 214)
BORDER = (255, 255, 255, 34)
WHITE = (255, 255, 255, 255)
GREY = (150, 150, 156, 255)
DIM = (88, 88, 94, 255)


def font(family, size):
    try:
        path = subprocess.run(['fc-match', '-f', '%{file}', family], capture_output=True, text=True).stdout.strip()
        if path:
            return ImageFont.truetype(path, size)
    except (OSError, FileNotFoundError):
        pass
    return ImageFont.load_default(size)


BOLD = lambda s: font('Inter:bold', s)            # noqa: E731
SEMI = lambda s: font('Inter:semibold', s)        # noqa: E731
MONO = lambda s: font('JetBrains Mono:medium', s)  # noqa: E731
MONOB = lambda s: font('JetBrains Mono:bold', s)   # noqa: E731


def canvas():
    return Image.new('RGBA', (W, H), (0, 0, 0, 0))


def pill(img, box, fill=PANEL, radius=None, shadow=True, border=True):
    x0, y0, x1, y1 = box
    r = radius if radius is not None else (y1 - y0) // 2
    if shadow:
        sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 10, x1, y1 + 14), r, fill=(0, 0, 0, 110))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle(box, r, fill=fill, outline=BORDER if border else None, width=2 if border else 0)
    img.alpha_composite(layer)


def text_w(d, s, f):
    return d.textlength(s, font=f)


def progress_bar(img, k, n=8):
    d = ImageDraw.Draw(img)
    box = (86, 300, 994, 375)
    pill(img, box)
    d = ImageDraw.Draw(img)
    f = MONOB(27)
    cy = (box[1] + box[3]) // 2
    d.text((112, cy), f'{k:02d}', font=f, fill=WHITE, anchor='lm')
    d.text((112 + text_w(d, f'{k:02d}', f), cy), f'/{n:02d}', font=MONO(27), fill=GREY, anchor='lm')
    x0, x1, gap = 226, 966, 12
    seg = (x1 - x0 - gap * (n - 1)) / n
    for i in range(1, n + 1):
        sx = x0 + (i - 1) * (seg + gap)
        col = WHITE if i < k else ORANGE if i == k else DIM
        d.rounded_rectangle((sx, cy - 4, sx + seg, cy + 5), 4, fill=col)


def stage_label(img, k, name, file_, rest):
    d = ImageDraw.Draw(img)
    fname = BOLD(70)
    w = text_w(d, name, fname)
    box = (86, 1272, int(86 + 140 + w + 56), 1418)
    pill(img, box)
    d = ImageDraw.Draw(img)
    cx, cy = 86 + 72, (box[1] + box[3]) // 2
    d.ellipse((cx - 55, cy - 55, cx + 55, cy + 55), fill=ORANGE)
    d.text((cx, cy + 2), str(k), font=BOLD(50), fill=WHITE, anchor='mm')
    d.text((86 + 140, cy + 2), name, font=fname, fill=WHITE, anchor='lm')
    # mono caption
    fm = MONO(27)
    cw = text_w(d, file_ + ' ', fm) + text_w(d, rest, fm)
    cbox = (86, 1442, int(86 + 36 + cw + 36), 1508)
    pill(img, cbox, shadow=False)
    d = ImageDraw.Draw(img)
    cy2 = (cbox[1] + cbox[3]) // 2
    d.text((122, cy2), file_ + ' ', font=fm, fill=ORANGE, anchor='lm')
    d.text((122 + text_w(d, file_ + ' ', fm), cy2), rest, font=fm, fill=WHITE, anchor='lm')


def spark(d, cx, cy, r, col):
    import math
    for i in range(12):
        a = i * math.pi / 6
        rr = r if i % 2 == 0 else r * 0.78
        d.line((cx, cy, cx + rr * math.cos(a), cy + rr * math.sin(a)), fill=col, width=7)
    d.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), fill=col)


def badge(img, left='Claude', right='Blender'):
    box = (86, 300, 994, 462)
    pill(img, box)
    d = ImageDraw.Draw(img)
    f = BOLD(66)
    cy = (box[1] + box[3]) // 2
    wl, wr, wp = text_w(d, left, f), text_w(d, right, f), text_w(d, '+', SEMI(56))
    icon = 64
    total = icon + 28 + wl + 34 + wp + 34 + icon + 28 + wr
    x = (W - total) / 2
    spark(d, x + icon / 2, cy, icon / 2, ORANGE)
    x += icon + 28
    d.text((x, cy + 2), left, font=f, fill=WHITE, anchor='lm')
    x += wl + 34
    d.text((x, cy + 2), '+', font=SEMI(56), fill=GREY, anchor='lm')
    x += wp + 34
    # simple orange ring icon (generic, not a trademark logo)
    d.ellipse((x + 6, cy - 26, x + icon - 6, cy + 26), outline=(240, 140, 40, 255), width=10)
    d.ellipse((x + 22, cy - 10, x + icon - 22, cy + 10), fill=(60, 120, 200, 255))
    x += icon + 28
    d.text((x, cy + 2), right, font=f, fill=WHITE, anchor='lm')


def cta(img, word, sub):
    d = ImageDraw.Draw(img)
    box = (132, 1263, 948, 1422)
    pill(img, box, fill=(30, 26, 28, 222))
    d = ImageDraw.Draw(img)
    cy = (box[1] + box[3]) // 2
    f = SEMI(66)
    fw = BOLD(64)
    ww = text_w(d, word, fw)
    inner = (box[2] - 24 - ww - 96, box[1] + 22, box[2] - 24, box[3] - 22)
    lw = text_w(d, 'Comment', f)
    d.text((inner[0] - 34 - lw, cy + 2), 'Comment', font=f, fill=WHITE, anchor='lm')
    d.rounded_rectangle(inner, (inner[3] - inner[1]) // 2, fill=WHITE)
    d.text(((inner[0] + inner[2]) / 2, cy + 2), word, font=fw, fill=(15, 15, 15, 255), anchor='mm')
    fm = MONO(28)
    sw = text_w(d, sub, fm)
    sbox = (int(W / 2 - sw / 2 - 34), 1452, int(W / 2 + sw / 2 + 34), 1518)
    pill(img, sbox, shadow=False)
    d = ImageDraw.Draw(img)
    d.text((W / 2, (sbox[1] + sbox[3]) / 2), sub, font=fm, fill=WHITE, anchor='mm')


def fmt(n):
    return f'{n:,}'.replace(',', ' ')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('render_dir')
    ap.add_argument('out_dir')
    ap.add_argument('--cta-word', default='FOLDER')
    ap.add_argument('--cta-sub', default='no scans · no downloaded textures · no AI video')
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    st = json.load(open(os.path.join(a.render_dir, 'stats.json')))
    tri = st['triangles']
    tri_s = f'{tri / 1e6:.1f}M' if tri >= 1e6 else f'{tri / 1e3:.0f}K'
    stages = [
        ('Model', 'st_street.py', f"{fmt(st['objects'])} meshes · {tri_s} triangles"),
        ('Color', 'st_blocks.py', f"{st['materials']} materials"),
        ('Texture', 'st_roadmap.py', 'drawn by code · 0 downloads'),
        ('Materials', 'st_real.py', f"{fmt(st['shader_nodes'])} shader nodes"),
        ('Sky', 'st_sky.py', 'procedural clouds'),
        ('Lights', 'st_lights.py', f"{st['lights']} lights · one by one"),
        ('Air', 'st_rays.py', 'haze · sun rays'),
        ('Rain', 'st_water.py', f"{fmt(st['rain_streaks'])} drops · wet asphalt"),
    ]
    for k, (name, f, rest) in enumerate(stages, 1):
        img = canvas()
        progress_bar(img, k)
        stage_label(img, k, name, f, rest)
        img.save(os.path.join(a.out_dir, f'stage_{k}.png'))
    img = canvas()
    badge(img)
    img.save(os.path.join(a.out_dir, 'badge.png'))
    img = canvas()
    cta(img, a.cta_word, a.cta_sub)
    img.save(os.path.join(a.out_dir, 'cta.png'))
    print('overlays ->', a.out_dir)


if __name__ == '__main__':
    main()
