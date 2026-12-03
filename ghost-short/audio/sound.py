"""Синтез звука для шорта «Жилец»: эмбиент, SFX и музыка, всё сгенерировано кодом.
Время событий = кадр / 30 (совпадает с scene.html). Микс: музыка +3 дБ, SFX -6 дБ."""
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

SR = 48000
DUR = 50.0
n = int(SR * DUR)
rng = np.random.default_rng(7)
t = np.arange(n) / SR
fr = lambda f: f / 30.0


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], 'bandpass', fs=SR, output='sos'), x)


def lp(x, hi, order=2):
    return sosfilt(butter(order, hi, 'lowpass', fs=SR, output='sos'), x)


def hp(x, lo, order=2):
    return sosfilt(butter(order, lo, 'highpass', fs=SR, output='sos'), x)


def env(length, a, d):
    i = np.arange(length) / SR
    return np.minimum(1, i / max(a, 1e-4)) * np.exp(-i / d)


def put(buf, at, sig, gain=1.0):
    s = int(at * SR)
    e = min(n, s + len(sig))
    if s < n:
        buf[s:e] += sig[:e - s] * gain


def seg(a, b, fade=0.3):
    """Gain curve: 1 between a and b seconds, with fades."""
    g = np.clip((t - a) / fade, 0, 1) * np.clip((b - t) / fade, 0, 1)
    return g


def noise(sec):
    return rng.standard_normal(int(sec * SR))


music = np.zeros(n)
sfx = np.zeros(n)

# ---------- ambience ----------
drone = (np.sin(2 * np.pi * 55 * t) + .7 * np.sin(2 * np.pi * 55.4 * t) + .5 * np.sin(2 * np.pi * 82.6 * t))
drone *= .5 + .5 * np.sin(2 * np.pi * .07 * t)
drone_g = np.clip(t / 3, 0, 1) * (1 - seg(fr(850), fr(1090), .1) * .6) * (1 - seg(fr(1468), 50, .02))
music += drone * drone_g * .10
wind = lp(noise(DUR)[:n], 400) * (.6 + .4 * np.sin(2 * np.pi * .11 * t + 1))
sfx += wind * .05 * (1 - seg(fr(1468), 50, .02))
rain = hp(noise(DUR)[:n], 1500)
rain_g = seg(0, fr(150), .3) * .22 + seg(fr(150), fr(760), .3) * .05 + seg(fr(1180), fr(1300), .3) * .03
sfx += rain * rain_g
# thunder after the lightning
th = lp(noise(4), 160, 4) * env(int(4 * SR), .25, 1.1)
put(sfx, fr(50), th, 2.2)

# ---------- footsteps (S2) ----------
for k, f in enumerate([170, 195, 220, 245, 270]):
    thump = lp(noise(.35), 140, 3) * env(int(.35 * SR), .004, .07)
    knock = bp(noise(.12), 300, 900) * env(int(.12 * SR), .001, .025)
    put(sfx, fr(f) - .03, thump, 2.6)
    put(sfx, fr(f) - .03, knock, .8)
    if k in (1, 3):  # floorboard creak
        cl = int(.45 * SR)
        ph = np.cumsum(220 + 60 * np.sin(np.linspace(0, 6, cl))) / SR
        cr = np.sign(np.sin(2 * np.pi * ph)) * env(cl, .05, .2)
        put(sfx, fr(f) + .08, bp(cr, 300, 2000), .10)

# ---------- mug scrape + light flicker (S3) ----------
a, b = fr(322), fr(378)
L = int((b - a) * SR)
scr = bp(noise(b - a), 900, 3500) * (0.6 + 0.4 * np.abs(np.sin(np.linspace(0, 40, L))))
scr *= np.minimum(1, np.minimum(np.arange(L), L - np.arange(L)) / (0.08 * SR))
put(sfx, a, scr, .5)
for f in range(330, 396, 2):
    on = (np.sin((f // 2) * 7.3 * 127.1 + 11 * 127.1 + 311.7) * 43758.5453) % 1 > .45
    if not on:
        bz = int(2 / 30 * SR)
        tt = np.arange(bz) / SR
        sig = np.sign(np.sin(2 * np.pi * 120 * tt)) * .5 + bp(noise(2 / 30), 2000, 6000)
        put(sfx, fr(f), sig, .12)

# ---------- camcorder (S4, S6) ----------
def beep(freq=2200, sec=.12):
    tt = np.arange(int(sec * SR)) / SR
    return np.sin(2 * np.pi * freq * tt) * env(len(tt), .003, .06)
put(sfx, fr(482), beep(), .35)
put(sfx, fr(482) + .14, beep(2600), .25)
put(sfx, fr(790), beep(1800, .1), .3)
whirr = bp(noise(1.2), 500, 1400) * (0.6 + .4 * np.sin(2 * np.pi * 30 * np.arange(int(1.2 * SR)) / SR))
put(sfx, fr(795), whirr * env(len(whirr), .1, .5), .12)

# ---------- S5 shout tension, lamp crash, door slam ----------
a, b = fr(586), fr(675)
riser = bp(noise(b - a), 200, 3000) * np.linspace(0, 1, int((b - a) * SR)) ** 2
put(sfx, a, riser, .25)


def crash(muffle=False):
    s = bp(noise(1.2), 1500, 9000) * env(int(1.2 * SR), .001, .18)
    tink = sum(np.sin(2 * np.pi * f0 * np.arange(int(.8 * SR)) / SR) * env(int(.8 * SR), .001, .12) * rng.uniform(.2, .6)
               for f0 in rng.uniform(2500, 6000, 7))
    body = lp(noise(.6), 200) * env(int(.6 * SR), .002, .12)
    x = np.zeros(int(1.2 * SR))
    x += s * .8
    x[:len(tink)] += tink * .5
    x[:len(body)] += body * 2.5
    return lp(x, 1200) * 1.6 if muffle else x


def slam(muffle=False):
    x = lp(noise(1.5), 120, 4) * env(int(1.5 * SR), .002, .35) * 4
    x += bp(noise(1.5), 200, 1500) * env(int(1.5 * SR), .001, .05) * 1.2
    return lp(x, 600) * 1.3 if muffle else x
put(sfx, fr(675), crash(), 1.0)
put(sfx, fr(718), slam(), 1.0)

# ---------- S7 / S10 tape hiss + glitches ----------
hiss = hp(noise(DUR)[:n], 3000)
sfx += hiss * (seg(fr(850), fr(1090), .05) + seg(fr(1300), fr(1400), .05)) * .06
put(sfx, fr(850), bp(noise(.35), 300, 6000) * env(int(.35 * SR), .001, .12), .8)
put(sfx, fr(925), crash(True), 1.0)
put(sfx, fr(994), slam(True), 1.0)
for f in range(1300, 1390):
    if (np.sin((f + 300) * 11.3) * 43758.5453) % 1 > .93:
        put(sfx, fr(f), bp(noise(.08), 800, 8000), .5)
put(sfx, fr(1390), bp(noise(10 / 30), 300, 9000), 1.0)

# ---------- S8 heartbeat + reveal string ----------
for i, at in enumerate(np.arange(fr(1095), fr(1180), .8)):
    for d, g in ((0, 1.0), (.16, .7)):
        hb = lp(noise(.25), 90, 4) * env(int(.25 * SR), .005, .06)
        put(sfx, at + d, hb, 4.0 * (0.6 + i * .1))

# ---------- music: piano motif, string swells, final boom ----------
def piano(freq, sec=3.0):
    tt = np.arange(int(sec * SR)) / SR
    x = sum(np.sin(2 * np.pi * freq * h * tt) / h ** 1.6 * np.exp(-tt * (1.2 + h * .7)) for h in range(1, 7))
    return x * np.minimum(1, tt / .004)
NOTE = lambda m: 440 * 2 ** ((m - 69) / 12)
motif = [(0.6, 57), (2.0, 60), (3.4, 64), (4.6, 63), (6.6, 57), (8.0, 60), (9.4, 63), (12.0, 56),
         (14.0, 57), (15.4, 60), (16.8, 64), (18.2, 63)]
for at, m in motif:
    put(music, at, piano(NOTE(m)), .22)


def string(freqs, a, b, curve=1.0):
    L = int((b - a) * SR)
    tt = np.arange(L) / SR
    x = sum(np.sin(2 * np.pi * f0 * tt + 4 * np.sin(2 * np.pi * 5.2 * tt) / f0 * 20) for f0 in freqs)
    g = np.linspace(0, 1, L) ** curve
    g *= np.minimum(1, (L - np.arange(L)) / (.4 * SR))
    put(music, a, lp(x * g, 3000), .08)
string([220, 233.1, 329.6], fr(586), fr(680), 2)
string([440, 466.2, 622.3, 880], fr(1100), fr(1190), 1.5)
# music-box in the mirror scene (detuned)
for i, m in enumerate([81, 76, 72, 77, 76, 71, 69]):
    put(music, fr(1185) + i * .55, piano(NOTE(m) * 1.012, 2.0), .12)
# final: reverse swell into the boom, then silence
a, b = fr(1420), fr(1468)
L = int((b - a) * SR)
sw = bp(noise(b - a), 100, 4000) * np.linspace(0, 1, L) ** 3
put(music, a, sw, .5)
string([110, 116.5, 164.8], fr(1405), fr(1468), 2.5)
boom = lp(noise(3), 90, 4) * env(int(3 * SR), .003, .7) * 5 + np.sin(2 * np.pi * 38 * np.arange(int(3 * SR)) / SR) * env(int(3 * SR), .002, .9) * 2
put(music, fr(1468), boom, 1.0)
music *= 1 - seg(fr(1468) + 2.0, 50, .5) * 0  # keep boom tail

np.savez('/home/user/Cloud-/ghost-short/audio/stems.npz', music=music, sfx=sfx)
# ---------- mix ----------
db = lambda x: 10 ** (x / 20)
mix = music * db(3) + sfx * db(-6)
mix[int(fr(1468) * SR) - 200:int(fr(1468) * SR)] *= np.linspace(1, 0, 200)
mix = np.tanh(mix / np.max(np.abs(mix)) * 1.6) / np.tanh(1.6) * .89
st = np.stack([mix, mix], 1).astype(np.float32)
wavfile.write('/home/user/Cloud-/ghost-short/audio/mix.wav', SR, st)
print('ok', mix.shape, float(np.sqrt(np.mean(mix ** 2))))
