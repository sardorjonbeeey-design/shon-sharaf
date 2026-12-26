// grow.js: heroes start weaker and get better by PLAYING (user, 2026-12-26). Five skills, ten steps each (power nine), points from matches, each step costs more. No money, no luck.
// Rivals have their own steps by level, shown openly, so an upgraded team really feels stronger. Numbers measured with check/growth.mjs
import {STAT} from './sim.js';
export const SK=5,MAX=[10,10,10,10,9],TOP=49,START=-14,STEP=2; // speed, shot, tackle, pass, power
export const cost=n=>[1,1,2,2,3,3,4,5,6,7][n]; // price of step n+1
export const steps=a=>a.reduce((s,x)=>s+x,0),level=a=>1+steps(a);
export const val=(k,i,n)=>Math.min(99,STAT[k][i]+START+STEP*n);
export const fill=n=>.85+.05*n; // how fast the power comes
export const keeper=(k,T)=>Math.min(99,Math.round(STAT[k][4]+START+20*T.reduce((s,a)=>s+steps(a),0)/T.length/TOP)); // the goalkeeper is as good as the trust of his team
// what a match needs to know about a team: four heroes, the last one is the goalkeeper
export const kit=(T,of)=>{const F=T.slice(0,3).map(of);return T.map((k,j)=>{const a=of(k);return{s:[0,1,2,3].map(i=>val(k,i,a[i])).concat(j===3?keeper(k,F):STAT[k][4]),f:fill(a[4])}})};
// RIVALS GROW WITH THE PLAYER, a little slower, so that an improved hero still feels stronger. Two parts:
// 1. their skills: a start for each level plus 30 parts of 100 of the steps of the player's team; 2. their brain (form, FORM0..FORM): up after a win, down after a loss, so that everybody ends near 6 wins of 10
export const RIVAL=[0,3,6],FORM0=[0,-.6,-.8],FORM=[1.2,1.6,.8];
export const mean=T=>T.reduce((s,a)=>s+steps(a),0)/T.length/TOP*10; // average step 0..10 of our heroes
export const foe=(l,u)=>MAX.map(m=>Math.min(m,Math.round(RIVAL[l]+.30*u)));
export const rivals=(T,l,u=0)=>kit(T,()=>foe(l,u));
export const foeLevel=(l,u,f)=>Math.max(1,Math.min(50,level(foe(l,u))+Math.round(f*9))); // the number on the VS screen
// diff: goals we won by; row: losses in a row, this one included
export const form=(f,l,win,diff,row)=>Math.max(FORM0[l],Math.min(FORM[l],f+(win===0?(diff>=3?.13:.09):win===1?(row>=2?-.18:-.11):0)));
// points after a match for each hero of the team
export const earn=(win,l)=>(win===0?3:win===2?2:1)+(win===0?l:0);
export const GIFT=[[5,'plate'],[12,'joy'],[25,'gold'],[40,'boots']]; // level: reward, only looks
