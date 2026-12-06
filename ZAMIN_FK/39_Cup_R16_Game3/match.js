// node match.js -> result.json. Seed-only match (no vote). 3 goal slots -> never a draw.
const T=require("../33_Cup_Teams/data/16_teams_linked.json"),fs=require("fs");
const W={ST:34,LW:16,RW:16,CAM:14,CM:7,LB:2,RB:2,CB:1,GK:0};
let s=20261206;const r=()=>(s=(s*1664525+1013904223)>>>0)/4294967296;
const club=n=>T.find(t=>t.name===n);
const pick=c=>{const p=c.xi.filter(x=>W[x.pos]>0),tot=p.reduce((a,x)=>a+W[x.pos],0);let v=r()*tot;for(const x of p){v-=W[x.pos];if(v<=0)return x}return p.at(-1)};
const A=club("FC NURAFSHON"),B=club("UZBEK LIONS");
const mins=[0,1,2].map(()=>8+Math.floor(r()*80)).sort((a,b)=>a-b);
let a=0,b=0;const goals=mins.map(m=>{const c=r()<.5?A:B,p=pick(c);c===A?a++:b++;return{min:m,club:c.name,pos:p.pos,u:p.username,score:[a,b]}});
fs.writeFileSync("result.json",JSON.stringify({seed:20261206,home:"NURAFSHON FC",away:"UZBEK LIONS",result:[a,b],winner:a>b?"NURAFSHON FC":"UZBEK LIONS",goals},null,1));console.log(a,b,JSON.stringify(goals))
