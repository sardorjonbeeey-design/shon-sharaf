// node check/growth.mjs <match.bin.gz> [matches] : heroes that grow (grow.js). Pass or fail: prices rise, nothing over 99, a new team can win, a grown team wins more but not always, one skill makes a difference
import fs from 'fs';import zlib from 'zlib';import {STAT} from '../sim.js';import {cost,MAX,val,steps,level,earn,GIFT,keeper} from '../grow.js';
import {execFile} from 'child_process';import {fileURLToPath} from 'url';const D=fileURLToPath(new URL('..',import.meta.url)),B=process.argv[2],N=process.argv[3]||'60';let bad=0;const ok=(n,c,x='')=>{if(!c)bad++;console.log((c?'ok    ':'FAIL  ')+n+' '+x)};
const T=[0,1,2,3,4,5,6,7,8,9];ok('each step costs the same or more',T.every(n=>!n||cost(n)>=cost(n-1)),T.map(cost).join(' '));const all=MAX.reduce((s,m)=>s+T.slice(0,m).reduce((a,n)=>a+cost(n),0),0);
ok('no skill over 99, none under 20',Object.keys(STAT).every(k=>[0,1,2,3].every(i=>val(k,i,MAX[i])<=99&&val(k,i,0)>=20)));ok('best level is 50',level(MAX)===50);ok('last reward can be reached',GIFT[3][0]<=50);
ok('one win pays for the first step',earn(0,0)>=cost(0));const per=(earn(0,1)*.55+earn(1,1)*.45);ok('one hero to the top: 40 to 90 matches',all/per>=40&&all/per<=90,`${all} points, ${Math.round(all/per)} matches on Normal`);
ok('goalkeeper grows with his team',keeper('tree',[MAX,MAX,MAX])>keeper('tree',[[0,0,0,0,0],[0,0,0,0,0],[0,0,0,0,0]])+15);
const one=(l,n,w,seed)=>new Promise(k=>execFile('node',[D+'test.mjs',B,N,String(l),w],{env:{...process.env,SEED:String(seed),STEPS:String(n)},maxBuffer:1e7},(e,o)=>{const j=JSON.parse(o.split('\n').find(q=>q.startsWith('{"goals')));k({w:100*j.win[0]/N,bad:j.bad+j.stuck})}));
// four parts with their own luck: 60 matches alone swing by 6 of 100
const run=async(l,n,w='average')=>{const r=await Promise.all([501,902,1303,1704].map(x=>one(l,n,w,x)));return{w:Math.round(r.reduce((a,q)=>a+q.w,0)/4),bad:r.reduce((a,q)=>a+q.bad,0)}};
// third word: 1 = wins of new and grown teams, 2 = a whole career; both take about a minute, run them one after the other
const PART=process.argv[4]||'12';
if(PART.includes('1')){const [e0,n0,n1,h0,h1]=await Promise.all([run(0,0),run(1,0),run(1,10),run(2,0,'user'),run(2,10,'user')]);ok('new team, Easy: wins often',e0.w>=75,e0.w+'%');ok('new team, Normal: a fair fight',n0.w>=35&&n0.w<=65,n0.w+'%');ok('grown team, Normal: clearly better, not always',n1.w>=n0.w+6&&n1.w<=90,n1.w+'%');ok('grown team, Hard, strong player: clearly better, not always',h1.w>=h0.w+8&&h1.w<=80,h0.w+'% to '+h1.w+'%');
ok('no broken or stuck match',[e0,n0,n1,h0,h1].every(x=>!x.bad));}
if(PART.includes('2')){const car=(l,w,s)=>new Promise(k=>execFile('node',[D+'test.mjs',B,'1',String(l),w],{env:{...process.env,SEED:String(s),CAREER:'30'},maxBuffer:1e7},(e,o)=>k(JSON.parse(o.trim().split('\n').pop()).all)));
const[ca,cu]=(await Promise.all([car(1,'average',31),car(1,'average',77),car(1,'user',31),car(1,'user',77)])).reduce((r,x,i)=>(r[i>>1]+=x/2,r),[0,0]);ok('rivals grow with you: average player wins 40 to 70 of 100 on Normal',ca>=40&&ca<=70,ca+'%');ok('rivals grow with you: strong player wins 55 to 85',cu>=55&&cu<=85,cu+'%');
}
process.exit(bad?1:0)
