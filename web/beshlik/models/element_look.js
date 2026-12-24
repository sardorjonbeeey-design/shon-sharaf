// Living surface of every element: light from inside, a rim in his own colour, slow movement. Used on skin, hair and extras (never on the kit).
import {grade} from './grade.js';
import {GLSL} from './crystal_look.js';
const RIM={fire:'vec3(1.0,.46,.03)*.42',shadow:'vec3(.38,.10,1.0)*.42',water:'vec3(.25,.78,1.0)*.55',wind:'vec3(.45,1.0,.85)*.35',lightning:'vec3(.46,.38,1.0)*.42',sand:'vec3(1.0,.62,.20)*.20',tree:'vec3(.45,.8,.2)*.10'};
const LIVE={
 fire:'float fl=cN(vO*vec3(2.6,1.7,2.6)-vec3(0.,uT*2.2,0.));fl=fl*.6+.4*cN(vO*5.2-vec3(0.,uT*3.4,0.));totalEmissiveRadiance*=.72+.75*fl;diffuseColor.rgb*=vec3(.42,.32,.10);',
 shadow:'float fl=cN(vO*vec3(2.2,1.4,2.2)-vec3(0.,uT*1.1,0.));totalEmissiveRadiance*=.45+1.2*fl;',
 water:'vec3 wq=vO*1.7+vec3(0.,-uT*.35,uT*.2);wq+=.5*vec3(cN(vO*2.+uT*.3),cN(vO*2.+7.),cN(vO*2.-uT*.2));float cw=abs(cN(wq)-.5);totalEmissiveRadiance+=vec3(.20,.55,.75)*(1.-smoothstep(0.,.055,cw))*.26;if(vO.y>4.4&&length(vO-vec3(0.,5.05,-.1))>1.0){float th=atan(vO.x,vO.y-4.6),rr=length(vO.xy-vec2(0.,4.6));float s1=cN(vec3(th*3.2+uT*1.5,rr*8.,vO.z*3.4)),s2=cN(vec3(th*7.+uT*2.7,rr*15.,vO.z*7.));float st=smoothstep(.56,.80,s1*.65+s2*.35),dk=smoothstep(.46,.24,s1);diffuseColor.rgb*=1.-.38*dk;totalEmissiveRadiance*=1.-.38*dk;totalEmissiveRadiance+=vec3(.30,.62,.80)*st*.55;}',
 wind:'float fl=cN(vO*1.8+vec3(uT*.5,-uT*.8,0.));totalEmissiveRadiance*=.8+.45*fl;',
 lightning:'float yl=smoothstep(.25,.6,diffuseColor.r-diffuseColor.b*1.6);totalEmissiveRadiance+=vec3(1.,.72,.08)*yl*(.55+.55*step(.35,cN(vec3(uT*9.,vO.y*.7,3.))));',
 sand:'',tree:''};
export function dressElement(m,id,o){m.onBeforeCompile=q=>{o.uniforms(q);q.vertexShader=o.vertex(q.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vO;').replace('#include <begin_vertex>','#include <begin_vertex>\nvO=position;'));
  q.fragmentShader=q.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vO;uniform float uT;'+GLSL).replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>\n{${LIVE[id]}float rm=pow(1.-clamp(abs(dot(normalize(vNormal),normalize(vViewPosition))),0.,1.),2.4);totalEmissiveRadiance+=${RIM[id]}*rm*${(o.k??1).toFixed(2)};}`);if(id==='fire')q.fragmentShader=q.fragmentShader.replace('#include <opaque_fragment>','outgoingLight=vec3(outgoingLight.r,outgoingLight.g,outgoingLight.b*.12);outgoingLight*=min(1.,1.22/max(outgoingLight.r,outgoingLight.g));\n#include <opaque_fragment>');if(o.k===undefined||o.k===1)grade(q,id)};m.customProgramCacheKey=()=>id+(o.k??1)+(o.key||0);return m}
