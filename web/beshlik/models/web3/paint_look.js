// The four drawings on the body, exactly like the Blender version: the drawing that fits the viewer and the surface best wins.
import * as T from 'three';
const EA={tree:36,stone:28,sand:24,iron:24,shadow:24,wind:20,water:20};
export async function textures(H,bytes,R){const O={};for(const k in H.tex){const t=H.tex[k],mk=async([o,l])=>{const b=await createImageBitmap(new Blob([bytes.slice(o,o+l)],{type:'image/webp'}),{colorSpaceConversion:'none'});const x=new T.Texture(b);x.flipY=false;x.colorSpace=T.SRGBColorSpace;x.anisotropy=8;x.generateMipmaps=true;x.minFilter=T.LinearMipmapLinearFilter;x.needsUpdate=true;return x};O[k]={...t,a:await mk(t.file),b:t.file2?await mk(t.file2):null}}return O}
const VERT_H='\nuniform float uT,uF;uniform vec3 uX,uS;attribute vec3 rest;attribute vec4 wnf;varying vec3 vR,vW3,vV3;varying float vFF;',
 VERT_B=`{mat4 k_=skinWeight.x*getBoneMatrix(skinIndex.x)+skinWeight.y*getBoneMatrix(skinIndex.y)+skinWeight.z*getBoneMatrix(skinIndex.z)+skinWeight.w*getBoneMatrix(skinIndex.w);mat3 m_=mat3(modelMatrix)*mat3(k_);vec3 w_=(modelMatrix*vec4(transformed,1.)).xyz;vV3=(cameraPosition-w_)*m_;vR=rest;vW3=wnf.xyz;vFF=wnf.w;}`;
export function painted(m,id,g,x,uni,vert){const e1=(['head','tail','arm'].includes(g)?EA[id]:0)||16,f=v=>v.toFixed(4),hw=x.hw,h=x.p1-x.p0,two=!!x.b;
 m.onBeforeCompile=q=>{uni(q);q.uniforms.tA={value:x.a};q.uniforms.tB={value:x.b};q.vertexShader=vert(q.vertexShader.replace('#include <common>','#include <common>'+VERT_H).replace('#include <project_vertex>','transformed+=uX;'+VERT_B+'\n#include <project_vertex>'));
  q.fragmentShader=q.fragmentShader.replace('#include <common>',`#include <common>
uniform sampler2D tA,tB;varying vec3 vR,vW3,vV3;varying float vFF;
vec2 uvk(float c,float p,vec2 t){return (vec2(clamp((c+${f(hw)})/${f(2*hw)},.004,.996),clamp((p-${f(x.p0)})/${f(h)},.004,.996))+t)*.5;}
vec3 four(){vec3 V=normalize(vV3),r=vR*100.;V=vec3(V.x,-V.z,V.y);vec3 n=normalize(vec3(vW3.x,-vW3.z,vW3.y)+1e-5);float bx=r.x,by=-r.z,p=812.5-r.y,sd=1.-smoothstep(.94,.985,abs(V.x));vec2 a0=uvk(bx,p,vec2(0.)),a1=uvk(by,p,vec2(1.,0.)),a2=uvk(-bx,p,vec2(0.,1.)),a3=uvk(-by,p,vec2(1.));
 vec3 c0=texture2D(tA,a0).rgb,c1=texture2D(tA,a1).rgb,c2=texture2D(tA,a2).rgb,c3=texture2D(tA,a3).rgb;
 ${two&&g==='head'?'c1=mix(texture2D(tB,a1).rgb,c1,sd);c3=mix(texture2D(tB,a3).rgb,c3,sd);':''}
 ${two&&g==='shorts'?'float tn=1.-smoothstep(.93,.985,abs(V.y));c0=mix(c0,texture2D(tB,a0).rgb,tn);c2=mix(c2,texture2D(tB,a2).rgb,tn);if(bx<0.)c1=texture2D(tB,a1).rgb;if(bx>0.)c3=texture2D(tB,a3).rgb;':''}
 vec4 a=max(vec4(-V.y,V.x,V.y,-V.x),0.)+.04,b=max(vec4(-n.y,n.x,n.y,-n.x),0.)+.10,l=${f(e1)}*log(a)+12.*log(b);l+=vec4(0.,vec3(log(max(1.-vFF*(1.-sd*0.)*sd,1e-4))));l-=max(max(l.x,l.y),max(l.z,l.w));vec4 w=exp(l);vec3 c=(c0*w.x+c1*w.y+c2*w.z+c3*w.w)/dot(w,vec4(1.));return pow(max(c,vec3(0.)),vec3(1.05))*.88;}`)
  .replace('#include <color_fragment>','vec3 P4=four();diffuseColor.rgb=P4*diffuseColor.rgb;').replace('#include <emissivemap_fragment>','totalEmissiveRadiance=P4*emissive;')};
 m.customProgramCacheKey=()=>'four'+id+g+(vert.key||0)}
export function plain(m,uni,vert){m.onBeforeCompile=q=>{uni(q);q.vertexShader=vert(q.vertexShader.replace('#include <common>','#include <common>\nuniform float uT,uF;uniform vec3 uX,uS;').replace('#include <project_vertex>','transformed+=uX;\n#include <project_vertex>'));q.fragmentShader=q.fragmentShader.replace('#include <map_fragment>','#include <map_fragment>\nvec3 P4=diffuseColor.rgb;').replace('#include <emissivemap_fragment>','totalEmissiveRadiance=P4*emissive;')};m.customProgramCacheKey=()=>'plain3'+(vert.key||0)+(m.map?1:0)}
export const attrs={u16:(u,n,s,lo,k)=>{const a=new Uint16Array(u.buffer,u.byteOffset,n*4),r=new Float32Array(n*s);for(let i=0;i<n;i++)for(let c=0;c<s;c++)r[i*s+c]=lo+a[i*4+c]/65535*k;return r}};
