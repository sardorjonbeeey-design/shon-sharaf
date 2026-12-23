// Skeleton + body-size viewer: poses prove the joints before any detail goes on.
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import SJ from './stone_bones.json';
import {MOVES} from './athlete_moves.js';
const J=window.BONES||SJ;
const R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:!!window.SHOT}); document.body.prepend(R.domElement); R.shadowMap.enabled=true; R.shadowMap.type=T.PCFSoftShadowMap; R.toneMapping=T.AgXToneMapping;
const S=new T.Scene(); S.background=new T.Color(0x0b1a45); S.environment=new T.PMREMGenerator(R).fromScene(new RoomEnvironment(),.04).texture; S.environmentIntensity=.45;
const C=new T.PerspectiveCamera(30,1,.1,80),O=new OrbitControls(C,R.domElement); O.enablePan=false; O.minDistance=7; O.maxDistance=22; O.maxPolarAngle=1.6; O.target.set(0,window.BONES?3.1:2.55,0); O.enableDamping=true;
const L=new T.DirectionalLight(0xfff1dd,3.2); L.position.set(-4,8,6); L.castShadow=true; L.shadow.mapSize.set(2048,2048); Object.assign(L.shadow.camera,{left:-5,right:5,top:7,bottom:-3}); L.shadow.normalBias=.03; S.add(L); const L2=new T.DirectionalLight(0x5c8dff,2.2); L2.position.set(4,4,-6); S.add(L2);
const fl=new T.Mesh(new T.CircleGeometry(4.5,64),new T.MeshStandardMaterial({color:0x14286a,roughness:.9})); fl.rotation.x=-Math.PI/2; fl.receiveShadow=true; S.add(fl);
const rg=new T.Mesh(new T.RingGeometry(2.5,2.6,96),new T.MeshBasicMaterial({color:0xffc94d})); rg.rotation.x=-Math.PI/2; rg.position.y=.01; S.add(rg);
// bones
const B={},root=new T.Group(); S.add(root); const bone=new T.MeshBasicMaterial({color:0xffd23f,depthTest:false,transparent:true}),dot=new T.MeshBasicMaterial({color:0xff5a5a,depthTest:false,transparent:true}),sk=[];
for(const [k,{parent:p,pos}] of Object.entries(J)){const g=B[k]=new T.Group(),o=p?J[p].pos:[0,0,0]; g.position.set(pos[0]-o[0],pos[1]-o[1],pos[2]-o[2]); g.userData.p=g.position.clone(); (p?B[p]:root).add(g);
  const s=new T.Mesh(new T.SphereGeometry(.09,16,12),dot); s.renderOrder=11; g.add(s); sk.push(s); if(p){const a=g.position,l=a.length(),m=new T.Mesh(new T.CylinderGeometry(.025,.07,l,10),bone); m.position.copy(a).multiplyScalar(.5); m.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),a.clone().normalize()); m.renderOrder=10; B[p].add(m); sk.push(m)}}
for(const [k,v] of [['head',[0,.9,0]],['fistR',[-.1,-1.05,.05]],['fistL',[.1,-1.05,.05]],['bootR',[-.03,-.25,.9]],['bootL',[.03,-.25,.9]]]){const a=new T.Vector3(...v),m=new T.Mesh(new T.CylinderGeometry(.02,.06,a.length(),10),bone); m.position.copy(a).multiplyScalar(.5); m.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),a.clone().normalize()); m.renderOrder=10; B[k].add(m); sk.push(m)}
const skin=[]; const bytes=Uint8Array.from(atob(window.GLB),c=>c.charCodeAt(0));
new GLTFLoader().parse(bytes.buffer,'',g=>{const l=[];g.scene.traverse(o=>o.isMesh&&l.push(o));for(const o of l){const n=(o.name.includes('__')?o.name:o.parent.name).split('__')[0];o.position.set(0,0,0);o.castShadow=o.receiveShadow=true;B[n].add(o);skin.push(o)}look(mode);document.getElementById('load').remove();window.READY=true});
let mode='both'; function look(m){mode=m; sk.forEach(o=>o.visible=m!=='body'); skin.forEach(o=>{o.visible=true;o.material.transparent=m!=='body';o.material.opacity=m==='body'?1:m==='bones'?.16:.62;o.material.depthWrite=m!=='bones';o.castShadow=m!=='bones'})}
// poses: joint -> [x,y,z] rotation in radians; t = seconds
const s=Math.sin,PI=Math.PI, POSES={
 stand:t=>({chest:[.02*s(t*1.8),0,0],head:[0,.15*s(t*.6),0],armR:[.03*s(t*1.8),0,-.05],armL:[.03*s(t*1.8),0,.05]}),
 picture:()=>({hips:[.06,-.1,0],chest:[.12,-.16,-.06],head:[.08,.2,.04],armR:[-.28,0,-.08],foreR:[-.22,0,.12],fistR:[-.1,.15,0],armL:[.14,0,.05],foreL:[-.2,0,0],legR:[-.16,-.1,-.1],shinR:[.16,0,.06],legL:[.04,.55,.12],shinL:[.02,0,-.1]}),
 run:t=>{const a=t*8.5,o={y:.09*Math.abs(s(a)),hips:[.16,.14*s(a),0],chest:[.14,-.3*s(a),0],head:[-.2,.16*s(a),0]};for(const [S,q] of[['R',0],['L',PI]]){const w=s(a+q),k=Math.max(0,s(a+q+1.35));Object.assign(o,{['leg'+S]:[-.8*w-.1,0,0],['shin'+S]:[.15+1.15*Math.max(0,s(a+q-1.5+PI*2)*-1*0+k*(w<.4?1:.6)),0,0],['boot'+S]:[-.15+.35*Math.max(0,-w),0,0],['arm'+S]:[.75*w,0,S==='R'?-.12:.12],['fore'+S]:[-.75-.25*w,0,0]})}return o},
 dive:t=>{const u=Math.min(1,(t%2.6)/.55),e=u*u*(3-2*u),b=Math.min(1,Math.max(0,(t%2.6-1.7)/.7)),k=e*(1-b*b*(3-2*b));return {x:-1.75*k,y:1.35*s(Math.min(1,k)*PI*.62),roll:-1.05*k,chest:[0,0,-.12*k],head:[0,0,.45*k],armL:[-.3*k,0,2.3*k],foreL:[-.15*k,0,.15*k],armR:[-.7*k,0,-1.1*k-.9*k],foreR:[-.4*k,0,-.2*k],legR:[-.25*k,0,-.42*k],shinR:[.75*k,0,0],legL:[-.75*k,0,.05*k],shinL:[1.15*k,0,0]}}};
if(window.BONES){delete POSES.dive;POSES.picture=MOVES.picture;POSES.run=MOVES.run;POSES.kick=t=>MOVES.kick(t%2.6);B.head.scale.setScalar(1.2);C.zoom=.86}
let pose='stand',cur={};
function apply(t,snap){const o=POSES[pose](t),f=snap?1:.25;for(const k in B){const r=o[k]||[0,0,0],c=cur[k]??=[0,0,0];r.forEach((v,i)=>c[i]+=(v-c[i])*f);B[k].rotation.set(...c)} for(const k of['x','y','roll'])cur[k]=(cur[k]||0)+((o[k]||0)-(cur[k]||0))*f; root.position.set(cur.x,cur.y+(window.BONES?.0:0),0);root.rotation.z=cur.roll}
document.querySelectorAll('[data-p]').forEach(b=>b.onclick=()=>{pose=b.dataset.p;t0=t;mark()}); document.querySelectorAll('[data-m]').forEach(b=>b.onclick=()=>{look(b.dataset.m);mark()});
function mark(){document.querySelectorAll('button').forEach(b=>b.classList.toggle('on',b.dataset.p===pose||b.dataset.m===mode))} mark();
function size(){const w=innerWidth,h=innerHeight;R.setPixelRatio(Math.min(devicePixelRatio,2));R.setSize(w,h);C.aspect=w/h;C.fov=2*Math.atan(.275*Math.max(1,.95/C.aspect))*180/PI;C.updateProjectionMatrix()} addEventListener('resize',size);size();
C.position.set(-3.6,2.6,11); let t=0,t0=0; const ck=new T.Clock();
window.view=(p,m,a,tt=0,y=2.4,d=11.5)=>{pose=p;look(m);apply(tt,true);C.position.set(s(a)*d,y,Math.cos(a)*d);C.lookAt(O.target);R.render(S,C)};
if(!window.SHOT)R.setAnimationLoop(()=>{t+=Math.min(ck.getDelta(),.05);apply(t-t0);O.update();R.render(S,C)});
