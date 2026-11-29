"""Soundtrack for "30 DAYS TO CURE" episode 2 (horror, Ryan's street at midnight): night wind, crickets, a dog, far
sirens; the car's engine and screeching tyres, the crash into the mailbox and the stuck horn; running feet; the hedge
and Mr. Dale's growls; Mom's scream; three skateboard blows and the body falling; the kitchen hum, the syringe; radio
static under Dr. Hale; fists on the window and cracking glass; the basement door; the garage door being hammered;
ticks under the vote card. Music: low pads, a detuned music box, a chase pulse, a heartbeat, stingers.
Usage: python make_sound.py <voice_dir> <out_dir>  ->  mix.wav, music.wav, sfx.wav"""
import json, sys
sys.path.insert(0, "/home/user/Cloud-/smile-short/audio")
import numpy as np
from dsp import SR, ns, tt, rng, lp, hp, bp, place, st, pan, make_ir, convolve_st, integrated, read_wav, write_wav, dbg, fades
from instruments import m2f, musicbox, pad, timpani
from sfx_gen import stroll_step, creak, water_bed, boot, hammer_hit, clink

DUR = 2130 / 30
N = ns(DUR)
CRASH = 12.27
HITS = [23.0 + h for h in (0.55, 1.45, 2.35)]
BANGS = [t for t in ((np.pi / 2 + 2 * np.pi * n) / 6.3 for n in range(80)) if 58.3 < t < DUR - 0.3]

def music():
    r = rng(302); out = np.zeros((2, N)); root = 38
    for (t0, t1, notes, v) in [(0, 12.2, [root, root + 7], 0.3), (12.3, 28.0, [root + 1, root + 6, root + 13], 0.42), (28.05, 41.5, [root - 2, root + 3, root + 10], 0.38), (41.5, 58.2, [root + 1, root + 8, root + 13], 0.42), (58.25, DUR, [root, root + 3, root + 10], 0.38)]:
        place(out, pad([m2f(n) for n in notes], t1 - t0, v, r, att=1.5, rel=1.5, warm=480, detune=13, trem=lambda x: 0.7 + 0.3 * np.sin(2 * np.pi * 0.3 * x)), t0)
    mel = [64, 67, 71, 67, 64, 63, 60, 63, 64, -1, 59, -1]
    for (t0, t1, vel) in [(0, 7.6, 0.8), (36.6, 39.8, 0.55), (64.6, DUR - 1.0, 1.0)]:
        t, i = t0, 0
        while t < t1:
            n = mel[i % len(mel)]
            if n > 0: place(out, pan(musicbox(m2f(n) * 2 ** (r.uniform(-35, 35) / 1200), 0.5 * vel, r, dur=2.0), 0.25 * np.sin(i)), t)
            t += 1.0; i += 1
    for (t0, t1, amp, rate) in [(28.1, 36.5, 0.8, 1.1), (50.0, 53.3, 0.9, 1.4), (58.3, 64.5, 1.0, 1.2)]:  # heartbeat
        t = t0
        while t < t1:
            k = (t - t0) / (t1 - t0)
            for dt, a in ((0, 1.0), (0.22, 0.7)): place(out, st(lp(np.sin(2 * np.pi * 52 * tt(0.25)) * np.exp(-tt(0.25) / 0.06), 200) * a * amp * (0.6 + 0.4 * k)), t + dt)
            t += 1 / (rate * (1 + 0.5 * k))
    t = 20.3
    while t < 27.9:  # chase pulse
        f = m2f(33 if int((t - 20.3) / 0.4) % 2 else 36)
        place(out, st(lp(np.sign(np.sin(2 * np.pi * f * tt(0.14))) * np.exp(-tt(0.14) / 0.05), 600) * 0.4), t); t += 0.2
    for t in HITS: place(out, st(timpani(m2f(36), 0.9, r, dur=2.0)), t)
    for tsg in (CRASH, 17.1, 20.35, 28.1, 41.6, 50.3, 63.0):
        boom = lp(r.standard_normal(ns(2.5)), 120) * np.exp(-tt(2.5) / 0.7) * 2.0 + np.sin(2 * np.pi * 36 * tt(2.5)) * np.exp(-tt(2.5) / 0.9)
        n = ns(1.4); sc = bp(r.standard_normal(n), 2500, 6500) * np.linspace(0, 1, n) ** 2 * 0.25
        place(out, st(boom * 0.65), tsg); place(out, pan(sc, 0.3), tsg - 1.35)
    out[:, ns(28.05):ns(28.9)] *= 0.08  # the beat after the last blow
    rev = make_ir(2.8, 17, hf=0.6); out = 0.65 * out + 0.35 * convolve_st(out, rev)[:, :N]
    return np.vstack([fades(c, 0.3, 2.0) for c in out])

def sfx():
    r = rng(78); out = np.zeros((2, N))
    def at(x, t, g=1.0, p=0.0): place(out, pan(x * g, p) if x.ndim == 1 else x * g, t)
    def env(d, a=0.05, rl=0.2): x = tt(d); return np.minimum(1, np.minimum(x / a, (d - x) / rl))
    def growl(dd): x = lp(r.standard_normal(ns(dd)), 400) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * tt(dd))); return x * env(dd, 0.1, 0.2) * 0.8
    # night: wind, crickets, a dog far off, distant sirens
    at(water_bed(30.6, r, close=0.15), 0, 0.22)
    cr = sum(bp(r.standard_normal(ns(30.5)), f * 0.97, f * 1.03) * (np.mod(tt(30.5) * rate, 1) < 0.35) for f, rate in ((4300, 17), (5200, 13.5))) * 0.05
    at(cr, 0, 1.0, 0.4)
    for t in (2.2, 2.6, 5.9): at(bp(r.standard_normal(ns(0.25)), 400, 1500) * np.exp(-tt(0.25) / 0.06) * 0.25, t, 1.0, -0.7)
    sir = lambda d, a: lp(np.sin(2 * np.pi * np.cumsum(np.where(np.mod(tt(d), 1.6) < 0.8, 560, 720)) / SR), 1500) * a
    at(sir(7.5, 0.04), 0.3, 1.0, -0.6); at(sir(4.3, 0.1), 7.7, 1.0, -0.4)
    hum = (np.sin(2 * np.pi * 120 * tt(7.7)) * 0.4 + hp(r.standard_normal(ns(7.7)), 3000) * 0.05) * 0.05; at(hum, 0, 1.0, 0.3)
    # the car: engine rising, swerves, tyres, the crash, the stuck horn, steam
    d = CRASH - 7.8; x = tt(d); f = 55 + 70 * (x / d) ** 1.5 + 8 * np.sin(2 * np.pi * 0.37 * x)
    eng = lp(np.mod(np.cumsum(f) / SR, 1) - 0.5, 900) * (0.2 + 0.8 * (x / d) ** 2) * 0.9
    at(eng, 7.8, 1.0, 0.5)
    for t, dd in ((9.6, 0.6), (11.2, 1.05)): at(bp(r.standard_normal(ns(dd)), 1800, 4200) * env(dd, 0.05, 0.1) * 0.35, t, 1.0, 0.3)
    n = ns(2.2); boom = lp(r.standard_normal(n), 250) * np.exp(-tt(2.2) / 0.35) * 2.2 + np.sin(2 * np.pi * 45 * tt(2.2)) * np.exp(-tt(2.2) / 0.5) * 1.2
    crunch = bp(r.standard_normal(ns(0.9)), 600, 3000) * np.exp(-tt(0.9) / 0.18) * 1.2
    at(st(boom), CRASH, 0.9); at(crunch, CRASH + 0.02, 1.0, 0.2); at(hp(r.standard_normal(ns(1.2)), 3500) * np.exp(-tt(1.2) / 0.2) * 0.7, CRASH + 0.05, 1.0)
    [at(clink(r, f0=r.uniform(3000, 6000), dur=0.06), CRASH + r.uniform(0.05, 0.9), 0.5, r.uniform(-0.6, 0.6)) for _ in range(10)]
    hd = 3.2; horn = lp(np.sign(np.sin(2 * np.pi * 415 * tt(hd))) + 0.7 * np.sign(np.sin(2 * np.pi * 523 * tt(hd))), 2500) * env(hd, 0.02, 1.0) * 0.07
    at(horn, CRASH + 0.15, 1.0, 0.4)
    at(hp(r.standard_normal(ns(8.0)), 2500) * env(8.0, 0.5, 2) * 0.05, CRASH + 0.6, 1.0, 0.4)
    # Mom: the car door, running feet; the hedge, Mr. Dale
    at(hammer_hit(r, 1.0), 14.35, 0.6, 0.4)
    t = 14.6
    while t < 16.8: at(stroll_step(r, 0.9) * 1.4, t, 1.0, 0.2); t += 0.29
    at(bp(r.standard_normal(ns(1.6)), 1500, 6000) * env(1.6, 0.2, 0.4) * 0.3, 17.0, 1.0, -0.5)
    at(growl(1.3), 17.5, 1.0, -0.4); at(growl(1.8), 19.0, 0.9, -0.2); at(growl(2.0), 20.6, 1.0, 0.1)
    d = 2.4; tsc = tt(d); fc = 900 + 1400 * np.sin(np.pi * tsc / d)
    scream = sum(bp(r.standard_normal(ns(d)), c * 0.8, c * 1.25) for c in (900, 1500, 2600)) * (0.6 + 0.4 * np.sin(2 * np.pi * 6 * tsc)) * env(d, 0.12, 0.4) * 0.3
    at(scream * (fc / fc.max()), 20.4, 1.0)
    # the blows, the body hitting the ground
    for t in HITS:
        at(lp(hammer_hit(r, 1.5), 1200), t, 1.2); at(lp(r.standard_normal(ns(0.25)), 900) * np.exp(-tt(0.25) / 0.05) * 1.4, t + 0.01, 1.0)
        at(bp(r.standard_normal(ns(0.3)), 300, 1200) * np.exp(-tt(0.3) / 0.08) * 0.6, t + 0.03, 1.0)  # wet
        at(bp(r.standard_normal(ns(0.2)), 200, 2000) * env(0.2, 0.02, 0.1) * 0.2, t - 0.25, 1.0)  # whoosh
    at(st(lp(r.standard_normal(ns(0.5)), 300) * np.exp(-tt(0.5) / 0.1) * 1.4), HITS[1] + 0.45, 1.0)
    at(growl(0.7), HITS[0] + 0.1, 0.8)
    # the kitchen: fridge hum, the syringe, Mom's breathing
    kh = (np.sin(2 * np.pi * 60 * tt(19.6)) * 0.5 + np.sin(2 * np.pi * 180 * tt(19.6)) * 0.2) * 0.05; at(kh, 30.55, 1.0)
    at(clink(r, f0=3200, dur=0.04), 31.3, 0.8); at(clink(r, f0=2600, dur=0.05), 32.1, 0.6)
    for t in np.arange(30.8, 39.5, 1.6): at(bp(r.standard_normal(ns(0.6)), 400, 2500) * env(0.6, 0.2, 0.3) * 0.06, t, 1.0, -0.3)
    # the radio: squelch, static under Dr. Hale, squelch off
    for t in (40.05, 47.95): at(np.sin(2 * np.pi * 1800 * tt(0.08)) * 0.15, t, 1.0)
    stat = bp(r.standard_normal(ns(8.0)), 800, 5000) * (0.6 + 0.4 * (r.standard_normal(ns(8.0)) > 1.2)) * env(8.0, 0.05, 0.1) * 0.05
    at(stat, 40.1, 1.0, 0.2)
    # the window: fists, cracks, growls
    for t in (50.3, 50.55, 50.85, 51.35, 51.6, 52.05, 52.4, 52.8, 53.1):
        at(lp(hammer_hit(r, 1.2), 900), t + r.uniform(0, 0.04), 1.0, r.uniform(-0.4, 0.4))
    for t in (50.7, 51.3, 51.9): at(hp(r.standard_normal(ns(0.4)), 3000) * np.exp(-tt(0.4) / 0.08) * 0.5, t, 1.0)
    at(growl(1.6), 50.4, 0.9, -0.3); at(growl(2.2), 51.2, 0.9, 0.3); at(growl(1.4), 52.3, 0.9)
    # the basement door: creak, slam, the bolt; the infected still at the glass
    at(creak(1.4, r, rate0=50, rate1=110), 56.1, 0.7); at(hammer_hit(r, 1.5), 57.55, 1.1); at(clink(r, f0=1400, dur=0.08), 57.85, 0.9)
    for t in np.arange(53.6, 58.2, 0.7): at(lp(hammer_hit(r, 0.8), 600), t + r.uniform(0, 0.2), 0.45, 0.5)
    # the garage door, hammered
    for t in BANGS:
        at(st(lp(r.standard_normal(ns(0.5)), 500) * np.exp(-tt(0.5) / 0.12) * 1.3), t, 1.0)
        at(bp(r.standard_normal(ns(0.6)), 900, 3500) * np.exp(-tt(0.6) / 0.15) * 0.5, t + 0.01, 1.0)
    at(growl(2.0), 59.0, 0.7, 0.3); at(growl(2.5), 61.2, 0.7, -0.3); at(growl(2.0), 66.0, 0.5)
    t = 64.6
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
    msk = speech_mask(words)
    m *= (1 - (1 - dbg(-6)) * msk)[None, :]; s *= (1 - (1 - dbg(-3)) * msk)[None, :]
    mix = np.vstack([v, v]) * 0.92 + m + s
    for _ in range(3):
        mix *= dbg(-15 - integrated(mix)); c, k = dbg(-1.2), dbg(-6); a = np.abs(mix); over = a > k
        mix[over] = np.sign(mix[over]) * (k + (c - k) * np.tanh((a[over] - k) / (c - k)))
    mix = np.vstack([fades(c, 0.005, 0.8) for c in mix])
    write_wav(f"{out}/mix.wav", mix, 16); write_wav(f"{out}/music.wav", m, 16); write_wav(f"{out}/sfx.wav", s, 16)
    print("mix", round(integrated(mix), 2), "LUFS, len", mix.shape[1] / SR, "s")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
