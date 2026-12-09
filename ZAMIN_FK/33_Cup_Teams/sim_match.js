// node sim_match.js <seed> "<HOME>" "<AWAY>" -> result.json (cwd). Seed-only, deterministic.
// Goals per team are independent draws (0-4, avg ~1.6) so 0-0 / 3-0 / 2-2 / 4-3 etc. all occur, not only 2:1.
// A draw after 90' goes to extra time (golden-goal style: 2 slots at 91'-120'); still level -> penalties.
const T=require("./data/16_teams_linked.json"),fs=require("fs");
const W={ST:34,LW:16,RW:16,CAM:14,CM:7,LB:2,RB:2,CB:1,GK:0};
function sim(seed,home,away){
  let s=(seed*2654435761)>>>0;const r=()=>{s=(s+0x6D2B79F5)>>>0;let t=s;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296};
  const club=n=>T.find(t=>t.name===n);
  const pick=c=>{const p=c.xi.filter(x=>W[x.pos]>0),tot=p.reduce((a,x)=>a+W[x.pos],0);let v=r()*tot;for(const x of p){v-=W[x.pos];if(v<=0)return x}return p.at(-1)};
  const n=()=>{const v=r();return v<.20?0:v<.52?1:v<.78?2:v<.93?3:4};
  const A=club(home),B=club(away),gA=n(),gB=n();
  const ev=[];for(let i=0;i<gA;i++)ev.push({min:1+Math.floor(r()*89),c:A});for(let i=0;i<gB;i++)ev.push({min:1+Math.floor(r()*89),c:B});
  let stage="90";
  if(gA===gB){stage="ET";for(const c of [A,B])if(r()<.35)ev.push({min:91+Math.floor(r()*29),c})}
  ev.sort((x,y)=>x.min-y.min);let a=0,b=0;
  const goals=ev.map(e=>{const p=pick(e.c);e.c===A?a++:b++;return{min:e.min,club:e.c.name,pos:p.pos,u:p.username,score:[a,b]}});
  let pens=null;if(a===b){stage="PEN";const pa=3+Math.floor(r()*3);let pb=3+Math.floor(r()*3);if(pb===pa)pb+=r()<.5?1:-1;pens=[pa,pb]}
  const winner=pens?(pens[0]>pens[1]?A.name:B.name):(a>b?A.name:B.name);
  return{seed,home:A.name,away:B.name,result:[a,b],stage,pens,winner,goals};
}
module.exports=sim;
if(require.main===module){const[,,seed,h,a]=process.argv;const o=sim(+seed,h,a);fs.writeFileSync("result.json",JSON.stringify(o,null,1));console.log(o.result.join("-"),o.stage,o.pens||"",o.winner)}
