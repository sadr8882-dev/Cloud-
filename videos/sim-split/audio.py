"""events.json -> sfx.wav. Matches the reference: quiet between crushes; on each crush a low
thud (~64 Hz + ~146 Hz body) with a crunch; a small metal click when the jaws lock."""
import json, wave, sys
import numpy as np
SR = 44100
DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 20.0
ev = json.load(open('events.json'))
out = np.zeros(int(SR * (DUR + 2)))
rng = np.random.default_rng(2)
def put(t, sig):
    i = max(0, int(t * SR)); out[i:i + len(sig)] += sig[:len(out) - i]
def thud(n):
    tt = np.arange(int(0.6 * SR)) / SR
    a = min(1.0, 0.45 + 0.08 * np.log2(1 + n))
    body = (np.sin(2*np.pi*64*tt) * np.exp(-tt*9) + 0.6*np.sin(2*np.pi*146*tt) * np.exp(-tt*14))
    nz = rng.standard_normal(len(tt))
    crunch = np.convolve(nz, np.ones(6)/6, 'same') * np.exp(-tt*30) * (0.25 + 0.05*np.log2(1+n))
    return a * (body + crunch)
def click():
    tt = np.arange(int(0.08 * SR)) / SR
    return 0.18 * (np.sin(2*np.pi*1900*tt) + 0.5*np.sin(2*np.pi*3100*tt)) * np.exp(-tt*80)
def pop(n):
    tt = np.arange(int(0.25 * SR)) / SR
    f = 380 + 40 * min(n, 20)
    return 0.12 * np.sin(2*np.pi*f*tt*(1+tt*2)) * np.exp(-tt*16)
for e in ev:
    t, kind, side, n = e
    if kind == 'lock':
        put(t, click())
    elif kind == 'crush':
        put(t - 0.01, thud(n))
        put(t + 0.06, pop(n))
out = out[:int(SR * DUR)]
out = np.tanh(out * 1.5) / np.tanh(1.5)
out *= 0.9 / (np.abs(out).max() + 1e-9)
with wave.open('sfx.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype('<i2').tobytes())
print('sfx ok')
