import {resolve} from './src/resolve.js';import fs from 'fs';import {SHOTS} from './src/shots.js';const L=JSON.parse(fs.readFileSync('timeline.json')).lines;let p=-1,o=[];
const T=JSON.parse(fs.readFileSync('timeline.json'));T.dur+=2.6;for(const s of resolve(SHOTS,T))o.push([s.t0,s]);
o.forEach(([t,s],i)=>{const e=o[i+1]?o[i+1][0]:t+3;const d=e-t;if(d>3.6||d<.5)console.log(d>3.6?'LONG':'SHORT',s.l,JSON.stringify(s.w??s.post??0),d.toFixed(2),L[s.l].words.map((w,k)=>k+w[0]).join(' ').slice(0,260))});console.log(o.length)
