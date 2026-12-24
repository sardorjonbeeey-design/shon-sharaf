// Samples Stone's moves for stone_match.py -> json: per clip, times and [x,y,z] turns per bone + body offset (x, air, z, roll, open hands)
import {POSES,setBones} from './rig.js'; import {MOVES} from './athlete_moves.js'; import J from './stone_bones.json'; import fs from 'fs';
const names=Object.keys(J),PI=Math.PI,s=Math.sin,ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)},LEG=.24,out={};
const clip=(n,len,fps,f)=>{const N=Math.round(len*fps),c=out[n]={t:[],b:Object.fromEntries(names.map(k=>[k,[]])),x:[],air:[],z:[],roll:[],yaw:[],open:[]};for(let i=0;i<=N;i++){const t=i/N*len,o=f(t);c.t.push(t);for(const k of names)c.b[k].push(o[k]||[0,0,0]);for(const k of['x','air','z','roll','yaw','open'])c[k].push(o[k]||0)}};
clip('Stand',2*PI/1.8,6,t=>({...POSES.stand(t),head:[-.02,.1*s(t*1.8),0]}));
clip('Run',2*PI/8.5,24,t=>{const o=POSES.run(t);return{...o,air:o.y}});
clip('Block',1.7,20,t=>POSES.block(t));
const dive=t=>{const k=t<1.5?ss(0,.5,t):1-ss(1.5,2.2,t);const D={...POSES.dive(1.)},r={},l=t<1.5?ss(.45,.9,t):1-ss(1.5,2.,t);
 // on landing the lower arm slides up past his head, so he lies on his side instead of standing on his hand
 D.armL=[-.25-.2*l,0,2.15+.35*l];D.legR=[-.25,0,-.42+.3*l];for(const n of names)r[n]=(D[n]||[0,0,0]).map(v=>v*k);const w=t<.12?ss(0,.12,t):1-ss(.12,.3,t);for(const n of['legR','legL'])r[n]=[r[n][0]-.45*w,r[n][1],r[n][2]];for(const n of['shinR','shinL'])r[n]=[r[n][0]+.8*w,0,0];return{...r,x:1.2*ss(.1,.7,t),air:1.15*(t>.12&&t<.92?s((t-.12)/.8*PI):0),roll:-1.05*k-.5*l,open:t<1.5?ss(.05,.25,t):1-ss(1.7,2.,t)}};
const flip=o=>{const r={};for(const n of names){const m=n.endsWith('R')?n.slice(0,-1)+'L':n.endsWith('L')?n.slice(0,-1)+'R':n,a=o[m]||[0,0,0];r[n]=[a[0],-a[1],-a[2]]}return{...r,x:-o.x,air:o.air,roll:-o.roll,open:o.open}};
clip('Dive_L',2.2,20,dive);clip('Dive_R',2.2,20,t=>flip(dive(t)));   // to his own left / right, head first
clip('Kick',1.7,20,t=>{const o=MOVES.kick(t),r={...o,z:(o.z||0)};for(const[k,g]of[['armR',-1],['armL',1]]){const e=o[k]||[0,0,0];r[k]=[e[0]*.8,e[1],e[2]*.8+.12*g]}return{...r,air:0}});
fs.writeFileSync(process.argv[2],JSON.stringify(out));
