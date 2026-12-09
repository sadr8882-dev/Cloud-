"""Turn sim events.json into a WAV: pentatonic plucks for splits, pops for takeovers."""
import json, math, wave, sys
import numpy as np
SR = 44100
DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 18.0
ev = json.load(open('events.json'))
out = np.zeros(int(SR * (DUR + 1)))
scale = [0, 2, 4, 7, 9]
def note(deg, base=60):
    o, k = divmod(deg, 5)
    return 440 * 2 ** ((base + 12 * o + scale[k] - 69) / 12)
def add(t, f, dur, amp, harm=0.35, dec=9.0):
    n = int(dur * SR); tt = np.arange(n) / SR
    env = np.exp(-tt * dec) * np.minimum(1, tt * 400)
    w = np.sin(2 * np.pi * f * tt) + harm * np.sin(4 * np.pi * f * tt) + 0.12 * np.sin(6 * np.pi * f * tt)
    i = int(t * SR); out[i:i + n] += (w * env * amp)[:len(out) - i]
last = {}
k = 0
for t, kind, n in ev:
    slot = (kind, int(t * 30))
    last[slot] = last.get(slot, 0) + 1
    if last[slot] > 2:
        continue
    if kind == 'split':
        deg = k % 15; k += 1
        add(t, note(deg), 0.5, 0.22 / (1 + n / 400))
    elif kind == 'wall':
        add(t, 1800, 0.05, 0.05, 0, 60)
    elif kind == 'infect':
        add(t, note((n // 25) % 10, 48), 0.35, 0.16, 0.6, 12)
    elif kind == 'seed':
        for d in (0, 4, 7):
            add(t, note(d, 48), 2.0, 0.18, 0.4, 2.5)
# final chord
for d in (0, 2, 4, 7):
    add(DUR - 3.0, note(d, 55), 3.0, 0.12, 0.3, 1.5)
out = out[:int(SR * DUR)]
out = np.tanh(out * 1.4) / np.tanh(1.4)
out *= 0.9 / (np.abs(out).max() + 1e-9)
pcm = (out * 32767).astype('<i2')
with wave.open('sfx.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('sfx.wav', len(ev), 'events')
