# Usage: tts.py <dir>  — voices script.json with Kokoro (local, free) and builds voice.wav + timeline.json
import json, sys, os, subprocess
import soundfile as sf
from kokoro_onnx import Kokoro
M = os.environ.get("KOKORO_DIR", "/tmp/claude-0/s/449904304459/scratchpad/kmodel")
VOICE = os.environ.get("VOICE", "af_heart")
k = Kokoro(f"{M}/kokoro-v1.0.onnx", f"{M}/voices-v1.0.bin")
d = sys.argv[1]
lines = json.load(open(f"{d}/script.json")); os.makedirs(f"{d}/audio", exist_ok=True)
gap = 0.35; t = 0.4; timeline = []; parts = []
for i, l in enumerate(lines):
    out = f"{d}/audio/{i:02d}_{l['id']}.wav"
    samples, sr = k.create(l["text"], voice=VOICE, speed=1.08, lang="en-us")
    sf.write(out, samples, sr)
    dur = len(samples) / sr
    timeline.append({"id": l["id"], "text": l["text"], "start": round(t, 3), "dur": round(dur, 3)})
    parts.append((out, t)); t += dur + gap
total = round(t + 0.8, 3)
json.dump({"total": total, "scenes": timeline}, open(f"{d}/timeline.json", "w"), indent=1)
inputs = sum([["-i", p] for p, _ in parts], [])
filt = "".join(f"[{i}]adelay={int(s*1000)}|{int(s*1000)}[a{i}];" for i, (_, s) in enumerate(parts))
filt += "".join(f"[a{i}]" for i in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0,apad,atrim=0:{total}[out]"
subprocess.check_call(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", filt, "-map", "[out]", "-ar", "44100", "-ac", "2", f"{d}/voice.wav"])
print(d, "total", total, [(s["id"], s["start"], s["dur"]) for s in timeline])
