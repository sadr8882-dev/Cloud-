const {chromium}=require('playwright');const fs=require('fs');
const [a,b_,dir]=[+process.argv[2],+process.argv[3],process.argv[4]];
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:600,height:1000}});
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+__dirname+'/film.html');await p.waitForFunction(()=>window.READY||window.FAIL,null,{timeout:300000});
fs.mkdirSync(dir,{recursive:true});
for(let f=a;f<b_;f++){const d=await p.evaluate(t=>frame(t,.92),f/30);fs.writeFileSync(`${dir}/f${String(f).padStart(5,'0')}.jpg`,Buffer.from(d.split(',')[1],'base64'));if(f%100==0)console.log('frame',f)}
console.log('done',a,b_);await b.close()})();
