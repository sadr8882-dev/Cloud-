"""ASMR-рассказчик по референсу: ~92 Гц, 1.5 слова/с, фразы по 2-3 слова, придыхание и вдохи, «близкий микрофон»."""
import subprocess, numpy as np, soundfile as sf, librosa
from scipy.signal import resample_poly, butter, sosfilt
import vo, narrator
SR = 48000
LINES = [
    (0.4, 4.9, "Anna. Alone. Or so she thinks.", .78, 1.0),
    (5.2, 9.9, "Three oh seven. Slow footsteps. Closer now.", .76, 1.0),
    (10.3, 14.1, "A cup moves. Lights flicker. Don't breathe.", .78, 1.0),
    (14.4, 19.2, "Set the camera. Red light. Tonight... she will know.", .8, 1.0),
    (19.4, 22.3, "Get out. Get out of my house!", .9, 1.35),
    (25.4, 28.3, "Morning. Press play.", .74, .95),
    (28.6, 32.9, "No ghost. Just... them.", .72, 1.0),
    (33.35, 36.5, "Two strangers. Terrified. Of her.", .78, 1.0),
    (36.6, 39.6, "But Anna? Not there.", .74, 1.0),
    (39.9, 43.3, "A photo. A candle. Last winter.", .76, .95),
    (43.4, 46.9, "Three oh seven. Still walking.", .74, .95),
    (49.5, 52.4, "Her house. Always.", .7, .95),
]
STYLE = vo.k.get_voice_style('am_onyx') * .6 + vo.k.get_voice_style('am_echo') * .4
TARGET = 92.0
def raw(text, sp):
    a, sr = vo.k.create(text, voice=STYLE, speed=sp, lang='en-us')
    return resample_poly(a, SR, sr)
# measure blend pitch once
probe = librosa.resample(raw("Small loader. Soft push. So satisfying. Breathe in.", .8), orig_sr=SR, target_sr=16000)
f0, vf, _ = librosa.pyin(probe, fmin=50, fmax=300, sr=16000, frame_length=1024)
base = float(np.nanmedian(f0[vf])); R = TARGET / base
print(f"blend f0 {base:.1f} Hz -> shift x{R:.3f}")
import re
def tts(text, sp, gap=.32):
    frags = [f for f in re.split(r'(?<=[.?!])\s+', text) if f]
    if len(frags) > 1:
        parts = []
        for f in frags: parts += [tts1(f, sp), np.zeros(int(gap * SR))]
        return np.concatenate(parts[:-1])
    return tts1(text, sp)
def tts1(text, sp):
    a = raw(text, sp * R)          # speed up/down first so length is unchanged after the shift
    a = resample_poly(a, 1000, int(round(1000 * R)))  # pitch x R (and length / R)
    nz = np.where(np.abs(a) > .01)[0]; return a[max(0, nz[0] - 480): nz[-1] + 3600]
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
rng = np.random.default_rng(5)
def breathy(a):
    envl = np.convolve(np.abs(a), np.ones(480) / 480, 'same')
    return a + bp(rng.standard_normal(len(a)), 1200, 7000) * envl * .9
def inhale(sec=.42):
    L = int(sec * SR); e = np.sin(np.linspace(0, np.pi, L)) ** 1.5
    return bp(rng.standard_normal(L), 600, 5000) * e * .035
n = len(narrator.vo.music); v = np.zeros(n); duck = np.zeros(n); rep = []
for i, (st, end, text, sp, gain) in enumerate(LINES):
    a = tts(text, sp); win = end - st
    if len(a) / SR > win:
        a = tts(text, sp, .18)
        if len(a) / SR > win: a = tts(text, sp * (len(a) / SR) / win * 1.03, .18)
    a = breathy(a / (np.sqrt(np.mean(a[np.abs(a) > .01] ** 2)) + 1e-9) * .12 * gain)
    if i == len(LINES) - 1: a = narrator.reverb(a, 1.4, .2)
    s = int(st * SR); e = min(n, s + len(a)); v[s:e] += a[:e - s]
    hb = inhale(); hs = s - len(hb) - 1200
    if hs > 0 and i != 4: v[hs:hs + len(hb)] += hb
    duck[max(0, s - 9600):min(n, e + 9600)] = 1
    rep.append(f"{st:5.1f}s {len(a)/SR:4.2f}/{win:.1f} {text}")
sf.write('/tmp/asmr_dry.wav', v.astype(np.float32), SR)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/asmr_dry.wav', '-af',
    'highpass=f=55,equalizer=f=120:t=q:w=1:g=4,equalizer=f=450:t=q:w=1:g=-2,equalizer=f=6500:t=q:w=2:g=-3,acompressor=threshold=-26dB:ratio=4:attack=5:release=150:makeup=3',
    '-ar', str(SR), '/tmp/asmr_wet.wav'], check=True)
w, _ = sf.read('/tmp/asmr_wet.wav'); w = np.pad(w, (0, max(0, n - len(w))))[:n]
w = w / (np.sqrt(np.mean(w[np.abs(w) > .01] ** 2)) + 1e-9) * .12
g = np.convolve(duck, np.ones(4800) / 4800, 'same')
mix = vo.music * vo.db(3) * (1 - .6 * g) + vo.sfx * vo.db(-6) * (1 - .3 * g)
mix = mix / np.max(np.abs(mix)) * .45
full = np.tanh((mix + w) * 1.3) / np.tanh(1.3) * .9
sf.write('/home/user/Cloud-/ghost-short/audio/asmr_mix.wav', np.stack([full, full], 1).astype(np.float32), SR)
sf.write('/tmp/asmr_vo_only.wav', w.astype(np.float32), SR)
print('\n'.join(rep))
