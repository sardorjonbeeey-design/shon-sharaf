// solve.mjs: finds a winning plan for every Draw-the-line level (used for the hints) with a random search
import * as G from './logic.js';
const r=G.rnd(11),bez=(a,b,c,n=10)=>{const m=[(a[0]+b[0])/2,(a[1]+b[1])/2],dx=b[0]-a[0],dy=b[1]-a[1],L=Math.hypot(dx,dy)||1,q=[m[0]-dy/L*c*L,m[1]+dx/L*c*L],o=[];for(let i=0;i<=n;i++){const t=i/n,u=1-t;o.push([+(u*u*a[0]+2*u*t*q[0]+t*t*b[0]).toFixed(3),+(u*u*a[1]+2*u*t*q[1]+t*t*b[1]).toFixed(3)])}return o};
const perms=(n,k)=>{const o=[];const go=(p)=>{if(p.length)o.push([...p]);if(p.length===k)return;for(let i=1;i<n;i++)if(!p.includes(i)){p.push(i);go(p);p.pop()}};go([]);o.push([]);return o};
const out=[];
G.LINES.forEach((L,li)=>{let best=null;const P=perms(L.a.length,L.n+1);
  for(let it=0;it<60000;it++){const order=P[Math.floor(r()*P.length)];let cur=0;const segs=[];
    for(const j of order){const s=bez(L.a[cur],L.a[j],(r()-.5)*.9);s.to=j;segs.push(s);cur=j}
    const tx=.37+r()*.26,sh=bez(L.a[cur],[tx,-.04],(r()-.5)*1.1,14),c=G.cutShot(sh);if(!c)continue;segs.push(c);
    const res=G.play(L,segs);if(res.out!=='goal')continue;const st=G.stars(L,segs,res,0),sc=st*10-segs.length;if(!best||sc>best.sc)best={sc,st,segs:segs.map(s=>({to:s.to,p:s}))};if(st===3&&segs.length-1<=L.n)break}
  console.log('line',li+1,best?best.st+' stars, '+(best.segs.length-1)+' passes':'NONE');out.push(best&&best.segs.map(s=>s.p))});
import fs from 'fs';fs.writeFileSync(process.argv[2]||'/tmp/hints.json',JSON.stringify(out));
