"""Soundtrack for "30 DAYS TO CURE" episode 1 (horror): a low drone and a detuned music-box motif, fluorescent hum in
the lab, the drone's buzz, metal thumps in the duct, the vial shattering, Dr. Kane's scream and the silence after,
wet attacks and growls, the alarm siren, a chase pulse and heartbeat, the bite, the security-room door, the TV news,
the phone buzzing, a final boom on "thirty days", and a ticking clock under the vote card.
Usage: python make_sound.py <voice_dir> <out_dir>  ->  mix.wav, music.wav, sfx.wav"""
import json, sys
sys.path.insert(0, "/home/user/Cloud-/smile-short/audio")
import numpy as np
from dsp import SR, ns, tt, rng, lp, hp, bp, place, st, pan, make_ir, convolve_st, integrated, read_wav, write_wav, dbg, fades
from instruments import m2f, musicbox, pad, timpani
from sfx_gen import stroll_step, creak, water_bed, boot, hammer_hit, clink

DUR = 2105 / 30
N = ns(DUR)

def music():
    r = rng(301); out = np.zeros((2, N)); root = 40
    for (t0, t1, notes, v) in [(0, 29.9, [root, root + 7], 0.3), (30.2, 33.5, [root + 1, root + 6, root + 13], 0.45), (34.6, 51.2, [root - 2, root + 5, root + 13], 0.45), (51.2, DUR, [root, root + 3, root + 10], 0.35)]:
        place(out, pad([m2f(n) for n in notes], t1 - t0, v, r, att=1.5, rel=1.5, warm=480, detune=13, trem=lambda x: 0.7 + 0.3 * np.sin(2 * np.pi * 0.3 * x)), t0)
    mel = [64, 67, 71, 67, 64, 63, 60, 63, 64, -1, 59, -1]
    for (t0, t1, vel) in [(0, 19.0, 0.8), (51.3, 58.0, 0.6), (63.4, DUR - 1.0, 1.0)]:
        t, i = t0, 0
        while t < t1:
            n = mel[i % len(mel)]
            if n > 0: place(out, pan(musicbox(m2f(n) * 2 ** (r.uniform(-35, 35) / 1200), 0.5 * vel, r, dur=2.0), 0.25 * np.sin(i)), t)
            t += 60 / 60; i += 1
    for (t0, t1, amp, rate) in [(23.1, 29.9, 0.7, 1.3), (44.5, 51.2, 0.9, 1.1), (58.0, 63.4, 1.0, 1.0)]:
        t = t0
        while t < t1:
            k = (t - t0) / (t1 - t0)
            for dt, a in ((0, 1.0), (0.22, 0.7)): place(out, st(lp(np.sin(2 * np.pi * 52 * tt(0.25)) * np.exp(-tt(0.25) / 0.06), 200) * a * amp * (0.6 + 0.4 * k)), t + dt)
            t += 1 / (rate * (1 + 0.6 * k))
    t = 38.05
    while t < 44.4:  # chase pulse
        f = m2f(33 if int((t - 38.05) / 0.4) % 2 else 36)
        place(out, st(lp(np.sign(np.sin(2 * np.pi * f * tt(0.14))) * np.exp(-tt(0.14) / 0.05), 600) * 0.4), t); t += 0.2
    for t in (38.05, 41.4, 42.5): place(out, st(timpani(m2f(38), 0.9, r, dur=2.0)), t)
    for tsg in (19.3, 29.95, 34.6, 42.55, 48.2, 54.4, 61.6):
        boom = lp(r.standard_normal(ns(2.5)), 120) * np.exp(-tt(2.5) / 0.7) * 2.0 + np.sin(2 * np.pi * 36 * tt(2.5)) * np.exp(-tt(2.5) / 0.9)
        n = ns(1.4); sc = bp(r.standard_normal(n), 2500, 6500) * np.linspace(0, 1, n) ** 2 * 0.25
        place(out, st(boom * 0.65), tsg); place(out, pan(sc, 0.3), tsg - 1.35)
    out[:, ns(33.5):ns(34.55)] *= 0.05  # the silence after the scream
    rev = make_ir(2.8, 17, hf=0.6); out = 0.65 * out + 0.35 * convolve_st(out, rev)[:, :N]
    return np.vstack([fades(c, 0.3, 2.0) for c in out])

def buzz(d, r, f0=170, up=0.0):
    t = tt(d); f = f0 * (1 + up * t / d); ph = 2 * np.pi * np.cumsum(f) / SR
    x = (np.mod(ph / (2 * np.pi), 1) - 0.5) + 0.5 * (np.mod(2.03 * ph / (2 * np.pi), 1) - 0.5)
    return bp(x * (0.7 + 0.3 * np.sin(2 * np.pi * 23 * t)), 300, 4000) * np.minimum(1, np.minimum(t / 0.2, (d - t) / 0.3)) * 0.35

def sfx():
    r = rng(77); out = np.zeros((2, N))
    def at(x, t, g=1.0, p=0.0): place(out, pan(x * g, p) if x.ndim == 1 else x * g, t)
    at(water_bed(9.3, r, close=0.2), 0, 0.25)  # wind over the street
    at(buzz(9.0, r, 180), 0.2, 0.3, 0.3)
    hum = (np.sin(2 * np.pi * 120 * tt(20.6)) * 0.5 + np.sin(2 * np.pi * 240 * tt(20.6)) * 0.25) * 0.08
    at(hum, 9.3, 1.0); at(hum * 0.8, 44.5, 1.0)
    for t in (10.1, 14.3, 17.0, 27.4): at(hp(r.standard_normal(ns(0.08)), 2000) * np.exp(-tt(0.08) / 0.02) * 0.4, t, 1.0, 0.5)  # flicker crackles
    at(buzz(4.0, r, 200, 0.4), 19.1, 0.5, -0.2)
    t = 23.3
    while t < 26.6: at(lp(hammer_hit(r, 0.5), 700), t, 0.35, 0.1 * np.sin(t)); t += 0.55  # knees and hands on the duct
    at(buzz(3.3, r, 190, 0.9), 26.65, 0.55, 0.2)
    n = ns(1.6); glass = hp(r.standard_normal(n), 3000) * np.exp(-tt(1.6) / 0.25) * 0.9
    at(glass, 29.95, 1.0); [at(clink(r, f0=r.uniform(3000, 6000), dur=0.06), 29.95 + r.uniform(0.05, 1.2), 0.6, r.uniform(-0.6, 0.6)) for _ in range(14)]
    d = 3.2; tsc = tt(d); fc = 900 + 1700 * np.sin(np.pi * tsc / d)
    scream = sum(bp(r.standard_normal(ns(d)), c * 0.8, c * 1.25) for c in (900, 1500, 2600)) * (0.6 + 0.4 * np.sin(2 * np.pi * 6 * tsc)) * np.minimum(1, np.minimum(tsc / 0.15, (d - tsc) / 0.4)) * 0.35
    at(scream * (fc / fc.max()), 30.3, 1.0)
    def growl(dd): x = lp(r.standard_normal(ns(dd)), 400) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * tt(dd))); return x * np.minimum(1, np.minimum(tt(dd) / 0.1, (dd - tt(dd)) / 0.2)) * 0.8
    at(growl(1.2), 34.7, 1.0); at(growl(2.4), 35.6, 1.0, 0.2); at(growl(1.5), 39.2, 0.7, -0.4); at(growl(1.2), 42.5, 1.0)
    for t in np.arange(35.7, 37.9, 0.32): at(lp(r.standard_normal(ns(0.18)), 900) * np.exp(-tt(0.18) / 0.05) * 1.2, t + r.uniform(0, 0.1), 1.0)  # tearing
    tsr = tt(6.4); f = np.where(np.mod(tsr, 1.2) < 0.6, 640, 820)
    siren = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.18; at(np.vstack([siren, siren]), 38.05, 1.0)
    for t in (39.0, 40.2): at(st(boot(r, 0.7)), t, 0.5)
    t = 41.4
    while t < 42.5: at(stroll_step(r, 0.9) * 1.6, t, 1.0); t += 0.17
    at(hammer_hit(r, 1.4), 44.55, 1.1); at(creak(0.6, r, rate0=60, rate1=120), 44.5, 0.7)  # the security-room door
    tv = bp(r.standard_normal(ns(6.7)), 300, 3000) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 3.1 * tt(6.7)))) * 0.12
    at(tv, 51.3, 1.0, -0.3); at(water_bed(18.0, r, close=0.15), 51.3, 0.2)
    far = np.sin(2 * np.pi * np.cumsum(np.where(np.mod(tt(6.0), 1.6) < 0.8, 560, 720)) / SR) * 0.05; at(lp(far, 1500), 52.0, 1.0, 0.6)  # distant sirens
    for t in (54.4, 54.75, 55.6, 55.95):  # the phone vibrates
        x = np.sin(2 * np.pi * 170 * tt(0.28)) * (np.mod(tt(0.28) * 170, 1) < 0.5) * 0.5; at(lp(x, 900), t, 1.0)
    t = 63.4
    while t < DUR - 0.6: at(clink(r, f0=2400 if int(t) % 2 else 2000, dur=0.05), t, 0.9); t += 1.0  # tick, tock
    return out

def speech_mask(words, pre=0.08, post=0.15):
    ctl = np.zeros(int(DUR * 100) + 2)
    for w in words: ctl[int((w["s"] - pre) * 100):int((w["e"] + post) * 100)] = 1
    ctl = np.convolve(ctl, np.ones(25) / 25, "same")
    return np.interp(np.arange(N) / SR, np.arange(len(ctl)) / 100, ctl)

def main(vdir, out):
    v, _ = read_wav(f"{vdir}/voice.wav"); v = v if v.ndim == 1 else v.mean(0); v = np.pad(v, (0, max(0, N - len(v))))[:N]
    words = json.load(open(f"{vdir}/words.json"))
    m, s = music(), sfx(); vL = integrated(np.vstack([v, v]))
    m *= dbg(vL - 15 - integrated(m) + 3); s *= dbg(vL - 9 - integrated(s) - 4)
    m *= (1 - (1 - dbg(-6)) * speech_mask(words))[None, :]
    mix = np.vstack([v, v]) * 0.92 + m + s
    for _ in range(3):
        mix *= dbg(-15 - integrated(mix)); c, k = dbg(-1.2), dbg(-6); a = np.abs(mix); over = a > k
        mix[over] = np.sign(mix[over]) * (k + (c - k) * np.tanh((a[over] - k) / (c - k)))
    mix = np.vstack([fades(c, 0.005, 0.8) for c in mix])
    write_wav(f"{out}/mix.wav", mix, 16); write_wav(f"{out}/music.wav", m, 16); write_wav(f"{out}/sfx.wav", s, 16)
    print("mix", round(integrated(mix), 2), "LUFS, len", mix.shape[1] / SR, "s")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
