// Rules of the match, 3 v 3 plus a goalkeeper each (user, 2026-12-26): no pictures and no browser, so test.mjs can play hundreds of matches with the same code.
// Metres and seconds. x goes from our goal (-15) to theirs (+15), z is up. Angle a: 0 looks to -y, so forward is (sin a, -cos a).
export const F={gx:15,gw:2.05,gh:2.4,br:.205,deep:1.35,hx:17.6,hy:11.6,r:4.4,wall:1.05,g:11.5,len:90,extra:45};
const Q=.84; // body size: everything that depends on arms, legs and reach
export const STAT={ice:[78,84,52,80,58],fire:[84,93,40,66,42],stone:[38,62,96,58,95],lightning:[96,76,44,70,62],shadow:[88,80,56,62,66],tree:[46,58,92,76,92],sand:[80,74,58,82,55],iron:[70,86,82,60,78],water:[82,78,60,90,64],wind:[92,82,44,78,60]}; // speed, shot, tackle, pass, goalkeeping
const cl=(x,a=0,b=1)=>x<a?a:x>b?b:x,hy=Math.hypot,ang=(x,y)=>Math.atan2(x,-y),wrap=a=>Math.atan2(Math.sin(a),Math.cos(a)),toward=(a,b,s)=>{const d=wrap(b-a);return Math.abs(d)<s?b:a+Math.sign(d)*s};
const N=4,START={0:[[-2.2,0],[-4.4,4.4],[-5.6,-4.2],[-13,0]],1:[[3.6,-1.0],[5.0,-4.4],[6.0,4.2],[13,0]]}; // the last of each team is the keeper
// clips: {hero:{Shot:{hit,toe,n,p0},Pass:{...},Run:{speed,per},sph:{Ready:[frame][x,y,z,r]...}}}
export class Match{
  constructor(clips,{teams=[['ice','fire','sand','tree'],['lightning','shadow','iron','stone']],level=1,rnd=Math.random}={}){
    this.c=clips;this.rnd=rnd;this.level=level;this.score=[0,0];this.clock=F.len;this.time=0;this.phase='count';this.pt=3.64;this.ev=[];this.golden=false;this.ice=0;this.kick=0;this.scorers=[];this.armed=0;this.buf=null;this.lt=0;
    this.st=[{shots:0,on:0,saves:0,tackles:0,passes:0,poss:0},{shots:0,on:0,saves:0,tackles:0,passes:0,poss:0}];
    for(const T of teams)if(new Set(T).size<T.length)throw Error('One team cannot have the same hero twice'); // user's rule, 2026-12-26: all four of a team are different, goalkeeper included; both teams may have the same hero
    this.p=[];teams.forEach((T,t)=>T.forEach((k,i)=>this.p.push({id:t*N+i,k,team:t,gk:i===N-1,d:t?-1:1,x:0,y:0,vx:0,vy:0,a:0,st:'free',t:0,ph:0,cd:0,no:0,stam:1,en:t?0:i===0?55:30,goals:0,ast:0,won:0,think:0,go:null,slow:0,side:i===1?1:i===2?-1:(t?1:-1),rad:Q*(k==='stone'?.8:k==='tree'?.6:k==='iron'?.5:.45),cut:0,vmax:3.75+.017*STAT[k][0],shot:STAT[k][1],hold:0,dive:null,seen:0})));
    this.act=this.p[0];this.b={x:0,y:0,z:F.br,vx:0,vy:0,vz:0,own:null,last:null,prev:null,to:null,comet:0,shot:null,goal:0,held:false};this.reset(0)}
  say(t,o={}){this.ev.push({t,...o})}
  mates(p){return this.p.filter(q=>q.team===p.team&&q!==p)} opp(p){return this.p.filter(q=>q.team!==p.team)} keeper(t){return this.p[t*N+N-1]}
  field(p){return this.p.filter(q=>q.team===p.team&&q!==p&&!q.gk)} // team-mates without the keeper
  near(p){const b=this.b;return this.field(p).sort((a,c)=>hy(a.x-b.x,a.y-b.y)-hy(c.x-b.x,c.y-b.y))[0]}
  // how good a pass to q is: free, forward, not too far, nobody in the way
  open(p,q){const e=Math.min(...this.opp(q).filter(o=>!o.gk).map(o=>hy(o.x-q.x,o.y-q.y))),L=hy(q.x-p.x,q.y-p.y);return cl(e/3.5)*1.4+cl((q.x-p.x)*p.d/8,-1,1)*.9-(this.block(p,q,p)?1.3:0)-(L<2.6?.8:0)-cl((L-12)/8)*.8}
  best(p){return this.field(p).map(q=>({q,s:this.open(p,q)})).sort((a,c)=>c.s-a.s)[0]}
  reset(team){this.kick=team;for(const p of this.p){const[x,y]=START[p.team][p.id%N],s=p.gk?1:team===p.team?1:1.35;p.x=x*s;p.y=y;if(!p.gk&&p.id%N===0&&team===p.team){p.x=p.d*-1.05;p.y=0}p.vx=p.vy=0;p.a=ang(p.d,0);p.st='free';p.t=0;p.cd=0;p.no=0;p.slow=0;p.hold=0;p.dive=null}
    const b=this.b;Object.assign(b,{x:0,y:0,z:F.br,vx:0,vy:0,vz:0,own:null,last:null,prev:null,to:null,comet:0,shot:null,goal:0,held:false,out:0});b.own=this.p[team*N];this.calm=1.1;this.buf=null;b.ay=0;this.lt=team;if(team===0)this.act=this.p[0]}
  set(p,st){p.st=st;p.t=0}
  // ------------------------------------------------------------ one step
  step(dt,inp){const b=this.b;this.time+=dt;
    if(this.phase==='end'){this.pt-=dt;for(const p of this.p){p.vx*=.9;p.vy*=.9;p.t+=dt}if(!b.own)this.fly(dt);return}
    if(this.phase==='count'){const n=Math.ceil(this.pt-.6);this.pt-=dt;const m=Math.ceil(this.pt-.6);if(m!==n&&m>0)this.say('tick',{n:m});for(const p of this.p)p.t+=dt;if(this.pt<=.6&&!this.go){this.go=1}if(this.pt<=.6){this.phase='play';this.say('whistle')}return}
    if(this.phase==='goal'||this.phase==='out'){this.pt-=dt;for(const p of this.p){p.t+=dt;p.vx*=.93;p.vy*=.93;p.x+=p.vx*dt;p.y+=p.vy*dt;if(p.st==='shot'||p.st==='pass'||p.st==='tackle'){if(p.t>.8)this.set(p,this.phase==='goal'?(p.team===this.goalTeam?'joy':'sad'):'free')}}this.fly(dt);
      if(this.pt<=0){if(this.phase==='goal'){if(this.golden||(this.clock<=0))return this.finish();this.reset(1-this.goalTeam);this.phase='play';this.say('whistle',{short:1})}else{const k=this.keeper(this.outTeam);b.own=k;b.held=true;b.goal=0;b.vx=b.vy=b.vz=0;k.hold=0;this.set(k,'free');this.phase='play'}}return}
    this.calm=Math.max(0,this.calm-dt);if(b.own!==this.p[this.kick*N]||hy(b.x,b.y)>2.2)this.calm=0;this.clock-=dt;if(this.clock<=0&&!this.golden){if(b.own||!b.shot){if(this.score[0]===this.score[1]){this.golden=true;this.clock=F.extra;this.say('golden')}else return this.finish()}else if(this.clock<-1.5)return this.score[0]===this.score[1]?(this.golden=true,this.clock=F.extra,this.say('golden')):this.finish()}
    if(this.golden&&this.clock<=0)return this.finish();
    if(this.clock<10.02&&!this.golden&&Math.ceil(this.clock)!==Math.ceil(this.clock+dt))this.say('tock');
    if(this.ice>0){this.ice-=dt;if(this.ice<=0)this.say('iceEnd')}
    if(b.own)this.st[b.own.team].poss+=dt;
    // powers fill up
    for(const p of this.p)if(!p.gk)p.en=Math.min(100,p.en+dt*(p.team?2.0+.8*this.level:3.6)*(this.clock<20||this.golden?1.8:1));this.armed=Math.max(0,this.armed-dt);
    // the ball is lost: once, the nearest of us takes over. After that only a tap changes the hero
    if(b.own&&b.own.team!==this.lt){this.lt=b.own.team;if(this.lt===1&&!inp.auto){const n=this.p.filter(q=>q.team===0&&!q.gk).sort((a,c)=>hy(a.x-b.x,a.y-b.y)-hy(c.x-b.x,c.y-b.y))[0];if(n!==this.act){this.act=n;this.say('switch')}}}
    if(b.own&&b.own.team===0&&!b.own.gk&&b.own!==this.act){this.act=b.own;this.say('switch')}
    this.input(inp,dt);
    for(const p of this.p){p.t+=dt;p.cd=Math.max(0,p.cd-dt);p.no=Math.max(0,p.no-dt);p.slow=Math.max(0,p.slow-dt);p.cut=Math.max(0,p.cut-dt);let w=null;if(p===this.act&&!inp.auto)w=this.user(p,inp);else if(p.gk)w=this.keep(p,dt);else{w=this.space(p,this.brain(p,dt));if(p.dodge>0){p.dodge-=dt;if(b.own===p){const v=hy(p.vx,p.vy)||1;w={x:-p.vy/v*p.side2+p.vx/v*.25,y:p.vx/v*p.side2+p.vy/v*.25,run:true,k:w.k}}}}this.move(p,w,dt)}
    // a ball that lies where nobody can reach it goes to the nearest keeper
    this.lost=!b.own&&hy(b.vx,b.vy)<1.2&&(Math.abs(b.x)>F.gx?Math.abs(b.y)<3.6:false)?(this.lost||0)+dt:!b.own&&hy(b.vx,b.vy)<.3?(this.lost||0)+dt*.25:0;if(this.lost>.8){this.lost=0;const k=this.keeper(b.x<0?0:1);if(k.st==='free')this.hold(k)}
    this.bump();if(b.own)this.carry(dt);else{this.fly(dt);if(this.phase==='play')this.touch()}}
  finish(){this.phase='end';this.pt=2.5;const w=this.score[0]===this.score[1]?-1:this.score[0]>this.score[1]?0:1;this.win=w;for(const p of this.p){this.set(p,w<0?'free':p.team===w?'joy':'sad')}this.say('end',{w})}
  // ------------------------------------------------------------ the person's buttons
  input(i,dt){const p=this.act,b=this.b,mine=b.own===p;if(i.auto)return;
    if(mine&&i.shoot&&p.st==='free')p.charge=(p.charge||0)+dt/.62;
    if(mine&&p.st==='free'&&p.charge&&(!i.shoot||p.charge>1.35)){const L=hy(i.x,i.y),k=this.keeper(1),ty=L>.3?cl(i.y*2.6,-1,1)*(F.gw-.42):(k.y>0?-1:1)*(F.gw-.55);this.shoot(p,ty,cl(p.charge-.1,0,1.3),0);p.charge=0;i.shoot=false}
    if(!mine)p.charge=0;
    if(i.flick){this.buf={f:i.flick,t:.55};i.flick=null}if(this.buf){this.buf.t-=dt;if(this.buf.t<=0)this.buf=null;else if(mine&&p.st==='free'){const f=this.buf.f;this.buf=null;this.flick(p,f)}else if(!mine&&b.to!==p&&!(b.own&&b.own.team===0)&&p.st==='free'){const f=this.buf.f;this.buf=null;this.tackle(p,f)}}
    if(i.tap){i.tap=false;if(!mine&&!(b.own&&b.own.team===0)){const m=this.near(p);if(m){this.act=m;this.say('switch')}}}
    if(i.pass&&!(b.to===p&&!mine)){i.pass=false;if(mine&&p.st==='free')this.pass(p,this.pick(p,i));else if(!mine&&!(b.own&&b.own.team===0)){const m=this.near(p);if(m){this.act=m;this.say('switch')}}}
    if(i.tackle){i.tackle=false;if(!mine&&p.st==='free'&&!(b.own&&b.own.team===0))this.tackle(p,i)}
    if(i.power){const q=this.p.find(q=>q.team===0&&!q.gk&&q.k===i.power);i.power=0;if(q)this.power(q)}}
  // a swipe with the ball: at the goal it is a shot, at a team-mate a pass
  flick(p,f){const L=hy(f.x,f.y)||1,x=f.x/L,y=f.y/L,c=q=>((q.x+q.vx*.3-p.x)*x+(q.y+q.vy*.3-p.y)*y)/(hy(q.x+q.vx*.3-p.x,q.y+q.vy*.3-p.y)||1),M=this.mates(p).map(q=>({q,c:c(q)-(q.gk?.12:0)})).sort((a,b)=>b.c-a.c)[0],Y=x>.18?p.y+y/x*(F.gx-p.x):99,far=F.gx-p.x,goal=far<19&&Math.abs(Y)<F.gw+1.7+far*.14;
    if(goal&&!(M.c>(p.x>5?.992:.965)&&!M.q.gk&&M.q.x>p.x))return this.shoot(p,cl(Y,-F.gw+.36,F.gw-.36),.12+.86*f.pow,0,f.bend||0);this.pass(p,M.c>.3?M.q:this.best(p).q)}
  pick(p,i){const M=this.mates(p),L=hy(i.x,i.y);if(L>.4){const c=q=>((q.x-p.x)*i.x+(q.y-p.y)*i.y)/(hy(q.x-p.x,q.y-p.y)*L+1e-6),R=M.map(q=>({q,s:c(q)*2.2+(q.gk?-.5:this.open(p,q)*.22),c:c(q)})).sort((a,b)=>b.s-a.s)[0];if(R.c>.25)return R.q}return this.best(p).q}
  power(p){if(p.en<100||this.phase!=='play')return this.say('nopower');if(p.k==='ice'){p.en=0;this.ice=3.6;if(p.st==='free'&&this.b.own!==p)this.set(p,'cast');this.say('ice',{p});for(const q of this.p)if(q.team!==p.team){q.slip=.12+.28*this.rnd()+(q.gk?9:0)}}
    else if(p.k==='fire'){p.en=0;this.armed=7;this.say('armed',{p})}}
  user(p,i){const b=this.b;let x=i.x,y=i.y,L=hy(x,y);if(b.to===p&&!b.own){const m=this.meet(p),q=hy(m.x-p.x,m.y-p.y);if(q>.25){const s=Math.min(1,q/1.2);x=x*.35+(m.x-p.x)/q*s*.9;y=y*.35+(m.y-p.y)/q*s*.9;L=hy(x,y)}}else if(L<.12&&b.own!==p)return this.brain(p,1/60);
    if(L>1){x/=L;y/=L}p.stam=1;return{x,y,run:true}}
  // who wins the ball in a tackle: skill against control, from the front or the side, and not if the other one has just cut away
  win1(p,o){const fx=Math.sin(o.a),fy=-Math.cos(o.a),d=hy(p.x-o.x,p.y-o.y)||1,f=((p.x-o.x)*fx+(p.y-o.y)*fy)/d,me=p===this.act&&!this.auto;let c=(me?.82:p.team?.46+.13*this.level:.56)+(STAT[p.k][2]-STAT[o.k][3])*.0045;if(f<-.35)c*=.55;if(o.cut>0)c*=.3;if(this.time-(o.got||0)<.45)c*=1.2;return cl(c,.05,.88)}
  // ------------------------------------------------------------ running
  move(p,w,dt){const slip=this.ice>0&&p.team===1;if(p.slip>0&&slip){p.slip-=dt;if(p.slip<=0){if(p.st==='free'||p.st==='tackle'){this.set(p,'fall');if(this.b.own===p)this.loose(p,p.vx*.7,p.vy*.7);this.say('slip',{p})}}}
    let vx=0,vy=0,acc=slip?5:26;
    if(p.st==='free'){const run=w.run&&p.stam>.02,V=p.vmax*(run?1.22:1)*(this.b.own===p?.93:1)*(p.slow>0?.45:1)*(p.charge?.62:1)*(w.k||1)*(p.gk?.8:1);p.stam=cl(p.stam+dt*(run&&hy(w.x,w.y)>.3?-.30:.17));vx=w.x*V;vy=w.y*V;p.run=run;const L=hy(w.x,w.y);if(this.b.own===p&&L>.5&&hy(p.vx,p.vy)>2.4&&p.cut<=0&&Math.abs(wrap(ang(w.x,w.y)-ang(p.vx,p.vy)))>.9)p.cut=.40;const face=w.face!=null?w.face:L>.15?ang(w.x,w.y):null;if(face!=null)p.a=toward(p.a,face,dt*(slip?4:this.b.own===p?9.5:12))}
    else if(p.st==='shot'||p.st==='pass'){vx=p.vx*.2;vy=p.vy*.2;acc=9;if(p.aim!=null&&p.t<p.at)p.a=toward(p.a,p.aim,dt*11);if(!p.done&&p.t>=p.at)this.release(p);if(p.t>p.end)this.set(p,'free')}
    else if(p.st==='tackle'){const s=p.t<.30?p.vmax*1.55:p.vmax*1.55*cl(1-(p.t-.30)/.28);p.vx=Math.sin(p.a)*s;p.vy=-Math.cos(p.a)*s;vx=p.vx;vy=p.vy;const b=this.b,fx=p.x+Math.sin(p.a)*.95*Q,fy=p.y-Math.cos(p.a)*.95*Q;
      if(!p.done&&p.t>.05&&p.t<.46&&b.z<.8&&(!b.own||(b.own.team!==p.team&&!b.held))&&Math.min(hy(b.x-fx,b.y-fy),hy(b.x-p.x,b.y-p.y))<.60*Q&&(!b.own||b.own.st!=='shot')&&(!b.own||this.rnd()<this.win1(p,b.own)||(p.done=2,p.cd=2.1,this.say('miss',{p,v:b.own,cut:b.own.cut>0}),false))){p.done=1;const v=b.own;this.loose(p,Math.sin(p.a)*3.2,-Math.cos(p.a)*3.2);if(v){v.no=.75;v.slow=.7;p.won++;this.st[p.team].tackles++;p.en=Math.min(100,p.en+14);this.say('steal',{p,v})}p.no=.18}if(p.t>(p.done===1?.98:1.30))this.set(p,'free')}
    else if(p.st==='fall'){acc=2.2;if(p.t>1.75)this.set(p,'free')}
    else if(p.st==='sink'){p.vx=p.vy=0;acc=99;if(p.t>.95){const g=p.tgt,b=this.b,hit=b.own===g&&!b.held;p.x=(hit?g.x:b.x)-g.d*.9;p.y=(hit?g.y:b.y)+.2;p.a=ang(p.d,0);this.set(p,'free');p.no=.1;if(hit){this.loose(p,0,0);b.own=p;b.last=p;g.no=.8;g.slow=.6;this.st[p.team].tackles++;p.won++}this.say('rise',{p,hit})}}
    else if(p.st==='cast'){acc=30;if(p.t>.55)this.set(p,'free')}
    else if(p.st==='dive'){const D=p.dive;p.x+=0;vy=0;p.vx=0;acc=99;const u=p.t*D.rate;p.vy=u<.72&&u>.12?D.v:0;vy=p.vy;if(D.f+u*30>=74){const e=this.c[p.k].ends[D.m],q=this.rot(e,p.a);p.x+=q[0];p.y+=q[1];this.set(p,'free')}}
    if(p.st!=='tackle'&&p.st!=='dive'){const ex=vx-p.vx,ey=vy-p.vy,e=hy(ex,ey),m=acc*dt;if(e<=m){p.vx=vx;p.vy=vy}else{p.vx+=ex/e*m;p.vy+=ey/e*m}}
    p.x+=p.vx*dt;p.y+=p.vy*dt;const v=hy(p.vx,p.vy),R=this.c[p.k].Run;p.v=v;p.amp=Math.min(1,.30+v/6.2);p.ph+=dt*Math.min(1.65,v/(R.speed*p.amp))/R.per;this.fence(p)}
  fence(p){const X=16.7,Y=10.9,r=3.6,m=p.rad*.4,ax=Math.abs(p.x),ay=Math.abs(p.y),lim=ay<F.gw+.7?F.gx-.35:X;if(ax>lim)p.x=Math.sign(p.x)*lim;if(ay>Y)p.y=Math.sign(p.y)*Y;const qx=Math.abs(p.x)-(X-r),qy=Math.abs(p.y)-(Y-r);if(qx>0&&qy>0){const q=hy(qx,qy);if(q>r){p.x-=Math.sign(p.x)*qx*(1-r/q);p.y-=Math.sign(p.y)*qy*(1-r/q)}}}
  bump(){const P=this.p;for(let i=0;i<P.length;i++)for(let j=i+1;j<P.length;j++){const a=P[i],b=P[j];if(a.st==='sink'||b.st==='sink')continue;const dx=b.x-a.x,dy=b.y-a.y,q=hy(dx,dy)||.01,m=a.rad+b.rad;if(q<m){const s=(m-q)/q,wa=a.st==='dive'?0:b.st==='dive'?1:a.gk?.25:b.gk?.75:.5;a.x-=dx*s*wa;a.y-=dy*s*wa;b.x+=dx*s*(1-wa);b.y+=dy*s*(1-wa)}}}
  rot([x,y],a){const c=Math.cos(a),s=Math.sin(a);return[x*c-y*s,x*s+y*c]}
  // ------------------------------------------------------------ ball at the boot, in the hands
  carry(dt){const b=this.b,p=b.own;if(b.held){const u=p.st==='dive'?Math.min(74,Math.floor(p.dive.f+p.t*p.dive.rate*30)):0,S=this.c[p.k].sph[p.st==='dive'?p.dive.m:'Ready'],h=S[Math.min(u,S.length-1)].hands,m=[(h[0][0]+h[1][0])/2,(h[0][1]+h[1][1])/2],q=this.rot(m,p.a);const tx=p.x+q[0],ty=p.y+q[1],tz=Math.max(F.br,(h[0][2]+h[1][2])/2),k=1-Math.exp(-22*dt);b.vx=b.vy=b.vz=0;b.x+=(tx-b.x)*k;b.y+=(ty-b.y)*k;b.z+=(tz-b.z)*k;return}
    let l;if((p.st==='shot'||p.st==='pass')&&!p.done)l=this.c[p.k][p.st==='shot'?'Shot':'Pass'].ball;else{const u=p.ph%1,m=Math.min(1,(p.v||0)/4);l=[-.10*Q,-Q*(.72+.23*m+.34*m*4*u*(1-u)+(p.k==='stone'?.25:0))]}
    const q=this.rot(l,p.a),k=1-Math.exp(-(p.st==='free'?16:20)*dt),x=b.x,y=b.y;b.x+=(p.x+q[0]-b.x)*k;b.y+=(p.y+q[1]-b.y)*k;b.z+=(F.br-b.z)*k;b.vx=(b.x-x)/dt;b.vy=(b.y-y)/dt;b.vz=0;
    {const qx=Math.abs(b.x)-(F.hx-F.r),qy=Math.abs(b.y)-(F.hy-F.r),R=F.r-F.br;if(qx>0&&qy>0){const q=hy(qx,qy);if(q>R){b.x-=Math.sign(b.x)*qx*(1-R/q);b.y-=Math.sign(b.y)*qy*(1-R/q)}}else{if(qx>R)b.x=Math.sign(b.x)*(F.hx-F.br);if(qy>R)b.y=Math.sign(b.y)*(F.hy-F.br)}}
    if(this.box(b)){const s=Math.sign(b.x);b.x=Math.min(Math.abs(b.x),F.gx-.1)*s}
    // walked into a keeper: he takes it
    const g=this.keeper(1-p.team);if(!p.gk&&g.st==='free'&&g.slowk!==1&&hy(b.x-g.x,b.y-g.y)<g.rad+.42*Q&&g.cd<=0&&!(this.ice>0&&g.team===1)){p.no=.6;p.slow=.4;this.hold(g);this.st[g.team].saves++;this.say('save',{p:g,catch:1})}}
  box(b){return Math.abs(b.x)>F.gx&&Math.abs(b.y)<F.gw+.1}
  loose(p,vx,vy,vz=0){const b=this.b;b.prev=b.last;b.last=p;b.own=null;b.held=false;b.vx=vx;b.vy=vy;b.vz=vz;b.shot=null;b.to=null;b.comet=0}
  hold(k){const b=this.b;b.own=k;b.held=true;b.shot=null;b.to=null;b.comet=0;k.hold=0;b.last=k}
  aimAt(p,x,y){return ang(x-p.x,y-p.y)}
  shoot(p,ty,ch,comet,bend=0){if(p.team===0&&this.armed>0){this.armed=0;comet=1;this.say('comet',{p})}const c=this.c[p.k].Shot;p.aim=this.aimAt(p,F.gx*p.d,ty);p.done=0;p.at=.25;p.from=c.hit/30-.25;p.end=.25+.50;p.kick={ty,ch,comet,bend};this.set(p,'shot')}
  pass(p,m){if(!m)return;const c=this.c[p.k].Pass;p.done=0;p.at=.20;p.from=c.hit/30-.20;p.end=.20+.30;p.mate=m;p.aim=this.aimAt(p,m.x+m.vx*.3,m.y+m.vy*.3);this.set(p,'pass')}
  release(p){p.done=1;const b=this.b;if(b.own!==p)return;const e=this.level;
    if(p.st==='shot'){const{ty,ch,comet,bend}=p.kick,X=F.gx*p.d,dx=X-b.x,dy=ty-b.y,q=hy(dx,dy),press=Math.min(1,Math.max(0,1.6-Math.min(...this.opp(p).map(o=>hy(o.x-p.x,o.y-p.y))))),ai=p!==this.act||this.auto,sp=comet?28:15.2+p.shot*.045+3.2*Math.min(1,ch),n=(ai&&p.team===1?.064-.013*this.level:.020)+(80-p.shot)*.0005+.03*press+.0016*q,g=()=>(this.rnd()+this.rnd()+this.rnd()-1.5)*1.15;let tz=comet?.8:.30+1.48*Math.min(ch,1)+Math.max(0,ch-1)*4.2;const t=q/sp,a=Math.atan2(dy,dx)+(comet?0:g()*n);tz+=comet?0:g()*n*q*.45;b.own=null;b.held=false;b.prev=b.last&&b.last.team===p.team&&b.last!==p?b.last:b.prev;b.last=p;b.vx=Math.cos(a)*sp;b.vy=Math.sin(a)*sp;b.vz=(tz-b.z+.5*F.g*t*t)/t;b.ay=bend*Math.min(16,3.8/(t*t));b.vy-=.5*b.ay*t;b.shot={p,t:0,seen:0};b.to=null;b.comet=comet?1:0;p.no=.4;this.st[p.team].shots++;this.say('kick',{p,v:sp,comet,x:b.x,y:b.y})}
    else{const m=p.mate,q0=hy(m.x-b.x,m.y-b.y),sp=cl(6.5+q0*.92,8,17),t=q0/sp,x=m.x+m.vx*t*.75+m.d*.4,y=m.y+m.vy*t*.75,dx=x-b.x,dy=y-b.y,q=hy(dx,dy)||1,lob=p.gk||this.block(b,{x,y},p)?1:0,n=(this.rnd()-.5)*(.012+.0016*(100-STAT[p.k][3])),a=Math.atan2(dy,dx)+n;b.own=null;b.held=false;b.prev=b.last;b.last=p;const T=q/(sp*.95);b.vx=Math.cos(a)*sp;b.vy=Math.sin(a)*sp;b.vz=lob?Math.min(6,(.4-b.z+.5*F.g*T*T)/T):.6;b.shot=null;b.to=m;b.comet=0;p.no=.35;this.st[p.team].passes++;if(p.team===0&&!m.gk&&!this.auto)this.act=m;this.say('pass',{p,x:b.x,y:b.y})}}
  block(a,m,p,w=1.0){const dx=m.x-a.x,dy=m.y-a.y,L=hy(dx,dy)||1;return this.opp(p).some(o=>{const u=((o.x-a.x)*dx+(o.y-a.y)*dy)/L;return u>.6&&u<L-.6&&Math.abs((o.x-a.x)*dy-(o.y-a.y)*dx)/L<w&&!o.gk})}
  tackle(p,i){if(p.cd>0)return;p.done=0;const b=this.b,L=i?hy(i.x,i.y):0,q=hy(b.x-p.x,b.y-p.y);p.a=q<3.4?this.aimAt(p,b.x+b.vx*.14,b.y+b.vy*.14):L>.3?ang(i.x,i.y):p.a;p.cd=1.35;this.set(p,'tackle');this.say('slide',{p})}
  // ------------------------------------------------------------ ball in flight
  fly(dt){const b=this.b,n=Math.max(1,Math.ceil(hy(b.vx,b.vy,b.vz)*dt/.14)),h=dt/n;if(b.shot)b.shot.t+=dt;for(let i=0;i<n&&!b.own;i++){const px=b.x,py=b.y,pz=b.z;if(b.shot&&b.ay)b.vy+=b.ay*h;b.vz-=F.g*h*(b.comet?.5:1);b.x+=b.vx*h;b.y+=b.vy*h;b.z+=b.vz*h;
      if(b.z<F.br){b.z=F.br;if(b.vz<-1.1){this.say('bounce',{v:-b.vz});b.vz*=-.56;b.vx*=.93;b.vy*=.93}else b.vz=0}
      if(b.z<=F.br+.01){const v=hy(b.vx,b.vy),s=Math.max(0,v-(1.5+v*.42)*h)/(v||1);b.vx*=s;b.vy*=s}else{const s=1-.06*h;b.vx*=s;b.vy*=s}
      if(this.phase==='play'||this.phase==='out')this.saveTest(px,py);if(b.own)return;this.frame(px,py,pz);if(!b.goal)this.wall();}
    if(b.shot&&(hy(b.vx,b.vy)<5||b.shot.t>2.2))b.shot=null}
  frame(px,py,pz){const b=this.b,s=Math.sign(b.x)||1,ax=Math.abs(b.x),R=F.br+.075;
    if(b.goal){const D=F.gx+F.deep-Math.max(0,b.z-.3)*.28;if(ax>D-F.br){b.x=s*(D-F.br);b.vx*=-.12;b.vy*=.5;b.vz*=.5}if(ax<F.gx+F.br&&b.vx*s<0){b.vx*=-.2}if(Math.abs(b.y)>F.gw-F.br){b.y=Math.sign(b.y)*(F.gw-F.br);b.vy*=-.2;b.vx*=.6}if(b.z>F.gh-F.br){b.z=F.gh-F.br;b.vz*=-.2}return}
    for(const y of[-F.gw,F.gw]){const dx=b.x-s*F.gx,dy=b.y-y,q=hy(dx,dy);if(q<R&&b.z<F.gh+.1){const nx=dx/q,ny=dy/q,v=b.vx*nx+b.vy*ny;b.x=s*F.gx+nx*R;b.y=y+ny*R;if(v<0){b.vx-=1.72*v*nx;b.vy-=1.72*v*ny;this.say('post',{v:-v});b.shot=null;b.comet=0}}}
    {const dx=b.x-s*F.gx,dz=b.z-F.gh,q=hy(dx,dz);if(q<R&&Math.abs(b.y)<F.gw){const nx=dx/q,nz=dz/q,v=b.vx*nx+b.vz*nz;b.x=s*F.gx+nx*R;b.z=F.gh+nz*R;if(v<0){b.vx-=1.72*v*nx;b.vz-=1.72*v*nz;this.say('post',{v:-v});b.shot=null;b.comet=0}}}
    if(ax>F.gx&&Math.abs(px)<=F.gx&&Math.abs(b.y)<F.gw&&b.z<F.gh&&this.phase==='play')return this.goal(s);
    if(ax>F.gx+.02&&ax<F.gx+F.deep+F.br&&Math.abs(b.y)<F.gw+F.br&&b.z<F.gh+.1){if(pz>F.gh){b.z=F.gh+.12;b.vz=Math.abs(b.vz)*.3}else if(Math.abs(py)>=F.gw){b.y=Math.sign(py)*(F.gw+F.br+.02);b.vy*=-.3}else if(Math.abs(px)>F.gx+F.deep){b.x=s*(F.gx+F.deep+F.br+.02);b.vx*=-.3}else{b.x=s*(F.gx-.02);b.vx*=-.2}}}
  wall(){const b=this.b,qx=Math.abs(b.x)-(F.hx-F.r),qy=Math.abs(b.y)-(F.hy-F.r);let d,nx,ny;if(qx>0&&qy>0){const q=hy(qx,qy);d=q-F.r;nx=qx/q*Math.sign(b.x);ny=qy/q*Math.sign(b.y)}else if(qx>qy){d=qx-F.r;nx=Math.sign(b.x);ny=0}else{d=qy-F.r;nx=0;ny=Math.sign(b.y)}
    if(d>-F.br){if(b.out||b.z>F.wall+.1){if(this.phase==='play'&&d>.1){this.phase='out';this.pt=1.15;this.outTeam=b.last?1-b.last.team:b.x>0?1:0;b.shot=null;b.out=1;this.say('out')}if(d>1.6){b.vx*=.4;b.vy*=.4;b.x-=nx*(d-1.6);b.y-=ny*(d-1.6)}return}b.x-=nx*(d+F.br);b.y-=ny*(d+F.br);const v=b.vx*nx+b.vy*ny;if(v>0){b.vx-=1.62*v*nx;b.vy-=1.62*v*ny;if(v>2)this.say('board',{v});b.shot=null}}}
  goal(s){const b=this.b,t=s>0?0:1;b.goal=1;this.score[t]++;this.goalTeam=t;this.phase='goal';this.pt=4.2;const sc=b.last&&b.last.team===t?b.last:null;if(sc){sc.goals++;sc.en=Math.min(100,sc.en+10);if(b.prev&&b.prev!==sc&&b.prev.team===t&&!b.prev.gk)b.prev.ast++;this.st[t].on++}this.scorer=sc||this.p[t*N];const at=Math.round(F.len-this.clock);this.scorers.push({k:sc?sc.k:null,t,at:this.golden?F.len:at});for(const p of this.p)if(p.st==='free'||p.st==='cast'||p.st==='sink')this.set(p,p.team===t?'joy':'sad');this.ice=0;b.shot=null;b.comet=0;this.say('goal',{team:t,p:this.scorer,own:!sc})}
  // a keeper's body, hand by hand, as it is drawn
  saveTest(px,py){const b=this.b;for(const k of[this.keeper(0),this.keeper(1)]){if(k.no>0||hy(b.x-k.x,b.y-k.y)>4.2||(b.last===k&&b.to))continue;const C=this.c[k.k].sph,D=k.st==='dive',S=C[D?k.dive.m:'Ready'],f=D?Math.min(S.length-1,Math.floor(k.dive.f+k.t*k.dive.rate*30)):0,q=this.rot([b.x-k.x,b.y-k.y],-k.a);
      for(const s of S[f].all){const dx=q[0]-s[0],dy=q[1]-s[1],dz=b.z-s[2],r=s[3]+F.br*.9,d=hy(dx,dy,dz);if(d>r)continue;const v=hy(b.vx,b.vy,b.vz),hand=s[4];if(b.comet&&(hand||this.rnd()<.6)){b.vx*=.8;k.no=1;k.slow=1;this.say('burn',{p:k});return}
        const shot=b.shot&&b.shot.p.team!==k.team;k.no=.12;if(shot){this.st[k.team].saves++;this.st[1-k.team].on++}
        if(v<10.5||(hand&&this.rnd()<cl(1.35-v/21,.05,.9))){this.hold(k);this.say('save',{p:k,catch:1});return}
        const n=this.rot([dx/d,dy/d],k.a),nz=dz/d;const vn=b.vx*n[0]+b.vy*n[1]+b.vz*nz;if(vn<0){b.vx-=1.38*vn*n[0];b.vy-=1.38*vn*n[1];b.vz-=1.38*vn*nz}b.vx*=.52;b.vy=b.vy*.52+(b.y-k.y>0?1:-1)*2.4;b.vz=Math.max(b.vz*.4,1.8);if(b.vx*k.d<1.6)b.vx=k.d*(1.6+2*this.rnd());b.last=k;b.shot=null;b.to=null;this.say('save',{p:k,v});return}}}
  // ------------------------------------------------------------ who takes a free ball
  touch(){const b=this.b,v=hy(b.vx,b.vy);if(b.own)return;let best=null,bd=9;for(const p of this.p){if(p.no>0||(p.st!=='free'&&p.st!=='cast'&&!(p.st==='tackle'&&p.done)))continue;const X=p.x+Math.sin(p.a)*.45*Q,Y=p.y-Math.cos(p.a)*.45*Q,q=Math.min(hy(b.x-X,b.y-Y),hy(b.x-p.x,b.y-p.y));if(p.gk){if(b.last===p&&b.to)continue;const area=Math.abs(p.x-b.x)<2&&Math.abs(b.x)>9&&Math.abs(b.y)<5.5;if(area&&q<1.05*Q&&b.z<2.2*Q&&v<9){this.hold(p);this.say('catch',{p});return}continue}
      const own=b.to===p,r=Q*(own?1.05:.78);if(b.z>(own?1.7:1.15))continue;if(q<r&&q<bd){if(b.shot&&b.shot.p.team!==p.team&&v>11){if(q<p.rad+.02){b.vx*=-.25+this.rnd()*.3;b.vy=b.vy*.4+(this.rnd()-.5)*6;b.vz=2+2*this.rnd();b.shot=null;b.comet=0;b.last=p;p.no=.3;this.say('body',{p});return}continue}if(b.shot&&b.shot.p.team===p.team)continue;if(!own&&v>12.5&&this.rnd()>.12)continue;best=p;bd=q}}
    if(best){const p=best;if(b.last!==p){b.prev=b.last&&b.last.team===p.team?b.last:null}b.own=p;b.held=false;b.last=p;b.to=null;b.shot=null;p.got=this.time;p.think=.25+.2*this.rnd();this.say('take',{p})}}
  meet(p){const b=this.b;let x=b.x,y=b.y,vx=b.vx,vy=b.vy;for(let t=0;t<1.6;t+=.1){if(hy(x-p.x,y-p.y)<p.vmax*1.1*t+.3)break;x+=vx*.1;y+=vy*.1;vx*=.955;vy*=.955}return{x:cl(x,-16.2,16.2),y:cl(y,-10.4,10.4)}}
  // team-mates keep a few steps between them, unless one goes for the ball
  space(p,w){const b=this.b;if(p.press||b.own===p||b.to===p||(!b.own&&hy(b.x-p.x,b.y-p.y)<4))return w;let x=w.x,y=w.y;for(const q of this.field(p)){const dx=p.x-q.x,dy=p.y-q.y,d=hy(dx,dy)||.01;if(d<3){const k=(3-d)/3*1.3;x+=dx/d*k;y+=(Math.abs(dy)<.15?(p.id>q.id?1:-1):dy/d)*k}}const L=hy(x,y);return L<.12?w:{...w,x:L>1?x/L:x,y:L>1?y/L:y}}
  // ------------------------------------------------------------ computer players
  brain(p,dt){const b=this.b,o=b.own,G=F.gx*p.d,lead=this.score[p.team]-this.score[1-p.team],lv=p.team===1?cl(.885+.095*this.level-.03*lead,.76,1.09):1,go=(x,y,run,k=1)=>{const q=hy(x-p.x,y-p.y);if(q<.3)return{x:0,y:0,face:this.aimAt(p,b.x,b.y),k};const s=Math.min(1,q/1.1);return{x:(x-p.x)/q*s,y:(y-p.y)/q*s,run,k}};
    if(p.team===1&&p.en>=100&&p.st==='free'&&this.phase==='play'&&!(this.ice>0)){
      if(p.k==='lightning'&&o===p&&this.opp(p).some(q=>!q.gk&&hy(q.x-p.x,q.y-p.y)<2.3)&&p.x*p.d<8){const x0=p.x,y0=p.y,x=p.x+p.d*4.4,y=cl(p.y*.7+(this.rnd()-.5)*3,-7,7);if(!this.p.some(q=>q!==p&&hy(q.x-x,q.y-y)<1.5)){p.en=0;p.x=x;p.y=y;this.b.x+=x-x0;this.b.y+=y-y0;p.a=ang(p.d,0);p.think=.5;p.got=this.time;this.say('blink',{p,x0,y0})}}
      else if(p.k==='shadow'&&o&&o.team===0&&!o.gk&&o.st==='free'&&this.time-(o.got||0)>.6&&hy(o.x-p.x,o.y-p.y)<9){p.en=0;p.tgt=o;this.set(p,'sink');this.say('sink',{p});return{x:0,y:0}}}
    if(o===p){p.think-=dt;const K=this.keeper(1-p.team),dg=hy(G-p.x,p.y),near=this.opp(p).filter(q=>!q.gk&&q.st!=='fall').map(q=>({q,d:hy(q.x-p.x,q.y-p.y)})).sort((a,c)=>a.d-c.d)[0]||{d:9},B=this.best(p),m=B&&B.q;
      if(p.st==='free'&&p.think<=0){p.think=.16+.12*this.rnd();const press=near.d<2.1,side=[1,-1].filter(c=>!this.block(p,{x:G,y:c*(F.gw-.6)},p,.72)),lane=side.length,face=Math.cos(wrap(p.a-ang(G-p.x,-p.y)));
        if(dg<10&&face>.1&&this.rnd()<((dg<5.5?.8:dg<7.5?.5:.2)+(press?.12:0))*(lane?1:.12)){let c=this.rnd()<.8?(K.y>0?-1:1):(K.y>0?1:-1);if(lane===1)c=side[0];this.shoot(p,c*(F.gw-.38-.5*this.rnd()),this.rnd()<.6?.12+.3*this.rnd():.6+.42*this.rnd(),0);return{x:0,y:0}}
        const open=m&&B.s>.55&&!this.block(p,m,p)&&hy(m.x-p.x,m.y-p.y)>3,better=m&&(G-m.x)*p.d<(G-p.x)*p.d-1;if(open&&(press?this.rnd()<.42:better&&this.rnd()<.14)){this.pass(p,m);return{x:0,y:0}}}
      let x=G-p.d*1.5-p.x,y=(p.x*p.d>4?0:p.side*2.5)-p.y;if(Math.abs(p.x)>12&&Math.abs(p.y)>3){x=Math.sign(p.x)*10.5-p.x;y=p.y*.45-p.y}let q=hy(x,y)||1;x/=q;y/=q;for(const e of this.opp(p)){if(e.gk)continue;const ex=e.x-p.x,ey=e.y-p.y,eq=hy(ex,ey);if(eq<4.2&&ex*x+ey*y>0){const s=(ex*y-ey*x)>0?1:-1,k=(4.2-eq)/4.2*1.5;x+=-y*-s*k;y+=x*-s*k}}if(Math.abs(p.y)>8.5)y-=Math.sign(p.y)*.9;q=hy(x,y)||1;return{x:x/q,y:y/q,run:near.d<3&&p.stam>.35,k:lv}}
    const M=this.field(p).filter(q=>q.st!=='fall'),user=!this.auto?this.act:null;
    if(b.to===p&&!o){const m=this.meet(p);return go(m.x,m.y,true)}
    if(!o){const m=this.meet(p),dm=hy(m.x-p.x,m.y-p.y),mm=Math.min(99,...M.map(q=>hy(m.x-q.x,m.y-q.y)-(q===user?.6:0)));if(b.to&&b.to.team===p.team&&b.to!==p)return this.support(p,go,b.to);if(dm<=mm)return go(m.x,m.y,dm>2,lv);return this.cover(p,go,lv)}
    if(o.team===p.team)return this.support(p,go,o);
    if(this.calm>0&&p.team!==this.kick)return{x:0,y:0,face:this.aimAt(p,b.x,b.y)};
    // press the ball or cover
    const dm=hy(b.x-p.x,b.y-p.y),mine=!M.some(q=>{const d=hy(b.x-q.x,b.y-q.y);return q===user?dm>=d-2.5:dm>d+(p.press?.8:0)-(q.press&&!p.press?.8:0)});p.press=mine;if(o.gk)return this.cover(p,go,lv);
    if(mine){const gx=-G,ux=gx-b.x,uy=-b.y,u=hy(ux,uy)||1,wait=p.seen<(p.team?1.0-.25*this.level:.8),k=wait?2.5:.35;p.seen=dm<3.3?p.seen+dt:Math.max(0,p.seen-dt);if(p===user)p.seen=0;if(dm<1.75&&p.cd<=0&&p.st==='free'&&this.time-(o.got||0)>1.0&&o.st==='free'&&!wait&&this.rnd()<dt*(p.team===1?.5+.55*this.level:.8)){this.tackle(p);p.cd=2.6+1.6*this.rnd();p.seen=0;if(o!==this.act||this.auto){if(this.rnd()<.10+.14*(o.team?this.level:1))o.dodge=.34,o.side2=this.rnd()<.5?-1:1}}return go(b.x+ux/u*k+o.vx*.18,b.y+uy/u*k+o.vy*.18,dm>3.2&&p.stam>.3,lv)}p.seen=0;return this.cover(p,go,lv)}
  // two help the one with the ball: one goes forward and wide, the other stays behind on the other side, so there is always a safe pass
  support(p,go,o){const d=p.d,t=this.time*.35+p.id,S=this.field(p).filter(q=>q!==o&&(this.auto||q!==this.act)),q=S[0],far=!q||(p.x-q.x)*d+(p.lead?1.2:-1.2)>0;p.lead=far;let s=Math.abs(o.y)>1.2?-Math.sign(o.y):p.side;if(!far)s=-s;p.side=s;
    const x=cl(o.x+d*(far?5.6+1.4*Math.sin(t):-1.4+1.2*Math.sin(t)),-11,11.8),y=cl(far?s*(4.6+1.2*Math.sin(t*1.7)):o.y+s*5.2,-7.6,7.6);return go(x,y,hy(x-p.x,y-p.y)>4&&p.stam>.4)}
  // without the ball: each defender takes the rival that costs the team the fewest steps
  cover(p,go,lv){const b=this.b,g=-F.gx*p.d,A=this.opp(p).filter(q=>!q.gk&&q!==b.own).sort((a,c)=>Math.abs(a.x-g)-Math.abs(c.x-g)),q=this.field(p).filter(f=>!f.press&&f.st!=='fall'&&(this.auto||f!==this.act))[0],D=(f,r)=>hy(f.x-r.x,f.y-r.y);let r=A[0];if(A.length>1&&q){const k=D(p,A[0])+D(q,A[1])-(p.mark===A[0]?1.5:0),l=D(p,A[1])+D(q,A[0])-(p.mark===A[1]?1.5:0);r=k<l||(k===l&&p.id<q.id)?A[0]:A[1]}else if(A.length>1&&p.mark&&A.includes(p.mark)&&D(p,p.mark)<D(p,A[0])-2)r=p.mark;p.mark=r;
    let x=r.x*.62+g*.38*.9,y=r.y*.66;x=x*.8+(b.x*.5+g*.5)*.2;{const ex=x-b.x,ey=y-b.y,q=hy(ex,ey)||1;if(q<3.6){x=b.x+ex/q*3.6;y=b.y+ey/q*3.6}}return go(cl(x,-12.5,12.5),y,hy(x-p.x,y-p.y)>4.5,lv)}
  keep(k,dt){const b=this.b,g=-F.gx*k.d,o=b.own,stand={x:0,y:0,face:ang(b.x-k.x,b.y-k.y)};
    if(o===k){k.hold+=dt;if(k.st!=='free')return stand;const f=this.mates(k).filter(q=>!q.gk).sort((a,c)=>Math.min(...this.opp(c).map(e=>hy(e.x-c.x,e.y-c.y)))-Math.min(...this.opp(a).map(e=>hy(e.x-a.x,e.y-a.y))))[0];const face=this.aimAt(k,f.x,f.y);if(k.hold>1.0){this.pass(k,f);k.hold=-9}return{x:0,y:0,face}}
    const slip=this.ice>0&&k.team===1,S=b.shot;
    if(S&&S.p.team!==k.team&&!o&&b.vx*k.d<0){S.seen+=dt;const T=(k.x-b.x)/b.vx,y=b.y+b.vy*T+.25*(b.ay||0)*T*T,z=b.z+b.vz*T-.5*F.g*T*T,dy=y-k.y,react=(k.k==='stone'?.17:.15)+Math.max(0,90-STAT[k.k][4])*.0032+(slip?.22:0)+(k.team===1?.03*(1-this.level):0)+(b.comet?.1:0);
      if(T>0&&S.seen>react&&k.st==='free'&&Math.abs(y)<F.gw+.9&&z<F.gh+.8){const w=k.rad*.75;if(Math.abs(dy)>w&&T<.62){const left=dy*k.d>0,m=left?'Dive_L':'Dive_R',f=5,peak=17,rate=cl((peak-f)/30/Math.max(T,.05),1.0,1.75);k.dive={m,f,rate,v:Math.sign(dy)*cl((Math.abs(dy)-Q*(k.k==='stone'?1.25:1.15))/Math.max(T,.15),0,k.k==='stone'?2.3:3.0)};k.a=ang(k.d,0);this.set(k,'dive');this.say('dive',{p:k});return stand}return{x:0,y:cl(dy*2.2,-1,1),face:ang(k.d,0)}}return{...stand,y:0}}
    if(!o&&!S&&!b.to&&Math.abs(b.x-g)<5&&Math.abs(b.y)<4.5&&hy(b.vx,b.vy)<8){const q=hy(b.x-k.x,b.y-k.y),r=Math.min(...this.opp(k).map(e=>hy(e.x-b.x,e.y-b.y)));if(q<r+.6){return{x:(b.x-k.x)/(q||1),y:(b.y-k.y)/(q||1),run:true}}}
    const q=hy(b.x-g,b.y)||1,out=1.15+cl((9-q)/5)*1.25*(o&&o.team!==k.team?1:.4),tx=g+(b.x-g)/q*out,ty=cl(b.y/q*out*1.15,-1.5,1.5),dx=tx-k.x,dy=ty-k.y,L=hy(dx,dy);if(L<.12)return stand;const s=Math.min(1,L/.6)*.62;return{x:dx/L*s,y:dy/L*s,face:ang(b.x-k.x,b.y-k.y)}}
}
// what the match needs to know about each hero, read from the same file as the pictures
export function readClips(H,get){const C={};const mul=(a,b)=>[a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1],a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0],a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3],a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]],turn=(q,v)=>{const[x,y,z,w]=q,tx=2*(y*v[2]-z*v[1]),ty=2*(z*v[0]-x*v[2]),tz=2*(x*v[1]-y*v[0]);return[v[0]+w*tx+y*tz-z*ty,v[1]+w*ty+z*tx-x*tz,v[2]+w*tz+x*ty-y*tx]};
  for(const h of H){const c=C[h.k]={},n=h.names.length,ix=Object.fromEntries(h.names.map((q,i)=>[q,i]));for(const m of['Shot','Pass']){const M=h.mv[m],p=M.p[M.hit];c[m]={hit:M.hit,n:M.p.length,ball:[M.toe[0]-p[0],M.toe[1]-p[1]-F.br*.72]}}c.Run={speed:h.mv.Run.speed,per:h.mv.Run.p.length/30};c.ends={};c.sph={};
    for(const m of['Ready','Dive_L','Dive_R']){const M=h.mv[m],Q=ArrayBuffer.isView(M.q)?M.q:get(M.q),N=M.p.length;c.ends[m]=M.p[N-1];c.sph[m]=[];for(let f=0;f<(m==='Ready'?1:N);f++){const G=[];for(let i=0;i<n;i++){const o=(f*n+i)*4,s=1/Math.hypot(Q[o],Q[o+1],Q[o+2],Q[o+3]),q=[Q[o]*s,Q[o+1]*s,Q[o+2]*s,Q[o+3]*s],a=h.par[i];if(a<0)G.push([q,h.J[i].map((v,j)=>v+M.p[f][j])]);else{const g=G[a],r=turn(g[0],h.J[i].map((v,j)=>v-h.J[a][j]));G.push([mul(g[0],q),r.map((v,j)=>v+g[1][j])])}}
      const all=h.sph.map(([b,x,y,z,r])=>{const g=G[b],v=turn(g[0],[x,y,z]);return[v[0]+g[1][0],v[1]+g[1][1],v[2]+g[1][2],r,/hand|fore|Finger/.test(h.names[b])]}),hd=s=>{const i=h.sph.findIndex(q=>q[0]===ix['hand_'+s]);return all[i]};c.sph[m].push({all,hands:[hd('L'),hd('R')]})}}}
  return C}
