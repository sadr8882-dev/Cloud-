"""Generate a voice-over with Kokoro TTS and word timings with faster-whisper.

usage: python voice.py SCRIPT.txt OUT_DIR [--voice am_michael] [--speed 1.05]
Writes OUT_DIR/voice.wav (48 kHz mono) and OUT_DIR/words.json ([{"w","s","e"}]).
SCRIPT.txt: one paragraph per line; a short pause is inserted between paragraphs.
Run with a Python 3.12 env that has: kokoro>=0.9 soundfile faster-whisper torch(cpu).
"""
import sys, json, argparse
import numpy as np
import soundfile as sf

ap = argparse.ArgumentParser()
ap.add_argument("script"); ap.add_argument("out")
ap.add_argument("--voice", default="am_michael"); ap.add_argument("--speed", type=float, default=1.05)
ap.add_argument("--gap", type=float, default=0.35)
a = ap.parse_args()

import os
paras = [l.strip() for l in open(a.script, encoding="utf-8") if l.strip()]
if os.environ.get("ALIGN_ONLY"):
    wav48, _ = sf.read(f"{a.out}/voice.wav", dtype="float32")
else:
    from kokoro import KPipeline
    pipe = KPipeline(lang_code="a")
    chunks = []
    for p in paras:
        for _, _, audio in pipe(p, voice=a.voice, speed=a.speed):
            chunks.append(np.asarray(audio, np.float32))
        chunks.append(np.zeros(int(24000 * a.gap), np.float32))
    wav24 = np.concatenate(chunks)
    # resample 24k -> 48k (linear is fine for speech at 2x)
    x = np.arange(len(wav24) * 2) / 2.0
    wav48 = np.interp(x, np.arange(len(wav24)), wav24).astype(np.float32)
    wav48 = wav48 / max(1e-6, np.abs(wav48).max()) * 0.9
    os.makedirs(a.out, exist_ok=True)
    sf.write(f"{a.out}/voice.wav", wav48, 48000, subtype="PCM_16")

from faster_whisper import WhisperModel
m = WhisperModel("small.en", device="cpu", compute_type="int8")
x16 = np.arange(0, len(wav48), 3.0)
audio16 = np.interp(x16, np.arange(len(wav48)), wav48).astype(np.float32)
segs, _ = m.transcribe(audio16, word_timestamps=True, beam_size=5, language="en",
                       condition_on_previous_text=False, vad_filter=True)
words = [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)}
         for s in segs for w in s.words]
json.dump(words, open(f"{a.out}/words.json", "w"), indent=0)
print(len(words), "words,", round(len(wav48) / 48000, 2), "s")
