"""Episode 5 printed matter (system python + PIL).

  python3 motel_prints.py schedule <TEX>          sun-bleached bus timetable
  python3 motel_prints.py polaroids <TEX>         frame ph_<name>.png renders as aged polaroids -> pol_<name>.png
"""
import os, random, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

FONTS = "/tmp/claude-0/s/511328068471/scratchpad/assets/fonts"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
COND = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
HAND = os.path.join(FONTS, "caveat.ttf")
YEARS = ["1984", "1989", "1993", "1998", "2003", "2009", "2014", "2020"]


def grain(im, amount, seed):
    rnd = random.Random(seed)
    px = im.load()
    w, h = im.size
    for _ in range(w * h // 6):
        x, y = rnd.randrange(w), rnd.randrange(h)
        d = rnd.randint(-amount, amount)
        px[x, y] = tuple(max(0, min(255, c + d)) for c in px[x, y][:3])
    return im


def schedule(tex):
    W, H = 1000, 1300
    im = Image.new("RGB", (W, H), (226, 216, 190))
    d = ImageDraw.Draw(im)
    f1 = ImageFont.truetype(SANS, 92)
    f2 = ImageFont.truetype(COND, 56)
    f3 = ImageFont.truetype(SANS, 150)
    f4 = ImageFont.truetype(COND, 38)
    d.rectangle((0, 0, W, 190), fill=(150, 64, 48))
    d.text((W // 2, 95), "BUS STOP", font=f1, fill=(236, 226, 205), anchor="mm")
    d.text((W // 2, 290), "MORNING BUS", font=f2, fill=(60, 52, 44), anchor="mm")
    d.text((W // 2, 450), "7:00 AM", font=f3, fill=(48, 42, 36), anchor="mm")
    d.text((W // 2, 590), "DAILY", font=f2, fill=(60, 52, 44), anchor="mm")
    y = 700
    for stop, tm in [("DESERT MOTEL", "7:00"), ("DRY WELLS", "7:40"), ("COPPER FLATS", "8:25"), ("TOWN", "9:10")]:
        d.text((120, y), stop, font=f4, fill=(70, 62, 52))
        d.text((W - 120, y), tm, font=f4, fill=(70, 62, 52), anchor="ra")
        d.line((120, y + 52, W - 120, y + 52), fill=(150, 140, 120), width=2)
        y += 80
    d.text((W // 2, 1150), "TIMETABLE VALID FROM JUNE 1986", font=f4, fill=(90, 80, 66), anchor="mm")
    # sun-bleached: lift and wash the colours, uneven fading, water stains, rust from the pins
    im = ImageEnhance.Color(im).enhance(0.45)
    im = ImageEnhance.Contrast(im).enhance(0.55)
    fade = Image.new("L", (W, H), 0)
    fd = ImageDraw.Draw(fade)
    rnd = random.Random(7)
    for _ in range(26):
        x, yy, r = rnd.randrange(W), rnd.randrange(H), rnd.randrange(80, 300)
        fd.ellipse((x - r, yy - r, x + r, yy + r), fill=rnd.randrange(40, 120))
    fade = fade.filter(ImageFilter.GaussianBlur(70))
    im = Image.composite(Image.new("RGB", (W, H), (238, 230, 210)), im, fade)
    st = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(st)
    for _ in range(9):
        x, yy, r = rnd.randrange(W), rnd.randrange(H), rnd.randrange(30, 140)
        sd.ellipse((x - r, yy - r, x + r, yy + r), outline=140, width=6)
    st = st.filter(ImageFilter.GaussianBlur(6))
    im = Image.composite(Image.new("RGB", (W, H), (170, 140, 100)), im, st)
    for (x, yy) in [(40, 40), (W - 40, 40), (40, H - 40), (W - 40, H - 40)]:
        rs = Image.new("L", (W, H), 0)
        ImageDraw.Draw(rs).ellipse((x - 18, yy - 18, x + 18, yy + 120), fill=150)
        rs = rs.filter(ImageFilter.GaussianBlur(14))
        im = Image.composite(Image.new("RGB", (W, H), (120, 70, 40)), im, rs)
    im = grain(im, 10, 3)
    im.save(os.path.join(tex, "schedule.png"))


def polaroid(tex, name, label, age, seed):
    ph = Image.open(os.path.join(tex, f"ph_{name}.png")).convert("RGB")
    s = 880
    ph = ph.resize((s, s), Image.LANCZOS)
    # old instant film: faded, warm, lower contrast, magenta/yellow shift growing with age
    ph = ImageEnhance.Color(ph).enhance(1.0 - 0.45 * age)
    ph = ImageEnhance.Contrast(ph).enhance(1.0 - 0.3 * age)
    r, g, b = ph.split()
    r = r.point(lambda v: min(255, int(v * (1 + 0.06 * age) + 18 * age)))
    g = g.point(lambda v: min(255, int(v * (1 + 0.02 * age) + 10 * age)))
    b = b.point(lambda v: int(v * (1 - 0.18 * age) + 6))
    ph = Image.merge("RGB", (r, g, b))
    vg = Image.new("L", (s, s), 0)
    ImageDraw.Draw(vg).ellipse((-s * 0.3, -s * 0.3, s * 1.3, s * 1.3), fill=255)
    vg = vg.filter(ImageFilter.GaussianBlur(110))
    ph = Image.composite(ph, Image.new("RGB", (s, s), (50, 38, 30)), vg)
    ph = grain(ph, int(8 + 14 * age), seed)
    bw, top, bottom = 60, 60, 250
    W, H = s + 2 * bw, s + top + bottom
    paper = (int(246 - 22 * age), int(244 - 28 * age), int(236 - 46 * age))
    card = Image.new("RGB", (W, H), paper)
    card.paste(ph, (bw, top))
    d = ImageDraw.Draw(card)
    fh = ImageFont.truetype(HAND, 120)
    rnd = random.Random(seed)
    d.text((W // 2 + rnd.randint(-60, 60), top + s + bottom // 2 + 5), label, font=fh, fill=(38, 40, 70), anchor="mm")
    # yellowed edges and fingerprints of time on the card
    ed = Image.new("L", (W, H), 0)
    ImageDraw.Draw(ed).rectangle((0, 0, W, H), outline=255, width=26)
    ed = ed.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * (0.35 + 0.5 * age)))
    card = Image.composite(Image.new("RGB", (W, H), (200, 170, 110)), card, ed)
    card = grain(card, 5, seed + 1)
    card.save(os.path.join(tex, f"pol_{name}.png"))


if __name__ == "__main__":
    what, tex = sys.argv[1], sys.argv[2]
    if what == "schedule":
        schedule(tex)
    else:
        for i, y in enumerate(YEARS):
            if os.path.exists(os.path.join(tex, f"ph_guest{i}.png")):
                polaroid(tex, f"guest{i}", y, (2026 - int(y)) / 42.0, 10 + i)
        if os.path.exists(os.path.join(tex, "ph_family.png")):
            polaroid(tex, "family", "room 7", 0.0, 99)
