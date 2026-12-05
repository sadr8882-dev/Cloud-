#!/bin/bash
# usage: audit.sh outdir [step]
OUT=$1;STEP=${2:-0.5};rm -rf $OUT;mkdir -p $OUT
TS=$(python3 -c "s=$STEP;print(' '.join(str(round(i*s,2)) for i in range(int(74.4/s)+1)))")
arr=($TS);N=${#arr[@]}
for w in 0 1 2 3;do L="";for((i=w;i<N;i+=4));do L="$L,${arr[$i]}";done;L=${L:1}
 node $(dirname $0)/../stills.js $L $OUT > $OUT/log$w.txt 2>&1 & done;wait
grep -h "ERR\|LOG" $OUT/log*.txt | sort | uniq -c | head
