# mix narration + SFX + music for THE GATE -> audio/mix.wav   (python3 audio/mix.py)
import numpy as np, subprocess, os
SR = 48000; DUR = 60.0; D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')
def load(n):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{D}/{n}.mp3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()
out = np.zeros(int(SR * DUR), np.float32); voice = np.zeros_like(out)
def fade(x, a=.02, b=.3):
    x = x.copy(); na, nb = min(len(x), int(a * SR)), min(len(x), int(b * SR))
    if na: x[:na] *= np.linspace(0, 1, na)
    if nb: x[-nb:] *= np.linspace(1, 0, nb)
    return x
def put(n, t, g=1., dur=None, loop=False, buf=None, fi=.02, fo=.3):
    x = load(n)
    if dur is not None:
        if loop: x = np.tile(x, int(np.ceil(dur * SR / len(x))) + 1)
        x = x[:int(dur * SR)]
    x = fade(x, fi, fo) * g; i = int(t * SR); b = out if buf is None else buf
    j = min(len(b), i + len(x)); b[i:j] += x[:j - i]
def env(points):
    ts, gs = zip(*points); return np.interp(np.arange(len(out)) / SR, ts, gs).astype(np.float32)
# beds: wind, drone, battle drums
bed = np.zeros_like(out); put('wind', 0, 1., DUR, True, bed, 1.0, 2.0)
out += bed * env([(0, .5), (9, .55), (16.5, .4), (22, .2), (40, .2), (46, .3), (54, .4), (56, .25), (60, .1)])
dr = np.zeros_like(out); put('drone', 8, 1., DUR - 8, True, dr, 2, 2)
out += dr * env([(0, 0), (8, 0), (13, .35), (16, .25), (22, .1), (40, .15), (44, .3), (50, .4), (54.6, .5), (56, .2), (60, 0)])
mu = np.zeros_like(out); put('drums', 22.2, 1., 18.8, True, mu, .05, 1.2)
out += mu * env([(0, .55), (37.3, .6), (37.45, .15), (38.2, .5), (39, .35), (41, 0), (60, 0)])
# storm and the gate
for t, g in [(2.0, .35), (4.3, .3), (7.4, .6), (12.3, .7)]: put('thunder', t, g)
put('portal', 9.6, .8, fo=1.0); put('whoosh', 13.1, .6); put('impact', 14.0, 1.0); put('boom', 14.0, .6)
put('footrun', 16.5, .5, 3.8, True, fo=.2)
put('charge', 21.1, .7); put('strike', T := 22.4, .6); put('zap', 22.4, .3)
# the fight
for t in (24.9, 26.95, 27.2, 27.45, 27.7, 29.3, 29.9, 30.5, 32.15, 37.15): put('swoosh', t, .55)
put('impact', 27.95, .7); put('zap', 27.95, .35)
for t, g in [(25.15, .9), (29.45, .75), (30.05, .75), (30.65, .8)]: put('clash', t, g)
put('slam', 32.4, 1.0); put('boom', 32.4, .4)
put('zap', 35.2, .9); put('thunder', 35.2, .6)
put('strike', 37.4, 1.0); put('boom', 37.4, .8)
# the reveal and the ending
put('clash', 42.95, .35, fo=.6); put('crumble', 48.6, .7); put('armor', 52.1, .8); put('portal', 52.9, .45, fo=1.0)
put('sting', 54.4, .9, fo=1.5); put('boom', 55.0, .7, fo=2.0)
# narration
VT = {'v1': .6, 'v2': 9.6, 'v3': 16.6, 'v4': 40.8, 'v5': 43.8, 'k1': 46.6, 'v6': 51.0}
for n, t in VT.items(): put(n, t, 1.0 if n != 'k1' else 1.1, buf=voice, fi=.01, fo=.1)
lvl = np.abs(voice); k = int(.25 * SR) // 100; sm = np.convolve(lvl[::100], np.ones(k) / k, 'same').repeat(100)[:len(lvl)]
duck = 1 - .5 * np.clip(sm / (sm.max() + 1e-9) * 4, 0, 1)
out = out * duck + voice * 1.15
out /= np.abs(out).max() / .89
pcm = (np.clip(out, -1, 1) * 32767).astype(np.int16)
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mix.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.stack([pcm, pcm], 1).tobytes())
print('mix ->', p)
