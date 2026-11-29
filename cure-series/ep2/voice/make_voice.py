"""Narration for "30 DAYS TO CURE" episode 2 (our own story): Kokoro am_fenrir, natural pitch,
then word timings from Whisper (faster-whisper word timestamps) for the word-by-word captions.
Usage: python make_voice.py <kokoro.onnx> <voices.bin> <voice> <semitones>"""
import json, os, subprocess, sys, tempfile, wave
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
SR = 48000
LINES = [
    ("In this town, the streetlights still came on. Like nothing was wrong.", 0.6),
    ("You voted. So I stayed home and waited for Mom.", 0.5),
    ("Midnight. Sirens everywhere. Then headlights tore down our street.", 0.4),
    ("Her car smashed into our mailbox.", 0.6),
    ("She got out. Bleeding. Running for the door.", 0.4),
    ("Then I saw Mister Dale. Our neighbor. What was left of him.", 0.5),
    ("He grabbed her by the hair. Right on our porch.", 0.4),
    ("I hit him with my skateboard. Again. And again. Until he stopped moving.", 0.6),
    ("Too late. He'd already bitten her.", 0.9),
    ("Inside, Mom pulled a syringe from her bag. Serum. It slows it down. It doesn't stop it.", 0.5),
    ("Then she saw my hand. And she went very quiet.", 0.7),
    ("Her radio crackled.", 0.4),
    ("Ryan. This is Doctor Hale. I can make a cure. I need five ingredients. Bring them to me.", 0.5, "bm_george"),
    ("How does he know my name?", 0.6),
    ("Then something hit the window. Then another. Then all of them.", 0.4),
    ("Mom locked herself in the basement. Go, she said. Don't come back without it.", 0.5),
    ("In the garage: my skateboard, fast and loud. My bike, slow and quiet.", 0.4),
    ("Twenty-nine days left.", 1.0),
]
def main(model, voices, voice, semi):
    k = Kokoro(model, voices); tmp = tempfile.mkdtemp()
    pieces, t, lines = [np.zeros(int(0.25 * SR), np.float32)], 0.25, []
    for i, (text, pause, *vv) in enumerate(LINES):
        a, sr = k.create(text, voice=(vv[0] if vv else voice), speed=float(os.environ.get("SPEED", "0.95")), lang="en-us"); sf.write(f"{tmp}/r.wav", a, sr)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/r.wav", "-af", (f"aresample={SR},highpass=f=380,lowpass=f=3200,acrusher=bits=10:mix=0.25,volume=1.6," if vv else f"aresample={SR},") + f"rubberband=pitch={2 ** (float(semi) / 12):.4f}:formant=shifted:pitchq=quality", "-ac", "1", f"{tmp}/c.wav"], check=True)
        with wave.open(f"{tmp}/c.wav") as w: a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        on = np.where(np.convolve(np.abs(a), np.ones(480) / 480, "same") > 0.01)[0]; a = a[max(0, on[0] - 240): on[-1] + 1200]
        lines.append({"i": i, "text": text, "s": round(t, 3), "e": round(t + len(a) / SR, 3)})
        pieces += [a, np.zeros(int(pause * SR), np.float32)]; t += len(a) / SR + int(pause * SR) / SR
    y = np.concatenate(pieces); y = y / np.abs(y).max() * 0.89
    with wave.open(f"{tmp}/all.wav", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/all.wav", "-af", "highpass=f=90,equalizer=f=3000:t=q:w=1.4:g=2,acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=1", "-ac", "1", "-c:a", "pcm_s16le", "voice.wav"], check=True)
    json.dump(lines, open("lines.json", "w"), indent=0)
    # word timings from Whisper, matched back to each line
    from faster_whisper import WhisperModel
    m = WhisperModel(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../tools/models/faster-whisper-small"), device="cpu", compute_type="int8")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "voice.wav", "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], check=True, capture_output=True).stdout
    segs, _ = m.transcribe(np.frombuffer(raw, np.int16).astype(np.float32) / 32768, language="en", word_timestamps=True, initial_prompt=" ".join(l["text"] for l in lines))
    words = []
    for s in segs:
        for w in s.words:
            li = next((l["i"] for l in lines if l["s"] - 0.15 <= w.start <= l["e"] + 0.15), -1)
            words.append({"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3), "i": li})
    json.dump(words, open("words.json", "w"), indent=0)
    print(f"{t:.2f} s, {len(words)} words")
    for l in lines: print(l["i"], l["s"], l["e"], l["text"][:50])
if __name__ == "__main__":
    main(*sys.argv[1:5])
