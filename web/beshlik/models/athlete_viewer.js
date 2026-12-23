// Shared page for the slim footballers. window.CH (from characters.json) says who it is; the skin shader and the power belong to the element.
import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {setBones,makeRig,unpack,gunzip,movePose,ss} from './rig.js';
import {MOVES,BALL} from './athlete_moves.js';
const CH=window.CH, s=Math.sin, PI=Math.PI, col=c=>new T.Color(...c); setBones(window.BONES,.25);
const R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:!!window.SHOT}); document.body.prepend(R.domElement);
R.shadowMap.enabled=true; R.shadowMap.type=T.PCFSoftShadowMap; R.toneMapping=T.NeutralToneMapping; R.toneMappingExposure=.8;
const S=new T.Scene(); S.background=new T.Color(0x030c30); S.fog=new T.Fog(0x030c30,16,30); S.environment=new T.PMREMGenerator(R).fromScene(new RoomEnvironment(),.04).texture; S.environmentIntensity=.45;
const C=new T.PerspectiveCamera(30,1,.1,60), O=new OrbitControls(C,R.domElement); O.target.set(0,3.2,0); O.enableDamping=true; O.enablePan=false; O.minDistance=5; O.maxDistance=24; O.maxPolarAngle=1.62;
const key=new T.DirectionalLight(0xf6f4ff,2.); key.position.set(-3,7,6); key.castShadow=true; key.shadow.mapSize.set(2048,2048); key.shadow.radius=5; key.shadow.bias=-.0004; key.shadow.normalBias=.02; Object.assign(key.shadow.camera,{left:-5,right:5,top:7,bottom:-4,near:1,far:22}); S.add(key);
const l=(c,i,x,y,z)=>{const d=new T.DirectionalLight(c,i);d.position.set(x,y,z);S.add(d)}; l(0x4f82ff,1.4,5,3,-6); l(0x4f82ff,1.4,-6,2.5,-5); l(0xdfe6ff,1.,1,6,-6); l(0xc4d0ff,.9,5,2,6);
{const c=document.createElement('canvas');c.width=c.height=512;const g=c.getContext('2d'),q=g.createRadialGradient(256,256,20,256,256,256);q.addColorStop(0,CH.floor);q.addColorStop(.5,'#06103a');q.addColorStop(1,'#030c30');g.fillStyle=q;g.fillRect(0,0,512,512);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;const f=new T.Mesh(new T.CircleGeometry(13,64),new T.MeshLambertMaterial({map:t,color:0x18245a}));f.rotation.x=-PI/2;f.receiveShadow=true;f.renderOrder=-3;S.add(f)}
const ring=new T.Mesh(new T.RingGeometry(1.84,1.92,128),new T.MeshBasicMaterial({color:col(CH.ring),transparent:true,side:2})); ring.rotation.x=-PI/2; ring.position.y=.012; S.add(ring);
const time={value:0}, NOISE=`varying vec3 vO; uniform float uT;
float h3(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float vein(vec3 p,float w){return 1.-smoothstep(0.,w,abs(n3(p)-.5));}`;
// what each skin does with the lit colour. br = brightness of the light on it, fr = rim, ed = facet edge
const SKIN={ice:`vec3 vd=normalize(vViewPosition),gn=normalize(vNormal); float cv=length(fwidth(gn))/max(length(fwidth(vO)),1e-4),ed=smoothstep(3.,14.,cv);
 vec3 dp=vO-vec3(gn.x,gn.y,.6)*.1; float cloud=n3(dp*3.1)*.6+n3(dp*8.)*.4, cr=vein(dp*vec3(4.,2.6,4.),.035)*step(.45,n3(dp*2.3))+.6*vein(vO*vec3(7.,5.,6.)+3.,.03)*step(.5,n3(vO*3.));
 vec3 b=vColor.rgb; float k1=n3(dp*2.1+7.)*.6+n3(dp*4.7+2.)*.4,k2=n3(dp*vec3(3.4,1.7,3.4)+11.); b=mix(b,vec3(.46,.8,1.),.42*smoothstep(.54,.76,k1)); b=mix(b,vec3(.01,.15,.72),.62*smoothstep(.48,.72,k2)); outgoingLight=outgoingLight*.42+b*(.5+.56*cloud)+vec3(.3,.68,1.)*(0.*ed+.1*cr)+vec3(.08,.42,1.1)*fr*.6;`};
function skin(kind){
  if(kind==='eye'||kind==='brow'){const m=new T.MeshStandardMaterial({vertexColors:true,roughness:.35,envMapIntensity:.4});m.onBeforeCompile=q=>{q.fragmentShader=q.fragmentShader.replace('#include <opaque_fragment>','outgoingLight=outgoingLight*.2+vColor.rgb*.85;\n#include <opaque_fragment>')};return m}
  const own=!!SKIN[kind], m=new T.MeshStandardMaterial({vertexColors:true,roughness:own?CH.rough:kind==='cloth'?.82:.62,envMapIntensity:own?1.3:1}), fr={cloth:'140.',boot:'60.'}[kind];
  m.customProgramCacheKey=()=>kind+(window.LOW||''); m.onBeforeCompile=q=>{q.uniforms.uT=time;
    q.vertexShader=q.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vO;').replace('#include <begin_vertex>','#include <begin_vertex>\nvO=position;');
    q.fragmentShader=q.fragmentShader.replace('#include <common>','#include <common>\nuniform mat3 normalMatrix;\n'+NOISE+(own?'':`float bmp(vec3 p){return n3(p*${fr})+.5*n3(p*${fr}*2.3);}`));
    if(!own)q.fragmentShader=q.fragmentShader.replace('#include <normal_fragment_maps>',`{float e=.25/${fr},b=bmp(vO);vec3 gd=normalMatrix*(vec3(bmp(vO+vec3(e,0,0)),bmp(vO+vec3(0,e,0)),bmp(vO+vec3(0,0,e)))-b)/e;normal=normalize(normal-${kind==='cloth'?'.0009':'.0002'}*(gd-normal*dot(gd,normal)));}`);
    q.fragmentShader=q.fragmentShader.replace('#include <opaque_fragment>',`float fr=pow(1.-clamp(dot(normalize(vNormal),normalize(vViewPosition)),0.,1.),2.8); {${own?SKIN[kind]:`outgoingLight+=vec3(${CH.rim})*fr*.5*smoothstep(.02,.16,dot(vColor.rgb,vec3(.3,.5,.4)));`}}
#include <opaque_fragment>`)};
  return m}
const hull=new T.MeshBasicMaterial({color:col(CH.hull),side:T.BackSide,depthWrite:false}); hull.onBeforeCompile=q=>{q.vertexShader=q.vertexShader.replace('#include <begin_vertex>','vec3 transformed=position+normal*.013;')};
const {B,root,skel}=makeRig(0), body=new T.Group(); body.add(root); S.add(body); B.head.scale.setScalar(1.1);
// football: 12 pentagons + 20 hexagons, coloured per point
const ball=(()=>{const g=new T.IcosahedronGeometry(BALL,48),p=g.attributes.position,c=new Float32Array(p.count*3),f=(1+Math.sqrt(5))/2,P=[],H=[]; for(const a of[-1,1])for(const b of[-f,f]){P.push(new T.Vector3(0,a,b),new T.Vector3(a,b,0),new T.Vector3(b,0,a))} P.forEach(v=>v.normalize());
  for(let i=0;i<12;i++)for(let j=i+1;j<12;j++)for(let k=j+1;k<12;k++)if(P[i].dot(P[j])>.4&&P[j].dot(P[k])>.4&&P[i].dot(P[k])>.4)H.push(P[i].clone().add(P[j]).add(P[k]).normalize());
  const v=new T.Vector3(),A=col(CH.ball[0]),D=col(CH.ball[1]),L=col(CH.ball[2]),q=new T.Color(); for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i).normalize();const d=[...P.map(x=>[v.dot(x)-.0,1]),...H.map(x=>[v.dot(x)+.0205-.0,0])].sort((a,b)=>b[0]-a[0]),e=d[0][0]-d[1][0],w=ss(.004,.02,e);q.copy(d[0][1]?D:A).lerp(L,1-w);c.set([q.r,q.g,q.b],i*3);v.multiplyScalar(BALL*(.985+.015*w));p.setXYZ(i,v.x,v.y,v.z)}
  g.setAttribute('color',new T.BufferAttribute(c,3));g.computeVertexNormals(); const m=skin(CH.ballSkin||CH.skin),q2=new T.Mesh(g,m);q2.castShadow=true;S.add(q2);return q2})();
(async()=>{const M=unpack(await gunzip(window.GLB)); window.GLB=null;
  for(const k in M){const g=mergeGeometries(M[k]),mk=m=>{const q=new T.SkinnedMesh(g,m);q.frustumCulled=false;root.add(q);q.bind(skel,new T.Matrix4());return q},q=mk(skin(k));q.castShadow=k!=='eye'&&k!=='brow';q.receiveShadow=q.castShadow;if(q.castShadow)mk(hull).renderOrder=-1}
  document.getElementById('load').remove(); window.READY=true})().catch(e=>{console.error(e);document.getElementById('load').textContent='Could not load. Please update your browser.'});
const hc=document.createElement('canvas');hc.width=hc.height=256;{const q=hc.getContext('2d'),a=q.createRadialGradient(128,128,10,128,128,128);a.addColorStop(0,`rgba(${CH.haze},.55)`);a.addColorStop(.55,`rgba(${CH.haze},.18)`);a.addColorStop(1,`rgba(${CH.haze},0)`);q.fillStyle=a;q.fillRect(0,0,256,256)}
const haze=new T.Sprite(new T.SpriteMaterial({map:new T.CanvasTexture(hc),transparent:true,depthWrite:false,fog:false,opacity:.5,blending:T.AdditiveBlending}));haze.scale.set(9,9,1);haze.renderOrder=-2;S.add(haze);
// soft mist drifting behind him
const mist=[];{const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d');for(let i=0;i<70;i++){const a=i*2.4,r=78*Math.sqrt(((i*37)%70)/70),x=128+Math.cos(a)*r*(.7+.3*s(i)),y=128+s(a)*r,q=14+((i*53)%30),d=g.createRadialGradient(x,y,0,x,y,q);d.addColorStop(0,`rgba(${CH.mist},.13)`);d.addColorStop(1,`rgba(${CH.mist},0)`);g.fillStyle=d;g.fillRect(0,0,256,256)}
  const m=new T.CanvasTexture(c);for(let i=0;i<9;i++){const q=new T.Sprite(new T.SpriteMaterial({map:m,depthTest:true,transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending,rotation:i*1.7}));q.renderOrder=-2;q.userData={x:[-1.5,1.6,-1.4,1.5,-1.2,1.3,-1.8,1.7,0][i],y:[4.7,3.7,2.6,2.1,1.7,1.6,3.5,2.9,5.6][i],k:1.5+.7*((i*31)%9)/9};q.scale.setScalar(q.userData.k*1.5);mist.push(q);S.add(q)}}
// floating crystals and the power: ice spears break out of the ground, then shatter
const im=new T.MeshStandardMaterial({color:col(CH.bits),roughness:.12,flatShading:true,emissive:col(CH.bits),emissiveIntensity:.45}), rnd=(i,n)=>{const x=Math.sin(i*127.1+n*311.7)*43758.5;return x-Math.floor(x)}, ob=new T.Object3D(), up=new T.Vector3(0,1,0), dir=new T.Vector3();
const bits=[];for(let i=0;i<18;i++){const q=new T.Mesh(new T.OctahedronGeometry(.045+.06*rnd(i,1),0),im);q.scale.y=1.4;q.userData={a:i*2.4,r:1.9+.5*rnd(i,2),y:.7+5*rnd(i,3)};bits.push(q);S.add(q)}
const NS=34,NP=110,spg=new T.ConeGeometry(1,1,6,1).translate(0,.5,0),spm=new T.InstancedMesh(spg,im,NS),shm=new T.InstancedMesh(new T.OctahedronGeometry(1,0),im,NP); for(const m of[spm,shm]){m.frustumCulled=false;m.castShadow=true;m.visible=false;S.add(m)}
function power(u){const on=u>.62&&u<2.9; spm.visible=on&&u<1.95; shm.visible=on&&u>1.9; if(!on)return;
  for(let i=0;i<NS;i++){const a=i/NS*2*PI+rnd(i,1)*.3,r=1.25+1.25*rnd(i,2),k=ss(0,.16,u-.62-(r-1.25)*.16),h=(.9+1.3*rnd(i,3))*k*(1+.08*s(k*PI)); dir.set(s(a)*.55,1,Math.cos(a)*.55).normalize(); ob.position.set(s(a)*r,-.05,Math.cos(a)*r);ob.quaternion.setFromUnitVectors(up,dir);ob.scale.set(.1+.12*rnd(i,4),Math.max(.001,h),.1+.12*rnd(i,5));ob.updateMatrix();spm.setMatrixAt(i,ob.matrix)} spm.instanceMatrix.needsUpdate=true;
  const w=Math.max(0,u-1.9); for(let i=0;i<NP;i++){const j=i%NS,a=j/NS*2*PI+rnd(j,1)*.3,r=1.25+1.25*rnd(j,2)+w*(1+2.4*rnd(i,6)); ob.position.set(s(a)*r+w*(rnd(i,7)-.5),Math.max(.05,1.6*rnd(i,8)+w*3.2*rnd(i,9)-4.2*w*w),Math.cos(a)*r+w*(rnd(i,10)-.5));ob.rotation.set(i+w*9*rnd(i,11),i*2+w*7,0);ob.scale.setScalar((.05+.11*rnd(i,12))*ss(1.,.35,w));ob.updateMatrix();shm.setMatrixAt(i,ob.matrix)} shm.instanceMatrix.needsUpdate=true}
const comp=new EffectComposer(R,new T.WebGLRenderTarget(4,4,{type:T.HalfFloatType,samples:4})); comp.addPass(new RenderPass(S,C)); comp.addPass(new UnrealBloomPass(new T.Vector2(4,4),.36,.75,1.12)); comp.addPass(new OutputPass());
let pose='picture',cur={},shake=0; const LONG={kick:2.6,power:3.1}, ZOOM={picture:1,run:.92,kick:.7,power:.62};
function apply(t,snap){const o=MOVES[pose](t),f=snap?1:.28; movePose(B,cur,o,t,f); cur.z=(cur.z||0)+((o.z||0)-(cur.z||0))*f; root.position.set(cur.x,cur.y,cur.z); root.rotation.z=cur.roll;
  const b=o.ball; ball.visible=!!b; if(b){ball.position.set(...b);ball.rotation.set(b[2]/BALL,.4,-b[0]/BALL)} power(pose==='power'?t:9); shake=pose==='power'&&t>.62&&t<.95?(.95-t)*.25:0}
function fx(t){time.value=t;bits.forEach((q,i)=>{const u=q.userData,a=u.a+t*.13;q.position.set(Math.cos(a)*u.r,u.y+.1*s(t+i),s(a)*u.r);q.rotation.set(t*.4+i,t*.3,0);q.visible=q.position.x*C.position.x+q.position.z*C.position.z<.35*u.r*Math.hypot(C.position.x,C.position.z)});{const c=C.position,n=Math.hypot(c.x,c.z)||1,X=c.x/n,Z=c.z/n;mist.forEach((q,i)=>{const u=q.userData,x=u.x+.18*s(t*.3+i*2),b=.9;q.position.set(x*Z-X*b,u.y+.15*s(t*.23+i),-x*X-Z*b);q.material.rotation=i*1.7+t*.05*(i%2?1:-1);q.material.opacity=.17+.07*s(t*.4+i*1.3)})}haze.position.copy(O.target).sub(C.position).setY(0).normalize().multiplyScalar(4).add(O.target);ring.material.color.copy(col(CH.ring)).multiplyScalar(1+.12*s(t*1.7));S.position.set(shake*s(t*70),shake*s(t*83),0)}
document.querySelectorAll('[data-p]').forEach(b=>b.onclick=()=>{pose=b.dataset.p;t0=t;mark()}); function mark(){document.querySelectorAll('button').forEach(b=>b.classList.toggle('on',b.dataset.p===pose))} mark();
function size(){const w=innerWidth,h=innerHeight,p=Math.min(devicePixelRatio,2);R.setPixelRatio(p);R.setSize(w,h);comp.setPixelRatio(p);comp.setSize(w,h);C.aspect=w/h;C.fov=2*Math.atan(.395*Math.max(1,.82/C.aspect))*180/PI;C.updateProjectionMatrix()} addEventListener('resize',size);size();
C.position.set(-1.7,1.5,8.5); let t=0,t0=0; const ck=new T.Clock();
window.view=(p,a,tt=0,y=2.4,d=9.4,ty=3.05)=>{pose=p;apply(tt,true);C.position.set(s(a)*d,y,Math.cos(a)*d);C.lookAt(0,ty,0);fx(tt);comp.render()};
if(!window.SHOT)R.setAnimationLoop(()=>{t+=Math.min(ck.getDelta(),.05);if(LONG[pose]&&t-t0>LONG[pose]){pose='picture';t0=t;mark()}C.zoom+=(ZOOM[pose]-C.zoom)*.08;C.updateProjectionMatrix();apply(t-t0);fx(t);O.update();comp.render()});
