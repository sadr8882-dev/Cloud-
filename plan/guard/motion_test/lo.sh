bash b.sh; sed 's/const W=1080,H=1920/const W=270,H=480/' ep.js > lo.js; npx esbuild lo.js --bundle --outfile=lo.b.js --log-level=error
