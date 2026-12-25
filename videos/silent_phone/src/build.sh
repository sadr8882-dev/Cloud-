python3 - <<'P'
c=open('src/core.js').read();m=open('src/main.js').read();s=open('src/shots.js').read();r=open('src/rig.js').read()
open('src/all.js','w').write(m.replace('//@@CORE',c).replace('//@@RIG',r).replace('//@@SHOTS',s))
P
npx esbuild src/all.js --bundle --outfile=app.js --log-level=warning
