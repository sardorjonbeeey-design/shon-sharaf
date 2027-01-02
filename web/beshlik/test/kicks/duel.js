// duel.js: the rules of the 1v1 DUEL on the street court (user, 2027-01-01). No picture here, no dice in the duels:
//  face to face = the one without the ball wins it. So keep the distance, or do a trick in time.
//  STREET (user, 2027-01-01): a goal = 1, soon after a trick = 2, off the boards one more. A won trick fills STYLE, losing the ball empties half of it. With full STYLE a ball through his legs is a PANNA KO: the match is over, whatever the score.
//  Fire leaves a burning line behind him, Ice freezes the ground under the rival.
//  side beats a tackle, nutmeg beats a waiting rival, back beats a running rival, wall = a pass to yourself off the boards. The same trick a third time in a row is read.
const hy=Math.hypot,cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),sg=v=>v<0?-1:1;
export const C={hx:11.45,hy:7.45,gx:11,w:1.3,h:.9,br:.18,zone:2.15,to:99,len:60,hot:5,line:1.9,frost:3.2,fr:2.3,near:1.2,warn:2.2,touch:.25,circle:2.15,V:4.5,run:1.30,stam:.27,rest:.17,cost:.28};
export const rng=s=>()=>(s=(s*48271)%2147483647)/2147483647;
// what the man without the ball is doing, as everybody can see it
export const state=q=>q.st==='tackle'||q.st==='wind'?'tackle':q.close>2.3?'run':'wait';
const WIN={side:'tackle',nut:'wait',back:'run'},LOSE={side:'wait',nut:'tackle',back:'wait'};
export const result=(k,s,third,qWall)=>k==='wall'?qWall?'lose':s==='tackle'?'half':'win':third?'lose':WIN[k]===s?'win':LOSE[k]===s?'lose':'half';
export class Duel{
  constructor({rnd=Math.random,to=C.to,len=C.len,el=['fire','ice']}={}){this.r=rnd;this.el=el;this.fire=[];this.ice=null;this.ko=null;this.to=to;this.clock=len;this.score=[0,0];this.time=0;this.ev=[];this.golden=false;this.p=[0,1].map(i=>({i,d:i?-1:1,stam:1,hist:[],style:0,full:false,hot:0,sm:1,kos:0,goals:0,tricks:0,won:0,lost:0,shots:0}));this.b={};this.place(0);this.ph='count';this.pt=2.4}
  say(t,o={}){this.ev.push({t,...o})}
  place(k){this.fire=[];this.ice=null;for(const p of this.p){const own=p.i===k;Object.assign(p,{x:own?-p.d*1.2:-p.d*5.2,y:0,vx:0,vy:0,a:Math.atan2(p.d,0),st:'free',t:0,safe:0,ftf:0,cd:0,close:0,charge:0,arm:null,slow:0,hot:0,trail:0,burn:0,stam:Math.max(p.stam,.6)})}Object.assign(this.b,{x:0,y:0,z:C.br,vx:0,vy:0,vz:0,own:this.p[k],shot:null,wall:0,no:null,nt:0,wp:0})}
  set(p,s){p.st=s;p.t=0}
  face(p){return[Math.sin(p.a),-Math.cos(p.a)]}
  gain(p,v){if(p.full)return;p.style=Math.min(1,p.style+v*p.sm);if(p.style>=.995){p.style=1;p.full=true;this.say('full',{p})}}
  drop(p){p.style*=p.keep||.5;p.full=false;p.hot=0}
  // what the elements leave on the ground, and what it does to the other one
  ground(dt){for(const f of this.fire)f.t-=dt;this.fire=this.fire.filter(f=>f.t>0);if(this.ice&&(this.ice.t-=dt)<=0)this.ice=null;
    for(const p of this.p){const q=this.p[1-p.i];p.hot=Math.max(0,p.hot-dt);p.burn=Math.max(0,p.burn-dt);p.skid=!!this.ice&&this.ice.i!==p.i&&hy(p.x-this.ice.x,p.y-this.ice.y)<this.ice.r;
      if(p.trail>0){p.trail-=dt;const L=this.fire[this.fire.length-1];if(!L||L.i!==p.i||hy(L.x-p.x,L.y-p.y)>.32)this.fire.push({x:p.x,y:p.y,t:C.line,i:p.i})}
      if(p.st==='free'||p.st==='wind'||p.st==='tackle')for(const f of this.fire)if(f.i!==p.i&&hy(f.x-p.x,f.y-p.y)<.5&&p.burn<=0){p.burn=.7;p.slow=.55;const d=hy(p.x-f.x,p.y-f.y)||1;p.vx=(p.x-f.x)/d*2.2-p.vx*.3;p.vy=(p.y-f.y)/d*2.2-p.vy*.3;if(p.st!=='free')this.set(p,'free');this.say('burn',{p});break}}}
  knock(p,q){const dx=q.x-p.x,dy=q.y-p.y,D=hy(dx,dy)||1,u=[dx/D,dy/D],b=this.b;this.ko={i:p.i,u,x:q.x,y:q.y};p.kos++;this.ph='ko';this.pt=2.7;b.own=null;b.shot=null;b.vx=u[0]*5;b.vy=u[1]*5;b.vz=0;b.x=p.x+u[0]*.5;b.y=p.y+u[1]*.5;b.z=C.br;for(const m of[p,q]){m.vx=m.vy=m.v=0;m.charge=0}p.a=Math.atan2(u[0],-u[1]);q.a=Math.atan2(-u[0],u[1]);this.set(p,'panna');this.set(q,'split');this.say('ko',{p,q})}
  step(dt,I){this.time+=dt;if(this.ph==='ko'){const b=this.b,k=this.ko,p=this.p[k.i],q=this.p[1-k.i];this.pt-=dt;for(const m of this.p)m.t+=dt;b.x=cl(b.x+b.vx*dt,-C.hx+.2,C.hx-.2);b.y=cl(b.y+b.vy*dt,-C.hy+.2,C.hy-.2);b.vx*=Math.exp(-dt*.7);b.vy*=Math.exp(-dt*.7);if(p.st==='panna'&&p.t>.75)this.set(p,'joy');if(q.st==='split'&&q.t>.62){this.set(q,'down');this.say('down',{p:q})}if(this.pt<=0)this.finish();return}if(this.ph==='end'){this.pt-=dt;for(const p of this.p){p.t+=dt;p.vx*=.9;p.vy*=.9}return}
    if(this.ph==='count'){const n=Math.ceil(this.pt);this.pt-=dt;if(Math.ceil(this.pt)!==n&&this.pt>0)this.say('tick',{n:Math.ceil(this.pt)});for(const p of this.p)p.t+=dt;if(this.pt<=0){this.ph='play';this.say('go')}return}
    if(this.ph==='goal'){this.pt-=dt;for(const p of this.p){p.t+=dt;p.vx*=.92;p.vy*=.92;p.x+=p.vx*dt;p.y+=p.vy*dt}this.fly(dt);if(this.pt<=0){if(this.golden||this.score[this.gt]>=this.to)return this.finish();this.place(1-this.gt);this.ph='play';this.say('go')}return}
    this.clock-=dt;if(this.clock<=0){if(this.golden)return this.finish();if(!this.b.shot){if(this.score[0]===this.score[1]){this.golden=true;this.clock=30;this.say('golden')}else return this.finish()}}
    const[a,z]=this.p;const dx=z.x-a.x,dy=z.y-a.y,D=hy(dx,dy)||.01;this.D=D;for(const[p,s]of[[a,1],[z,-1]]){const c=(p.vx*dx+p.vy*dy)/D*s;p.close+=(c-p.close)*(1-Math.exp(-dt*12))}
    for(const p of this.p)this.man(p,I[p.i],dt);
    // two bodies never share one place
    if(D<.62&&a.st!=='trick'&&z.st!=='trick'){const k=(.62-D)/2,ux=dx/D,uy=dy/D;a.x-=ux*k;a.y-=uy*k;z.x+=ux*k;z.y+=uy*k}
    this.ground(dt);this.touch(dt);this.fly(dt)}
  man(p,i,dt){const b=this.b,q=this.p[1-p.i],mine=b.own===p;p.t+=dt;p.cd=Math.max(0,p.cd-dt);p.safe=Math.max(0,p.safe-dt);p.slow=Math.max(0,p.slow-dt);
    if(p.st==='stum'||p.st==='miss'){const s=Math.exp(-dt*6);p.vx*=s;p.vy*=s;if(p.t>p.dur)this.set(p,'free')}
    else if(p.st==='trick'){this.trick(p,dt);if(p.t>p.dur){this.set(p,'free')}}
    else if(p.st==='shot'){p.vx*=.93;p.vy*=.93;if(!p.done&&p.t>=.22){p.done=1;this.kick(p)}if(p.t>.55)this.set(p,'free')}
    else if(p.st==='wind'){p.vx*=.86;p.vy*=.86;if(p.t>=p.dur){const u=hy(b.x-p.x,b.y-p.y)||1;p.a=Math.atan2(b.x-p.x,-(b.y-p.y));p.vx=(b.x-p.x)/u*6.8;p.vy=(b.y-p.y)/u*6.8;this.set(p,'tackle');p.hit=0;this.say('lunge',{p})}}
    else if(p.st==='tackle'){if(p.t>.34){p.vx*=.85;p.vy*=.85}if(p.t>.5){this.set(p,'miss');p.dur=p.hit?.05:p.skid?1.1:.55}}
    else{const L=hy(i.x,i.y),k=L>1?1/L:1,run=i.sprint&&p.stam>.03&&L>.3,V=C.V*(run?C.run:1)*(mine?.93:1)*(p.charge>0?.62:1)*(p.slow>0?.5:1)*(p.vk||1),acc=(run?17:15)*(p.skid?.16:1);p.run=run;const wx=i.x*k*V,wy=i.y*k*V,ex=wx-p.vx,ey=wy-p.vy,e=hy(ex,ey),m=Math.min(e,acc*dt);if(e>1e-4){p.vx+=ex/e*m;p.vy+=ey/e*m}
      p.stam=cl(p.stam+dt*(run?-C.stam:C.rest));const v=hy(p.vx,p.vy);if(mine&&p.charge>0){const t=Math.atan2(p.d*C.gx-p.x,p.y);let d=t-p.a;d=Math.atan2(Math.sin(d),Math.cos(d));p.a+=cl(d,-9*dt,9*dt)}else if(v>.5){const t=Math.atan2(p.vx,-p.vy);let d=t-p.a;d=Math.atan2(Math.sin(d),Math.cos(d));p.a+=cl(d,-11*dt,11*dt)}else if(!mine&&b.own===q){const t=Math.atan2(b.x-p.x,-(b.y-p.y));let d=t-p.a;d=Math.atan2(Math.sin(d),Math.cos(d));p.a+=cl(d,-8*dt,8*dt)}
      if(mine){if(i.shoot)p.charge=Math.min(1,p.charge+dt/.62);else if(p.charge>0){p.pw=p.charge;p.aim=cl(i.y,-1,1);p.charge=0;p.done=0;this.set(p,'shot')}if(i.trick&&p.cd<=0){const D=this.D,up=q.st!=='stum'&&q.st!=='miss';if(!i.buf&&!i.auto||D<=2.3)this.start(p,i);else if(!i.buf){p.cd=.8;this.say(D<5.2&&up?'early':'far',{p})}else if(D<5.2&&up)p.arm={t:.6,i:{...i},k:i.auto?null:this.kindOf(p,i)};else this.say('far',{p})}if(p.arm){p.arm.t-=dt;if(p.arm.t<=0)p.arm=null;else if(this.D<=2.3&&p.st==='free'){const a=p.arm;p.arm=null;this.start(p,a.i,a.k)}}}
      else{p.charge=0;p.arm=null;if(i.tackle&&p.cd<=0){p.dur=i.wind??.14;p.cd=1.5;this.set(p,'wind');this.say('wind',{p})}}}
    p.x+=p.vx*dt;p.y+=p.vy*dt;p.x=cl(p.x,-C.hx+.35,C.hx-.35);p.y=cl(p.y,-C.hy+.35,C.hy-.35);
    // nobody stands in front of his own small goal
    const ox=-p.d*C.gx,ex=p.x-ox,ey=p.y,r=hy(ex,ey);if(r<C.circle){const k=C.circle/(r||.01);p.x=ox+(r?ex*k:p.d*C.circle);p.y=ey*k}p.v=hy(p.vx,p.vy)}
  // ---- tricks. kindOf: which trick the stick would do now (the button shows it)
  kindOf(p,i){const q=this.p[1-p.i];if(i.auto){const s=state(q);return s==='tackle'?'side':p.full||s==='wait'?'nut':'back'}const dx=q.x-p.x,dy=q.y-p.y,D=hy(dx,dy)||1,ux=dx/D,uy=dy/D,L=hy(i.x,i.y),f=L>.3?(i.x*ux+i.y*uy)/L:0,edge=C.hy-Math.abs(p.y),to=L>.3&&i.y/L*sg(p.y)>.6&&edge<2.1;return to?'wall':L<=.3?'side':f>.62?'nut':f<-.55?'back':'side'}
  start(p,i,kk){const q=this.p[1-p.i],dx=q.x-p.x,dy=q.y-p.y,D=hy(dx,dy)||1,ux=dx/D,uy=dy/D,L=hy(i.x,i.y);if(p.stam<C.cost){this.say('tired',{p});p.cd=.4;return}const s=L>.3?(i.x*-uy+i.y*ux)/L:0;
    const k=kk||this.kindOf(p,i),[fx,fy]=this.face(p),live=D<=C.warn+.35&&D>=.70&&fx*ux+fy*uy>-.55&&q.st!=='stum'&&q.st!=='miss',S=state(q),h=p.hist,third=!i.auto&&h.length>1&&h[h.length-1]===k&&h[h.length-2]===k;
    p.stam=Math.max(0,p.stam-C.cost);p.cd=.9;p.tricks++;let R='free';if(live){R=k==='nut'&&p.full?S==='tackle'?'lose':'win':result(k,S,third,C.hy-Math.abs(q.y)<1.3&&sg(q.y)===sg(p.y));h.push(k);if(h.length>6)h.shift()}
    const side=L>.3&&Math.abs(s)>.15?sg(s):-sg(p.y*ux||1);p.k=k;p.R=R;p.dur=k==='back'?.34:k==='wall'?.52:.40;p.safe=p.dur+(R==='win'?.55:R==='free'?.18:0);if(R==='half')p.slow=p.dur+.45;const v=C.V*C.run;
    // where the trick goes: straight for the rival goal once he is beaten
    const gx=p.d*C.gx-p.x,gy=-p.y,G=hy(gx,gy)||1;if(k==='side'){p.tx=-uy*side*1.0+ux*.55;p.ty=ux*side*1.0+uy*.55}else if(k==='nut'){p.tx=ux;p.ty=uy}else if(k==='back'){p.tx=-ux*.45;p.ty=-uy*.45}else{p.tx=ux*.9;p.ty=uy*.9}const T=hy(p.tx,p.ty)||1,sp=k==='back'?2.4:v*(k==='nut'?1.12:1.05);p.vx=p.tx/T*sp;p.vy=p.ty/T*sp;p.side=side;p.sl=side>0===p.d>0?'trl':'trr';p.u=[ux,uy];this.set(p,'trick');
    if(R==='win'){if(k==='nut'&&p.full&&this.ph==='play')return this.knock(p,q);const pr=h[h.length-2];this.gain(p,pr===k&&!i.auto?.28:.52);p.hot=C.hot;if(this.el[p.i]==='fire')p.trail=.8;if(this.el[p.i]==='ice')this.ice={x:q.x,y:q.y,r:C.fr,t:C.frost,i:p.i};q.charge=0;this.set(q,'stum');q.dur=k==='back'?1.35:1.25;q.vx=k==='back'?-ux*3.4:q.vx*.4;q.vy=k==='back'?-uy*3.4:q.vy*.4;if(k==='nut'||k==='wall'){q.x+=-uy*side*-.30;q.y+=ux*side*-.30}}
    if(R==='lose'){p.lost++;q.won++;p.dur=.16}
    this.say('trick',{p,q,k,R,S,third:live&&third})}
  trick(p,dt){const u=p.t/p.dur,b=this.b;if(p.R==='lose'&&p.t>=p.dur-dt){const q=this.p[1-p.i];this.win(q,p,'trick');return}
    if(p.k==='nut'&&u<.9){const w=Math.sin(Math.min(1,u)*Math.PI)*1.7*p.side;p.vx=p.tx*C.V*1.45-p.u[1]*w;p.vy=p.ty*C.V*1.45+p.u[0]*w}
    if(p.k==='side'&&u>.55){const gx=p.d*C.gx-p.x,gy=-p.y,G=hy(gx,gy)||1,k=1-Math.exp(-dt*10);p.vx+=(gx/G*C.V*1.2-p.vx)*k;p.vy+=(gy/G*C.V*1.2-p.vy)*k}
    const v=hy(p.vx,p.vy);if(p.k!=='back'&&v>1){const t=Math.atan2(p.vx,-p.vy);let d=t-p.a;d=Math.atan2(Math.sin(d),Math.cos(d));p.a+=cl(d,-12*dt,12*dt)}}
  win(q,p,why){const b=this.b;this.drop(p);this.gain(q,.16);b.own=q;b.no=p;b.nt=.5;q.ftf=0;q.safe=.55;q.charge=0;if(q.st!=='free')this.set(q,'free');p.ftf=0;p.charge=0;this.set(p,'stum');p.dur=.55;this.say('steal',{p:q,q:p,why})}
  // ---- who wins the ball
  touch(dt){const b=this.b,o=b.own;if(!o)return;const q=this.p[1-o.i],dx=q.x-o.x,dy=q.y-o.y,D=hy(dx,dy)||1,[fx,fy]=this.face(o),f=(dx*fx+dy*fy)/D,up=q.st!=='stum'&&q.st!=='miss';
    this.front=f;const near=state(q)==='run'?1.1:C.near,f2f=D<near&&f>.35&&up&&o.safe<=0&&o.st!=='trick';if(f2f)o.ftf+=dt*(D<.80?9:o.close>1.5?2.5:1);else o.ftf=Math.max(0,o.ftf-dt*2);if(o.ftf>C.touch){o.lost++;q.won++;return this.win(q,o,'face')}
    if(q.st==='tackle'&&!q.hit&&q.t>.05&&q.t<.36&&o.safe<=0&&o.st!=='trick'&&f>-.35&&hy(b.x-q.x,b.y-q.y)<.72){q.hit=1;o.lost++;q.won++;this.win(q,o,'tackle')}}
  // a well timed shot (gold zone of the ring, .35 to .75) is straight, a hurried one or one with the rival on your foot is wild, too long = over the bar
  kick(p){const b=this.b;if(b.own!==p)return;const q=this.p[1-p.i],X=p.d*C.gx,half=p.x*p.d>0,dx=X-b.x,dy=p.aim*.24-b.y,L=hy(dx,dy)||1,good=p.pw>=.35&&p.pw<=.75,D=hy(q.x-p.x,q.y-p.y),near=D<1.7&&q.st!=='stum'&&q.st!=='miss',sd=(.062+.0050*L)*(good?.55:p.pw<.35?L<5?.75:1.7:1.25)*(near?1.5:1),an=Math.atan2(dy,dx)+sd*Math.sqrt(-2*Math.log(this.r()+1e-9))*Math.cos(6.2832*this.r()),v=p.pw<.35?8.5+14*p.pw:10.5+8.5*p.pw,hard=p.pw>.88;b.own=null;b.no=p;b.nt=.35;b.vx=Math.cos(an)*v;b.vy=Math.sin(an)*v;b.vz=hard?4.9:1.2+1.0*p.pw;b.shot={p,half,hard,good};b.wall=0;p.shots++;this.say('shot',{p,half,hard,good,v})}
  // ---- ball
  fly(dt){const b=this.b,o=b.own;if(o){let r=.50,sx=0,sy=0;const[fx,fy]=this.face(o);if(o.st==='trick'){const u=cl(o.t/o.dur);if(o.k==='side'){r=.45;sx=-o.u[1]*o.side*.35*Math.sin(u*Math.PI);sy=o.u[0]*o.side*.35*Math.sin(u*Math.PI)}else if(o.k==='nut'){r=.55+1.15*Math.sin(u*Math.PI)}else if(o.k==='back')r=.5-.75*Math.sin(u*Math.PI);
      if(o.k==='wall'){const e=sg(o.y)*(C.hy-C.br),w=Math.sin(u*Math.PI);const x=o.x+fx*.5+o.tx*.6*w,y=o.y+fy*.5+(e-o.y)*w;if(u>.5&&!o.wb){o.wb=1;this.say('board',{v:5,x,y})}if(u<.5)o.wb=0;b.vx=(x-b.x)/dt;b.vy=(y-b.y)/dt;b.x=x;b.y=y;b.z=C.br;return}}
      const x=o.x+fx*r+sx,y=o.y+fy*r+sy,k=o.st==='trick'?1:1-Math.exp(-dt*22);b.vx=(x-b.x)*k/dt;b.vy=(y-b.y)*k/dt;b.x+=(x-b.x)*k;b.y+=(y-b.y)*k;b.z=C.br;b.x=cl(b.x,-C.hx+C.br,C.hx-C.br);b.y=cl(b.y,-C.hy+C.br,C.hy-C.br);return}
    b.nt=Math.max(0,b.nt-dt);b.vz-=14*dt;const px=b.x;b.x+=b.vx*dt;b.y+=b.vy*dt;b.z+=b.vz*dt;if(b.z<C.br){b.z=C.br;b.vz=b.vz<-1.5?-b.vz*.5:0}if(b.z<=C.br+.02){const v=hy(b.vx,b.vy),n=Math.max(0,v-2.6*dt);b.vx*=v?n/v:0;b.vy*=v?n/v:0}
    if(this.ph==='goal'){const s=sg(b.x);if(Math.abs(b.x)>C.gx+.7){b.x=s*(C.gx+.7);b.vx*=-.1}b.y=cl(b.y,-C.w/2+.1,C.w/2-.1);b.vx*=Math.exp(-dt*5);return}
    // goal line
    if(Math.abs(b.x)>=C.gx&&Math.abs(px)<C.gx){const s=sg(b.x);if(Math.abs(b.y)<C.w/2-.06&&b.z<C.h-.06){const t=s>0?0:1;if(b.shot&&b.shot.p.i===t&&!b.shot.half){this.say('nogoal',{tm:t});this.place(1-t);return}const sm=b.shot&&b.shot.p.i===t,tk=sm&&this.p[t].hot>0,wl=sm&&b.wall>0,n=1+(tk?1:0)+(wl?1:0);this.score[t]+=n;this.gt=t;this.p[t].goals+=n;this.ph='goal';this.pt=2.0;this.say('goal',{tm:t,n,tk,wl,x:b.x,y:b.y});for(const p of this.p)this.set(p,p.i===t?'joy':'sad');return}if(Math.abs(b.y)<C.w/2+.16&&b.z<C.h+.14){b.x=s*(C.gx-.02);b.vx*=-.55;this.say('post',{x:b.x,y:b.y})}}
    if(Math.abs(b.y)>C.hy-C.br&&b.y*b.vy>0){b.y=sg(b.y)*(C.hy-C.br);b.vy*=-.72;b.wall++;this.say('board',{v:Math.abs(b.vy),x:b.x,y:b.y})}if(Math.abs(b.x)>C.hx-C.br&&b.x*b.vx>0){b.x=sg(b.x)*(C.hx-C.br);b.vx*=-.72;if(b.shot){this.say('miss',{p:b.shot.p});b.shot=null}this.say('board',{v:Math.abs(b.vx),x:b.x,y:b.y})}
    const v=hy(b.vx,b.vy);if(b.shot&&v<4)b.shot=null;if(b.z<1.5)for(const p of this.p){if(p===b.no&&b.nt>0||p.st==='stum'||p.st==='trick')continue;const d=hy(b.x-p.x,b.y-p.y);if(d>(v>9?.52:.62))continue;if(b.shot&&b.shot.p!==p&&v>9){b.vx*=-.28;b.vy=b.vy*.4+(b.y-p.y)*4;b.vz=1.6;b.no=p;b.nt=.25;this.say('block',{p});b.shot=null;return}if(v>12)continue;b.own=p;p.ftf=0;p.safe=Math.max(p.safe,.25);b.shot=null;b.vz=0;this.say('take',{p});return}}
  finish(){this.ph='end';this.pt=this.ko?.5:2.2;this.win_=this.ko?this.ko.i:this.score[0]===this.score[1]?-1:this.score[0]>this.score[1]?0:1;if(!this.ko)for(const p of this.p)this.set(p,this.win_<0?'free':p.i===this.win_?'joy':'sad');this.say('end',{w:this.win_})}
}
// ---------------------------------------------------------------- the rival. lag: he sees late; read: how often he picks the right trick; wind: how long he shows a tackle before it comes; go: how long he waits between two attacks
export const LV=[{keep:.75,sty:.45,cover:.45,lag:.38,read:.30,wind:.46,go:[1.3,2.4],V:.90,shy:.5,shot:[.18,1.0],rng:6.0},{sty:.65,cover:.5,lag:.26,read:.52,wind:.36,go:[1,1.9],V:.97,shy:.35,shot:[.28,.86],rng:6.8},{sty:.85,cover:.8,lag:.15,read:.88,wind:.23,go:[.5,1.1],V:1.07,shy:.22,shot:[.36,.74],rng:7.4}];
// the king of the street: every win in a row makes the next rival a little stronger
export const king=(l,w)=>{const A=LV[l],B=LV[l+1]||{keep:.9,sty:.95,cover:.9,lag:.10,read:.95,wind:.20,go:[.4,.9],V:1.12,shy:.18,shot:[.40,.72],rng:7.8},k=Math.min(l?.9:1,w*.16),o={};for(const q in B)o[q]=Array.isArray(B[q])?B[q].map((x,i)=>(A[q]||B[q])[i]+(x-(A[q]||B[q])[i])*k):(A[q]??.5)+(B[q]-(A[q]??.5))*k;return o};
export function brain(L,r){const s={q:[],t:0,mode:'wait',mt:0,ch:0,zz:0,act:null,seen:0};return(m,p,dt)=>{const q=m.p[1-p.i],b=m.b,I={x:0,y:0,sprint:false,shoot:false,trick:false,tackle:false,wind:L.wind};p.vk=L.V;q.keep=L.keep||.5;p.sm=L.sty||1;s.q.push({st:state(q),x:q.x,y:q.y});if(s.q.length>L.lag*60+1)s.q.shift();const w=s.q[0],go=(x,y,k=1)=>{const dx=x-p.x,dy=y-p.y,d=hy(dx,dy);if(d>.12){I.x=dx/d*k*Math.min(1,d/.5);I.y=dy/d*k*Math.min(1,d/.5)}return d};if(m.ph!=='play'||b.own!==p)s.ch=0;if(m.ph!=='play')return I;
  const mine=b.own===p,G=p.d*C.gx,D=hy(q.x-p.x,q.y-p.y);
  if(!b.own){const t=Math.min(.5,hy(b.x-p.x,b.y-p.y)/6);go(b.x+b.vx*t,b.y+b.vy*t);I.sprint=true;return I}
  if(mine){const dg=hy(G-p.x,p.y),free=q.st==='stum'||q.st==='miss',lane=()=>{const ax=G-p.x,ay=-p.y,l=hy(ax,ay),u=((q.x-p.x)*ax+(q.y-p.y)*ay)/l/l;return u<0||u>1||Math.abs((q.x-p.x)*ay-(q.y-p.y)*ax)/l>.62};
    if(s.ch>0){s.ch-=dt;I.shoot=s.ch>0;I.y=s.aim;I.x=p.d*.5;return I}
    if(dg<(free?L.rng+1:L.rng)&&p.x*p.d>1&&(free||lane()&&(D>1.5||(q.x-p.x)*p.d<.25))){s.ch=(L.shot[0]+(L.shot[1]-L.shot[0])*r())*.62;s.aim=(r()<.5?-1:1)*(.4+.6*r());I.shoot=true;return I}
    if(s.zz<=0){s.zz=.8+1.0*r();s.side=r()<.5?-1:1}s.zz-=dt;
    const ahead=(q.x-p.x)*p.d>-.3;if(D<C.warn&&ahead&&!free){if(!s.dec){s.dec=1;const good=w.st==='tackle'?'side':w.st==='run'?'back':'nut',K=['side','nut','back'];s.pick=p.full&&w.st!=='tackle'&&r()<L.read+.3?'nut':r()<L.read?good:r()<L.shy?w.st==='run'?'side':'away':K[r()*3|0];const h=p.hist;if(h.length>1&&h[h.length-1]===s.pick&&h[h.length-2]===s.pick&&r()<L.read+.2)s.pick=s.pick==='back'?'side':s.pick==='side'?'back':'away';s.at=s.pick==='back'?2.3:C.near+.2+.6*r()}
      const ux=(q.x-p.x)/D,uy=(q.y-p.y)/D;if(s.pick==='away'||p.stam<C.cost+.02||p.cd>0){I.x=-ux*.6-uy*s.side*.8;I.y=-uy*.6+ux*s.side*.8;if(D>C.warn-.1)s.dec=0;return I}
      const fc=m.face(p),see=fc[0]*ux+fc[1]*uy>.35;if(!see&&D>1.3){I.x=ux*.5;I.y=uy*.5;return I}if(see&&(D<=s.at||w.st==='tackle')){const k=s.pick;I.trick=true;if(k==='nut'){I.x=ux;I.y=uy}else if(k==='back'){I.x=-ux;I.y=-uy}else{I.x=-uy*s.side;I.y=ux*s.side}s.dec=0;return I}I.x=ux*.9;I.y=uy*.9;return I}
    s.dec=0;if(ahead&&D<4.2&&!free)go(q.x-p.d*.6,p.y+(s.side*2.2-p.y)*.5+(q.y-p.y)*.25,.9);else go(G-p.d*3.2,p.y*.35);I.sprint=free&&p.stam>.2||D>5&&p.stam>.6;return I}
  // without the ball: stand between him and the goal, then attack: run at him, tackle, or wait
  const gx=-p.d*C.gx,tx=w.x-gx,ty=w.y,l=hy(tx,ty)||1,keep=Math.min(l-.3,Math.max(C.circle+.25,l-1.95));s.mt-=dt;if(s.mt<=0){const a=r();s.mode=q.full&&r()<L.read?(a<.45?'run':'tackle'):l<8.5&&a<L.cover?'wait':a<.40?'run':a<.72?'tackle':'wait';s.mt=L.go[0]+(L.go[1]-L.go[0])*r();s.did=0}
  if(q.charge>.12&&L.cover>.2&&b.own===q&&p.cd<1.2){const bx=b.x-gx,by=b.y,bl=hy(bx,by)||1,kk=Math.max(C.circle+.1,bl-1.5);go(gx+bx/bl*kk,by/bl*kk);I.sprint=true;return I}
  if(s.mode==='run'&&D<4.6){const[fx,fy]=m.face(q);go(w.x+fx*.5,w.y+fy*.5);I.sprint=D>2.4;if(D<.9&&s.mt>.5)s.mt=.5;return I}
  if(s.mode==='tackle'&&!s.did&&D<2.25&&p.cd<=0){s.did=1;s.mt=1.1;I.tackle=true;return I}
  go(gx+tx/l*keep,ty/l*keep,1);I.sprint=hy(p.x-(gx+tx/l*keep),p.y-ty/l*keep)>1.6;return I}}
