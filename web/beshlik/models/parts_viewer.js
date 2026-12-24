// Character made of separate named parts on one skeleton. window.CH = who it is, window.BONES = joints, window.GLB = the same .glb file that is exported for other uses.
import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {make} from './full_powers.js';
import * as ICE from './power_ice.js';
import {iceEnv,dress} from './crystal_look.js';
import {MOVES as M0} from './athlete_moves.js';
const CH=window.CH,s=Math.sin,PI=Math.PI,J=window.BONES,END=J._.end,TOP=J._.top; delete J._; const names=Object.keys(J), V3=a=>new T.Vector3(...a), ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)}, col=c=>new T.Color(...c);
const R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:!!window.SHOT}); document.body.prepend(R.domElement); R.shadowMap.enabled=true; R.shadowMap.type=T.PCFSoftShadowMap; R.toneMapping=T.NeutralToneMapping; R.toneMappingExposure=1;
const S=new T.Scene(); S.background=new T.Color(0x0a1a52); S.fog=new T.Fog(0x0a1a52,18,34); S.environment=new T.PMREMGenerator(R).fromScene(new RoomEnvironment(),.04).texture; S.environmentIntensity=.35;
const C=new T.PerspectiveCamera(28,1,.1,80),O=new OrbitControls(C,R.domElement),MID=TOP*.5; O.target.set(0,MID,0); O.enableDamping=true; O.enablePan=false; O.minDistance=6; O.maxDistance=30; O.maxPolarAngle=1.62;
S.add(new T.HemisphereLight(0xffffff,0x6f7fb8,1.25)); const key=new T.DirectionalLight(0xfffaf0,1.75); key.position.set(-3,8,7); key.castShadow=true; key.shadow.mapSize.set(2048,2048); key.shadow.radius=5; key.shadow.bias=-.0005; key.shadow.normalBias=.03; Object.assign(key.shadow.camera,{left:-5,right:5,top:8,bottom:-4,near:1,far:24}); S.add(key);
for(const[c,i,x,y,z]of[[CH.back||0x6f9bff,1.6,5,4,-6],[CH.back||0x6f9bff,1.6,-6,3,-5]]){const l=new T.DirectionalLight(c,i);l.position.set(x,y,z);S.add(l)}
{const c=document.createElement('canvas');c.width=c.height=512;const g=c.getContext('2d'),q=g.createRadialGradient(256,256,10,256,256,256);q.addColorStop(0,'#2747ae');q.addColorStop(.45,'#132a78');q.addColorStop(1,'#0a1a52');g.fillStyle=q;g.fillRect(0,0,512,512);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;const f=new T.Mesh(new T.CircleGeometry(15,64),new T.MeshLambertMaterial({map:t}));f.rotation.x=-PI/2;f.receiveShadow=true;S.add(f)}
const ring=new T.Mesh(new T.RingGeometry(2.2,2.3,128),new T.MeshBasicMaterial({color:col(CH.ring).multiplyScalar(.7),side:2})); ring.rotation.x=-PI/2; ring.position.y=.012; S.add(ring);
// skeleton
const root=new T.Group(),B={}; S.add(root); for(const k of names){const b=new T.Bone(),p=J[k].parent;b.name=k;b.position.copy(V3(J[k].pos));if(p)b.position.sub(V3(J[p].pos));(p?B[p]:root).add(b);B[k]=b} root.updateMatrixWorld(true); const skel=new T.Skeleton(names.map(k=>B[k]));
const bones=new T.Group(); bones.visible=false; S.add(bones); const bm=new T.MeshBasicMaterial({color:0xffd23f,depthTest:false}),jm=new T.MeshBasicMaterial({color:0xffffff,depthTest:false}),links=[]; for(const k of names){const j=new T.Mesh(new T.SphereGeometry(.075,12,8),jm);j.renderOrder=11;bones.add(j);links.push([j,k]);const p=J[k].parent;if(p){const q=new T.Mesh(new T.CylinderGeometry(.03,.055,1,8).translate(0,.5,0),bm);q.renderOrder=10;bones.add(q);links.push([q,k,p])}}
const L1=B.shinR.position.length(),L2=B.bootR.position.length(),LEG=(L1+L2)/2.13,BR=.6*LEG+.06, time={value:0};
// what still moves on its own: flame, smoke, wind and water hair, driven by distance from the skull
const SW={fire:.085,shadow:.07,wind:.05,water:.03}[CH.id]||0, SK=V3(J.head.pos); SK.y+=1;
let IENV=null;const PARTS=[],ex={v:0,to:0}; window.PARTS=PARTS;
async function load(){const u=new Uint8Array(await new Response(new Blob([Uint8Array.from(atob(window.GLB),c=>c.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());window.GLB=null;const G=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(u.buffer,'');
  G.scene.updateMatrixWorld(true);const L=[];G.scene.traverse(o=>o.isSkinnedMesh&&L.push(o));for(const o of L){const g=o.geometry,m=o.material.clone(),k=new T.SkinnedMesh(g,m);k.name=o.name;k.frustumCulled=false;k.castShadow=true;k.receiveShadow=!/^(Eye|Iris|Pupil|Glint|Teeth|Lipline)/.test(o.name);
    // same bones, by name, in this page's skeleton
    const map=o.skeleton.bones.map(b=>names.indexOf(b.name)),a=g.attributes.skinIndex,q=new Uint8Array(a.count*4);for(let i=0;i<a.count;i++)for(let c=0;c<4;c++)q[i*4+c]=map[a.getComponent(i,c)];{const M4=new T.Matrix4().makeTranslation(...J[o.skeleton.bones[0].name].pos).multiply(o.skeleton.boneInverses[0]),P=g.attributes.position,F=new Float32Array(P.count*3),w=new T.Vector3();for(let i=0;i<P.count;i++)w.fromBufferAttribute(P,i).applyMatrix4(M4).toArray(F,i*3);g.setAttribute('position',new T.BufferAttribute(F,3))} // compressed files store squeezed positions
    g.setAttribute('skinIndex',new T.BufferAttribute(q,4));g.computeBoundingBox();const c=g.boundingBox.getCenter(new T.Vector3());
    const x=m.userData||{};if(m.map){m.map.anisotropy=8} if(SW&&/^Hair/.test(k.name))x.wave=1;
    const off={value:new T.Vector3()};k.userData={c,off};const uni=q=>{q.uniforms.uT=time;q.uniforms.uX=off},vert=a=>{a=a.replace('#include <common>','#include <common>\nuniform float uT;uniform vec3 uX;').replace('#include <project_vertex>','transformed+=uX;\n#include <project_vertex>');return x.wave?a.replace('#include <begin_vertex>','#include <begin_vertex>\n'+wave):a};
    if(CH.id==='ice'&&/^(Arm|Leg|Hand|Head|Neck|Ear_|Hair)/.test(k.name)){const f=/^(Head|Neck|Ear_)/.test(k.name),h=/^Hand/.test(k.name);m.envMap=IENV||(IENV=iceEnv(R));m.envMapIntensity=.42;m.roughness=.16;dress(m,{s:h?4.2:f?2.6:2.7,k:f?.26:h?.55:.85,glow:f?1:h?.35:.25,uniforms:uni,vertex:vert,key:x.wave||0})}
    else{m.onBeforeCompile=q=>{uni(q);q.vertexShader=vert(q.vertexShader)};m.customProgramCacheKey=()=>'p'+(x.wave||0)}
    root.add(k);k.bind(skel,new T.Matrix4());PARTS.push(k)}
  document.getElementById('load').remove();window.READY=true}
const wave=`{float r=length(position-vec3(${SK.x.toFixed(2)},${SK.y.toFixed(2)},${SK.z.toFixed(2)})),k=smoothstep(1.,1.9,r);vec3 q=position*2.4;transformed+=k*${SW.toFixed(3)}*vec3(sin(q.y*1.7-uT*5.+q.x*2.),.7*sin(uT*6.+q.x*3.+q.z*2.),sin(q.y*1.9-uT*4.+2.));}`;
// exploded view: every part slides away from the middle on its own
const EX=[[/^Hair/,0,2.3,-.3],[/^Brow/,.55,1.,1.6],[/^Eye/,.35,.55,1.3],[/^Iris/,.35,.55,1.6],[/^Pupil/,.35,.55,1.9],[/^Glint/,.35,.55,2.2],[/^Teeth_Up/,0,-.1,2.6],[/^Teeth_Low/,0,-.5,2.6],[/^(Mouth|Tongue)/,0,-.3,1.7],[/^Ear/,.8,.5,0],[/^Head/,0,.85,0],[/^Collar/,0,.45,.5],[/^Number_F/,0,0,1.6],[/^Number_B/,0,0,-1.6],[/^Shirt/,0,0,0],[/^Cuff/,.75,-.1,0],[/^Hem/,0,-.25,.2],[/^Arm/,1.35,-.15,0],[/^Hand/,1.75,-.75,.3],[/^Shorts/,0,-.55,0],[/^Stripe/,.6,-.6,.1],[/^Waist/,0,-.4,.4],[/^Leg/,.55,-1.1,0],[/^Boot_St/,1.25,-1.7,.4],[/^Boot_Stu/,.95,-2.,.4],[/^Boot_La/,.95,-1.25,.6],[/^Boot_So/,.95,-1.8,.4],[/^Boot/,.95,-1.55,.4]];
function explode(){ex.v+=(ex.to-ex.v)*.12;for(const k of PARTS){const e=EX.find(e=>e[0].test(k.name));if(!e)continue;const s=k.name.endsWith('_L')?1:k.name.endsWith('_R')?-1:0;k.userData.off.value.set(e[1]*s,e[2]+(ex.v>.01?1.2*ex.v/ex.v:0),e[3]).multiplyScalar(ex.v)}}
load().catch(e=>{console.error(e);document.getElementById('load').textContent='Could not load. Please update your browser.'});
// ball: white with painted panels
const ball=(()=>{const c=document.createElement('canvas');c.width=1024;c.height=512;const g=c.getContext('2d'),im=g.createImageData(1024,512),f=(1+Math.sqrt(5))/2,P=[];for(const a of[-1,1])for(const b of[-f,f])P.push([0,a,b],[a,b,0],[b,0,a]);const n=P.map(p=>{const l=Math.hypot(...p);return p.map(x=>x/l)}),a=new T.Color(CH.ball||0x1f4fb8);for(let y=0;y<512;y++)for(let x=0;x<1024;x++){const t=y/512*PI,u=x/1024*2*PI,d=[Math.cos(u)*s(t),Math.cos(t),s(u)*s(t)];let m=-1,m2=-1;for(const q of n){const e=q[0]*d[0]+q[1]*d[1]+q[2]*d[2];if(e>m){m2=m;m=e}else if(e>m2)m2=e}const i=(y*1024+x)*4,k=ss(.915,.925,m),l=m<.915?ss(.022,.008,m-m2):0;for(let z=0;z<3;z++)im.data[i+z]=255*Math.min(1,(1-k)*(.97-.35*l)+k*[a.r,a.g,a.b][z]);im.data[i+3]=255}g.putImageData(im,0,0);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;const q=new T.Mesh(new T.SphereGeometry(BR,48,32),new T.MeshStandardMaterial({map:t,roughness:.4}));q.castShadow=true;S.add(q);return q})();
const fade=window.fade=a=>{for(const k of PARTS){k.material.transparent=a<1;k.material.opacity=a;k.material.needsUpdate=true}};
// moves: the shared ones, plus a neutral stand exactly like the sheet
const MOVES={...M0,neutral:t=>{const b=.012*s(t*1.8);return{chest:[b,0,0],head:[-b,0,0]}},stand:t=>{const b=.02*s(t*1.8);return{chest:[.03+b,0,0],head:[-.03-b,.1*s(t*.6),0],armR:[.05,0,.18+b],armL:[.05,0,-.18-b],foreR:[-.38,0,.1],foreL:[-.38,0,-.1]}}};
MOVES.picture=t=>{const b=.015*s(t*2);return{hips:[-.04,.1,-.08],chest:[-.02+b,.2,.05],head:[.05-b,-.12+.06*s(t*.7),.02],armR:[.25+b,0,-.12],foreR:[-.75,0,.35],armL:[-.05-b,0,.2],foreL:[-.95,0,-.35],legR:[-1.12,-.12,-.1],shinR:[1.18,0,0],bootR:[-.08,0,0],legL:[.06,.12,.1],shinL:[.05,0,0],bootL:[-.05,0,-.06],ball:'R'}};
const E=new T.Euler(),q1=new T.Quaternion(),v=new T.Vector3(),SOLE=['R','L'].map(k=>{const a=V3(J['boot'+k].pos);return[k,[[0,-a.y,.62],[0,-a.y,-.3],[.2,-a.y,.3],[-.2,-a.y,.3]].map(V3)]});
// lift the foot until its sole rests exactly on the ball
{const o=MOVES.picture(0);let a=-1.12;for(let i=0;i<40;i++){for(const k of names)B[k].quaternion.setFromEuler(E.set(...(o[k]||[0,0,0])));B.legR.rotation.set(a,-.12,-.1);B.shinR.rotation.set(-a*1.05,0,0);root.position.set(0,0,0);root.updateMatrixWorld(true);const lo=Math.min(...SOLE[1][1].map(p=>v.copy(p).applyMatrix4(B.bootL.matrixWorld).y)),y=v.set(0,-J.bootR.pos[1],.22).applyMatrix4(B.bootR.matrixWorld).y-lo;if(y>=2*BR-.06||a<-1.9)break;a-=.025}const f=MOVES.picture;MOVES.picture=t=>({...f(t),legR:[a,-.12,-.1],shinR:[-a*1.05,0,0],bootR:[.12,0,0]})}
const OWN={ice:ICE}[CH.id];let HITP=null; // powers with their own full animation
let pose='picture',cur={y:0,x:0,z:0},shake=0; const LONG={kick:2.6,power:OWN?OWN.DUR+.2:3.1},ZOOM={kick:.72,power:.7,run:.95};
const HEAVY=CH.id==='stone'||CH.id==='iron';
function apply(t,snap){const own=OWN&&pose==='power',o=own?OWN.pose(t):MOVES[pose](t),f=snap?1:own?.75:.28;root.rotation.set(0,o.yaw||0,o.lean||0,'YXZ');for(const k of names){let e=o[k]||[0,0,0];if(HEAVY&&/^(arm)/.test(k)&&pose!=='neutral'){const g=k.endsWith('R')?-1:1;e=[e[0],e[1],e[2]+.12*g]}if(k.startsWith('fist')&&!o[k])e=[0,0,0];q1.setFromEuler(E.set(...e));B[k].quaternion.slerp(q1,f)}
  root.position.set((o.x||0)*(own?1:LEG),0,(o.z||0)*(own?1:LEG));root.updateMatrixWorld(true);let lo=9;for(const[k,p]of SOLE)for(const a of p)lo=Math.min(lo,v.copy(a).applyMatrix4(B['boot'+k].matrixWorld).y);const hop=own?o.hop:pose==='run'?.09*Math.abs(s(t*10)):pose==='power'?Math.max(0,(o.y||0))*LEG:0;cur.y+=(hop-lo-cur.y)*(snap||own?1:.5);root.position.y=cur.y+.02;root.updateMatrixWorld(true);
  let b=o.ball;ball.visible=!!b;if(b==='R'){v.set(0,-J.bootR.pos[1],.22).applyMatrix4(B.bootR.matrixWorld);ball.position.set(v.x,BR,v.z+.02);ball.rotation.set(.5,.4,0)}else if(b){ball.position.set(b[0]*LEG,Math.max(BR,b[1]*LEG+BR-.6*LEG),b[2]*LEG+(pose==='run'?.15:.1));ball.rotation.set(b[2]*LEG/BR,.4,-b[0]*LEG/BR)}power(pose==='power'?t:99,HITP);shake=pose!=='power'?0:OWN?(t>OWN.HIT&&t<OWN.HIT+.5?.22*Math.pow(1-(t-OWN.HIT)/.5,2):0):t>.62&&t<.95?(.95-t)*.25:0;
  if(bones.visible)for(const[m,k,p]of links){B[k].getWorldPosition(m.position);if(p){const a=B[p].getWorldPosition(new T.Vector3()),d=m.position.clone().sub(a),n=d.length()||.001;m.position.copy(a);m.scale.set(1,n,1);m.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),d.divideScalar(n))}}}
const power=OWN?OWN.make(S,R):make(CH.id,S);
// where the fist lands, measured once from the pose itself
if(OWN){pose='power';apply(OWN.HIT+OWN.FREEZE*.5,true);HITP=new T.Vector3(0,-.42,0).applyMatrix4(B.fistR.matrixWorld);window.HITY=HITP.y;HITP.y=0;pose='picture'}
const comp=new EffectComposer(R,new T.WebGLRenderTarget(4,4,{type:T.HalfFloatType,samples:4}));comp.addPass(new RenderPass(S,C));comp.addPass(new UnrealBloomPass(new T.Vector2(4,4),.07,.5,1.15));comp.addPass(new OutputPass());
const ck=new T.Clock();let t=0,t0=0;C.position.set(0,MID+.5,17);function mark(){document.querySelectorAll('[data-p]').forEach(b=>b.classList.toggle('on',b.dataset.p===pose))}
document.querySelectorAll('[data-p]').forEach(b=>b.onclick=()=>{pose=b.dataset.p;t0=t;mark();if(pose==='power'&&OWN)try{OWN.sound()}catch(e){}});const bb=document.getElementById('bones');if(bb)bb.onclick=()=>{bones.visible=!bones.visible;bb.classList.toggle('on',bones.visible);fade(bones.visible?.45:1)};pose='neutral';mark();
const pb=document.getElementById('parts');if(pb)pb.onclick=()=>{ex.to=ex.to?0:1;pb.classList.toggle('on',!!ex.to);if(ex.to){pose='neutral';t0=t;mark()}};window.explodeNow=v=>{ex.v=ex.to=v;explode()};
document.querySelectorAll('[data-v]').forEach(b=>b.onclick=()=>{const a=+b.dataset.v,d=C.position.distanceTo(O.target);if(a>8)C.position.set(0,MID+d*.98,.2*d);else C.position.set(s(a)*d,MID+.03*d,Math.cos(a)*d)});
function size(){const w=innerWidth,h=innerHeight,p=Math.min(devicePixelRatio,2);R.setPixelRatio(p);R.setSize(w,h);comp.setPixelRatio(p);comp.setSize(w,h);C.aspect=w/h;C.fov=2*Math.atan(.26*Math.max(1,.62/C.aspect))*180/PI;C.updateProjectionMatrix()}addEventListener('resize',size);size();
window.view=(p,a,tt=0,y=MID+.4,d=16,ty=MID)=>{pose=p;apply(tt,true);C.position.set(s(a)*d,y,Math.cos(a)*d);C.lookAt(0,ty,0);time.value=tt;comp.render()};window.bonesOn=()=>bb.onclick();
if(window.SHOT)Object.assign(window,{BONE:B,THREE3:T,poseOnly:(p,t)=>{pose=p;apply(t,true)}});
if(!window.SHOT)R.setAnimationLoop(()=>{t+=Math.min(ck.getDelta(),.05);if(LONG[pose]&&t-t0>LONG[pose]){pose='neutral';t0=t;mark()}C.zoom+=((ex.to?.62:ZOOM[pose]||1)-C.zoom)*.08;C.updateProjectionMatrix();apply(t-t0);time.value=t;explode();O.update();if(shake)C.position.x+=shake*s(t*70);comp.render()});
