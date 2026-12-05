const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:600,height:1000}});
p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>{if(m.type()==='error')console.log('LOG',m.text())});
await p.goto('file://'+__dirname+'/film.html');await p.waitForFunction(()=>window.READY||window.FAIL,null,{timeout:180000});const f=await p.evaluate(()=>window.FAIL);if(f){console.log(f);process.exit(1)}
const ts=process.argv[2].split(',').map(Number);const dir=process.argv[3];fs.mkdirSync(dir,{recursive:true});
for(const t of ts){const t0=Date.now();const d=await p.evaluate(t=>frame(t,.8),t);fs.writeFileSync(`${dir}/s_${t}.jpg`,Buffer.from(d.split(',')[1],'base64'));console.log(t,Date.now()-t0,'ms')}
await b.close()})();
