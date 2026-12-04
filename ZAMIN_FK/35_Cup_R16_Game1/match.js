// node match.js  -> result.json. Legends won the comment vote (3-3 votes, tie broken by likes 5-4), so Legends win; scorers seeded from the clubs' XI.
const T=require("../33_Cup_Teams/data/16_teams_linked.json"),fs=require("fs");
const W={ST:34,LW:16,RW:16,CAM:14,CM:7,LB:2,RB:2,CB:1,GK:0};
let s=20261204;const r=()=>(s=(s*1664525+1013904223)>>>0)/4294967296;
const club=n=>T.find(t=>t.name===n);
const pick=c=>{const p=c.xi.filter(x=>W[x.pos]>0),tot=p.reduce((a,x)=>a+W[x.pos],0);let v=r()*tot;for(const x of p){v-=W[x.pos];if(v<=0)return x}return p.at(-1)};
const T1=club("TASHKENT FC"),L=club("LEGENDS FC");
const mins=[0,1,2].map(()=>8+Math.floor(r()*80)).sort((a,b)=>a-b);
const who=[L,T1,L]; let l=0,t=0;const goals=mins.map((m,i)=>{const c=who[i],p=pick(c);c===L?l++:t++;return{min:m,club:c.name,pos:p.pos,u:p.username,score:[t,l]}});
fs.writeFileSync("result.json",JSON.stringify({seed:20261204,home:"TOSHKENT FC",away:"LEGENDS FC",result:[t,l],winner:"LEGENDS FC",goals},null,1));console.log(JSON.stringify(goals))
