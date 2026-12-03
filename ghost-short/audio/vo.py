"""Английская озвучка (Kokoro TTS, локально) + микс: музыка +3 дБ, SFX -6 дБ, голос без изменений, музыка приглушается под голосом."""
import sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from scipy.signal import resample_poly
SR = 48000
D = '/home/user/Cloud-/ghost-short/audio/'
k = Kokoro(D + 'models/kokoro-v1.0.onnx', D + 'models/voices-v1.0.bin')
# (start s, latest end s, who, text, speed)
LINES = [
    (0.6, 4.8, 'A', "Everyone says this building is quiet.", 0.95),
    (5.4, 9.9, 'A', "Three oh seven. Every night. Footsteps.", 0.9),
    (10.4, 13.9, 'A', "Things move when I'm not looking.", 0.95),
    (14.6, 18.6, 'A', "Tonight... I'm going to see you.", 0.9),
    (19.6, 21.9, 'A', "Get out of my house!", 1.05),
    (25.6, 28.2, 'A', "Let's see who you are.", 0.95),
    (33.8, 36.2, 'T', "Is... is somebody there?", 0.95),
    (37.0, 39.2, 'A', "Why can't I see myself?", 0.95),
    (47.0, 48.9, 'A', "It's still... my house.", 0.85),
]
def tts(text, voice, speed):
    a, sr = k.create(text, voice=voice, speed=speed, lang='en-us' if voice[0] == 'a' else 'en-gb')
    a = resample_poly(a, SR, sr)
    nz = np.where(np.abs(a) > .01)[0]
    return a[max(0, nz[0] - 480): nz[-1] + 2400] if len(nz) else a
stems = np.load(D + 'stems.npz'); music, sfx = stems['music'], stems['sfx']; n = len(music)
db = lambda x: 10 ** (x / 20)
def build(anya, tenant='am_michael', out=None):
    vo = np.zeros(n); duck = np.zeros(n); report = []
    for st, end, who, text, sp in LINES:
        a = tts(text, anya if who == 'A' else tenant, sp)
        win = end - st
        if len(a) / SR > win:  # speed up to fit the window (pitch-preserving via resample of speed param)
            a = tts(text, anya if who == 'A' else tenant, sp * (len(a) / SR) / win * 1.03)
        a = a / (np.sqrt(np.mean(a[np.abs(a) > .01] ** 2)) + 1e-9) * .12
        if who == 'A' and text.startswith('Get out'): a *= 1.5
        s = int(st * SR); e = min(n, s + len(a)); vo[s:e] += a[:e - s]
        duck[max(0, s - 4800):min(n, e + 9600)] = 1
        report.append(f"{st:5.1f}s {len(a)/SR:4.2f}s/{win:.1f} {text}")
    g = np.convolve(duck, np.ones(4800) / 4800, 'same')
    mus = music * db(3) * (1 - .5 * g)
    mix = mus + sfx * db(-6)
    pk = np.max(np.abs(mix)); mix = mix / pk * .55
    full = mix + vo
    full = np.tanh(full * 1.3) / np.tanh(1.3) * .9
    sf.write(out, np.stack([full, full], 1).astype(np.float32), SR)
    return report
if __name__ == '__main__':
    for v in sys.argv[1:]:
        r = build(v, out=D + f'mix_{v}.wav'); print(v); print('\n'.join(r))
