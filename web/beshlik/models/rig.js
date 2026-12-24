// Shared by every Stone page: skeleton, cloth weights, file unpacking and the moves.
import * as T from 'three';
let J,names; const id=k=>names.indexOf(k);
// choose the character's skeleton before anything else
let UPY=0,UNW=y=>y;
export function setBones(j,up=0,unwarp){J=j;UPY=up;if(unwarp)UNW=unwarp;for(const k of'RL'){J['sho'+k]={parent:'chest',pos:J['arm'+k].pos};J['open'+k]={parent:'fore'+k,pos:J['fist'+k].pos}} names=Object.keys(J)}
export const LEG=.24, ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};
export function makeRig(leg=LEG){const B={},root=new T.Group();
  for(const k of names){const {parent:p,pos}=J[k],q=p?J[p].pos:[0,0,0],g=B[k]=new T.Bone(); g.position.set(pos[0]-q[0],pos[1]-q[1],pos[2]-q[2]); (p?B[p]:root).add(g)}
  root.updateMatrixWorld(true); const skel=new T.Skeleton(names.map(k=>B[k]));
  for(const k of'RL'){B['shin'+k].scale.y=1+leg;B['boot'+k].scale.y=1/(1+leg)}      // longer shins
  return {B,root,skel}}
function weigh(g,b){const cl=g.attributes.color;const p=g.attributes.position,n=p.count,I=new Uint8Array(n*4),W=new Float32Array(n*4);
  for(let i=0;i<n;i++){const x=p.getX(i),y=b==='pants'?UNW(p.getY(i))+.25*Math.min(1,Math.max(0,(UNW(p.getY(i))-1.22)/.68)):p.getY(i),s=x<0?'R':'L',ax=Math.abs(x); let a,w=0,c;
    if(b==='shirt'){const q=Math.sqrt(cl.getW(i)); if(q<.004){c='chest';a='hips';w=ss(2.75+UPY,2.3+UPY,y)*.35}else if(q<.5){c='chest';a='sho'+s;w=q*2}else{c='sho'+s;a='arm'+s;w=q*2-1}}
    else if(b==='pants'){c='hips';a='leg'+s;const lo=ss(1.74,1.56,y);w=ss(2.3,1.85,y)*(lo+(1-lo)*ss(.0,.3,ax))}      // below the crotch each leg of the shorts belongs to its own thigh
    else if(b==='shorts'){c='hips';a='leg'+s;w=ss(2.3,1.8,y)*ss(.0,.22,ax)} else {c=b;a=b}
    I.set([id(c),id(a),0,0],i*4);W.set([1-w,w,0,0],i*4)}
  g.setAttribute('skinIndex',new T.BufferAttribute(I,4));g.setAttribute('skinWeight',new T.BufferAttribute(W,4));return g}
export async function gunzip(b64){const z=Uint8Array.from(atob(b64),c=>c.charCodeAt(0));return new Uint8Array(await new Response(new Blob([z]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer())}
export function unpack(u,skip,thin){const dv=new DataView(u.buffer,u.byteOffset),hl=dv.getUint32(0,true),H=JSON.parse(new TextDecoder().decode(u.subarray(4,4+hl))),M={};let o=4+hl; const take=n=>u.subarray(o,o+=n);
  for(const h of H){const n=h.v,p=new Float32Array(n*3),no=new Int8Array(n*3),c=new Uint16Array(n*4),ix=new Uint32Array(h.i);
    for(let k=0;k<3;k++){const a=take(n),b=take(n);let x=0;for(let i=0;i<n;i++){x=(x+(a[i]|b[i]<<8))&65535;p[i*3+k]=h.lo[k]+x/65535*h.s}}
    for(let k=0;k<3;k++){const a=take(n);let x=0;for(let i=0;i<n;i++){x=(x+a[i])&255;no[i*3+k]=x<<24>>24}}
    for(let k=0;k<4;k++){const a=take(n);let x=0;for(let i=0;i<n;i++){x=(x+a[i])&255;c[i*4+k]=x*x/65025*65535}}
    const a=take(h.i),b=take(h.i),d=take(h.i);let mx=-1;for(let i=0;i<h.i;i++){const x=mx+1-(a[i]|b[i]<<8|d[i]<<16);ix[i]=x;if(x>mx)mx=x}
    const tn=thin&&thin(h.b);if(tn)for(let i=0;i<n;i++)for(const k of[0,2])p[i*3+k]=J[h.b].pos[k]+(p[i*3+k]-J[h.b].pos[k])*tn;if(thin&&h.b==='chest')for(let i=0;i<n;i++)if(Math.abs(p[i*3])<.42&&p[i*3+1]>4.02){const y=p[i*3+1];p[i*3+1]=4.02+(y-4.02)*.45;p[i*3+2]-=.3*Math.min(1,(y-4.02)*2.5)}const off=skip&&skip(h.b);const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('normal',new T.BufferAttribute(no,3,true));g.setAttribute('color',new T.BufferAttribute(c,4,true));g.setIndex(new T.BufferAttribute(ix,1));if(off)(off[h.m]??=[]).push(g);else (M[h.m]??=[]).push(weigh(g,h.b))}
  return M}
const s=Math.sin,PI=Math.PI; export const POSES={
 stand:t=>({chest:[.03+.02*s(t*1.8),0,0],head:[-.02,.15*s(t*.6),0],armR:[.16+.03*s(t*1.8),0,-.08],armL:[.16+.03*s(t*1.8),0,.08],foreR:[-.3,0,.08],foreL:[-.3,0,-.08],legR:[-.08,-.16,-.05],legL:[-.08,.16,.05],shinR:[.12,0,0],shinL:[.12,0,0],bootR:[-.07,0,.05],bootL:[-.07,0,-.05]}),
 picture:()=>({hips:[.02,.1,0],chest:[.1,.06,-.06],head:[.1,-.16,.03],armR:[-.24,0,.05],foreR:[-.2,0,.12],fistR:[-.1,.1,0],armL:[.1,0,.02],foreL:[-.16,0,-.06],legR:[-.12,-.12,-.13],shinR:[.1,0,.03],bootR:[-.02,0,.1],legL:[-.02,.35,.13],shinL:[.02,0,-.03],bootL:[-.02,0,-.1]}),
 run:t=>{const a=t*8.5,o={y:.09*Math.abs(s(a)),hips:[.16,.14*s(a),0],chest:[.14,-.3*s(a),0],head:[-.2,.16*s(a),0]};for(const [S,q] of[['R',0],['L',PI]]){const w=s(a+q),k=Math.max(0,s(a+q+1.35));Object.assign(o,{['leg'+S]:[-.8*w-.1,0,0],['shin'+S]:[.15+1.15*Math.max(0,s(a+q-1.5+PI*2)*-1*0+k*(w<.4?1:.6)),0,0],['boot'+S]:[-.15+.35*Math.max(0,-w),0,0],['arm'+S]:[.75*w,0,S==='R'?-.12:.12],['fore'+S]:[-.75-.25*w,0,0]})}return o},
 block:t=>{const u=t<.22?ss(0,.22,t):1-ss(1.1,1.6,t),k=t>.22&&t<1.1?.05*s(t*38)*(1.1-t):0;return {y:-.14*u,hips:[.1*u,0,0],chest:[.12*u,k,0],head:[.05*u,0,0],armR:[-1.0*u,k,.12*u],armL:[-1.0*u,k,-.12*u],foreR:[-.35*u,0,.3*u],foreL:[-.35*u,0,-.3*u],legR:[-.3*u,0,-.16*u],legL:[-.3*u,0,.16*u],shinR:[.42*u,0,0],shinL:[.42*u,0,0],bootR:[-.14*u,0,.1*u],bootL:[-.14*u,0,-.1*u]}},
 dive:t=>{const u=Math.min(1,(t%2.6)/.55),e=u*u*(3-2*u),b=Math.min(1,Math.max(0,(t%2.6-1.7)/.7)),k=e*(1-b*b*(3-2*b));return {open:k,x:-2.3*k,y:1.35*s(Math.min(1,k)*PI*.62),roll:-1.05*k,chest:[0,0,-.12*k],head:[0,0,.45*k],armL:[-.25*k,0,2.15*k],foreL:[-.15*k,0,.3*k],armR:[-.35*k,0,-2.0*k],foreR:[-.3*k,0,-.3*k],legR:[-.25*k,0,-.42*k],shinR:[.75*k,0,0],legL:[-.75*k,0,.05*k],shinL:[1.15*k,0,0]}}};
// blend the bones towards a move; body offset and roll stay in cur (x, y, roll) for the caller
export function movePose(B,cur,pose,t,f){const o=typeof pose==='string'?POSES[pose](t):pose;
  for(const k in B){const r=o[k]||[0,0,0],c=cur[k]??=[0,0,0];r.forEach((v,i)=>c[i]+=(v-c[i])*f);B[k].rotation.set(...c)}
  for(const k of['x','y','roll','open'])cur[k]=(cur[k]||0)+((o[k]||0)-(cur[k]||0))*f;
  const w=ss(.25,.75,cur.open);
  for(const k of'RL'){B['sho'+k].quaternion.identity().slerp(B['arm'+k].quaternion,.42);B['open'+k].quaternion.copy(B['fist'+k].quaternion);B['open'+k].scale.setScalar(Math.max(.001,w));B['fist'+k].scale.setScalar(Math.max(.001,1-w))}}
