const{chromium}=require('playwright'),fs=require('fs');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});const im=fs.readFileSync('t/c1311.jpg').toString('base64');
await p.setContent(`<style>*{margin:0}body{width:1080px;height:1920px;overflow:hidden;background:url(data:image/jpeg;base64,${im}) center/cover;font-family:'DejaVu Sans';font-weight:800;text-align:center}
.s{position:absolute;inset:0;background:linear-gradient(#0b0d1ccc 0,#0b0d1c99 640px,#0b0d1c00 900px)}
.p{position:absolute;top:285px;left:50%;transform:translateX(-50%);white-space:nowrap;background:#d23b30;color:#fff;border:9px solid #17131b;border-radius:60px;padding:12px 44px;font-size:56px}
.t{position:absolute;left:0;width:1080px;color:#fff;-webkit-text-stroke:30px #17131b;paint-order:stroke fill;line-height:1}</style>
<div class=s></div><div class=p>DAY 5 · FINAL</div><div class=t style="top:435px;font-size:122px">FROM <span style="color:#ff7a66">$0</span></div><div class=t style="top:575px;font-size:150px;color:#ffd36b">TO A HOME</div>`);
await p.screenshot({path:'cover.png'});await b.close()})()
