// node match.js -> result.json. Seed-only, forced 2-0 (user request): home side wins, 2 goals by the winner's attackers.
const T=require("../33_Cup_Teams/data/16_teams_linked.json"),fs=require("fs");
const W={ST:34,LW:16,RW:16,CAM:14,CM:7,LB:2,RB:2,CB:1,GK:0};
let s=20261210;const r=()=>(s=(Math.imul(s,1664525)+1013904223)>>>0)/4294967296;[1,2,3,4,5].forEach(r);
const club=n=>T.find(t=>t.name===n);
const pick=c=>{const p=c.xi.filter(x=>W[x.pos]>0),tot=p.reduce((a,x)=>a+W[x.pos],0);let v=r()*tot;for(const x of p){v-=W[x.pos];if(v<=0)return x}return p.at(-1)};
const A=club("BLACK STAR"),B=club("IJTIMOYAT FC"),win=(r(),A);
const mins=[0,1].map(()=>8+Math.floor(r()*80)).sort((a,b)=>a-b);if(mins[1]-mins[0]<6)mins[1]=Math.min(89,mins[0]+8);
let a=0,b=0;const goals=mins.map(m=>{const p=pick(win);win===A?a++:b++;return{min:m,club:win.name,pos:p.pos,u:p.username,score:[a,b]}});
fs.writeFileSync("result.json",JSON.stringify({seed:20261210,home:A.name,away:B.name,result:[a,b],winner:win.name,goals},null,1));console.log(a,b,JSON.stringify(goals))
