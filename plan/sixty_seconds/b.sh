(echo "import{FBXLoader}from'three/examples/jsm/loaders/FBXLoader.js';"; cat head.js p1.js rig.js world.js film.js take.js) > ep.js && npx esbuild ep.js --bundle --outfile=ep.b.js --log-level=warning
sed 's/const W=1080,H=1920/const W=270,H=480/' ep.js > lo.js; npx esbuild lo.js --bundle --outfile=lo.b.js --log-level=error
