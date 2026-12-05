const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:600,height:1000}});
p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>console.log('LOG',m.text()));
await p.goto('file://'+__dirname+'/render.html');
const ts=process.argv[2].split(',').map(Number);fs.mkdirSync(process.argv[3],{recursive:true});
for(const t of ts){const d=await p.evaluate(f=>{renderFrame(f);return document.getElementById('c').toDataURL('image/jpeg',.8)},Math.round(t*30));
fs.writeFileSync(`${process.argv[3]}/s_${t}.jpg`,Buffer.from(d.split(',')[1],'base64'));}
await b.close()})();
