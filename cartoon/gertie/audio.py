"""Original synthesized score + SFX for Galloping Gertie, mixed under voice/voice.wav.
usage: python3 audio.py  -> voice/mix.wav (48 kHz stereo)
"""
import os, math
import numpy as np
import soundfile as sf

SR = 48000
DUR = 67.6
N = int(SR * DUR)
HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(7)


def t_arr(n):
    return np.arange(n) / SR


def env(n, a=0.005, r=0.3):
    t = t_arr(n)
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)
    return e


def place(buf, sig, at, gain=1.0):
    i = int(at * SR)
    if i >= len(buf): return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[:j - i] * gain


def lp(x, k):
    """one-pole low-pass, k in (0,1] (smaller = darker)."""
    y = np.empty_like(x); acc = 0.0
    # vectorised via cumulative filter in blocks is overkill; use scipy-free IIR with numpy loop on decimated
    from scipy.signal import lfilter
    return lfilter([k], [1, k - 1], x)


def hp(x, k):
    return x - lp(x, k)


def note_hz(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def pluck(f, dur=0.5, bright=0.6):
    n = int(SR * dur); t = t_arr(n)
    s = sum((bright ** (h - 1)) * np.sin(2 * np.pi * f * h * t) / h for h in range(1, 7))
    return s * env(n, 0.003, dur * 0.35)


def pad(f, dur, att=0.4):
    n = int(SR * dur); t = t_arr(n)
    s = sum(np.sin(2 * np.pi * f * m * t + m) for m in (1, 1.003, 0.997, 2.001)) / 4
    e = np.minimum(1, t / att) * np.minimum(1, (dur - t) / att)
    return s * np.clip(e, 0, 1)


def bass(f, dur):
    n = int(SR * dur); t = t_arr(n)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * env(n, 0.01, dur * 0.5)


def kick():
    n = int(SR * 0.35); t = t_arr(n)
    f = 50 + 90 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)


def hat(dur=0.05):
    n = int(SR * dur)
    return hp(rng.standard_normal(n), 0.3) * np.exp(-t_arr(n) * 60)


CH = {"C": [60, 64, 67], "F": [53, 57, 60], "G": [55, 59, 62], "Am": [57, 60, 64], "Dm": [50, 53, 57],
      "E": [52, 56, 59], "Em": [52, 55, 59], "Bb": [58, 62, 65]}


def section_happy(music, t0, t1, prog=("C", "F", "G", "C"), bpm=112, arp=True, drums=True, gain=1.0):
    beat = 60 / bpm; bar = beat * 4; t = t0; i = 0
    while t < t1 - 0.05:
        ch = CH[prog[i % len(prog)]]
        place(music, bass(note_hz(ch[0] - 24), bar * 0.9), t, 0.35 * gain)
        for b in range(8):
            tt = t + b * beat / 2
            if tt >= t1: break
            nn = ch[[0, 1, 2, 1, 0, 2, 1, 2][b]] + (12 if b % 4 == 3 else 0)
            if arp: place(music, pluck(note_hz(nn + 12), 0.45), tt, 0.16 * gain)
            if drums:
                if b % 4 == 0: place(music, kick(), tt, 0.35 * gain)
                place(music, hat(), tt + (beat / 4 if b % 2 else 0), 0.05 * gain)
        place(music, pad(note_hz(ch[1]), min(bar, t1 - t)), t, 0.05 * gain)
        t += bar; i += 1


def section_tense(music, t0, t1, prog=("Am", "F", "Dm", "E"), bpm=96, rise=0.0, gain=1.0):
    beat = 60 / bpm; bar = beat * 4; t = t0; i = 0
    while t < t1 - 0.05:
        ch = CH[prog[i % len(prog)]]
        L = min(bar, t1 - t)
        place(music, pad(note_hz(ch[0] - 12), L, 0.2), t, 0.12 * gain)
        place(music, pad(note_hz(ch[2]), L, 0.2), t, 0.06 * gain)
        k = (t - t0) / max(1e-6, t1 - t0)
        sub = 4 if k < 0.5 or rise == 0 else 8
        for b in range(sub):
            tt = t + b * bar / sub
            if tt >= t1: break
            place(music, pluck(note_hz(ch[0] - 12), 0.18, 0.4), tt, (0.22 + 0.15 * rise * k) * gain)
            if b % (sub // 2) == 0: place(music, kick(), tt, 0.3 * gain)
        t += bar; i += 1


def section_dream(music, t0, t1):
    prog = ("F", "C", "Am", "G"); bar = 2.4; t = t0; i = 0
    while t < t1 - 0.05:
        ch = CH[prog[i % 4]]
        place(music, pad(note_hz(ch[0]), min(bar, t1 - t) + 0.3, 0.6), t, 0.09)
        for b, nn in enumerate([ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 24]):
            place(music, pluck(note_hz(nn), 0.9, 0.3), t + b * bar / 4, 0.09)
        t += bar; i += 1


# ------------------------------------------------------------------ SFX
def noise(n):
    return rng.standard_normal(n)


def wind(dur, strength=1.0):
    n = int(SR * dur); t = t_arr(n)
    x = lp(noise(n), 0.02 + 0.03 * strength)
    gust = 0.6 + 0.4 * np.sin(2 * np.pi * 0.23 * t + 1) * np.sin(2 * np.pi * 0.11 * t)
    e = np.minimum(1, t / 1.0) * np.minimum(1, (dur - t) / 0.6)
    return x / (np.abs(x).max() + 1e-9) * gust * np.clip(e, 0, 1) * strength


def rain_s(dur):
    n = int(SR * dur); t = t_arr(n)
    x = hp(noise(n), 0.4) * 0.3
    drops = np.zeros(n)
    for _ in range(int(dur * 40)):
        place(drops, hp(noise(200), 0.5) * np.exp(-t_arr(200) * 200), rng.uniform(0, dur), rng.uniform(0.2, 0.6))
    e = np.clip(np.minimum(t / 0.5, (dur - t) / 0.5), 0, 1)
    return (x + drops) * e


def thunder():
    n = int(SR * 2.5); t = t_arr(n)
    x = lp(noise(n), 0.01) * 6
    crack = hp(noise(n), 0.5) * np.exp(-t * 25)
    return (x * np.exp(-t * 1.6) + crack * 0.8) * np.minimum(1, t / 0.01)


def creak(dur=0.8, f0=180):
    n = int(SR * dur); t = t_arr(n)
    f = f0 + 60 * np.sin(2 * np.pi * 1.3 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sign(np.sin(ph)) * 0.5 + np.sin(ph * 2.01) * 0.5
    s = lp(s, 0.2) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * t) ** 2)
    return s * np.sin(np.pi * t / dur)


def snap():
    n = int(SR * 0.8); t = t_arr(n)
    ping = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((1250, 12), (2330, 18), (3410, 25)))
    return hp(noise(n), 0.5) * np.exp(-t * 40) * 1.2 + ping * 0.4


def rumble(dur=0.6):
    n = int(SR * dur); t = t_arr(n)
    return lp(noise(n), 0.008) * 8 * np.minimum(1, t / 0.1) * np.exp(-t * 2)


def splash_s():
    n = int(SR * 2.2); t = t_arr(n)
    body = lp(noise(n), 0.06) * 2.5 * np.exp(-t * 2.2)
    hiss = hp(noise(n), 0.3) * np.exp(-t * 1.4) * 0.5
    boom = np.sin(2 * np.pi * (40 + 30 * np.exp(-t * 8)) * t) * np.exp(-t * 4) * 0.9
    return (body + hiss + boom) * np.minimum(1, t / 0.005)


def cheer(dur=3.0):
    n = int(SR * dur); t = t_arr(n)
    x = lp(noise(n), 0.15) - lp(noise(n), 0.02)
    out = x * 0.8
    for _ in range(14):  # whoops
        L = rng.uniform(0.3, 0.6); m = int(SR * L); tt = t_arr(m)
        f = rng.uniform(500, 900) * (1 + 0.5 * np.sin(np.pi * tt / L))
        place(out, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / L) * 0.15, rng.uniform(0, dur - L))
    e = np.clip(np.minimum(t / 0.3, (dur - t) / 1.2), 0, 1)
    return out * e


def whoosh(dur=0.5):
    n = int(SR * dur); t = t_arr(n)
    return lp(noise(n), 0.1) * np.sin(np.pi * t / dur) ** 2 * 1.5


def crank(dur):
    n = int(SR * dur); out = np.zeros(n)
    k = 0.0
    while k < dur:
        place(out, hp(noise(300), 0.6) * np.exp(-t_arr(300) * 300), k, 0.6); k += 1 / 18
    return out


def tick():
    return hp(noise(600), 0.7) * np.exp(-t_arr(600) * 400)


def ding():
    n = int(SR * 1.2); t = t_arr(n)
    return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((1568, 3), (2349, 5), (3136, 7))) * 0.4


def honk():
    n = int(SR * 0.28); t = t_arr(n)
    s = np.sign(np.sin(2 * np.pi * 330 * t)) + np.sign(np.sin(2 * np.pi * 415 * t))
    return lp(s, 0.25) * np.clip(np.minimum(t / 0.01, (0.28 - t) / 0.03), 0, 1) * 0.4


def puff():
    n = int(SR * 0.7); t = t_arr(n)
    return lp(noise(n), 0.12) * np.sin(np.pi * t / 0.7) * 1.2


def flutter(dur):
    n = int(SR * dur); t = t_arr(n)
    x = hp(noise(n), 0.2) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 9 * t)))
    return lp(x, 0.3) * np.clip(np.minimum(t / 0.3, (dur - t) / 0.3), 0, 1)


def fan(dur):
    n = int(SR * dur); t = t_arr(n)
    hum = sum(np.sin(2 * np.pi * f * t) / k for k, f in enumerate((70, 140, 210), 1))
    return (hum * 0.3 + lp(noise(n), 0.05) * 1.2) * np.clip(np.minimum(t / 0.4, (dur - t) / 0.4), 0, 1)


def bubble():
    n = int(SR * 0.12); t = t_arr(n)
    f = 600 + 1800 * t / 0.12
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30)


def projector(dur):
    n = int(SR * dur); out = np.zeros(n); k = 0.0
    while k < dur:
        place(out, lp(hp(noise(500), 0.4), 0.5) * np.exp(-t_arr(500) * 150), k, 0.4); k += 1 / 24
    return out + lp(noise(n), 0.03) * 0.3


def build():
    music = np.zeros(N); sfx = np.zeros(N)
    section_tense(music, 0.0, 6.3, ("Am", "F"), 100, rise=1.0)
    section_happy(music, 6.3, 14.2, ("C", "F", "G", "C"), 112)
    section_happy(music, 14.2, 22.8, ("C", "Am", "F", "G"), 118)
    section_tense(music, 22.8, 31.3, ("Am", "F", "Dm", "E"), 104, rise=1.0)
    section_tense(music, 31.3, 36.9, ("Dm", "E"), 120, rise=1.0, gain=1.2)
    place(music, kick() * 2, 37.02, 0.5)
    section_happy(music, 38.45, 44.45, ("F", "C", "G", "C"), 126, drums=False, gain=0.8)
    section_happy(music, 44.45, 58.75, ("C", "Am", "F", "G"), 108, gain=0.85)
    section_dream(music, 58.75, 63.65)
    section_happy(music, 63.65, DUR, ("F", "G", "C", "C"), 116)
    # short fades at section edges to avoid clicks
    fade = np.ones(N)
    for edge in (6.3, 14.2, 22.8, 31.3, 38.45, 44.45, 58.75, 63.65):
        i = int(edge * SR); w = int(0.04 * SR)
        fade[i - w:i] *= np.linspace(1, 0.2, w); fade[i:i + w] *= np.linspace(0.2, 1, w)
    i = int(36.95 * SR); fade[i:int(38.45 * SR)] *= 0  # silence after the drop, except the hit
    music *= fade
    place(music, kick() * 2, 37.02, 0.5)
    e = np.ones(N); e[-int(1.2 * SR):] = np.linspace(1, 0, int(1.2 * SR)); music *= e

    # SFX timeline (seconds from words.json / story.py)
    place(sfx, wind(6.3, 1.0), 0.0, 0.5); place(sfx, rain_s(6.3), 0.0, 0.25)
    place(sfx, thunder(), 3.06, 0.6); place(sfx, creak(1.0, 150), 1.0, 0.25); place(sfx, creak(1.0, 130), 4.2, 0.25)
    place(sfx, whoosh(0.5), 6.05, 0.5)
    place(sfx, cheer(3.5), 6.35, 0.35)
    for tt in (15.8, 17.0, 18.2): place(sfx, creak(0.7, 220), tt, 0.12)
    place(sfx, honk(), 20.25, 0.35); place(sfx, honk(), 20.65, 0.3)
    place(sfx, cheer(1.8), 20.6, 0.2)
    place(sfx, wind(8.5, 0.6), 22.8, 0.45)
    for tt in (26.1, 26.9, 27.5, 28.2, 28.8, 29.1, 29.9, 30.6): place(sfx, creak(0.6, 140 + 30 * math.sin(tt)), tt, 0.3)
    place(sfx, wind(5.8, 1.0), 28.15, 0.55); place(sfx, rain_s(3.2), 28.15, 0.2)
    place(sfx, wind(3.0, 1.0), 31.3, 0.5); place(sfx, crank(1.3), 32.9, 0.6)
    for k in range(4): place(sfx, tick(), 34.2 + k * 0.2, 0.5)
    place(sfx, wind(3.5, 1.0), 35.0, 0.5); place(sfx, creak(0.7, 110), 35.1, 0.35)
    place(sfx, snap(), 35.74, 0.7); place(sfx, snap(), 35.95, 0.5)
    place(sfx, rumble(0.6), 36.5, 0.5); place(sfx, whoosh(0.5), 36.55, 0.6)
    place(sfx, splash_s(), 37.02, 0.95)
    place(sfx, whoosh(0.3), 38.75, 0.25)
    place(sfx, projector(4.6), 39.8, 0.35)
    place(sfx, puff(), 46.33, 0.6)
    place(sfx, flutter(1.9), 46.5, 0.25); place(sfx, flutter(4.1), 48.3, 0.35)
    place(sfx, wind(2.0, 0.5), 52.5, 0.35)
    place(sfx, fan(4.1), 54.6, 0.4)
    for k in range(18): place(sfx, bubble(), 58.8 + k * 0.27 + rng.uniform(0, 0.1), 0.15)
    place(sfx, ding(), 65.0, 0.5)
    return music, sfx


def main():
    voice, sr = sf.read(os.path.join(HERE, "voice", "voice.wav"), dtype="float32")
    assert sr == SR
    v = np.zeros(N); v[:min(N, len(voice))] = voice[:N]
    music, sfx = build()
    # normalise stems, then apply mix: music +3 dB, SFX -6 dB relative to the music bed baseline
    music = music / (np.abs(music).max() + 1e-9) * 0.25 * 10 ** (3 / 20)
    sfx = sfx / (np.abs(sfx).max() + 1e-9) * 0.5 * 10 ** (-6 / 20)
    # duck music under the voice
    from scipy.signal import lfilter
    ve = lfilter([0.002], [1, -0.998], np.abs(v))
    ve = ve / (ve.max() + 1e-9)
    duck = 1 - 0.55 * np.clip(ve * 4, 0, 1)
    mixd = v * 0.95 + music * duck + sfx
    # gentle stereo: music/sfx slightly wide
    L = v * 0.95 + music * duck * 1.0 + sfx * 0.9
    R = v * 0.95 + music * duck * 0.92 + sfx * 1.0
    st = np.stack([L, R], 1)
    st = st / max(1.0, np.abs(st).max() / 0.97)
    sf.write(os.path.join(HERE, "voice", "mix.wav"), st.astype(np.float32), SR, subtype="PCM_16")
    print("mix ok", st.shape[0] / SR, "s, peak", np.abs(st).max())


if __name__ == "__main__":
    main()
