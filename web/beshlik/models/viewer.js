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
R.shadowMap.enabled=true; R.shadowMap.type=T.PCFSoftShadowMap; R.toneMapping=T.ACESFilmicToneMapping; R.toneMappingExposure=.8;
const S=new T.Scene(); S.background=new T.Color(0x07164a); S.fog=new T.Fog(0x07164a,11,22);
S.environment=new T.PMREMGenerator(R).fromScene(new RoomEnvironment(),.04).texture; S.environmentIntensity=.3;
const C=new T.PerspectiveCamera(30,1,.1,60), O=new OrbitControls(C,R.domElement);
O.target.set(0,2.02,0); O.enableDamping=true; O.enablePan=false; O.minDistance=5; O.maxDistance=14; O.maxPolarAngle=1.62; O.autoRotateSpeed=1.6;
const key=new T.DirectionalLight(0xfff4e6,1.75); key.position.set(-3,7,6); key.castShadow=true; key.shadow.mapSize.set(2048,2048); key.shadow.radius=5; key.shadow.bias=-.0004; key.shadow.normalBias=.02;
Object.assign(key.shadow.camera,{left:-3.2,right:3.2,top:4.6,bottom:-2.4,near:1,far:18}); S.add(key);
const l=(c,i,x,y,z)=>{const d=new T.DirectionalLight(c,i);d.position.set(x,y,z);S.add(d)};
l(0x4f82ff,2.2,5,3,-6); l(0x4f82ff,2.2,-6,2.5,-5); l(0x9db8ff,.7,4,1,6);
const amber=new T.PointLight(0xffa030,.8,3,1.8); amber.position.set(0,.25,1.4); S.add(amber);
// ground and ring
const cv=document.createElement('canvas'); cv.width=cv.height=512; const g=cv.getContext('2d'),gr=g.createRadialGradient(256,256,20,256,256,256);
gr.addColorStop(0,'#16307c'); gr.addColorStop(.45,'#071236'); gr.addColorStop(1,'#07164a'); g.fillStyle=gr; g.fillRect(0,0,512,512);
const tx=new T.CanvasTexture(cv); tx.colorSpace=T.SRGBColorSpace;
const floor=new T.Mesh(new T.CircleGeometry(13,64),new T.MeshStandardMaterial({map:tx,color:0x5a6cb0,roughness:.95,metalness:0})); floor.rotation.x=-Math.PI/2; floor.receiveShadow=true; floor.renderOrder=-3; S.add(floor);
const ring=new T.Mesh(new T.RingGeometry(1.98,2.05,128),new T.MeshBasicMaterial({color:new T.Color(2.6,1.35,.3),transparent:true,side:2})); ring.rotation.x=-Math.PI/2; ring.position.y=.012; S.add(ring);
// surface detail and rim light, in object space so it moves with him
const time={value:0};
function skin(kind){
  const m=new T.MeshStandardMaterial({vertexColors:true,roughness:{vox:.85,rock:.78,cloth:.82,boot:.42,eye:.3,pupil:.3}[kind],metalness:0});
  if(kind==='eye'){m.emissive.set(0xff9a1c);m.emissiveIntensity=1.1}
  if(kind==='eye'||kind==='pupil'||kind==='vox')return m;
  const amp={rock:'.007',cloth:'.0012',boot:'.0008'}[kind],fr={rock:'19.',cloth:'95.',boot:'40.'}[kind];
  m.onBeforeCompile=s=>{
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vO;').replace('#include <begin_vertex>','#include <begin_vertex>\nvO=position;');
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
varying vec3 vO; uniform mat3 normalMatrix;
float h3(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float bmp(vec3 p){return n3(p*${fr})+.5*n3(p*${fr}*2.3);}`)
    .replace('#include <normal_fragment_maps>',`{float e=.25/${fr},b=bmp(vO);vec3 gd=normalMatrix*(vec3(bmp(vO+vec3(e,0,0)),bmp(vO+vec3(0,e,0)),bmp(vO+vec3(0,0,e)))-b)/e;normal=normalize(normal-${amp}*(gd-normal*dot(gd,normal)));}`)
    .replace('#include <opaque_fragment>',`float fr=pow(1.-clamp(dot(normalize(vNormal),normalize(vViewPosition)),0.,1.),2.8);
outgoingLight+=vec3(.16,.36,1.)*fr*smoothstep(.02,.16,dot(vColor.rgb,vec3(.3,.5,.4)))*${kind==='rock'?'2.4':'1.1'};
#include <opaque_fragment>`);};
  return m;
}
const hull=new T.MeshBasicMaterial({color:new T.Color(.3,.62,1.9),side:T.BackSide,depthWrite:false});
hull.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <begin_vertex>','vec3 transformed=position+normal*.016;')};
const G={},P={body:[0,2.1,0],hips:[0,1.8,0],head:[0,3.35,.15],armR:[-1.05,3.15,0],armL:[1.05,3.15,0],legR:[-.55,1.6,0],legL:[.55,1.6,0]};
const root=new T.Group(); S.add(root); const mats={};
const bytes=Uint8Array.from(atob(window.GLB),c=>c.charCodeAt(0)); window.GLB=null;
new GLTFLoader().parse(bytes.buffer,'',gl=>{
  const L=[]; gl.scene.traverse(o=>o.isMesh&&L.push(o));
  for(const o of L){const [grp,,mat]=(o.name.includes('__')?o.name:o.parent.name).split('__');
    if(!G[grp]){G[grp]=new T.Group();G[grp].position.set(...P[grp]);root.add(G[grp])}
    o.material=mats[mat]??=skin(mat); o.castShadow=o.receiveShadow=mat!=='eye'; o.position.set(-P[grp][0],-P[grp][1],-P[grp][2]); G[grp].add(o); if(mat==='rock'||/__(shirt|shorts|boot)/.test(o.name+o.parent?.name)){const q=new T.Mesh(o.geometry,hull);q.position.copy(o.position);q.renderOrder=-1;G[grp].add(q)}}
  document.getElementById('load').remove(); window.READY=true;
});
// floating stones
const stones=[]; const sm=new T.MeshStandardMaterial({color:0x8fa3cf,roughness:.7,flatShading:true,emissive:0x16306e});
for(let i=0;i<11;i++){const q=new T.Mesh(new T.IcosahedronGeometry(.045+.07*((i*7%5)/5),0),sm),a=i*2.4;q.userData={a,r:2.1+.35*(i%3),y:.7+3.4*((i*5%11)/11)};stones.push(q);S.add(q)}
// cube burst on Block
const NB=54,bm=new T.InstancedMesh(new RoundedBoxGeometry(.13,.13,.13,2,.022),new T.MeshStandardMaterial({roughness:.6}),NB),Q=[]; bm.castShadow=true; bm.frustumCulled=false; S.add(bm);
for(let i=0;i<NB;i++){const r=n=>{const x=Math.sin(i*127.1+n*311.7)*43758.5;return x-Math.floor(x)},s=i%2?1:-1; Q.push({p:[s*(1.35+.5*r(1)),1.9+.9*r(2),.75+.5*r(3)],d:[s*(.3+1.1*r(4)),.9*r(5)-.25,.5+1.1*r(6)],s:.45+.9*r(7),w:9*r(8)});
  bm.setColorAt(i,i%9===0?new T.Color(2.4,1.2,.2):i%6===0?new T.Color(.15,.3,.04):new T.Color(.3,.33,.42).multiplyScalar(.7+.6*r(9)))}
const ob=new T.Object3D(); function burst(){const u=(hit-.2)/1.15,on=u>0&&u<1,e=on?Math.sin(Math.PI*Math.pow(u,.55)):0; bm.visible=on; if(!on)return;
  Q.forEach((q,i)=>{ob.position.set(q.p[0]+q.d[0]*e,q.p[1]+q.d[1]*e,q.p[2]+q.d[2]*e);ob.rotation.set(q.w*e,q.w*e*.7,0);ob.scale.setScalar(q.s*Math.min(1,e*3));ob.updateMatrix();bm.setMatrixAt(i,ob.matrix)});bm.instanceMatrix.needsUpdate=true}
const comp=new EffectComposer(R,new T.WebGLRenderTarget(4,4,{type:T.HalfFloatType,samples:4})); comp.addPass(new RenderPass(S,C)); const bl=new UnrealBloomPass(new T.Vector2(4,4),.3,.6,1.); comp.addPass(bl); comp.addPass(new OutputPass());
function size(){const w=innerWidth,h=innerHeight,p=Math.min(devicePixelRatio,2);R.setPixelRatio(p);R.setSize(w,h);comp.setPixelRatio(p);comp.setSize(w,h);C.aspect=w/h;
  const d=Math.max(9.5,5.5/(2*Math.tan(.2618)*Math.min(C.aspect,1))); O.maxDistance=d*1.4; C.position.sub(O.target).setLength(d).add(O.target); C.updateProjectionMatrix()}
C.position.set(2.2,.95,8.6); addEventListener('resize',size); size();
let idle=0; O.addEventListener('start',()=>{O.autoRotate=false;idle=-1}); O.addEventListener('end',()=>idle=0);
let hit=9; document.getElementById('b').onclick=()=>hit=0;
window.view=(a,y=1.25,t=0,h=9)=>{hit=h;const d=C.position.distanceTo(O.target);C.position.set(Math.sin(a)*d,y,Math.cos(a)*d);O.update();pose(t);comp.render()};
function pose(t){time.value=t;burst(); const s=Math.sin(t*1.7),c=Math.cos(t*1.7);
  if(!G.head)return; const h=hit<1.5?Math.sin(Math.min(hit/.28,1)*Math.PI/2)*Math.min(1,Math.max(0,(1.5-hit)/.5)):0, k=hit<1.5&&hit>.25?Math.sin(hit*26)*.04*(1.5-hit):0;
  G.body.scale.set(1+.008*s,1+.011*s,1+.014*s); for(const n of['head','armL','armR'])G[n].position.y=P[n][1]+.018*s;
  G.head.rotation.set(.02*c-.12*h,.16*Math.sin(t*.55),0); 
  G.armR.rotation.set(.05*s-.75*h,-.35*h+k,-.03*c); G.armL.rotation.set(-.05*s-.75*h,.35*h+k,.03*c); root.position.y=0;
  stones.forEach((q,i)=>{const u=q.userData,a=u.a+t*.12;q.position.set(Math.cos(a)*u.r,u.y+.09*Math.sin(t+i),Math.sin(a)*u.r);q.rotation.set(t*.4+i,t*.3,0)});
  ring.material.color.setRGB(2.6+.5*s,1.35+.25*s,.3);}
const ck=new T.Clock(); let t=0; if(!window.SHOT)R.setAnimationLoop(()=>{const d=Math.min(ck.getDelta(),.05);t+=d;hit+=d;if(idle>=0&&(idle+=d)>4)O.autoRotate=true;pose(t);O.update();comp.render()});
