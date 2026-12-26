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
