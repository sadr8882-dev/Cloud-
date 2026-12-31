cd /tmp/claude-0/s/850048788910/scratchpad/n15; for i in 0 18 11 5 $(seq 1 4) $(seq 6 10) $(seq 12 17) $(seq 19 23); do echo $((i*103)); done | xargs -P4 -L1 bash one.sh; bash fin.sh
