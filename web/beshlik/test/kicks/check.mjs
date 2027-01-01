// check.mjs: the rules as built give the numbers of the plan. Fails when they are far away
import{rng,ours,theirs,judge,Duel,Hero,K}from'./rules.js';const r=rng(4242),N=()=>Math.sqrt(-2*Math.log(r()+1e-12))*Math.cos(6.28318*r()),MAN={new:[.55,.11,.22],average:[.43,.09,.14],good:[.35,.06,.08]};let bad=0;const ok=(n,v,a,b)=>{if(v<a||v>b)bad++;console.log(v>=a&&v<=b?'ok  ':'FAIL',n,v,`(${a} to ${b})`)};
const AIM={new:()=>[(r()<.5?-1:1)*(.3+.9*r()),.3+.9*r(),.3+.6*r()],average:()=>[(r()<.5?-1:1)*(.9+.3*r()),.3+.7*r(),.4+.3*r()],good:()=>[(r()<.5?-1:1)*1.28,r()<.5?.45:1.35,.55]};
const dive=(s,m)=>{const win=s.lead+s.T-.26,rt=m[0]+m[1]*N();if(s.fake){if(rt+.16<win&&r()<.6)return[s.side,s.lead+s.T-rt-.16]}if(rt<win)return[s.show,s.lead+s.T-rt];return r()<.2?[0,9]:[r()<.5?-1:1,.3]};
const want={new:[82,62,38],average:[90,78,56],good:[95,90,78]};for(const k in MAN)for(const l of[0,1,2]){let w=0,n=3000;for(let i=0;i<n;i++){const d=new Duel(l,1+(r()*2e9|0));while(d.win==null){if(!d.turn){const[y,z,p]=AIM[k](),m=MAN[k],o=ours(l,{y:y+N()*m[2],z:z+N()*m[2]*.8,p},d.hist,d.r);d.hist.push(o.side);d.put(o.out==='goal')}else{const s=theirs(l,d.r),[a,b]=dive(s,MAN[k]);d.put(judge(s,a,b)==='goal')}}w+=d.win}ok('penalty '+k+' level '+l,Math.round(w/n*100),want[k][l]-9,want[k][l]+9)}
const sv={new:8,average:19,good:25};for(const k in MAN){const a=[];for(let i=0;i<2000;i++){const h=new Hero(1+(r()*2e9|0));while(!h.over&&h.n<400){const s=h.next(),[d,b]=dive(s,MAN[k]);h.put(judge(s,d,b)==='save')}a.push(h.saves)}a.sort((x,y)=>x-y);ok('keeper '+k+' median saves',a[1000],sv[k]-5,sv[k]+6)}
// the same seed gives the same game
{const a=new Hero(77),b=new Hero(77);ok('same code, same shots',[...Array(40)].every(()=>JSON.stringify(a.next())===JSON.stringify(b.next()))?1:0,1,1)}
{const d=new Duel(0,5);for(const x of[1,0,1,0,1])d.put(x);ok('3:0 after 3 and 2: still open',d.win==null?1:0,1,1);d.put(0);ok('3:0 after 3 each: over',d.win===1?1:0,1,1)}
process.exit(bad?1:0)
