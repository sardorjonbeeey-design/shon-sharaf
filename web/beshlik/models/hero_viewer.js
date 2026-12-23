// Stone, full detail on the skeleton: rigid rock per bone, cloth that bends, poses, light and glow.
import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import J from './stone_bones.json';
const R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:!!window.SHOT}); document.body.prepend(R.domElement);
R.shadowMap.enabled=true; R.shadowMap.type=T.PCFSoftShadowMap; R.toneMapping=T.ACESFilmicToneMapping; R.toneMappingExposure=.64;
const S=new T.Scene(); S.background=new T.Color(0x04103a); S.fog=new T.Fog(0x04103a,16,30);
S.environment=new T.PMREMGenerator(R).fromScene(new RoomEnvironment(),.04).texture; S.environmentIntensity=.42;
const C=new T.PerspectiveCamera(30,1,.1,60), O=new OrbitControls(C,R.domElement);
O.target.set(0,2.68,0); O.enableDamping=true; O.enablePan=false; O.minDistance=6; O.maxDistance=24; O.maxPolarAngle=1.62; O.enableRotate=true; O.autoRotateSpeed=1.6;
const key=new T.DirectionalLight(0xf2f0ff,1.9); key.position.set(-3,7,6); key.castShadow=true; key.shadow.mapSize.set(2048,2048); key.shadow.radius=5; key.shadow.bias=-.0004; key.shadow.normalBias=.02;
Object.assign(key.shadow.camera,{left:-5,right:5,top:6.5,bottom:-4,near:1,far:22}); S.add(key);
const l=(c,i,x,y,z)=>{const d=new T.DirectionalLight(c,i);d.position.set(x,y,z);S.add(d)};
l(0x4f82ff,1.5,5,3,-6); l(0x4f82ff,1.5,-6,2.5,-5); l(0xdfe6ff,1.1,1,6,-6); l(0xb4c4ff,1.,5,2,6); l(0x9db8ff,.6,-5,-1,5);
const amber=new T.PointLight(0xffa030,.35,3,1.8); amber.position.set(0,.25,1.4); S.add(amber);
// ground and ring
const cv=document.createElement('canvas'); cv.width=cv.height=512; const g=cv.getContext('2d'),gr=g.createRadialGradient(256,256,20,256,256,256);
gr.addColorStop(0,'#16307c'); gr.addColorStop(.45,'#071236'); gr.addColorStop(1,'#04103a'); g.fillStyle=gr; g.fillRect(0,0,512,512);
const tx=new T.CanvasTexture(cv); tx.colorSpace=T.SRGBColorSpace;
const floor=new T.Mesh(new T.CircleGeometry(13,64),new T.MeshLambertMaterial({map:tx,color:0x0a1540,envMap:null})); floor.rotation.x=-Math.PI/2; floor.receiveShadow=true; floor.renderOrder=-3; S.add(floor);
const ring=new T.Mesh(new T.RingGeometry(2.02,2.1,128),new T.MeshBasicMaterial({color:new T.Color(2.6,1.35,.3),transparent:true,side:2})); ring.rotation.x=-Math.PI/2; ring.position.y=.012; S.add(ring);
// surface detail and rim light, in object space so it moves with him
const time={value:0};
function skin(kind){
  if(kind==='eye'||kind==='pupil')return new T.MeshBasicMaterial({vertexColors:true,color:new T.Color().setScalar(kind==='eye'?1.35:1)});
  const m=new T.MeshStandardMaterial({vertexColors:true,roughness:{vox:.85,rock:.93,cloth:.82,boot:.62,eye:.75,pupil:.3}[kind],metalness:0});
  if(kind==='eye'){m.emissive.set(0xff9a1c);m.emissiveIntensity=1.15;m.color.set(0xffd9a0);m.emissive.set(0xff8a10)}
  if(kind==='eye'||kind==='pupil'){m.roughness=1;m.envMapIntensity=.3}
  if(kind==='eye'||kind==='pupil'||kind==='vox')return m;
  const amp={rock:'.0012',cloth:'.0012',boot:'.0002'}[kind],fr={rock:'19.',cloth:'95.',boot:'40.'}[kind];
  m.customProgramCacheKey=()=>kind;
  m.onBeforeCompile=s=>{
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vO;').replace('#include <begin_vertex>','#include <begin_vertex>\nvO=position;');
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
varying vec3 vO; uniform mat3 normalMatrix;
float h3(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float bmp(vec3 p){return n3(p*${fr})+.5*n3(p*${fr}*2.3);}`)
    .replace('#include <normal_fragment_maps>',`{float e=.25/${fr},b=bmp(vO);vec3 gd=normalMatrix*(vec3(bmp(vO+vec3(e,0,0)),bmp(vO+vec3(0,e,0)),bmp(vO+vec3(0,0,e)))-b)/e;normal=normalize(normal-${amp}*(gd-normal*dot(gd,normal)));}`)
    .replace('#include <opaque_fragment>',`float fr=pow(1.-clamp(dot(normalize(vNormal),normalize(vViewPosition)),0.,1.),2.8);
float rim=1.;${kind==='rock'?`{vec3 gn=normalize(vNormal);float cv=length(fwidth(gn))/max(length(fwidth(vO)),1e-4),br=dot(vColor.rgb,vec3(.33));
 float ed=smoothstep(7.,26.,cv)*smoothstep(.05,.2,br);
 float s1=1.-smoothstep(.0,.022,abs(n3(vO*vec3(7.,3.,6.)+4.)-.5)),s2=1.-smoothstep(.0,.02,abs(n3(vO.zxy*vec3(5.,8.,4.)+9.)-.5));
 float sc=(s1*step(.56,n3(vO*3.3))+s2*step(.58,n3(vO*2.9+7.)));
 outgoingLight*=.74+.2*n3(vO*24.)+.12*n3(vO*70.); outgoingLight+=outgoingLight*(.5*ed+.32*sc)+vec3(.05,.07,.13)*ed;
 float fz=n3(vO*vec3(34.,20.,34.))*.6+n3(vO*70.)*.4, ms=smoothstep(.45,.52,vColor.a+.05+(fz-.5)*.3);
 rim=mix(1.,.3,ms);float bl=n3(vO*vec3(75.,26.,75.)),b2=n3(vO*130.); vec3 mo=mix(vec3(.028,.055,.006),vec3(.17,.29,.045),smoothstep(.15,.85,bl*.65+b2*.35))*(.75+.5*n3(vO*6.));
 float lit=dot(outgoingLight,vec3(.33))/max(br,.02); outgoingLight=mix(outgoingLight,mo*clamp(lit,.15,1.6)*clamp(br*4.,.35,1.15),ms);}`:''}outgoingLight+=vec3(.16,.36,1.)*fr*smoothstep(.02,.16,dot(vColor.rgb,vec3(.3,.5,.4)))*rim*${kind==='rock'?'1.15':'.5'};
#include <opaque_fragment>`);};
  return m;
}
const hull=new T.MeshBasicMaterial({color:new T.Color(.6,1.05,3.2),side:T.BackSide,depthWrite:false});
hull.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <begin_vertex>','vec3 transformed=position+normal*.012;')};
// skeleton
for(const k of'RL'){J['sho'+k]={parent:'chest',pos:J['arm'+k].pos};J['open'+k]={parent:'fore'+k,pos:J['fist'+k].pos}}
const B={},root=new T.Group(),names=Object.keys(J); S.add(root);
for(const k of names){const {parent:p,pos}=J[k],q=p?J[p].pos:[0,0,0],g=B[k]=new T.Bone(); g.position.set(pos[0]-q[0],pos[1]-q[1],pos[2]-q[2]); (p?B[p]:root).add(g)}
root.updateMatrixWorld(true); const skel=new T.Skeleton(names.map(k=>B[k])), id=k=>names.indexOf(k), ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};
function weigh(g,b){const cl=g.attributes.color;const p=g.attributes.position,n=p.count,I=new Uint8Array(n*4),W=new Float32Array(n*4);
  for(let i=0;i<n;i++){const x=p.getX(i),y=p.getY(i),s=x<0?'R':'L',ax=Math.abs(x); let a,w=0,c;
    if(b==='shirt'){const q=Math.sqrt(cl.getW(i)); if(q<.004){c='chest';a='hips';w=ss(2.75,2.3,y)*.35}else if(q<.5){c='chest';a='sho'+s;w=q*2}else{c='sho'+s;a='arm'+s;w=q*2-1}}
    else if(b==='shorts'){c='hips';a='leg'+s;w=ss(2.3,1.8,y)*ss(.0,.22,ax)} else {c=b;a=b}
    I.set([id(c),id(a),0,0],i*4);W.set([1-w,w,0,0],i*4)}
  g.setAttribute('skinIndex',new T.BufferAttribute(I,4));g.setAttribute('skinWeight',new T.BufferAttribute(W,4));return g}
const LEG=.24;for(const k of'RL'){B['shin'+k].scale.y=1+LEG;B['boot'+k].scale.y=1/(1+LEG)}
function unpack(u){const dv=new DataView(u.buffer,u.byteOffset),hl=dv.getUint32(0,true),H=JSON.parse(new TextDecoder().decode(u.subarray(4,4+hl))),M={};let o=4+hl; const take=n=>u.subarray(o,o+=n);
  for(const h of H){const n=h.v,p=new Float32Array(n*3),no=new Int8Array(n*3),c=new Uint16Array(n*4),ix=new Uint32Array(h.i);
    for(let k=0;k<3;k++){const a=take(n),b=take(n);let x=0;for(let i=0;i<n;i++){x=(x+(a[i]|b[i]<<8))&65535;p[i*3+k]=h.lo[k]+x/65535*h.s}}
    for(let k=0;k<3;k++){const a=take(n);let x=0;for(let i=0;i<n;i++){x=(x+a[i])&255;no[i*3+k]=x<<24>>24}}
    for(let k=0;k<4;k++){const a=take(n);let x=0;for(let i=0;i<n;i++){x=(x+a[i])&255;c[i*4+k]=x*x/65025*65535}}
    const a=take(h.i),b=take(h.i),d=take(h.i);let mx=-1;for(let i=0;i<h.i;i++){const x=mx+1-(a[i]|b[i]<<8|d[i]<<16);ix[i]=x;if(x>mx)mx=x}
    const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('normal',new T.BufferAttribute(no,3,true));g.setAttribute('color',new T.BufferAttribute(c,4,true));g.setIndex(new T.BufferAttribute(ix,1));(M[h.m]??=[]).push(weigh(g,h.b))}
  return M}
(async()=>{const z=Uint8Array.from(atob(window.GLB),c=>c.charCodeAt(0)); window.GLB=null;
  const M=unpack(new Uint8Array(await new Response(new Blob([z]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()));
  for(const mat in M){const g=mergeGeometries(M[mat]),mk=m=>{const q=new T.SkinnedMesh(g,m);q.frustumCulled=false;root.add(q);q.bind(skel,new T.Matrix4());return q},q=mk(skin(mat));q.castShadow=q.receiveShadow=mat!=='eye'; if(mat!=='eye'&&mat!=='pupil')mk(hull).renderOrder=-1}
  document.getElementById('load').remove(); window.READY=true})().catch(e=>{console.error(e);document.getElementById('load').textContent='Could not load. Please update your browser.'});
const hc=document.createElement('canvas');hc.width=hc.height=256;{const q=hc.getContext('2d'),a=q.createRadialGradient(128,128,10,128,128,128);a.addColorStop(0,'rgba(60,110,255,.55)');a.addColorStop(.55,'rgba(35,75,220,.2)');a.addColorStop(1,'rgba(20,50,180,0)');q.fillStyle=a;q.fillRect(0,0,256,256)}
const haze=new T.Sprite(new T.SpriteMaterial({map:new T.CanvasTexture(hc),transparent:true,depthWrite:false,fog:false,opacity:.32,blending:T.AdditiveBlending}));haze.scale.set(9,9,1);haze.position.set(0,2.8,0);haze.renderOrder=-2;S.add(haze);
// floating stones
const stones=[],sm=new T.MeshStandardMaterial({color:0x8fa3cf,roughness:.7,flatShading:true,emissive:0x16306e});
for(let i=0;i<16;i++){const q=new T.Mesh(new T.IcosahedronGeometry(.05+.08*((i*7%5)/5),0),sm),a=i*2.4;q.userData={a,r:2.5+.35*(i%3),y:.9+4.2*((i*5%11)/11)};stones.push(q);S.add(q)}
// cube burst on Block
const NB=54,bm=new T.InstancedMesh(new RoundedBoxGeometry(.13,.13,.13,2,.022),new T.MeshStandardMaterial({roughness:.6}),NB),Q=[]; bm.castShadow=true; bm.frustumCulled=false; S.add(bm);
for(let i=0;i<NB;i++){const r=n=>{const x=Math.sin(i*127.1+n*311.7)*43758.5;return x-Math.floor(x)},s=i%2?1:-1; Q.push({p:[s*(.5+1.1*r(1)),2.2+1.1*r(2),1.8+.5*r(3)],d:[s*(.3+1.1*r(4)),.9*r(5)-.25,.5+1.1*r(6)],s:.45+.9*r(7),w:9*r(8)});
  bm.setColorAt(i,i%9===0?new T.Color(2.4,1.2,.2):i%6===0?new T.Color(.15,.3,.04):new T.Color(.3,.33,.42).multiplyScalar(.7+.6*r(9)))}
const ob=new T.Object3D(); function burst(){const u=(hit-.2)/1.15,on=u>0&&u<1,e=on?Math.sin(Math.PI*Math.pow(u,.55)):0; bm.visible=on; if(!on)return;
  Q.forEach((q,i)=>{ob.position.set(q.p[0]+q.d[0]*e,q.p[1]+q.d[1]*e,q.p[2]+q.d[2]*e);ob.rotation.set(q.w*e,q.w*e*.7,0);ob.scale.setScalar(q.s*Math.min(1,e*3));ob.updateMatrix();bm.setMatrixAt(i,ob.matrix)});bm.instanceMatrix.needsUpdate=true}
const comp=new EffectComposer(R,new T.WebGLRenderTarget(4,4,{type:T.HalfFloatType,samples:4})); comp.addPass(new RenderPass(S,C)); const bl=new UnrealBloomPass(new T.Vector2(4,4),.5,.95,1.05); comp.addPass(bl); comp.addPass(new OutputPass());
// poses
const s=Math.sin,PI=Math.PI, POSES={
 stand:t=>({chest:[.02*s(t*1.8),0,0],head:[0,.15*s(t*.6),0],armR:[.03*s(t*1.8),0,-.05],armL:[.03*s(t*1.8),0,.05]}),
 picture:()=>({hips:[.02,.1,0],chest:[.1,.06,-.06],head:[.1,-.16,.03],armR:[-.24,0,.05],foreR:[-.2,0,.12],fistR:[-.1,.1,0],armL:[.1,0,.02],foreL:[-.16,0,-.06],legR:[-.12,-.12,-.13],shinR:[.1,0,.03],bootR:[-.02,0,.1],legL:[-.02,.35,.13],shinL:[.02,0,-.03],bootL:[-.02,0,-.1]}),
 run:t=>{const a=t*8.5,o={y:.09*Math.abs(s(a)),hips:[.16,.14*s(a),0],chest:[.14,-.3*s(a),0],head:[-.2,.16*s(a),0]};for(const [S,q] of[['R',0],['L',PI]]){const w=s(a+q),k=Math.max(0,s(a+q+1.35));Object.assign(o,{['leg'+S]:[-.8*w-.1,0,0],['shin'+S]:[.15+1.15*Math.max(0,s(a+q-1.5+PI*2)*-1*0+k*(w<.4?1:.6)),0,0],['boot'+S]:[-.15+.35*Math.max(0,-w),0,0],['arm'+S]:[.75*w,0,S==='R'?-.12:.12],['fore'+S]:[-.75-.25*w,0,0]})}return o},
 block:t=>{const u=t<.22?ss(0,.22,t):1-ss(1.1,1.6,t),k=t>.22&&t<1.1?.05*s(t*38)*(1.1-t):0;return {y:-.14*u,hips:[.1*u,0,0],chest:[.12*u,k,0],head:[.05*u,0,0],armR:[-1.0*u,k,.12*u],armL:[-1.0*u,k,-.12*u],foreR:[-.35*u,0,.3*u],foreL:[-.35*u,0,-.3*u],legR:[-.3*u,0,-.16*u],legL:[-.3*u,0,.16*u],shinR:[.42*u,0,0],shinL:[.42*u,0,0],bootR:[-.14*u,0,.1*u],bootL:[-.14*u,0,-.1*u]}},
 dive:t=>{const u=Math.min(1,(t%2.6)/.55),e=u*u*(3-2*u),b=Math.min(1,Math.max(0,(t%2.6-1.7)/.7)),k=e*(1-b*b*(3-2*b));return {open:k,x:-2.3*k,y:1.35*s(Math.min(1,k)*PI*.62),roll:-1.05*k,chest:[0,0,-.12*k],head:[0,0,.45*k],armL:[-.25*k,0,2.15*k],foreL:[-.15*k,0,.3*k],armR:[-.35*k,0,-2.0*k],foreR:[-.3*k,0,-.3*k],legR:[-.25*k,0,-.42*k],shinR:[.75*k,0,0],legL:[-.75*k,0,.05*k],shinL:[1.15*k,0,0]}}};
let hit=9,pose='picture',cur={};
function apply(t,snap){hit=pose==='block'?t:9;const o=POSES[pose](t),f=snap?1:.25;for(const k in B){const r=o[k]||[0,0,0],c=cur[k]??=[0,0,0];r.forEach((v,i)=>c[i]+=(v-c[i])*f);B[k].rotation.set(...c)} for(const k of'RL')B['sho'+k].quaternion.identity().slerp(B['arm'+k].quaternion,.42); for(const k of['x','y','roll','open'])cur[k]=(cur[k]||0)+((o[k]||0)-(cur[k]||0))*f; root.position.set(cur.x,cur.y+LEG*.74,0);root.rotation.z=cur.roll;const w=ss(.25,.75,cur.open);for(const k of'RL'){B['open'+k].quaternion.copy(B['fist'+k].quaternion);B['open'+k].scale.setScalar(Math.max(.001,w));B['fist'+k].scale.setScalar(Math.max(.001,1-w))}}
function fx(t){burst();stones.forEach((q,i)=>{const u=q.userData,a=u.a+t*.12;q.position.set(Math.cos(a)*u.r,u.y+.1*Math.sin(t+i),Math.sin(a)*u.r);q.rotation.set(t*.4+i,t*.3,0);q.visible=q.position.x*C.position.x+q.position.z*C.position.z<.35*u.r*Math.hypot(C.position.x,C.position.z)});haze.position.copy(O.target).sub(C.position).setY(0).normalize().multiplyScalar(4).add(O.target);ring.material.color.setRGB(2.6+.3*s(t*1.7),1.25+.14*s(t*1.7),.16)}
document.querySelectorAll('[data-p]').forEach(b=>b.onclick=()=>{pose=b.dataset.p;t0=t;mark()});
function mark(){document.querySelectorAll('button').forEach(b=>b.classList.toggle('on',b.dataset.p===pose))} mark();
function size(){const w=innerWidth,h=innerHeight,p=Math.min(devicePixelRatio,2);R.setPixelRatio(p);R.setSize(w,h);comp.setPixelRatio(p);comp.setSize(w,h);C.aspect=w/h;C.fov=2*Math.atan(.335*Math.max(1,.86/C.aspect))*180/PI;C.updateProjectionMatrix()} addEventListener('resize',size);size();
C.position.set(-2.9,.8,8.2); let t=0,t0=0; const ck=new T.Clock();
window.view=(p,a,tt=0,y=2.4,d=9.4)=>{pose=p;apply(tt,true);C.position.set(s(a)*d,y,Math.cos(a)*d);C.lookAt(O.target);fx(tt);comp.render()};
if(!window.SHOT)R.setAnimationLoop(()=>{t+=Math.min(ck.getDelta(),.05);if(pose==='block'&&t-t0>1.7){pose='stand';t0=t;mark()}C.zoom+=((pose==='dive'?.46:pose==='block'?.64:pose==='run'?.74:1)-C.zoom)*.08;C.updateProjectionMatrix();apply(t-t0);fx(t);O.update();comp.render()});
