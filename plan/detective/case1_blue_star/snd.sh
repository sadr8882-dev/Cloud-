ffmpeg -y -loglevel error -i au/mix.wav -af "volume=${1:-0}dB,alimiter=limit=0.80:level=disabled" -ar 48000 au/fin.wav
ffmpeg -hide_banner -nostats -i au/fin.wav -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E "I:|Peak"
curl -sS -F model_id=scribe_v1 -F file=@au/fin.wav https://api.elevenlabs.io/v1/speech-to-text | python3 -c "import json,sys;print(json.load(sys.stdin).get('text'))"
