cd /tmp/claude-0/s/850048788910/scratchpad/g5; rm -f seg/*
node rv.js seg 0 264 seg/0.mp4 & node rv.js seg 264 520 seg/1.mp4 & node rv.js seg 520 790 seg/2.mp4 & node rv.js seg 790 1056 seg/3.mp4 & wait; ls -la seg/*.mp4
