"""events.json -> sfx.wav: metal clank + rising chord on every squeeze, ticks on wall hits."""
import json, wave, sys
import numpy as np
SR = 44100
DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 18.0
ev = json.load(open('events.json'))
out = np.zeros(int(SR * (DUR + 2)))
rng = np.random.default_rng(1)
scale = [0, 2, 4, 7, 9]
def hz(deg, base=57):
    o, k = divmod(deg, 5); return 440 * 2 ** ((base + 12 * o + scale[k] - 69) / 12)
def put(t, sig):
    i = int(t * SR); out[i:i + len(sig)] += sig[:len(out) - i]
def tone(f, dur, amp, dec, harm=0.3):
    tt = np.arange(int(dur * SR)) / SR
    env = np.exp(-tt * dec) * np.minimum(1, tt * 500)
    return amp * env * (np.sin(2*np.pi*f*tt) + harm*np.sin(4*np.pi*f*tt) + 0.1*np.sin(6*np.pi*f*tt))
def clank(amp):
    tt = np.arange(int(0.35 * SR)) / SR
    metal = sum(np.sin(2*np.pi*f*tt) * a for f, a in ((523, 1), (1187, .6), (1931, .4), (2903, .25)))
    nz = rng.standard_normal(len(tt)) * np.exp(-tt * 60) * 0.6
    thump = np.sin(2*np.pi*70*tt) * np.exp(-tt * 18) * 1.4
    return amp * (metal * np.exp(-tt * 14) * 0.35 + nz + thump)
k = 0; seen = {}
for e in ev:
    t, kind = e[0], e[1]
    if kind == 'wall':
        b = int(t * 30)
        if seen.get(b): continue
        seen[b] = 1
        put(t, tone(1600, 0.05, 0.05, 70, 0))
    elif kind == 'squeeze':
        caught = e[3]
        put(t - 0.02, clank(0.22))
        if caught:
            for j, d in enumerate((0, 2, 4)):
                put(t + j * 0.035, tone(hz(k + d), 0.9, 0.12, 4.5))
            k += 1
for d in (0, 2, 4, 7):
    put(DUR - 3.0, tone(hz(d, 45), 3.0, 0.08, 1.2))
out = out[:int(SR * DUR)]
out = np.tanh(out * 1.3) / np.tanh(1.3)
out *= 0.9 / (np.abs(out).max() + 1e-9)
with wave.open('sfx.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype('<i2').tobytes())
print('sfx ok')
