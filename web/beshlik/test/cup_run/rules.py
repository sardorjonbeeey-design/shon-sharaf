"""The rules of the Cup Run (private test, user 2026-12-28), as changes to a COPY of match/sim.js. Without {rn} in the options every rule is exactly the old one.
rn = {cards: [...], react: 0..1}. Our goals can count more than 1; the rivals notice a person who only holds PRESS."""
SIM=[
 ("form=0,rule=null}={}){","form=0,rule=null,rn=null}={}){this.rn=rn;this.pz=0;this.pr=0;this.chain=0;this.bd=false;"),
 ("this.reset(0)}\n","this.reset(0);if(this.has('behind')&&!this.rl.nopow)this.score[1]=1}\n  has(c){return!!this.rn&&this.rn.cards.includes(c)}\n"),
 # behind: our powers fill twice as fast
 ("(this.clock<20||this.golden?1.8:1)*(this.rl.charge||1));","(this.clock<20||this.golden?1.8:1)*(this.rl.charge||1)*(!p.team&&this.has('behind')?2:1));"),
 # thief: a tackle that wins the ball fills half of his power
 ("this.say('steal',{p,v})","if(!p.team&&this.has('thief')){p.en=Math.min(100,p.en+36);this.say('card',{c:'thief',p})}this.say('steal',{p,v})"),
 # where our last shot came from, passes in one attack, the ball off the board
 ("this.st[p.team].shots++;this.say('kick'","this.st[p.team].shots++;this.lk={p,q,t:this.time};this.say('kick'"),
 ("if(v>2)this.say('board',{v});","if(v>2){this.say('board',{v});if(this.rn&&b.last&&!b.last.team)this.bd=true}"),
 ("if(b.own)this.st[b.own.team].poss+=dt;","if(b.own)this.st[b.own.team].poss+=dt;if(this.rn)this.watch(dt,inp);"),
 ("  say(t,o={})","""  // what the cards count, and how long the person has been holding PRESS while the rivals have the ball
  watch(dt,inp){const o=this.b.own;if(o&&o!==this.ow){if(o.team){this.chain=0;this.bd=false}else if(this.ow&&!this.ow.team)this.chain++;this.ow=o}
    if(o&&o.team&&!o.gk&&!inp.auto){const on=inp.sprint?1:0;this.pz+=(on-this.pz)*Math.min(1,dt/(on?5:2.2));const near=hy(this.act.x-o.x,this.act.y-o.y)<4.5;this.pr=on&&near?cl((this.pz-.35)/.4)*this.rn.react:0;if(this.pr>.3&&!this.told){this.told=1;this.say('card',{c:'press',p:this.act})}}else this.pr=0}
  // how much a goal of ours counts now: 1, and one more for every card that fits
  worth(sc){const w=[];if(this.rn&&sc&&!sc.team&&!this.golden){const k=this.lk;if(this.has('long')&&k&&k.p===sc&&k.q>LONG&&this.time-k.t<3)w.push('long');if(this.has('team')&&this.chain>=2)w.push('team');if(this.has('board')&&this.bd)w.push('board');if(this.has('last')&&this.clock<20)w.push('last')}return w}
  say(t,o={})"""),
 ("export const LV=[","export const LONG=11; // from here on a goal is a long shot\nexport const LV=["),
 ("b.goal=1;this.score[t]++;this.goalTeam=t;","b.goal=1;const sc0=b.last&&b.last.team===t?b.last:null;this.why=t?[]:this.worth(sc0);this.score[t]+=1+this.why.length;this.goalTeam=t;"),
 ("this.pw=[];for(const p of this.p){p.push=0;","this.pw=[];this.chain=0;this.bd=false;this.ow=null;this.lk=null;for(const p of this.p){p.push=0;"),
 # a rival who is pressed again and again looks for a team-mate sooner, steps aside and is harder to rob by running into him
 ("const press=near.d<2.1,","const pr=p.team&&near.q===this.act?this.pr:0,press=near.d<2.1+1.3*pr,"),
 ("if(p.st==='free'&&p.think<=0){","if(p.team&&this.pr>.2&&p.st==='free'&&!(p.dg>this.time)&&near.q===this.act&&near.d<2.3){p.dg=this.time+.9;if(this.rnd()<.9*this.pr){p.dodge=.36;const a=this.act,v=hy(a.vx,a.vy)||1;p.side2=((p.x-a.x)*a.vy-(p.y-a.y)*a.vx)*1>0?-1:1;p.cut=.40;p.think=Math.min(p.think,.2)}}if(p.st==='free'&&p.think<=0){"),
 ("if(e<(q===this.act&&!this.auto?.62:","if(e<(q===this.act&&!this.auto?.62-.24*this.pr:"),
 ("if(p.cut>0)c*=.35;c=cl(c,.06,.9)","if(p.cut>0)c*=.35;if(mine&&this.pr)c*=1-.72*this.pr;c=cl(c,.06,.9)"),
 # beaten while only pressing: he runs away with the ball, forward, and the presser needs a moment
 ("q.slow=Math.max(q.slow,.38);q.no=.4;this.say('past',{p,q})","q.slow=Math.max(q.slow,.38);q.no=.4;if(mine&&this.pr>.2){q.slow=Math.max(q.slow,.45+.5*this.pr);p.burst=Math.max(p.burst,.9*this.pr);p.think=Math.max(p.think,.25);this.esc=this.time+3.5;p.stam=Math.max(p.stam,.5)}this.say('past',{p,q})"),
 # his side step goes past the presser, not only sideways
 ("w={x:-p.vy/v*p.side2+p.vx/v*.25,y:p.vx/v*p.side2+p.vy/v*.25,","const fw=p.team&&this.pr>.2?.8:.25;w={x:-p.vy/v*p.side2+p.vx/v*fw,y:p.vx/v*p.side2+p.vy/v*fw,"),
 # they have got out of the press: for a few seconds they attack. Runs into the space behind the presser, balls into space, no passing back
 ("p.kind=kind;p.spot=","if(p.team&&this.pr>.2)this.esc=this.time+3.5;p.kind=kind;p.spot="),
 ("lv=p.team===1?cl(","E=this.esc>this.time&&p.team===1,lv=p.team===1?(E?.13*this.rn.react:0)+cl("),
 ("if(M2&&M2.f>2.6&&dg>6&&(press?","if(M2&&M2.f>2.6&&dg>6&&!(E&&(M2.q.x-p.x)*p.d<-.5)&&(press?"),
 ("this.rnd()<(p.team?(this.style==='block'&&this.time<this.ctr?.75:","this.rnd()<(p.team?(E||this.style==='block'&&this.time<this.ctr?.75:"),
 ("for(const fx of run?(p.team&&this.style==='block'&&this.time<this.ctr?","for(const fx of run?(p.team&&(this.esc>this.time||this.style==='block'&&this.time<this.ctr)?"),
 ("L>4.2||this.time<this.ctr&&L>2)","L>4.2||(this.time<this.ctr||p.team&&this.esc>this.time)&&L>2)"),
]
