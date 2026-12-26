// The Element Cup: three rivals in a row, each with his own team and way to play. And the golden trophy.
import * as T from 'three';
export const TEAMS=[{n:['Storm','Шторм'],h:['lightning','wind','water','stone'],s:'press'},{n:['Night','Ночь'],h:['shadow','lightning','iron','stone'],s:''},{n:['Desert','Пустыня'],h:['sand','fire','wind','tree'],s:''},{n:['River','Река'],h:['water','sand','ice','tree'],s:'block'},{n:['Metal','Металл'],h:['iron','fire','shadow','stone'],s:'press'},{n:['Frost','Мороз'],h:['ice','water','wind','stone'],s:'block'}];
export const draw=()=>({r:0,T:TEAMS.map((_,i)=>i).sort(()=>Math.random()-.5).slice(0,3),res:[]});
// the first match is easier than the chosen level, the final is harder
export const level=(r,l)=>Math.max(0,Math.min(2,l+r-1));
export function trophy(env){const g=new T.Group(),au=new T.MeshStandardMaterial({color:0xffc21a,metalness:1,roughness:.2,envMap:env||null,envMapIntensity:1.5}),bl=new T.MeshStandardMaterial({color:0x0c36b4,metalness:.1,roughness:.35,envMap:env||null,envMapIntensity:.35}),P=a=>a.map(([x,y])=>new T.Vector2(x,y)),add=(o,m)=>{const q=new T.Mesh(o,m);q.castShadow=true;g.add(q);return q};
  add(new T.LatheGeometry(P([[0,0],[.40,0],[.42,.03],[.42,.17],[.38,.21],[0,.21]]),64),bl);
  const c=new T.CatmullRomCurve3([[.33,.21],[.30,.26],[.13,.33],[.075,.44],[.12,.52],[.08,.58],[.20,.66],[.40,.84],[.47,1.08],[.49,1.30],[.52,1.33]].map(([x,y])=>new T.Vector3(x,y,0)),false,'catmullrom',.35).getPoints(90).map(p=>[p.x,p.y]);
  add(new T.LatheGeometry(P([...c,[.47,1.34],[.44,1.28],[.41,1.05],[.30,.82],[0,.72]]),72),au);
  for(const s of[-1,1])add(new T.TubeGeometry(new T.CatmullRomCurve3([[.47,1.20],[.68,1.24],[.76,1.08],[.66,.88],[.40,.80]].map(([x,y])=>new T.Vector3(x*s,y,0))),40,.038,12),au);
  add(new T.IcosahedronGeometry(.25,2),au).position.y=1.40;const st=new T.Mesh(new T.TorusGeometry(.425,.012,8,64),au);st.rotation.x=Math.PI/2;st.position.y=.10;g.add(st);
  const o=new T.Group();g.rotation.x=Math.PI/2;o.add(g);o.visible=false;return o}
