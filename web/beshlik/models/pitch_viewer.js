// Speed test: light Stones play a small match. One mesh and one draw call per player, no glow pass.
import * as T from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {setBones,LEG,makeRig,unpack,gunzip,movePose} from './rig.js';
import J from './stone_bones.json'; setBones(J);
const $=i=>document.getElementById(i), W=8, L=12.5, SC=.44;            // half pitch width, half length, player scale
const R=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance',preserveDrawingBuffer:!!window.SHOT}); document.body.prepend(R.domElement);
R.toneMapping=T.ACESFilmicToneMapping; R.toneMappingExposure=1; R.shadowMap.enabled=true; R.shadowMap.type=T.PCFShadowMap;
const S=new T.Scene(); S.background=new T.Color(0x04103a); const C=new T.PerspectiveCamera(40,1,1,90);
S.add(new T.HemisphereLight(0xcfdcff,0x24406a,1.5)); const sun=new T.DirectionalLight(0xfff4e0,2.3); sun.position.set(-7,16,8); sun.castShadow=true; sun.shadow.mapSize.set(1024,1024); sun.shadow.bias=-.002; sun.shadow.normalBias=.04;
Object.assign(sun.shadow.camera,{left:-15,right:15,top:16,bottom:-16,near:1,far:42}); S.add(sun); const back=new T.DirectionalLight(0x4f82ff,.8); back.position.set(5,5,-12); S.add(back);
// pitch
{const c=document.createElement('canvas');c.width=512;c.height=800;const g=c.getContext('2d'),u=512/(2*W+2),X=x=>(x+W+1)*u,Y=z=>(z+L)*800/(2*L);
 for(let i=0;i<10;i++){g.fillStyle=i%2?'#2f8f3c':'#37a046';g.fillRect(0,i*80,512,80)} g.strokeStyle='#ffffffdd';g.lineWidth=5;g.strokeRect(X(-W),5,2*W*u,790);g.beginPath();g.moveTo(X(-W),400);g.lineTo(X(W),400);g.stroke();g.beginPath();g.arc(256,400,70,0,7);g.stroke();for(const y of[5,695])g.strokeRect(X(-4.5),y,9*u,100);
 const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;const m=new T.Mesh(new T.PlaneGeometry(2*W+2,2*L),new T.MeshLambertMaterial({map:t}));m.rotation.x=-Math.PI/2;m.receiveShadow=true;S.add(m);
 const post=new T.MeshLambertMaterial({color:0xffffff});for(const z of[-L,L]){for(const x of[-2.6,2.6]){const p=new T.Mesh(new T.CylinderGeometry(.09,.09,2.6),post);p.position.set(x,1.3,z);p.castShadow=true;S.add(p)}const b=new T.Mesh(new T.CylinderGeometry(.09,.09,5.2),post);b.rotation.z=Math.PI/2;b.position.set(0,2.6,z);S.add(b)}}
const ball=new T.Mesh(new T.IcosahedronGeometry(.3,2),new T.MeshLambertMaterial({color:0xffffff,flatShading:true}));ball.castShadow=true;S.add(ball); const bv=new T.Vector3();
function mat(red){const m=new T.MeshLambertMaterial({vertexColors:true}); m.customProgramCacheKey=()=>'lite'+red;
  m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vO;').replace('#include <begin_vertex>','#include <begin_vertex>\nvO=position;');
   s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vO;').replace('#include <color_fragment>',`vec3 q=vColor.rgb; ${red?'if(q.b>4.*q.g)q=vec3(q.b*1.1,q.g*.5,q.g*.6);':''}
    float gs=sin(vO.x*41.)*sin(vO.y*37.)*sin(vO.z*43.); q=mix(q,vec3(.09,.19,.02)*(1.+.5*gs),smoothstep(.4,.6,vColor.a+gs*.15)*clamp(dot(q,vec3(1.6)),.3,1.)); if(max(q.r,q.b)<1.35*min(q.r,q.g)&&q.g<.55)q*=.78; diffuseColor.rgb*=q;`)
   .replace('#include <opaque_fragment>',`if(vColor.r>.75&&vColor.b<.35)outgoingLight=vColor.rgb*1.4; outgoingLight+=vec3(.05,.11,.28)*pow(1.-abs(dot(normalize(vNormal),normalize(vViewPosition))),3.);
#include <opaque_fragment>`)}; return m}
const mats=[mat(false),mat(true)]; let geo,men=[],n=0; const score=[0,0];
function add(team,i,per){const {B,root,skel}=makeRig(),q=new T.SkinnedMesh(geo,mats[team]);q.frustumCulled=false;q.castShadow=true;root.add(q);q.bind(skel,new T.Matrix4());const g=new T.Group();g.scale.setScalar(SC);g.add(root);S.add(g);
  const k=team?-1:1,c=per===3?[[0,11.2],[-3.6,4],[3.6,4]]:[[0,11.2],[-4.8,7],[4.8,7],[0,5],[-3.6,1.8],[3.6,1.8]]; men.push({B,root,skel,g,q,team,cur:{},keeper:i===0,home:[c[i][0]*k,c[i][1]*k],x:c[i][0]*k,z:c[i][1]*k,a:team?0:Math.PI,v:0,t:i*.7+team,pose:'stand',wait:0})}
function setup(per){for(const m of men){S.remove(m.g);m.skel.dispose()}men=[];n=per;for(const t of[0,1])for(let i=0;i<per;i++)add(t,i,per);kickoff();mark();reset()}
function kickoff(){ball.position.set(0,.3,0);bv.set((Math.random()-.5)*6,0,(Math.random()<.5?-1:1)*3)}
function step(dt,time){const b=ball.position; b.addScaledVector(bv,dt); bv.y-=14*dt; if(b.y<.3){b.y=.3;bv.y=Math.abs(bv.y)*.45;} bv.x*=1-.5*dt;bv.z*=1-.5*dt; ball.rotation.x+=bv.z*dt*3;ball.rotation.z-=bv.x*dt*3;
  if(Math.abs(b.x)>W-.3){b.x=Math.sign(b.x)*(W-.3);bv.x*=-.8} if(Math.abs(b.z)>L-.3){if(Math.abs(b.x)<2.4&&b.y<2.5){score[b.z<0?0:1]++;$('s').textContent=score.join(' : ');kickoff()}else{b.z=Math.sign(b.z)*(L-.3);bv.z*=-.8}}
  const near=[0,1].map(t=>men.filter(m=>m.team===t&&!m.keeper).sort((p,q)=>Math.hypot(p.x-b.x,p.z-b.z)-Math.hypot(q.x-b.x,q.z-b.z))[0]);
  for(const m of men){const own=m.team?-1:1; m.t+=dt; m.wait-=dt; let tx,tz; if(m.keeper){tx=Math.max(-2,Math.min(2,b.x));tz=own*11.2}else if(near[m.team]===m){tx=b.x;tz=b.z+own*.5}else{tx=m.home[0]+b.x*.25;tz=m.home[1]+b.z*.45}
   const far=Math.hypot(b.x-m.x,b.z-m.z), dive=m.keeper&&m.pose==='dive'&&m.t<1.9;
   if(!dive){const dx=tx-m.x,dz=tz-m.z,d=Math.hypot(dx,dz),sp=Math.min(m.keeper?3:4.6,d*3); m.v+=(sp-m.v)*Math.min(1,dt*6); if(d>.05){m.x+=dx/d*m.v*dt;m.z+=dz/d*m.v*dt}
    const want=m.v>.8&&!m.keeper?Math.atan2(dx,dz):Math.atan2(b.x-m.x,b.z-m.z);let da=want-m.a;da=Math.atan2(Math.sin(da),Math.cos(da));m.a+=da*Math.min(1,dt*8);
    const p=m.v>.8?'run':'stand'; if(p!==m.pose){m.pose=p;m.t=0}
    if(m.keeper&&far<4.5&&bv.z*own>5){m.pose='dive';m.t=0}}
   if(far<(m.keeper?1.7:1.15)&&m.wait<0&&b.y<2){m.wait=.7;const gx=(Math.random()-.5)*6-b.x,gz=-own*L-b.z,d=Math.hypot(gx,gz),f=m.keeper?11:8+Math.random()*5;bv.set(gx/d*f,2+Math.random()*3,gz/d*f)}
   for(const o of men)if(o!==m){const x=m.x-o.x,z=m.z-o.z,d=Math.hypot(x,z);if(d<1.9&&d>.01){m.x+=x/d*(1.9-d)*.25;m.z+=z/d*(1.9-d)*.25}} m.x=Math.max(-W+.8,Math.min(W-.8,m.x));
   movePose(m.B,m.cur,m.pose,m.t,1-Math.pow(.75,dt*60)); m.root.position.set(m.cur.x,m.cur.y+LEG*.74,0);m.root.rotation.z=m.cur.roll; m.g.position.set(m.x,0,m.z);m.g.rotation.y=m.a}}
// speed meter: one sample a second, first two seconds after a change are ignored
let fr=0,t0=0,skip=2,log=[]; function reset(){fr=0;t0=performance.now();skip=2;log=[];$('f').textContent='…';$('v').textContent='Measuring · Измеряем'}
function meter(now){fr++; if(now-t0<1000)return; const f=fr*1000/(now-t0);fr=0;t0=now; if(skip-->0)return; log.push(f);if(log.length>10)log.shift(); const a=log.reduce((x,y)=>x+y)/log.length;
  $('f').textContent=Math.round(a);$('l').textContent=Math.round(Math.min(...log)); const q=a>=50?['Smooth · Плавно','#5dff9b']:a>=28?['OK · Нормально','#ffd23f']:['Slow · Медленно','#ff7a6b'];$('v').textContent=q[0];$('v').style.color=q[1]}
document.addEventListener('visibilitychange',reset);
function mark(){document.querySelectorAll('[data-n]').forEach(b=>b.classList.toggle('on',+b.dataset.n===n));$('sh').classList.toggle('on',sun.castShadow)}
document.querySelectorAll('[data-n]').forEach(b=>b.onclick=()=>setup(+b.dataset.n)); $('sh').onclick=()=>{sun.castShadow=!sun.castShadow;mark();reset()};
function size(){const w=innerWidth,h=innerHeight,a=w/h;R.setPixelRatio(Math.min(devicePixelRatio,2));R.setSize(w,h);C.aspect=a;C.fov=2*Math.atan(.43*Math.max(1,.56/a))*180/Math.PI;C.updateProjectionMatrix();C.position.set(0,24,22);C.lookAt(0,0,1.6)} addEventListener('resize',size);size();
let last=0; (async()=>{const M=unpack(await gunzip(window.GLB)),gs=[]; window.GLB=null;
  for(const m in M)for(const g of M[m]){if(m!=='rock'){const c=g.attributes.color;for(let i=0;i<c.count;i++)c.setW(i,0)}gs.push(g)} geo=mergeGeometries(gs); setup(3); $('load').remove();
  R.setAnimationLoop(now=>{const dt=Math.min(.05,(now-last)/1000||.016);last=now;step(dt,now);R.render(S,C);meter(now)}); window.READY=true; window.INFO=()=>({tri:R.info.render.triangles,calls:R.info.render.calls,men:men.length,face:geo.index.count/3,bad:men.some(m=>!isFinite(m.x+m.z+m.a)),score:[...score]})
})().catch(e=>{console.error(e);$('load').textContent='Could not load. Please update your browser.'});
