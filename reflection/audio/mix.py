# mix narration + SFX for REFLECTION -> audio/mix.wav   (python3 audio/mix.py, from reflection/)
import numpy as np, subprocess, os
SR = 48000; DUR = 59.0; D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')
def load(n):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{D}/{n}.mp3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()
out = np.zeros(int(SR * DUR), np.float32); voice = np.zeros_like(out)
def fade(x, a=.05, b=.3):
    x = x.copy(); na, nb = int(a * SR), int(b * SR)
    if na: x[:na] *= np.linspace(0, 1, na)
    if nb: x[-nb:] *= np.linspace(1, 0, nb)
    return x
def put(n, t, g=1., dur=None, loop=False, buf=None, fi=.05, fo=.3):
    x = load(n)
    if dur is not None:
        if loop:
            reps = int(np.ceil(dur * SR / len(x))) + 1; x = np.tile(x, reps)
        x = x[:int(dur * SR)]
    x = fade(x, fi, fo) * g; i = int(t * SR); b = out if buf is None else buf
    j = min(len(b), i + len(x)); b[i:j] += x[:j - i]
def env(points):  # piecewise-linear gain curve over the whole timeline
    ts, gs = zip(*points); return np.interp(np.arange(len(out)) / SR, ts, gs).astype(np.float32)
# beds
bed = np.zeros_like(out); put('rain', 0, .32, DUR, True, bed, 1.5, 2.0)
dr = np.zeros_like(out); put('drone', 8, 1., DUR - 8, True, dr, 3, 2)
out += bed * env([(0, 1), (53.2, 1), (53.25, 1.5), (53.95, 1.5), (54.0, .0), (54.6, .45), (59, .3)])
out += dr * env([(0, 0), (9, 0), (20, .18), (30, .3), (37.8, .4), (40, .25), (47, .35), (53.2, .55), (53.95, .55), (54.0, 0), (59, 0)])
# her steps, running, the fall
put('steps', 0.3, .22, 12.2, True, fo=.4); put('steps', 15.0, .22, 11.0, True, fo=.5)
put('run', 31.9, .55, 6.0, True, fo=.2); put('splash', 37.75, .85)
put('heart', 26.6, .3, 11.2, True, fo=.6); put('heart', 47.0, .45, 6.2, True, fo=.1)
# lamps
put('glitch', 20.75, .35); put('spark', 21.25, .8); put('buzz', 26.5, .32, 5.6, True); put('buzz', 47.0, .25, 6.2, True, fo=.1)
# the reflection
put('whoosh', 13.4, .45); put('whoosh', 20.9, .45); put('glitch', 28.6, .4); put('whoosh', 28.9, .5); put('whoosh', 44.5, .55)
put('gurgle', 48.6, .55, 4.6, True, fo=.1)
put('scare', 53.2, 1.15, fo=.25); put('boom', 54.0, .95, fi=0, fo=1.5)
# narration (Adam), ducking the bed under it
for n, t in [('v1', 1.0), ('v2', 13.6), ('v3', 27.2), ('v5', 45.6), ('v4', 55.6)]: put(n, t, 1.0, buf=voice, fi=.01, fo=.1)
lvl = np.abs(voice); k = int(.25 * SR); c = np.cumsum(np.concatenate([[0], lvl])); sm = np.convolve(lvl[::100], np.ones(k // 100) / (k // 100), 'same').repeat(100)[:len(lvl)]; duck = 1 - .45 * np.clip(sm / (sm.max() + 1e-9) * 4, 0, 1)
out = out * duck + voice * 1.1
out[int(53.95 * SR):int(54.0 * SR)] *= np.linspace(1, 0, int(.05 * SR))
out /= np.abs(out).max() / .89
pcm = (np.clip(out, -1, 1) * 32767).astype(np.int16)
st = np.stack([pcm, pcm], 1).tobytes()
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mix.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=st)
print('mix ->', p)
