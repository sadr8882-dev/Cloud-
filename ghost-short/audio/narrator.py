"""Мужской рассказчик от третьего лица. Эмоции — через паузы (многоточия), темп по репликам и громкость; финал с лёгкой реверберацией."""
import sys, numpy as np, soundfile as sf
import vo
TOTAL = 52.5
vo.music = np.pad(vo.music, (0, int(TOTAL * 48000) - len(vo.music)))
vo.sfx = np.pad(vo.sfx, (0, int(TOTAL * 48000) - len(vo.sfx)))
SR = 48000
# (start s, latest end s, text, speed, gain)  — темп ниже = напряжённее
NARR = [
    (0.4, 4.9, "Anna lived alone. At least... she thought she did.", 0.88, 1.0),
    (5.2, 9.9, "Every night, at three oh seven... the footsteps came.", 0.85, 1.0),
    (10.3, 14.1, "Cups moved. Lights flickered. Something was here.", 0.92, 1.05),
    (14.4, 19.2, "So Anna set a trap. Tonight... she would finally see it.", 0.9, 1.05),
    (19.4, 22.3, "She screamed at it to leave her home!", 1.0, 1.35),
    (25.4, 28.3, "In the morning... she pressed play.", 0.85, .95),
    (28.6, 32.9, "But the camera didn't see a ghost.", 0.88, 1.0),
    (33.35, 36.5, "It saw a young couple. Terrified... of her.", 0.9, 1.1),
    (36.6, 39.6, "Because Anna... wasn't on the tape.", 0.82, 1.0),
    (39.9, 43.3, "She died here. Last winter.", 0.78, .95),
    (43.4, 46.9, "Now they hear the footsteps... at three oh seven.", 0.9, .95),
    (49.5, 52.4, "And Anna still thinks... it's her house.", 0.85, .9),
]
def reverb(a, sec=1.4, mix=.28):
    rng = np.random.default_rng(3); L = int(sec * SR)
    ir = rng.standard_normal(L) * np.exp(-np.arange(L) / SR * 4.5); ir /= np.sqrt(np.sum(ir ** 2))
    from scipy.signal import fftconvolve
    wet = np.zeros(len(a) + L); c = fftconvolve(a, ir); wet[:len(c)] = c[:len(a) + L]; out = np.zeros(len(a) + L); out[:len(a)] += a; return out * (1 - mix) + wet * mix
def build(voice, out):
    n = len(vo.music); v = np.zeros(n); duck = np.zeros(n); rep = []
    for i, (st, end, text, sp, gain) in enumerate(NARR):
        a = vo.tts(text, voice, sp); win = end - st
        if len(a) / SR > win: a = vo.tts(text, voice, sp * (len(a) / SR) / win * 1.03)
        a = a / (np.sqrt(np.mean(a[np.abs(a) > .01] ** 2)) + 1e-9) * .12 * gain
        if i == len(NARR) - 1: a = reverb(a, 1.8, .35)
        s = int(st * SR); e = min(n, s + len(a)); v[s:e] += a[:e - s]
        duck[max(0, s - 4800):min(n, e + 9600)] = 1
        rep.append(f"{st:5.1f}s {len(vo.tts(text, voice, sp))/SR:4.2f}s/{win:.1f} {text}")
    g = np.convolve(duck, np.ones(4800) / 4800, 'same')
    mix = vo.music * vo.db(3) * (1 - .55 * g) + vo.sfx * vo.db(-6) * (1 - .25 * g)
    mix = mix / np.max(np.abs(mix)) * .55
    full = np.tanh((mix + reverb(v, .6, .12)[:n]) * 1.3) / np.tanh(1.3) * .9
    sf.write(out, np.stack([full, full], 1).astype(np.float32), SR); return rep
if __name__ == '__main__':
    for voice in sys.argv[1:]:
        print(voice); print('\n'.join(build(voice, f'/home/user/Cloud-/ghost-short/audio/narr_{voice}.wav')))
