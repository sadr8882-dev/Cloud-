cd /tmp/claude-0/s/850048788910/scratchpad/n17
while pgrep -f "xargs -P4 -L1 bash one.sh" >/dev/null; do sleep 3; done; sleep 2
printf '%s\n' 1152 1248 1536 2496 2592 | xargs -P4 -L1 bash one.sh
bash fin.sh && bash qa.sh guard.mp4
