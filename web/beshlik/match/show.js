// The show around the football (2026-12-26): floodlight shadows, the goal replay with TV cameras, heads that follow the ball.
import {T,Z,cl,sm} from '../models/arena/stage.js';
const hy=Math.hypot,PI=Math.PI;
// ---- four floodlights: every body throws four soft shadows and one dark spot under the feet
const cv=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'));return new T.CanvasTexture(c)};
const long=cv(64,128,x=>{const d=x.createImageData(64,128);for(let j=0;j<128;j++)for(let i=0;i<64;i++){const u=1-j/127,w=.30+.45*u,s=Math.abs(i/31.5-1)/w,a=cl(1-s*s)*Math.pow(1-u,1.35)*cl(u/.05+.4);d.data[(j*64+i)*4+3]=255*a}x.putImageData(d,0,0)}),
 spot=cv(64,64,x=>{const g=x.createRadialGradient(32,32,2,32,32,32);g.addColorStop(0,'rgba(0,0,0,1)');g.addColorStop(.45,'rgba(0,0,0,.55)');g.addColorStop(1,'rgba(0,0,0,0)');x.fillStyle=g;x.fillRect(0,0,64,64)});
const N=20,mk=(t,g,n,o)=>{const m=new T.InstancedMesh(g,new T.MeshBasicMaterial({map:t,color:0x02101f,transparent:true,opacity:o,depthWrite:false}),n);m.frustumCulled=false;m.renderOrder=1;m.count=0;return m};
const L=mk(long,new T.PlaneGeometry(1,1).translate(0,.5,0),N*4,.62),D=mk(spot,new T.PlaneGeometry(1,1),N,.7);
const m4=new T.Matrix4(),q4=new T.Quaternion(),up=new T.Vector3(0,0,1),p3=new T.Vector3(),s3=new T.Vector3(),DIR=[[1,.62],[-1,.62],[1,-.62],[-1,-.62]].map(([x,y])=>Math.atan2(-x,y));
export function addShow(){Z.add(L,D)}
// list: [x, y, width, height above the grass]
export function shadows(list){let n=0,k=0;for(const[x,y,w,z=0]of list){if(k>=N)break;const f=1/(1+z*1.6);q4.identity();m4.compose(p3.set(x,y,.036),q4,s3.set(w*1.5*(1+z*.4),w*1.5*(1+z*.4),1).multiplyScalar(z>2.5?.001:1));D.setMatrixAt(k++,m4);
  DIR.forEach((a,i)=>{const o=z*.55;q4.setFromAxisAngle(up,a);m4.compose(p3.set(x-Math.sin(a)*o,y+Math.cos(a)*o,.030+i*.001),q4,s3.set(w*1.25,w*3.6*f,1));L.setMatrixAt(n++,m4)})}L.count=n;D.count=k;L.instanceMatrix.needsUpdate=D.instanceMatrix.needsUpdate=true}
// ---- the head and a little of the chest turn to the ball
export function watch(h,rel,dt,on){const t=on&&Math.abs(rel)<2.3?cl(rel,-1.05,1.05):0;h.hw=(h.hw||0)+(t-(h.hw||0))*(1-Math.exp(-dt*7));if(Math.abs(h.hw)<.01)return;for(const[n,k]of[['chest',.24],['neck',.18],['head',.50]]){const b=h.B[h.ix[n]];b&&b.quaternion.premultiply(q4.setFromAxisAngle(up,h.hw*k))}}
// ---- replay: the last seconds are kept as poses, 40 a second
const MAX=130;let buf=[],last=-1,use=0;
export const forget=()=>{buf.length=0;last=-1};
export function keep(time,hs,ball){if(time-last<1/40&&time>=last)return;last=time;const f=buf.length>=MAX?buf.shift():{h:[],b:{p:new T.Vector3(),q:new T.Quaternion()}};f.t=time;f.b.p.copy(ball.position);f.b.q.copy(ball.quaternion);f.b.v=ball.visible;
  hs.forEach((h,i)=>{const o=f.h[i]||(f.h[i]={});if(!o.q||o.q.length!==h.n*4)o.q=new Float32Array(h.n*4);for(let j=0;j<h.n;j++)h.B[j].quaternion.toArray(o.q,j*4);const r=h.G.rotation,p=h.G.position;o.g=[p.x,p.y,p.z,r.x,r.y,r.z];o.v=h.G.visible});f.h.length=hs.length;buf.push(f)}
const wr=a=>Math.atan2(Math.sin(a),Math.cos(a));
export const span=()=>buf.length?[buf[0].t,buf[buf.length-1].t]:[0,0];
export function showAt(time,hs,ball){let i=0;while(i<buf.length-2&&buf[i+1].t<time)i++;const a=buf[i],b=buf[Math.min(i+1,buf.length-1)],u=b.t>a.t?cl((time-a.t)/(b.t-a.t)):0;
  hs.forEach((h,k)=>{const A=a.h[k],B=b.h[k],n=h.n;if(!A||!B)return;for(let j=0;j<n;j++){let s=0;for(let c=0;c<4;c++)s+=A.q[4*j+c]*B.q[4*j+c];s=s<0?-1:1;const e=[0,1,2,3].map(c=>A.q[4*j+c]*(1-u)+B.q[4*j+c]*u*s);h.B[j].quaternion.set(...e).normalize()}
    const g=A.g.map((v,c)=>c>2?v+wr(B.g[c]-v)*u:v+(B.g[c]-v)*u),far=hy(B.g[0]-A.g[0],B.g[1]-A.g[1])>1.5;h.G.position.set(...(far?B.g:g).slice(0,3));h.G.rotation.set(g[3],g[4],g[5],'ZXY');h.G.visible=A.v;h.gl.visible=A.v;h.gl.position.x=h.G.position.x;h.gl.position.y=h.G.position.y;h.rg.visible=false});
  ball.visible=a.b.v;ball.position.copy(a.b.p).lerp(b.b.p,u);ball.quaternion.copy(a.b.q).slerp(b.b.q,u)}
// ---- weight (2026-12-26): every body is a spring on its feet. A bump, a kick, a tackle or a sharp turn pushes it, then it swings back.
// h.w = {x,y: tilt forward and sideways, vx,vy, s,vs: squash, c: bent knees, t: how hard he turns}
const W=h=>h.w||(h.w={x:0,y:0,vx:0,vy:0,s:0,vs:0,c:0,t:0,pa:null,dust:0,hit:0}),HEAVY={stone:.35,tree:.55,iron:.6};
export function jolt(h,dx,dy,k,sq=0){const w=W(h),a=h.G.rotation.z,s=Math.sin(a),c=Math.cos(a),L=hy(dx,dy)||1,m=k*(HEAVY[h.k]||1)/L;w.vx+=(dx*s-dy*c)*m;w.vy+=(dx*c+dy*s)*m;w.vs+=sq}
const E3=new T.Euler(),add=(h,n,x,y=0,z=0)=>{const j=h.ix[n];if(j!=null)h.B[j].quaternion.premultiply(q4.setFromEuler(E3.set(x,y,z)))};
export function weight(h,p,dt,v,dust){const w=W(h),n=Math.max(1,Math.ceil(dt*90)),d=dt/n,free=p.st==='free';for(let i=0;i<n;i++){w.vx+=(-150*w.x-13*w.vx)*d;w.x+=w.vx*d;w.vy+=(-150*w.y-13*w.vy)*d;w.y+=w.vy*d;w.vs+=(-260*w.s-17*w.vs)*d;w.s+=w.vs*d}
  w.x=cl(w.x,-.62,.62);w.y=cl(w.y,-.55,.55);w.s=cl(w.s,-.2,.2);const da=w.pa==null||!dt?0:Math.atan2(Math.sin(p.a-w.pa),Math.cos(p.a-w.pa))/dt;w.pa=p.a;const T_=free?cl(Math.abs(da)*Math.min(1,v/3.2)/7-.12):0;w.t+=(T_-w.t)*(1-Math.exp(-dt*(T_>w.t?26:4.2)));w.dust-=dt;if(w.t>.55&&v>2.2&&w.dust<=0){w.dust=.34;w.vs-=1.9;dust(p.x,p.y)}
  const fast=free?sm(3.6,6.2,v):0,lean=.20*fast;h.G.rotation.x+=w.x+lean;w.b=(w.b||0)+((T_>.2?Math.sign(da):0)*w.t*.30-(w.b||0))*(1-Math.exp(-dt*12));h.G.rotation.y+=w.y+w.b;h.G.scale.set(1-w.s*.45,1-w.s*.45,1+w.s);add(h,'spine',w.x*.6+w.t*.26+lean*.4,w.y*.4);add(h,'chest',w.x*.45,w.y*.35);add(h,'head',-w.x*.7-lean*.8,-w.y*.6);
  const arm=Math.min(1.1,Math.abs(w.x)*2.2+Math.abs(w.y)*2.4+w.t*.75);if(arm>.02){add(h,'upper_L',0,-arm);add(h,'upper_R',0,arm)}
  w.c+=((free?w.t*.92:0)+Math.max(0,-w.s)*2-w.c)*(1-Math.exp(-dt*20));if(w.c>.02&&free){const c=w.c,J=h.J,l=(a,b)=>J[h.ix[a]][2]-J[h.ix[b]][2],l1=l('thigh_L','shin_L'),l2=l('shin_L','foot_L');for(const q of['L','R']){add(h,'thigh_'+q,-c*.75);add(h,'shin_'+q,c*1.5);add(h,'foot_'+q,-c*.75)}h.G.position.z-=(l1+l2)*(1-Math.cos(c*.75))}}
// two bodies run into each other: both feel it, the lighter one more. on(a, b, strength, x, y) makes the sound
export function contact(ps,hs,time,on){for(let i=0;i<ps.length;i++)for(let j=i+1;j<ps.length;j++){const a=ps[i],b=ps[j];if(a.st==='fall'||b.st==='fall'||a.st==='sink'||b.st==='sink')continue;const dx=b.x-a.x,dy=b.y-a.y,q=hy(dx,dy);if(q>a.rad+b.rad+.14||q<.01)continue;const v=((a.vx-b.vx)*dx+(a.vy-b.vy)*dy)/q,A=W(hs[i]),B=W(hs[j]);if(v<1.5||A.hit>time||B.hit>time)continue;A.hit=B.hit=time+.55;const k=cl(v/6,.3,1);jolt(hs[i],-dx,-dy,5.2*k,-1.9*k);jolt(hs[j],dx,dy,6.6*k,-1.9*k);on(a,b,k,(a.x+b.x)/2,(a.y+b.y)/2)}}
