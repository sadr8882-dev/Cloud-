#!/bin/bash
# Renders the same frames with and without the speed-up and compares them. Run in the scene folder (it has rv.js):
#   tools/fast3d/check.sh 60 900 1300 2100
set -e
D=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d); mkdir "$T/off" "$T/on"; n=$#; h=$(((n + 1) / 2))
half() { bash "$D/run.sh" node rv.js "$1" "${@:2}"; }
FAST3D=0 half "$T/off/" "${@:1:h}" > "$T/1" 2>&1 & half "$T/on/" "${@:1:h}" > "$T/2" 2>&1 &
if [ $n -gt $h ]; then FAST3D=0 half "$T/off/" "${@:h+1}" > "$T/3" 2>&1 & half "$T/on/" "${@:h+1}" > "$T/4" 2>&1 & fi
wait; grep -h '\[fast3d\]\|ERR' "$T"/[1-4] | sort -u || true
python3 - "$T" $n <<'P'
import sys,glob,os,numpy as np
from PIL import Image
T,n=sys.argv[1],int(sys.argv[2]);bad=0;L=sorted(glob.glob(T+'/off/*.jpg'))
for a in L:
    b=a.replace('/off/','/on/');d=255
    if os.path.exists(b):d=int(np.abs(np.asarray(Image.open(a)).astype(int)-np.asarray(Image.open(b)).astype(int)).max())
    if d:bad+=1;print('DIFFERENT',os.path.basename(a),'max',d)
ms=lambda fs:sum(int(l.split()[1]) for f in fs if os.path.exists(T+f) for l in [x for x in open(T+f) if x.split() and x.split()[0].isdigit()][2:])
o,k=ms(['/1','/3']),ms(['/2','/4'])
print(f'{len(L)-bad} of {n} frames identical'+(f', {o/k:.2f}x faster (without the first two frames of each run)' if k else ''))
sys.exit(bad>0 or len(L)!=n)
P
