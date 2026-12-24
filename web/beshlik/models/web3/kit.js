// Shared pieces of the five new powers: mirrored poses, arms that reach for a point, debris, wind ribbons, shock rings, evening light.
import * as T from 'three';
import {PI,cl,ss,rnd} from '../fx.js';
export const V=(x,y,z)=>new T.Vector3(x,y,z),mix=(a,b,k)=>a+(b-a)*k,s=Math.sin,c=Math.cos;
// {arm:[x,y,z]} -> armR as written, armL mirrored
export const sym=o=>{const r={};for(const k in o){if(/[RL]$/.test(k)||['hips','chest','head'].includes(k))r[k]=o[k];else{const[x,y,z]=o[k];r[k+'R']=[x,y,z];r[k+'L']=[x,-y,-z]}}return r};
export const REST=sym({arm:[.05,0,.0],fore:[-.35,0,.08]});
// turn a straight arm so that it points from the shoulder to a direction (hero space)
const q=new T.Quaternion(),e=new T.Euler();export function reach(J,side,dir){const a=V(...J['arm'+side].pos),f=V(...J['fist'+side].pos).sub(a).normalize();e.setFromQuaternion(q.setFromUnitVectors(f,dir.clone().normalize()),'XYZ');return[e.x,e.y,e.z]}
export const lerp3=(a,b,k)=>a.map((x,i)=>x+(b[i]-x)*k);
// many small solid things in one draw call
export function bits(G,geo,mat,N,cast=true){const m=new T.InstancedMesh(geo,mat,N),o=new T.Object3D();m.frustumCulled=false;m.castShadow=cast;m.receiveShadow=cast;G.add(m);let n=0;return{m,o,begin(){n=0},put(x,y,z,a,b=a,d=a,rx=0,ry=0,rz=0){if(n>=N)return;o.position.set(x,y,z);o.rotation.set(rx,ry,rz);o.scale.set(a+1e-5,b+1e-5,d+1e-5);o.updateMatrix();m.setMatrixAt(n++,o.matrix)},end(){m.count=n;m.visible=n>0;m.instanceMatrix.needsUpdate=true}}}
export function rock(seed=1,d=2,k=.22){const g=new T.IcosahedronGeometry(1,d),p=g.attributes.position,v=V(0,0,0);const F=[];for(let i=0;i<11;i++){const a=2*PI*rnd(i,seed),z=2*rnd(i,seed+1)-1,r=Math.sqrt(1-z*z);F.push([V(c(a)*r,z,s(a)*r),.72+k*rnd(i,seed+2)])}for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i).normalize();let l=1;for(const[n,h]of F){const t=v.dot(n);if(t>.05)l=Math.min(l,h/t)}v.multiplyScalar(l);p.setXYZ(i,v.x,v.y,v.z)}g.computeVertexNormals();return g}
// dust and sparks thrown from one point: age a, i-th grain -> position
export const thrown=(i,sd,a,k,up,gr=9)=>{const an=2*PI*rnd(i,sd),r=(.4+rnd(i,sd+1))*k*a;return[c(an)*r,Math.max(.03,(.3+rnd(i,sd+2))*up*a-gr*a*a*.5),s(an)*r]};
// ribbons of air: a tube along a curve with light running through it
export function ribbon(G,col,w=.05,N=90){const u={uK:{value:0},uA:{value:0},uC:{value:new T.Color(...col)},uL:{value:.35}},g=new T.BufferGeometry(),P=new Float32Array(N*6),U=new Float32Array(N*4),I=[];for(let i=0;i<N;i++){U.set([i/(N-1),-1,i/(N-1),1],i*4);if(i<N-1)I.push(i*2,i*2+1,i*2+2,i*2+2,i*2+1,i*2+3)}const ap=new T.BufferAttribute(P,3).setUsage(T.DynamicDrawUsage);g.setAttribute('position',ap);g.setAttribute('uv',new T.BufferAttribute(U,2));g.setIndex(I);
 const m=new T.Mesh(g,new T.ShaderMaterial({uniforms:u,transparent:true,depthWrite:false,side:2,vertexShader:'varying vec2 vU;void main(){vU=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`uniform float uK,uA,uL;uniform vec3 uC;varying vec2 vU;void main(){float d=uK-vU.x,b=smoothstep(uL,0.,d)*step(0.,d),e=1.-vU.y*vU.y;float a=b*e*uA*smoothstep(0.,.05,vU.x)*smoothstep(1.,.95,vU.x);if(a<.01)discard;gl_FragColor=vec4(mix(uC,vec3(1.),.55*e*b),a);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`}));m.frustumCulled=false;m.renderOrder=4;G.add(m);const a=V(0,0,0),b=V(0,0,0),d=V(0,0,0);
 // f(u) -> [x,y,z]; head k runs 0..1+len
 return(f,k,alpha,C,len=.35)=>{u.uK.value=k;u.uA.value=alpha;u.uL.value=len;m.visible=alpha>.01;if(!m.visible)return;for(let i=0;i<N;i++){const t=i/(N-1);a.set(...f(t));b.set(...f(Math.min(1,t+.01))).sub(a);if(b.lengthSq()<1e-9)b.set(0,1,0);d.subVectors(C.position,a).cross(b).normalize().multiplyScalar(w*(.25+.75*s(PI*t)));P.set([a.x-d.x,a.y-d.y,a.z-d.z,a.x+d.x,a.y+d.y,a.z+d.z],i*6)}ap.needsUpdate=true}}
// flat rings that run over the pitch
export function shock(G,col,y=.03){const m=new T.Mesh(new T.RingGeometry(.945,1,96).rotateX(-PI/2),new T.MeshBasicMaterial({color:new T.Color(...col),transparent:true,depthWrite:false,side:2}));m.position.y=y;m.renderOrder=2;m.frustumCulled=false;G.add(m);return(x,z,r,a)=>{m.visible=a>.01&&r>.01;m.position.x=x;m.position.z=z;m.scale.set(r,1,r);m.material.opacity=a}}
export function dusk(S,hex){const bg=S.background.clone(),to=new T.Color(hex);let was=false;return k=>{if(k<=0&&!was)return;was=k>0;S.background.copy(bg).lerp(to,k);S.fog.color.copy(S.background)}}
export const orbit=(t,D,o={})=>({k:ss(0,.35,t)*(1-ss(D-.5,D,t)),az:o.az||0,y:o.y||4.6,d:o.d||19,tx:o.tx||0,ty:o.ty||3,tz:0});
