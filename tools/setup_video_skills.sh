#!/usr/bin/env bash
# Installs what the video skills in .claude/skills need on this machine. Safe to run again.
#   bash tools/setup_video_skills.sh            everything
#   bash tools/setup_video_skills.sh shorts     only the named ones: ffmpeg hyperframes shorts ghost openmontage
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SK="$ROOT/.claude/skills"
OM_DIR="$HOME/tools/OpenMontage"
OM_COMMIT=cdf36a0   # the version that was checked; change on purpose only

ffmpeg_skill() { npx -y ffmpeg-skill --version; }
hyperframes() { (cd "$HOME" && npx -y hyperframes --version); }
shorts() {
  [ -x "$HOME/.shorts-skill/bin/python" ] || python3 -m venv "$HOME/.shorts-skill"
  "$HOME/.shorts-skill/bin/pip" install -q -r "$SK/shorts/requirements.txt"
  (cd "$SK/shorts/remotion" && npm install --silent --no-package-lock)
}
ghost() {   # before using ghost-editor: export PATH="$HOME/.venvs/media/bin:$PATH"
  [ -x "$HOME/.venvs/media/bin/python" ] || python3 -m venv "$HOME/.venvs/media"
  "$HOME/.venvs/media/bin/pip" install -q numpy opencv-python-headless pillow google-genai openai-whisper yt-dlp
}
openmontage() {
  [ -d "$OM_DIR/.git" ] || git clone -q --filter=blob:limit=5m https://github.com/calesthio/OpenMontage "$OM_DIR"
  git -C "$OM_DIR" checkout -q "$OM_COMMIT"
  make -C "$OM_DIR" setup
}

[ $# -gt 0 ] || set -- ffmpeg hyperframes shorts ghost openmontage
for s in "$@"; do
  echo "== $s"
  case "$s" in
    ffmpeg) ffmpeg_skill ;;
    hyperframes|shorts|ghost|openmontage) "$s" ;;
    *) echo "unknown: $s" >&2; exit 2 ;;
  esac
done
echo "== done"
