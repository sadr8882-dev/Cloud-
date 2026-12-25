import {open} from './still.mjs';import {spawn} from 'child_process';import fs from 'fs';
// rend.mjs outdir segframes : workers claim segments
const [dir,SEG,only]=[process.argv[2],+process.argv[3],process.argv[4]];fs.mkdirSync(dir,{recursive:true});const {p,info,close}=await open();const n=Math.ceil(info.n/SEG);
const list=only?only.split(',').map(Number):[...Array(n).keys()];
for(const k of list){const o=`${dir}/${String(k).padStart(3,'0')}`;if(fs.existsSync(o+'.mp4'))continue;try{fs.mkdirSync(o+'.lock')}catch{continue}
 const a=k*SEG,b=Math.min(info.n,a+SEG);const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-c:v','mjpeg','-r','24','-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-threads','1','-video_track_timescale','12288',o+'.tmp.mp4'],{stdio:['pipe','inherit','inherit']});
 const t=Date.now();for(let f=a;f<b;f++){const d=await p.evaluate(f=>window.frame(f,.92),f);if(!ff.stdin.write(Buffer.from(d.slice(d.indexOf(',')+1),'base64')))await new Promise(r=>ff.stdin.once('drain',r))}
 ff.stdin.end();await new Promise(r=>ff.on('close',r));fs.renameSync(o+'.tmp.mp4',o+'.mp4');fs.rmdirSync(o+'.lock');console.log(k,((Date.now()-t)/(b-a)).toFixed(0)+'ms/f')}
await close();
