// studio.js: the stage of one hero on his page: his colour, slow rays, drifting specks and a round floor. The stadium is not drawn meanwhile, so this page is lighter than the pitch.
import {T,Z,S,tick} from '../models/arena/stage.js';
const c=()=>({value:new T.Color()}),U={a:c(),m:c(),d:c(),tick,o:{value:new T.Vector2(.3,.55)},asp:{value:1}};
const back=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:U,vertexShader:'varying vec2 q;void main(){q=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:`varying vec2 q;uniform vec3 a,m,d;uniform vec2 o;uniform float tick,asp;
float h(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5);}
void main(){vec2 v=(q-o)*(asp>1.?vec2(asp,1.):vec2(1.,1./asp));float r=length(v)/(asp>1.?1.:1.25);vec3 c=mix(a,m,smoothstep(0.,.52,r));c=mix(c,d,smoothstep(.35,1.05,r));
 float g=atan(v.y,v.x)+tick*.05;c+=a*.13*smoothstep(-.12,.12,sin(g*18.))*smoothstep(1.,.12,r);
 for(int i=0;i<2;i++){float s=float(i)*3.+7.;vec2 p=vec2(v.x*s,v.y*s-tick*(.35+.2*float(i)));vec2 f=floor(p);float n=h(f);vec2 w=fract(p)-vec2(.3+.4*h(f+3.1),.3+.4*h(f+7.7));c+=a*step(.72,n)*smoothstep(.10*n,.0,length(w))*(.35+.35*sin(tick*2.+n*40.))*smoothstep(1.1,.2,r);}
 gl_FragColor=vec4(c,1.);}`}));back.frustumCulled=false;back.renderOrder=-20;
const top=new T.MeshBasicMaterial({color:0xffffff}),side=new T.MeshBasicMaterial({color:0x222222});top.onBeforeCompile=s=>{Object.assign(s.uniforms,{ta:U.a,tm:U.m});s.vertexShader='varying vec2 e;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\ne=position.xz;');s.fragmentShader='varying vec2 e;uniform vec3 ta,tm;\n'+s.fragmentShader.replace('#include <color_fragment>','float r=length(e)/.92;diffuseColor.rgb=mix(mix(ta,tm,.35),tm*.8,smoothstep(.1,.95,r))*(1.-.45*smoothstep(.55,.05,r))+ta*.9*smoothstep(.90,.93,r)*smoothstep(1.,.97,r);')};
const disc=new T.Mesh(new T.CylinderGeometry(.92,.86,.12,56),[side,top,side]);disc.rotation.x=Math.PI/2;disc.position.z=-.055;const box=new T.Group();box.add(disc);box.visible=back.visible=false;
let hid=null;
export function open(k,col,x,keep){box.position.set(x,0,0);['a','m','d'].forEach((n,i)=>U[n].value.set(col[i]).convertLinearToSRGB());side.color.set(col[2]);if(hid)return;if(!box.parent){Z.add(box);S.add(back)}
  hid=[];for(const o of[...S.children,...Z.children])if(o!==Z&&o!==box&&o!==back&&!o.isLight&&o.visible&&!keep.has(o)&&!(o.isPoints&&o.renderOrder===6)){hid.push(o);o.visible=false}box.visible=back.visible=true}
export function close(){if(!hid)return;for(const o of hid)o.visible=true;hid=null;box.visible=back.visible=false}
export const aim=(x,y,asp)=>{U.o.value.set(x,y);U.asp.value=asp};
