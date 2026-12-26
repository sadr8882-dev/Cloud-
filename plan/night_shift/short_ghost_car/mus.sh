ffmpeg -y -loglevel error -i au/mix.wav -stream_loop -1 -i /home/user/Cloud-/assets/bgm30_quiet.wav -filter_complex "[0:a]volume=-0.1dB[v];[v][1:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.77:level=disabled[a]" -map "[a]" -ar 48000 au/fin.wav
ffmpeg -hide_banner -nostats -i au/fin.wav -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E "I:|Peak"
curl -sS -F model_id=scribe_v1 -F file=@au/fin.wav https://api.elevenlabs.io/v1/speech-to-text | python3 -c "import json,sys;print(json.load(sys.stdin).get('text'))"
