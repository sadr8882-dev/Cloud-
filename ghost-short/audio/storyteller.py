"""Рассказчик-сказочник: медленно, коротко, с паузами; глубокий тёплый голос (смесь michael+onyx, -1 полутон), «близкий микрофон»."""
import sys, subprocess, numpy as np, soundfile as sf
from scipy.signal import resample_poly
import vo, narrator
SR = 48000
LINES = [
    (0.4, 4.9, "Anna lived alone. That's what she told herself.", .82, 1.0),
    (5.2, 9.9, "But every night, at three oh seven... someone walked through her house.", .86, 1.0),
    (10.3, 14.1, "Cups moved. Lights flickered. And the air... turned cold.", .84, 1.0),
    (14.4, 19.2, "So she set up a camera. Tonight... she would see its face.", .84, 1.05),
    (19.4, 22.3, "Get out, she screamed. Get out of my house!", .95, 1.3),
    (25.4, 28.3, "In the morning... she pressed play.", .8, .95),
    (28.6, 32.9, "There was no ghost on the tape.", .78, 1.0),
    (33.35, 36.5, "Just two strangers. Shaking. Staring right at her.", .86, 1.05),
    (36.6, 39.6, "And Anna... wasn't there at all.", .78, 1.0),
    (39.9, 43.3, "She looked at the wall. And she remembered.", .8, .95),
    (43.4, 46.9, "She died here. Last winter. At three oh seven.", .82, .95),
    (49.5, 52.4, "In this house, everyone is afraid... except her.", .8, .9),
]
STYLE = vo.k.get_voice_style('am_michael') * .6 + vo.k.get_voice_style('am_onyx') * .4
PITCH = -1.0  # semitones
def tts(text, sp):
    a, sr = vo.k.create(text, voice=STYLE, speed=sp, lang='en-us')
    a = resample_poly(a, SR, sr)
    nz = np.where(np.abs(a) > .01)[0]; a = a[max(0, nz[0] - 480): nz[-1] + 2400]
    r = 2 ** (PITCH / 12)  # pitch down, keep length: stretch by 1/r then speed up via speed param compensation
    a = resample_poly(a, 1000, int(round(1000 * r)))
    return a
def main(out):
    n = len(narrator.vo.music); v = np.zeros(n); duck = np.zeros(n); rep = []
    r = 2 ** (PITCH / 12)
    for i, (st, end, text, sp, gain) in enumerate(LINES):
        sp2 = sp / r  # compensate the length added by the pitch shift
        a = tts(text, sp2); win = end - st
        if len(a) / SR > win: a = tts(text, sp2 * (len(a) / SR) / win * 1.03)
        a = a / (np.sqrt(np.mean(a[np.abs(a) > .01] ** 2)) + 1e-9) * .12 * gain
        if i == len(LINES) - 1: a = narrator.reverb(a, 1.8, .3)
        s = int(st * SR); e = min(n, s + len(a)); v[s:e] += a[:e - s]
        duck[max(0, s - 4800):min(n, e + 9600)] = 1
        rep.append(f"{st:5.1f}s {len(a)/SR:4.2f}/{win:.1f} {text}")
    sf.write('/tmp/vo_dry.wav', v.astype(np.float32), SR)
    # close-mic warmth: low-mid boost, de-harsh, gentle compression
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/vo_dry.wav', '-af',
                    'highpass=f=70,equalizer=f=140:t=q:w=1:g=3,equalizer=f=3200:t=q:w=1.5:g=-2,equalizer=f=9000:t=q:w=1:g=1.5,acompressor=threshold=-24dB:ratio=3:attack=8:release=120:makeup=2',
                    '-ar', str(SR), '/tmp/vo_wet.wav'], check=True)
    w, _ = sf.read('/tmp/vo_wet.wav'); w = np.pad(w, (0, max(0, n - len(w))))[:n]
    w = w / (np.sqrt(np.mean(w[np.abs(w) > .01] ** 2)) + 1e-9) * .12
    g = np.convolve(duck, np.ones(4800) / 4800, 'same')
    mix = vo.music * vo.db(3) * (1 - .55 * g) + vo.sfx * vo.db(-6) * (1 - .25 * g)
    mix = mix / np.max(np.abs(mix)) * .5
    full = np.tanh((mix + narrator.reverb(w, .5, .08)[:n]) * 1.3) / np.tanh(1.3) * .9
    sf.write(out, np.stack([full, full], 1).astype(np.float32), SR)
    print('\n'.join(rep))
main('/home/user/Cloud-/ghost-short/audio/story_mix.wav')
