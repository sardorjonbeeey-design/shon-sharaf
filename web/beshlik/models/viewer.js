import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:!!window.SHOT}); document.body.prepend(R.domElement);
R.shadowMap.enabled=true; R.shadowMap.type=T.PCFSoftShadowMap; R.toneMapping=T.NoToneMapping;
const S=new T.Scene(); 
const AZ=-.38,TY=2.33,CY=.71,DH=7,TF=2.6/7; // the picture's camera
{const c=document.createElement('canvas');c.width=c.height=512;const x=c.getContext('2d'),q=x.createRadialGradient(256,270,40,256,270,330);q.addColorStop(0,'#08205e');q.addColorStop(.45,'#031038');q.addColorStop(1,'#010822');x.fillStyle=q;x.fillRect(0,0,512,512);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;S.background=t}
S.environment=new T.PMREMGenerator(R).fromScene(new RoomEnvironment(),.04).texture; S.environmentIntensity=.45;
const C=new T.PerspectiveCamera(40,1,.1,60), O=new OrbitControls(C,R.domElement);
O.target.set(0,TY,0); O.enableDamping=true; O.enablePan=false; O.minDistance=4; O.maxDistance=10; O.maxPolarAngle=1.86; O.autoRotateSpeed=1.6;
const key=new T.DirectionalLight(0xfff4e6,1.5); key.position.set(-3,7,6); key.castShadow=true; key.shadow.mapSize.set(2048,2048); key.shadow.radius=5; key.shadow.bias=-.0004; key.shadow.normalBias=.02;
Object.assign(key.shadow.camera,{left:-3.2,right:3.2,top:4.6,bottom:-2.4,near:1,far:18}); S.add(key);
const l=(c,i,x,y,z)=>{const d=new T.DirectionalLight(c,i);d.position.set(x,y,z);S.add(d)};
l(0x4f82ff,2.2,5,3,-6); l(0x4f82ff,2.2,-6,2.5,-5); l(0x9db8ff,.7,4,1,6);
const amber=new T.PointLight(0xffa030,.8,3,1.8); amber.position.set(0,.25,1.4); S.add(amber);
const EY=new T.Vector3(Math.sin(AZ)*DH,CY,Math.cos(AZ)*DH),FW=new T.Vector3(0,TY,0).sub(EY).normalize(),RT=new T.Vector3().crossVectors(FW,new T.Vector3(0,1,0)).normalize(),UP=new T.Vector3().crossVectors(RT,FW),KK=724/TF;
const art3=(x,y,z)=>EY.clone().addScaledVector(FW,z).addScaledVector(RT,z*(x-543)/KK).addScaledVector(UP,-z*(y-724)/KK);
// ground glow and ring, placed where the picture has them
const RC=new T.Vector3(.05,.08,-.1),cv=document.createElement('canvas'); cv.width=cv.height=512; const g=cv.getContext('2d'); let gr=g.createRadialGradient(256,256,0,256,256,256);
gr.addColorStop(0,'rgba(14,8,14,.95)'); gr.addColorStop(.42,'rgba(30,17,16,.9)'); gr.addColorStop(.58,'rgba(60,32,16,.6)'); gr.addColorStop(.7,'rgba(40,26,34,.35)'); gr.addColorStop(1,'rgba(4,14,50,0)'); g.fillStyle=gr; g.fillRect(0,0,512,512);
const tx=new T.CanvasTexture(cv); tx.colorSpace=T.SRGBColorSpace;
const floor=new T.Mesh(new T.CircleGeometry(2.6,64),new T.MeshBasicMaterial({map:tx,transparent:true,depthWrite:false})); floor.rotation.x=-Math.PI/2; floor.position.copy(RC); floor.position.y=-.06; floor.renderOrder=-5; S.add(floor);
const ring=new T.Mesh(new T.RingGeometry(1.575,1.66,128),new T.MeshBasicMaterial({color:new T.Color(2,1.2,.35),side:2})); ring.rotation.x=-Math.PI/2; ring.position.copy(RC); ring.position.y=.12; S.add(ring);
{const c=document.createElement('canvas');c.width=c.height=512;const x=c.getContext('2d'),q=x.createRadialGradient(256,256,0,256,256,256);[[0,0],[.5,.05],[.66,.22],[.76,.6],[.84,.2],[1,0]].forEach(([p,a])=>q.addColorStop(p,`rgba(255,128,28,${a})`));x.fillStyle=q;x.fillRect(0,0,512,512);
const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;const m=new T.Mesh(new T.CircleGeometry(2.13,96),new T.MeshBasicMaterial({map:t,transparent:true,depthWrite:false,blending:T.AdditiveBlending,opacity:.45}));m.rotation.x=-Math.PI/2;m.position.copy(ring.position);m.position.y-=.01;S.add(m)}
// surface detail and rim light, in object space so it moves with him
const time={value:0},dev={value:0};
function skin(kind,map,back){
  const m=new T.MeshBasicMaterial({vertexColors:true}),rock=kind==='rock';
  m.onBeforeCompile=s=>{ s.uniforms.art={value:map}; s.uniforms.art2={value:back||map}; s.uniforms.dev=dev;
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec2 uv1; varying vec2 vA,vB; varying vec3 vN,vW;').replace('#include <begin_vertex>','#include <begin_vertex>\nvA=uv; vB=uv1; vN=mat3(modelMatrix)*normal; vW=(modelMatrix*vec4(position,1.)).xyz;');
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
varying vec2 vA,vB; varying vec3 vN,vW; uniform sampler2D art,art2; uniform float dev;`)
    .replace('#include <opaque_fragment>',`vec3 b=normalize(vColor.rgb*2.-1.), n=normalize(vN), e=normalize(cameraPosition-vW);
float f=mix(1.,smoothstep(.12,.55,b.z),dev), k=smoothstep(.12,.55,-b.z)*dev, sd=max(1.-f-k,0.);
vec3 q=texture2D(art,vA).rgb*f+texture2D(art2,vA).rgb*k+texture2D(art2,vB).rgb*sd; q/=f+k+sd;
float key=dot(n,normalize(vec3(-.45,.75,.5)))*.5+.5, fr=pow(1.-clamp(dot(n,e),0.,1.),3.);
q*=mix(1.,.62+.55*key,dev); q+=vec3(.1,.24,.75)*fr*mix(.0,${rock?'.75':'.4'},dev);
outgoingLight=q;
#include <opaque_fragment>`);};
  return m;
}
// thin bright edge plus a soft halo, drawn before the body so they only show outside the silhouette
const hulls=[[.008,.62,1.02,2.5],[.02,.012,.045,.19]].map(([w,...c],i)=>{const m=new T.MeshBasicMaterial({color:new T.Color(...c),side:T.BackSide,depthWrite:false,blending:i?T.AdditiveBlending:T.NormalBlending});
  m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <begin_vertex>',`vec3 transformed=position+normal*${w};`)};m.customProgramCacheKey=()=>'h'+i;return m});
const G={},P=Object.fromEntries(Object.entries({body:[600,600,0],hips:[640,850,0],head:[610,400,0],armR:[250,430,-120],armL:[880,560,75],legR:[470,900,-40],legL:[740,960,35]}).map(([k,[x,y,d]])=>[k,art3(x,y,DH+d*DH/KK).toArray()]));
const root=new T.Group(); S.add(root); const mats={};
const bytes=Uint8Array.from(atob(window.GLB),c=>c.charCodeAt(0)); window.GLB=null;
new GLTFLoader().parse(bytes.buffer,'',gl=>{
  const L=[]; gl.scene.traverse(o=>o.isMesh&&L.push(o));
  for(const o of L){const [grp,,mat]=(o.name.includes('__')?o.name:o.parent.name).split('__');
    if(!G[grp]){G[grp]=new T.Group();G[grp].position.set(...P[grp]);root.add(G[grp])}
    const mp=o.material.map,mb=o.material.emissiveMap; mp.anisotropy=8; if(mb)mb.anisotropy=8; o.material=skin(mat,mp,mb); o.castShadow=o.receiveShadow=mat!=='eye'; o.position.set(-P[grp][0],-P[grp][1],-P[grp][2]); G[grp].add(o); hulls.forEach((h,i)=>{const q=new T.Mesh(o.geometry,h);q.position.copy(o.position);q.renderOrder=i?-2:-1;G[grp].add(q)})}
  document.getElementById('load').remove(); window.READY=true;
});
// floating stones, at the picture's positions
const IG=new T.IcosahedronGeometry(1,0);{const p=IG.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),k=.86+.26*Math.abs(Math.sin(x*7.1+y*3.7+z*5.3));p.setXYZ(i,x*k,y*k*1.1,z*k)}IG.computeVertexNormals()}
const stones=[],sm=new T.MeshStandardMaterial({color:0x9db0dc,roughness:.6,flatShading:true,emissive:0x1c3a86});
[[290,187,22],[95,393,17],[62,492,9],[222,1061,17],[218,1153,9],[818,245,24],[993,587,10],[980,675,30],[966,428,7]].forEach(([x,y,r],i)=>{const q=new T.Mesh(IG,sm);q.userData.p=art3(x,y,6.9+.3*(i%3));q.scale.setScalar(r*7/KK);q.rotation.set(i,i*2,0);stones.push(q);S.add(q)});
{const eg=new T.EdgesGeometry(IG,18),em=new T.LineBasicMaterial({color:new T.Color(.55,.72,1.2)});stones.forEach(q=>{const l=new T.LineSegments(eg,em);l.scale.setScalar(1.01);q.add(l)})}
// faint blue haze behind him
const haze=[];{const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d');for(let i=0;i<26;i++){const a=i*2.4,d=4+i*1.35,px=64+Math.cos(a)*d,py=64+Math.sin(a)*d,k=x.createRadialGradient(px,py,0,px,py,24);k.addColorStop(0,'rgba(40,95,255,.09)');k.addColorStop(1,'rgba(120,165,255,0)');x.fillStyle=k;x.fillRect(0,0,128,128)}
const t=new T.CanvasTexture(c);[[90,300,300],[150,1120,330],[430,150,380],[790,290,300],[985,560,280],[250,1230,260],[560,170,300]].forEach(([x,y,w],i)=>{const q=new T.Sprite(new T.SpriteMaterial({map:t,transparent:true,depthWrite:false,blending:T.AdditiveBlending,opacity:.12}));q.userData.p=art3(x,y,8.4);q.scale.setScalar(w*1.5*8.4/KK);q.material.rotation=i;haze.push(q);S.add(q)})}
// cube burst on Block
const NB=54,bm=new T.InstancedMesh(new RoundedBoxGeometry(.13,.13,.13,2,.022),new T.MeshStandardMaterial({roughness:.6}),NB),Q=[]; bm.castShadow=true; bm.frustumCulled=false; S.add(bm);
for(let i=0;i<NB;i++){const r=n=>{const x=Math.sin(i*127.1+n*311.7)*43758.5;return x-Math.floor(x)},s=i%2?1:-1; const a=art3((s<0?270:850)+(r(1)-.5)*230,600+(r(2)-.5)*230,5.7+.3*r(3)),d=RT.clone().multiplyScalar((r(4)-.5)*1.5).addScaledVector(UP,(r(5)-.35)*1.3).addScaledVector(FW,-.2-.6*r(6)); Q.push({p:a.toArray(),d:d.toArray(),s:.45+.9*r(7),w:9*r(8)});
  bm.setColorAt(i,i%9===0?new T.Color(2.4,1.2,.2):i%6===0?new T.Color(.15,.3,.04):new T.Color(.3,.33,.42).multiplyScalar(.7+.6*r(9)))}
const ob=new T.Object3D(); function burst(){const u=(hit-.2)/1.15,on=u>0&&u<1,e=on?Math.sin(Math.PI*Math.pow(u,.55)):0; bm.visible=on; if(!on)return;
  Q.forEach((q,i)=>{ob.position.set(q.p[0]+q.d[0]*e,q.p[1]+q.d[1]*e,q.p[2]+q.d[2]*e);ob.rotation.set(q.w*e,q.w*e*.7,0);ob.scale.setScalar(q.s*Math.min(1,e*3));ob.updateMatrix();bm.setMatrixAt(i,ob.matrix)});bm.instanceMatrix.needsUpdate=true}
const comp=new EffectComposer(R,new T.WebGLRenderTarget(4,4,{type:T.HalfFloatType,samples:4})); comp.addPass(new RenderPass(S,C)); const bl=new UnrealBloomPass(new T.Vector2(4,4),.32,.7,.9); comp.addPass(bl); comp.addPass(new OutputPass());
function size(){const w=innerWidth,h=innerHeight,p=Math.min(devicePixelRatio,2);R.setPixelRatio(p);R.setSize(w,h);comp.setPixelRatio(p);comp.setSize(w,h);C.aspect=w/h;
  C.fov=2*Math.atan(TF*Math.max(1.0,.75/C.aspect))*180/Math.PI; C.updateProjectionMatrix()}
C.position.copy(EY); addEventListener('resize',size); size();
function match(){const d=C.position.clone().sub(O.target),e=EY.clone().sub(O.target);dev.value=Math.max(T.MathUtils.smoothstep(d.angleTo(e),.12,.75),hit<1.5?Math.min(1,hit*6,(1.5-hit)*2.5):0)}
let idle=0; O.addEventListener('start',()=>{O.autoRotate=false;idle=-1}); O.addEventListener('end',()=>idle=0);
let hit=9; document.getElementById('b').onclick=()=>hit=0;
window.view=(a,y=1.25,t=0,h=9)=>{hit=h;if(a==null)C.position.copy(EY);else C.position.set(Math.sin(a)*DH,y,Math.cos(a)*DH);C.lookAt(O.target);pose(t);match();comp.render()};
function pose(t){time.value=t;burst(); const s=Math.sin(t*1.7),c=Math.cos(t*1.7);
  if(!G.head)return; const h=hit<1.5?Math.sin(Math.min(hit/.28,1)*Math.PI/2)*Math.min(1,Math.max(0,(1.5-hit)/.5)):0, k=hit<1.5&&hit>.25?Math.sin(hit*26)*.04*(1.5-hit):0;
  G.body.scale.set(1+.008*s,1+.011*s,1+.014*s); for(const n of['head','armL','armR'])G[n].position.y=P[n][1]+.018*s;
  G.head.rotation.set(.02*c-.12*h,.16*Math.sin(t*.55),0); 
  G.armR.rotation.set(.05*s-.75*h,-.35*h+k,-.03*c); G.armL.rotation.set(-.05*s-.75*h,.35*h+k,.03*c); root.position.y=0;
  stones.forEach((q,i)=>{q.position.copy(q.userData.p);q.position.y+=.05*Math.sin(t*1.1+i*1.7);q.rotation.set(i+t*.25,i*2+t*.2,0)});
  haze.forEach((q,i)=>{q.position.copy(q.userData.p);q.position.y+=.12*Math.sin(t*.4+i);q.material.rotation=i+t*.05});
  ring.material.color.setRGB(1.15+.12*s,.62+.06*s,.12);}
const ck=new T.Clock(); let t=0; if(!window.SHOT)R.setAnimationLoop(()=>{const d=Math.min(ck.getDelta(),.05);t+=d;hit+=d;if(idle>=0&&(idle+=d)>4)O.autoRotate=true;pose(t);O.update();match();comp.render()});
