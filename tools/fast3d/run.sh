#!/bin/bash
# Speeds up a cartoon render without touching its code:  tools/fast3d/run.sh bash go.sh
export NODE_OPTIONS="--require $(cd "$(dirname "$0")" && pwd)/preload.js ${NODE_OPTIONS:-}"
exec "$@"
