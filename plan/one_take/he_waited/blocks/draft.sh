cat head.js tail.js act.js > ep.js; npx esbuild ep.js --bundle --outfile=ep.b.js --log-level=error || exit 1; rm -f t/d*.jpg
for k in 0 1 2 3; do SC0=3 node rv.js t/d $(seq $((k*30)) 120 5399) > t/dr$k.log 2>&1 & done; node cam.js > t/cam.log 2>&1 & wait; grep -hiE 'error|ERR' t/dr*.log | sort | uniq -c | head -4
