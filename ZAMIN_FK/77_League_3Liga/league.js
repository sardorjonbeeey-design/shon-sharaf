// node league.js  -> data/{season.json,fixtures.csv,tables.csv,final_table.csv}, LEAGUE.md   (deterministic, seed 20270101)
const fs=require("fs");
// 3-LIGA = virtual liga (ZAMIN FK taklif qilingan). 11 ta xayoliy klub va xayoliy futbolchilar — arxivdagi muxlis klublari EMAS.
const CLUBS=["ZARBDOR FC","BOYSUN RANGERS","TOMCHI UNITED","NAMUD FC","DOVUL FC","MERIDIAN 09","YALDO ATLETIKO","TUMAN CITY","GIRDOB FC","KAVSAR SC","SHAFAQ 1998"];
const ZAMIN={name:"ZAMIN FK",fans:true,xi:[["GK","@rahkmatovgk_"],["LB","@kamronbek746556"],["CB","@_lochinbek_4_"],["CB","@mr7nvv"],["RB","@l71o1"],["CM","@sherozbek0072026"],["CM","@giyosbek_1nomjonov"],["CM","@_yuldashev_.019"],["LW","@x7zm__"],["ST","@muhammad_sobir_x7"],["RW","@qodirov_701w"]].map(([pos,username])=>({pos,username}))};
const FN=["Aziz","Bexruz","Davron","Eldor","Farrux","G‘ayrat","Hasan","Ilhom","Jasur","Komil","Lochin","Mansur","Nodir","Otabek","Pulat","Qobil","Rustam","Sardor","Temur","Umid","Valijon","Xurshid","Yusuf","Zafar"];
const LN=["Karimov","Tursunov","Aliyev","Rahimov","Saidov","Normatov","Ergashev","Yusupov","Mirzaev","Qodirov","Xolmatov","Jurayev","Bobomurodov","Nazarov","Sobirov","Abdullaev","Ismoilov","Hamidov","Orifov","Zokirov","Rasulov","Toshpulatov","Mahmudov","Umarov"];
const POS=["GK","RB","CB","CB","LB","CM","CM","CAM","LW","ST","RW"];
const used=new Set();
const virt=(i)=>{let s=(20270101+i*7919)>>>0;const r=()=>{s=(s+0x6D2B79F5)>>>0;let t=s;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296};
  return POS.map(pos=>{let n;do{n=FN[Math.floor(r()*FN.length)][0]+". "+LN[Math.floor(r()*LN.length)]}while(used.has(n));used.add(n);return{pos,username:n}})};
const teams=[ZAMIN,...CLUBS.map((n,i)=>({name:n,fans:false,xi:virt(i+1)}))];
const W={ST:34,LW:16,RW:16,CAM:14,CM:7,LB:2,RB:2,CB:1,GK:0};
const mk=seed=>{let s=(seed*2654435761)>>>0;return()=>{s=(s+0x6D2B79F5)>>>0;let t=s;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}};
function sim(seed,A,B){const r=mk(seed);
  const n=()=>{const v=r();return v<.20?0:v<.52?1:v<.78?2:v<.93?3:4};
  const pick=c=>{const p=c.xi.filter(x=>W[x.pos]>0),tot=p.reduce((a,x)=>a+W[x.pos],0);let v=r()*tot;for(const x of p){v-=W[x.pos];if(v<=0)return x}return p.at(-1)};
  const gA=n(),gB=n(),ev=[];for(let i=0;i<gA;i++)ev.push({min:1+Math.floor(r()*89),c:A});for(let i=0;i<gB;i++)ev.push({min:1+Math.floor(r()*89),c:B});
  ev.sort((x,y)=>x.min-y.min);return{score:[gA,gB],goals:ev.map(e=>({min:e.min,club:e.c.name,u:pick(e.c).username}))}}
// circle method, 12 teams -> 11 matchdays
const N=teams.length,idx=[...Array(N).keys()],rounds=[];
for(let m=0;m<N-1;m++){const pairs=[];for(let i=0;i<N/2;i++){let a=idx[i],b=idx[N-1-i];if((m+i)%2===1)[a,b]=[b,a];pairs.push([a,b])}rounds.push(pairs);idx.splice(1,0,idx.pop())}
const season=[];const tab=teams.map(t=>({name:t.name,P:0,W:0,D:0,L:0,GF:0,GA:0,Pts:0,form:[]}));
const rank=()=>[...tab].sort((a,b)=>b.Pts-a.Pts||(b.GF-b.GA)-(a.GF-a.GA)||b.GF-a.GF||a.name.localeCompare(b.name));
const tables=[];
rounds.forEach((pairs,m)=>{const md={md:m+1,matches:[]};
  pairs.forEach(([a,b],i)=>{const o=sim(20270100+(m+1)*100+i,teams[a],teams[b]);const[x,y]=o.score;
    const H=tab[a],Aw=tab[b];H.P++;Aw.P++;H.GF+=x;H.GA+=y;Aw.GF+=y;Aw.GA+=x;
    if(x>y){H.W++;H.Pts+=3;Aw.L++;H.form.push("W");Aw.form.push("L")}else if(x<y){Aw.W++;Aw.Pts+=3;H.L++;H.form.push("L");Aw.form.push("W")}else{H.D++;Aw.D++;H.Pts++;Aw.Pts++;H.form.push("D");Aw.form.push("D")}
    md.matches.push({home:teams[a].name,away:teams[b].name,score:o.score,goals:o.goals,seed:20270100+(m+1)*100+i})});
  season.push(md);tables.push({md:m+1,rows:rank().map((t,i)=>({pos:i+1,name:t.name,P:t.P,W:t.W,D:t.D,L:t.L,GF:t.GF,GA:t.GA,GD:t.GF-t.GA,Pts:t.Pts,form:t.form.slice(-5).join("")}))})});
fs.writeFileSync("data/season.json",JSON.stringify({seed:20270101,teams:teams.map(t=>t.name),season,tables},null,1));
fs.writeFileSync("data/fixtures.csv","matchday,home,away,score,seed\n"+season.flatMap(d=>d.matches.map(m=>`${d.md},${m.home},${m.away},${m.score.join("-")},${m.seed}`)).join("\n")+"\n");
fs.writeFileSync("data/tables.csv","matchday,pos,club,P,W,D,L,GF,GA,GD,Pts,form\n"+tables.flatMap(t=>t.rows.map(r=>`${t.md},${r.pos},${r.name},${r.P},${r.W},${r.D},${r.L},${r.GF},${r.GA},${r.GD},${r.Pts},${r.form}`)).join("\n")+"\n");
// storyline per matchday
const Z="ZAMIN FK",story=[];
tables.forEach((t,i)=>{const d=season[i],zm=d.matches.find(m=>m.home===Z||m.away===Z),zr=t.rows.find(r=>r.name===Z),lead=t.rows[0],prev=i?tables[i-1].rows.find(r=>r.name===Z).pos:null;
  const opp=zm.home===Z?zm.away:zm.home,zg=zm.home===Z?zm.score[0]:zm.score[1],og=zm.home===Z?zm.score[1]:zm.score[0];const res=zg>og?"G‘ALABA":zg<og?"MAG‘LUBIYAT":"DURRANG";
  const big=[...d.matches].sort((a,b)=>(b.score[0]+b.score[1])-(a.score[0]+a.score[1]))[0];
  const mv=prev?(prev>zr.pos?`▲ ${prev}→${zr.pos}`:prev<zr.pos?`▼ ${prev}→${zr.pos}`:`= ${zr.pos}`):`${zr.pos}`;
  story.push({md:t.md,z:`${zm.home} ${zm.score[0]}–${zm.score[1]} ${zm.away} (${res}), ZAMIN FK ${zr.pos}-o‘rin (${zr.Pts} ochko, ${mv})`,lead:`${lead.name} ${lead.Pts} ochko bilan yetakchi`,big:`Eng gollisi: ${big.home} ${big.score[0]}–${big.score[1]} ${big.away}`,opp})});
let md=`# 3-LIGA · 1-mavsum — jadval, o‘yinlar, ssenariylar\n\n> Seed 20270101 (\`node league.js\` — har safar bir xil). 12 klub, bir doirali (11 tur). Mavsum boshlanishi: **mashq stadioni 3 000 muxlisda ochilgach** (va'da). Natijalar oldindan simulyatsiya qilingan — videoda faqat o‘sha kuni ochiladi. Bu **virtual liga** (muxlislar ligasi emas): 11 klub va ularning futbolchilari xayoliy; faqat ZAMIN FK tarkibida haqiqiy muxlislar o‘ynaydi va gol muallifi shulardan (pozitsiya og‘irligi: ST/LW/RW ko‘proq).\n\n## Klublar\n${teams.map((t,i)=>`${i+1}. ${t.name}`).join("\n")}\n\n## Turlar va jadvallar\n`;
season.forEach((d,i)=>{md+=`\n### ${d.md}-tur\n${d.matches.map(m=>`- ${m.home===Z||m.away===Z?"**":""}${m.home} ${m.score[0]}–${m.score[1]} ${m.away}${m.home===Z||m.away===Z?"**":""}`).join("\n")}\n\n| # | Klub | O | G | D | M | To‘p | +/- | Ochko |\n|---|---|---|---|---|---|---|---|---|\n${tables[i].rows.map(r=>`| ${r.pos} | ${r.name===Z?"**"+r.name+"**":r.name} | ${r.P} | ${r.W} | ${r.D} | ${r.L} | ${r.GF}:${r.GA} | ${r.GD>0?"+":""}${r.GD} | ${r.Pts} |`).join("\n")}\n\n_Ssenariy:_ ${story[i].z}. ${story[i].lead}. ${story[i].big}.\n`});
const fin=tables.at(-1).rows,zf=fin.find(r=>r.name===Z);
md+=`\n## Mavsum yakuni\nChempion: **${fin[0].name}** (${fin[0].Pts}). ZAMIN FK: ${zf.pos}-o‘rin, ${zf.Pts} ochko (${zf.W}G ${zf.D}D ${zf.L}M, ${zf.GF}:${zf.GA}). Quyi 2 klub: ${fin.slice(-2).map(r=>r.name).join(", ")}.\n`;
fs.writeFileSync("LEAGUE.md",md);
console.log("champion",fin[0].name,fin[0].Pts,"| ZAMIN",zf.pos,zf.Pts,`${zf.W}-${zf.D}-${zf.L}`);story.forEach(s=>console.log(s.md,s.z))
