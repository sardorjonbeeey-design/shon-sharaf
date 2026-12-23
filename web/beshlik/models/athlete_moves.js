// Moves of the slim footballers: [x,y,z] turns per bone, body offset x/y/z, and where the ball is.
const s=Math.sin,c=Math.cos,PI=Math.PI,ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)},mix=(a,b,k)=>a+(b-a)*k;
export const BALL=.6; const L1=1.13,L2=1.002;
// two-bone leg: ankle wanted `down` below the hip and `fwd` in front of it -> [thigh, knee]
function leg(down,fwd){const D=Math.min(L1+L2-.002,Math.hypot(down,fwd)),a=Math.atan2(fwd,down),h=Math.acos((L1*L1+D*D-L2*L2)/(2*L1*D)),k=PI-Math.acos((L1*L1+L2*L2-D*D)/(2*L1*L2));return[-(a+h),k]}
const blend=(A,B,k)=>{const o={};for(const n of new Set([...Object.keys(A),...Object.keys(B)])){if(n==='ball')continue;const a=A[n]??(typeof B[n]==='number'?0:[0,0,0]),b=B[n]??(typeof A[n]==='number'?0:[0,0,0]);o[n]=typeof a==='number'?mix(a,b,k):a.map((v,i)=>mix(v,b[i],k))}return o};
const run=(a,p=1)=>{const o={y:.07*Math.abs(s(a))*p-.03*p,hips:[.12*p,.16*s(a)*p,0],chest:[.12*p,-.36*s(a)*p,0],head:[-.18*p,.2*s(a)*p,0]};
  for(const[S,q]of[['R',0],['L',PI]]){const w=s(a+q),v=c(a+q),lift=Math.max(0,v);o['leg'+S]=[(-.85*w-.12)*p,0,0];o['shin'+S]=[(.2+1.35*lift+.25*Math.max(0,-w))*p,0,0];o['boot'+S]=[(-.1+.4*Math.max(0,-w)*(1-lift))*p,0,0];const g=S==='R'?-1:1;o['arm'+S]=[.9*w*p,0,g*(.05+.1*p)];o['fore'+S]=[(-1.25-.25*w)*p,0,0]}return o};
export const MOVES={
 stand:t=>{const b=.015*s(t*1.8);return{hips:[0,0,0],chest:[.03+b,0,0],head:[-.03-b,0,0],armR:[.06,0,-.08],armL:[.06,0,.08],foreR:[-.5,.25,.1],foreL:[-.5,-.25,-.1],legR:[-.1,-.22,-.1],legL:[-.1,.22,.1],shinR:[.14,0,0],shinL:[.14,0,0],bootR:[-.07,0,.1],bootL:[-.07,0,-.1],y:-.015}},
 // one foot on the ball, hips and shoulders tipped, chest turned: legs solved so both feet stay put
 picture:t=>{const b=.015*s(t*2);return{y:0.001,hips:[-.05,.06,-.13],chest:[-.04+b,.3,-.1],head:[.08-b,-.08+.05*s(t*.7),-.02],
  legR:[-1.348,-0.143,-0.558],shinR:[1.865,0,0],bootR:[-0.362,0.126,0.033],legL:[-0.077,0.296,0.313],shinL:[0.063,0,0],bootL:[0.039,0.122,-0.149],
  armR:[.2+b,0,-.5],foreR:[-.42,.25,.42],fistR:[-.15,0,.1],armL:[.22-b,0,.34],foreL:[-.6,0,-.2],fistL:[-.1,0,0],ball:[-.8,BALL,.6]}},
 // feet planted wide, leaning in
 wide:t=>{const b=.015*s(t*2);return{y:-0.231,hips:[-.02,.06,-.1],chest:[.02+b,.24,-.1],head:[.06-b,-.05+.05*s(t*.7),-.03],legR:[-0.381,-0.417,-0.203],shinR:[0.138,0,0],bootR:[0.306,0.069,0.137],legL:[-0.243,0.141,0.501],shinL:[0.628,0,0],bootL:[-0.276,0.217,-0.318]}},
 run:t=>{const a=t*10;return {...run(a),ball:[-.05,BALL,1.95+.22*s(a*.5)]}},
 kick:t=>{const bx=-.42,z0=1.22; let o; if(t<.55){o={...blend(run(t*11+.6),{hips:[-.1,.35,0],chest:[-.14,.5,0],head:[.16,-.4,0],armL:[-.9,0,.9],foreL:[-.2,0,0],armR:[.8,0,-.5],foreR:[-.4,0,0],legR:[1.0,0,-.1],shinR:[1.6,0,0],bootR:[.5,0,0],legL:[-.35,0,.05],shinL:[.3,0,0],bootL:[.05,0,0],y:-.06},ss(.3,.52,t))};o.z=-1.1*(1-ss(0,.5,t))}
  else{const k=ss(.55,.72,t),e=ss(1.15,1.7,t);o=blend(blend({hips:[-.1,.35,0],chest:[-.14,.5,0],head:[.16,-.4,0],armL:[-.9,0,.9],armR:[.8,0,-.5],legR:[1.0,0,-.1],shinR:[1.6,0,0],bootR:[.5,0,0],legL:[-.35,0,.05],shinL:[.3,0,0],y:-.06},{hips:[-.16,-.3,0],chest:[.22,-.45,0],head:[-.05,.4,0],armL:[.9,0,.5],foreL:[-.3,0,0],armR:[-.9,0,-.7],foreR:[-.5,0,0],legR:[-1.5,0,.12],shinR:[.12,0,0],bootR:[.55,0,0],legL:[.12,0,.06],shinL:[.1,0,0],bootL:[.28,0,0],y:.07},k),{},e)}
  const f=Math.max(0,t-.62); o.ball=t<.62?[bx,BALL,z0]:f<1.2?[bx+f*2.2,BALL+f*4.4-2.2*f*f,z0+f*9]:[bx,BALL+3*Math.max(0,1-(t-1.82)*3)*Math.abs(c((t-1.82)*7)),z0]; if(t>=1.82)o.ball=[bx,BALL+2.2*Math.abs(c(Math.min(1,(t-1.82)/.7)*PI*1.5))*(1-Math.min(1,(t-1.82)/.7)),z0]; return o},
 power:t=>{const w=ss(0,.38,t),d=ss(.46,.62,t),e=ss(1.9,2.5,t),A={y:.5*s(Math.min(1,t/.6)*PI),chest:[-.3,0,0],hips:[-.05,0,0],head:[-.05,0,0],armR:[-.3,0,-2.5],armL:[-.3,0,2.5],foreR:[-.3,0,.35],foreL:[-.3,0,-.35],legR:[-.5,0,-.1],shinR:[1.1,0,0],legL:[-.5,0,.1],shinL:[1.1,0,0],bootR:[.3,0,0],bootL:[.3,0,0]},[a,k]=leg(1.25,.12),
   D={y:-.88,hips:[.45,0,0],chest:[.42,0,0],head:[-.72,0,0],armR:[-1.15,0,.1],armL:[-1.15,0,-.1],foreR:[-.12,0,0],foreL:[-.12,0,0],legR:[a-.45,0,-.3],shinR:[k,0,0],bootR:[-(a+k),0,.3],legL:[a-.45,0,.3],shinL:[k,0,0],bootL:[-(a+k),0,-.3]}; return blend(blend(blend({},A,w),D,d),{},e)}};
