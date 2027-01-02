// dark.js: SURVIVAL in the Cyber Arena. The floor is the clock: it goes dark piece by piece, the seconds lie on it as a hologram, a goal lights it up again (user, 2027-01-02: every mode its own feeling; this one is PANIC)
import * as T from 'three';
export const G_={life:{value:new T.Vector2(2,0)}}; // x: how much of the floor is alive (1 = all, 2 = not used), y: flash of a goal
export const GRASS=`if(life.x<1.5){float od=r1*.50+.50*smoothstep(0.,20.,length(cell*vec2(1.,1.35))),al=smoothstep(-.02,.02,life.x-od),dy=al*smoothstep(.13,.0,life.x-od);
g=mix(vec3(.0025,.003,.009)+vec3(.55,.02,.06)*he*.10,g*(1.+.5*life.y),al);g=mix(g,vec3(.95,.06,.10)*(.30+.9*he),dy*(.35+.35*sin(tick*(11.+9.*r1)+r1*40.))*.8);g+=vec3(.25,.95,1.)*life.y*(.35+.8*he)*al;}`;
const cv=document.createElement('canvas');cv.width=512;cv.height=256;const X=cv.getContext('2d'),tx=new T.CanvasTexture(cv);tx.colorSpace=T.SRGBColorSpace;
const M=new T.MeshBasicMaterial({map:tx,transparent:true,blending:T.AdditiveBlending,depthWrite:false}),N=new T.Mesh(new T.PlaneGeometry(13,6.5),M);N.rotation.z=-Math.PI/2*0;N.renderOrder=3;N.name='darknumber';N.visible=false;
let last=-1,life=1,fl=0,Z=null;const draw=n=>{if(n===last)return;last=n;X.clearRect(0,0,512,256);X.font='italic 900 230px R,sans-serif';X.textAlign='center';X.textBaseline='middle';X.lineWidth=5;const c=n<=10?'#ff2a48':n<=18?'#ffb020':'#30dcff';X.strokeStyle=c;X.fillStyle=c;X.globalAlpha=.34;X.fillText(n,256,138);X.globalAlpha=1;X.strokeText(n,256,138);tx.needsUpdate=true};
export const MAX=45,START=35;
export function goal(){fl=1}
// every picture of the match. yaw: the number stands upright for the camera
export function step(dt,m,Z_,rot){if(!Z){Z=Z_;Z.add(N)}const k=Math.max(0,Math.min(1,m.clock/32)),want=m.phase==='end'||m.clock<=0?-.1:.10+.95*k;life+=(want-life)*(1-Math.exp(-dt*(want>life?2.2:5)));fl=Math.max(0,fl-dt*.8);G_.life.value.set(life,fl);const c=Math.ceil(Math.max(0,m.clock));draw(c);N.visible=c>0;N.position.set(0,0,.03);N.rotation.z=rot;const f=m.clock%1;M.opacity=c<=10?.45+.55*f*f:.55;N.scale.setScalar(c<=10?1+.16*f*f:1)}
export function off(){life=1;fl=0;G_.life.value.set(2,0);N.visible=false}
