// super.js: SUPER GOAL, pure rules (user, 2027-01-01: "I want such ideas for whole Rival Ball. To let users play again"). Hangs on a running Match and changes nothing in sim.js.
// Good play fills the bar of the team. Full and on the ball: 10 seconds the stadium burns or freezes, a goal counts 2.
export const SC={pass:.065,win:.13,dodge:.13,shot:.10,save:.09,goal:.16,against:.20,len:10,rival:[.5,.6,.85]};
export function hang(m,o={}){const s=m.sup={v:[0,0],hot:-1,t:0,k:null,n:[0,0],goals:[0,0],by:[],pc:0,pair:{},lo:null,rate:[o.rate||1,(o.rival??SC.rival[m.level])*(o.rate||1)]};
 const add=(t,x)=>{if(s.hot<0&&m.phase!=='end')s.v[t]=Math.min(1,s.v[t]+x*s.rate[t]*(m.score[1-t]-m.score[t]>=2?1.6:1))};s.add=add;
 const say=m.say.bind(m);m.say=(t,e={})=>{say(t,e);const p=e.p;
  if(t==='steal'||t==='nick'){if(p&&!p.gk){add(p.team,SC.win)}}
  else if(t==='miss'){if(e.cut&&e.v)add(e.v.team,SC.dodge)}
  else if(t==='save'){if(p){add(p.team,SC.save);add(1-p.team,SC.shot)}}
  else if(t==='post')add(m.b.last?m.b.last.team:0,SC.shot);
  else if(t==='goal'){const u=e.team;if(s.hot===u){m.score[u]++;s.goals[u]++;const q=m.scorer;s.by.push({k:q.k,t:u});const k=s.k;s.hot=-1;s.t=0;say('supgoal',{p:q,team:u,k})}else{if(s.hot>=0){s.hot=-1;s.t=0;say('supend',{team:1-u})}add(u,SC.goal);add(1-u,SC.against)}}};
 // in the ten seconds every shot of the team burns: harder to hold, never sure
 const shoot=m.shoot.bind(m);m.shoot=(p,ty,ch,comet,bend)=>shoot(p,ty,ch,comet||(s.hot===p.team&&p.x*p.d>0?1:0),bend);
 const step=m.step.bind(m);m.step=(dt,i)=>{step(dt,i);const b=m.b,q=b.own;if(m.phase!=='play'){s.lo=null;return}
  if(q&&q!==s.lo){const l=s.lo;if(l&&l.team===q.team&&!l.gk&&!q.gk){/* the same two players to and fro give less and less */const k=Math.min(l.id,q.id)+'-'+Math.max(l.id,q.id),c=s.pair[k]||0;s.pair[k]=c+1;add(q.team,SC.pass*Math.pow(.55,c))}else if(l&&l.team!==q.team)s.pair={};s.lo=q}
  if(s.hot>=0){s.t-=dt;if(s.t<=0&&!(b.shot&&b.shot.p.team===s.hot)){const u=s.hot;s.hot=-1;s.t=0;m.say('supend',{team:u})}}
  else if(q&&!q.gk&&!b.held&&s.v[q.team]>=1){s.v[q.team]=0;s.hot=q.team;s.t=SC.len;s.k=q.k;s.n[q.team]++;m.say('sup',{p:q,team:q.team})}};
 return s}
