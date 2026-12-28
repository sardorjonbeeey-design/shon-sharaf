"""make.py <raw dir> <out dir> [name..] : every match sound, built separately from layers (real CC0 recordings + synthesis).
raw/<id>.wav are Freesound CC0 clips from the FSD50K set (list in SOURCES.md, get_raw.py downloads them). Writes <out>/<name>.wav and prints a level table."""
import sys,os,numpy as np; from scipy.io import wavfile; from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
R=44100; RAW,OUT=sys.argv[1]+'/',sys.argv[2]+'/'; ONLY=set(sys.argv[3:]); os.makedirs(OUT,exist_ok=True); rng=np.random.default_rng(7)
_c={}
def rec(k,at=0,dur=None,rate=1.,st=False):
    """a piece of a recording; rate>1 = higher and shorter"""
    if k not in _c: r,x=wavfile.read(f'{RAW}{k}.wav'); x=x.astype('f8')/32768; x=x[:,None] if x.ndim<2 else x; _c[k]=x if r==R else resample_poly(x,R,r)
    x=_c[k]; x=x[int(at*R):int((at+(dur*rate if dur else 1e6))*R)]; x=x if st else x.mean(1,keepdims=True)
    if rate!=1: n=int(len(x)/rate); i=np.arange(n)*rate; x=np.stack([np.interp(i,np.arange(len(x)),c) for c in x.T],1)
    return x if st else x[:,0]
def snap(k,at,dur,rate=1.,pre=.004):
    """starts exactly on the hit"""
    x=rec(k,max(0,at-.03),dur+.08,rate); e=np.abs(x); i=np.argmax(e>.25*e[:int(.12*R)].max()); i=max(0,i-int(pre*R)); return fade(x[i:i+int(dur*R)],.002,dur*.35)
def fade(x,a=.003,b=.02):
    x=x.copy(); a=max(1,int(a*R)); b=max(1,min(len(x)-a,int(b*R))); w=np.ones(len(x)); w[:a]=np.linspace(0,1,a); w[-b:]*=np.cos(np.linspace(0,np.pi/2,b))**2; return x*(w if x.ndim<2 else w[:,None])
def filt(x,lo=None,hi=None,o=2):
    if lo: x=sosfilt(butter(o,lo,'hp',fs=R,output='sos'),x,0)
    if hi: x=sosfilt(butter(o,hi,'lp',fs=R,output='sos'),x,0)
    return x
def bell(x,f,db,q=1.):
    A=10**(db/40);w=2*np.pi*f/R;a=np.sin(w)/2/q;c=np.cos(w);return sosfilt(np.array([[1+a*A,-2*c,1-a*A,1+a/A,-2*c,1-a/A]])/(1+a/A),x,0)
T=lambda d:np.arange(int(d*R))/R
def sweep(f0,f1,d,k=6.,a=.001,dec=5.): t=T(d); f=f1+(f0-f1)*np.exp(-k*t/d); return fade(np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-dec*t/d),a,d*.2)
def noise(d,lo=None,hi=None,pink=0):
    x=rng.standard_normal(int(d*R))
    if pink: X=np.fft.rfft(x); X/=np.sqrt(np.maximum(np.arange(len(X)),20)); x=np.fft.irfft(X,len(x))
    x=filt(x,lo,hi); return x/np.abs(x).max()
def move(x,f0,f1,q=1.2,curve=1.):
    """band-pass that slides from f0 to f1 (whooshes)"""
    B=512; n=len(x); w=np.hanning(2*B); y=np.zeros(n+2*B)
    F=np.fft.rfftfreq(2*B,1/R); z=np.pad(x,(0,2*B))
    for i in range(0,n,B): p=(i/n)**curve; f=f0*(f1/f0)**p; H=1/(1+(q*(F/f-f/np.maximum(F,1)))**2); y[i:i+2*B]+=np.fft.irfft(np.fft.rfft(z[i:i+2*B]*w)*H,2*B)
    return y[:n]
def shape(x,*p):
    """volume points (part of length, level)"""
    a=np.interp(np.linspace(0,1,len(x)),[q[0] for q in p],[q[1] for q in p]); return x*(a if x.ndim<2 else a[:,None])
def nz(x,p=1.): return x*p/(np.abs(x).max()+1e-9)
def drive(x,g): return np.tanh(x*g)/np.tanh(g)
def mix(d,*L):
    """layers (sound, level, start)"""
    ch=max(1 if l[0].ndim<2 else 2 for l in L); y=np.zeros((int(d*R),ch))
    for l in L:
        x,g=l[0],l[1]; s=int((l[2] if len(l)>2 else 0)*R); x=x[:,None] if x.ndim<2 else x; x=np.repeat(x,ch,1) if x.shape[1]<ch else x; n=min(len(x),len(y)-s); 
        if n>0: y[s:s+n]+=g*x[:n]
    return y[:,0] if ch==1 else y
def room(x,d=.5,wet=.2,hi=4500,pre=.012,st=True,lo=180):
    """space around a sound: open stadium = long, soft and dark"""
    L=[]
    for c in range(2 if st else 1): i=rng.standard_normal(int(d*R))*np.exp(-6.9*T(d)/d); i=filt(i,lo,hi); i/=np.sqrt((i**2).sum()); L.append(np.pad(i,(int((pre+.006*c)*R),0)))
    z=x if x.ndim>1 else x[:,None]; n=len(z)+max(map(len,L)); w=np.zeros((n,len(L)))
    for c,i in enumerate(L): q=fftconvolve(z[:,min(c,z.shape[1]-1)],i); w[:len(q),c]=q
    dry=np.zeros((n,len(L))); dry[:len(z)]=z; y=dry+wet*w; return fade(y if len(L)>1 else y[:,0],.0005,.05)
def bells(fr,d,det=.002,dec=5.):
    t=T(d); y=0
    for f,g,s in fr: y=y+g*np.sin(2*np.pi*f*(1+det*rng.uniform(-1,1))*t+rng.uniform(0,6))*np.exp(-dec*s*t/d)
    return fade(y,.0008,d*.2)
def grains(src,n,d,rate=(.8,1.4),vol=(.2,1),curve=1.,st=True,pan=.8):
    """many small pieces thrown over time: src=[(id,at,dur)..]"""
    y=np.zeros((int(d*R)+R,2))
    for i in range(n): k,a,q=src[rng.integers(len(src))]; x=nz(snap(k,a,q,rng.uniform(*rate))); s=int(rng.uniform(0,1)**curve*d*R); p=.5+.5*pan*rng.uniform(-1,1); y[s:s+len(x)]+=rng.uniform(*vol)*x[:,None]*[np.sqrt(1-p),np.sqrt(p)]
    return y if st else y.mean(1)
def wide(x,s=1.4): m=x.mean(1,keepdims=True); return m+(x-m)*s
def KW(x):
    """loudest 400 ms (or the whole sound), K-weighted, LUFS-like"""
    x=x[:,None] if x.ndim<2 else x; y=filt(bell(x,2500,4,.6),60); p=(y**2).sum(1)/(1 if x.shape[1]>1 else .5); n=int(.4*R); p=np.pad(p,(0,max(0,n-len(p)))); c=np.cumsum(np.r_[0,p]); return -.691+10*np.log10(((c[n:]-c[:-n])/n).max()+1e-12)
def phone(x): return KW(filt(filt(x,350,None,2),220,None,2))
SND={}
def snd(name,lufs,n=1,peak=.89,cut=True):
    def deco(f):
        for i in range(n): SND[name+(str(i+1) if n>1 else '')]=(f,i,lufs,peak,cut)
        return f
    return deco
HEAVY=dict(stepstone=9,comet=6,ice=5.5,sink=6.5,rise=6)      # may keep more bass than the rest
def phonefix(x,lim):
    """small speakers drop the bass: lower it under 260 Hz and lift the middle until the sound survives on a phone"""
    for _ in range(14):
        if KW(x)-phone(x)<=lim: break
        x=x-.16*filt(x,None,260,1); x=bell(x,1100,.9,.5)
    return x
def finish(x,lufs,peak,cut,lim=4.5):
    x=phonefix(filt(x,38),lim); g=10**((lufs-KW(x))/20); x=x*g; m=np.abs(x).max()
    if m>peak: k=.55*peak; a=np.abs(x); x=np.where(a>k,np.sign(x)*(k+(peak-k)*np.tanh((a-k)/(peak-k))),x)     # soft limiter
    if cut: a=np.abs(x if x.ndim<2 else x.max(1)); e=np.flatnonzero(a>.0018); x=x[:min(len(x),(e[-1] if len(e) else 0)+int(.02*R))]; x=fade(x,.0005,min(.04,len(x)/R/4))
    return x
# ================================================================= THE BALL
LE=[('348243',.0),('348244',.0)]; BB=[(3.24,.40),(3.86,.60),(8.91,.5),(10.82,.5),(14.03,.8),(18.55,.7),(20.31,.7)]
def leather(i,d,r=1.): k,a=LE[i%2]; return nz(snap(k,a,d,r))
@snd('kick',-13,5)       # a full shot: a real football kick, leather, a deep push, air
def kick(i):
    k,a=[('497972',2.06),('496736',2.13),('418552',.84),('497972',2.06),('446639',.07)][i]; r=[1,1.05,1,.90,.92][i]; q=nz(snap(k,a,.30,r)); sl=nz(filt(snap('33941',[1.80,2.73,5.34,7.90,1.80][i],.05,.62*r),700,4200))
    return room(mix(.45,(bell(bell(drive(q,2.4),420,6),1700,5),1.),(nz(filt(snap('545523',[7.81,11.56,8.57,10.56,7.02][i],.16,r),90,5000)),.45),(drive(sweep(165*r,58*r,.15,9,dec=6),2),.42),(sl,.20,.001),(shape(move(noise(.2),1700,500),(0,0),(.12,1),(1,0)),.10,.02)),.5,.12)
@snd('comet',-9.5)       # Fire's Comet Shot leaves the boot
def comet(i):
    ex=nz(rec('251759',.07,1.6)); ig=nz(rec('386163',.0,1.5)); rush=shape(move(noise(1.5,pink=1),2600,240,.9,.6),(0,0),(.05,1),(.35,.6),(1,0)); sub=drive(sweep(120,38,.8,5,dec=4),2.2)
    f=nz(rec('214456',.05,1.05,1.1)); return room(mix(2.0,(kick(0)*2.0,.8),(bell(filt(ex,70,7000),700,4),.75,.006),(ig,.5),(sub,.7),(nz(rush),.55,.02),(shape(filt(f,250,6000),(0,.2),(.1,1),(1,0)),.5,.05),(grains([('422851',.7,.12),('422851',.85,.1)],16,.9,(.7,1.4),curve=1.4)*1.,.22,.1)),1.3,.22,3800)
@snd('pass',-18,5)
def pas(i):
    k,a=[('446639',.07),('536341',1.85),('536341',29.42),('496736',2.87),('536341',10.09)][i]; r=[1.12,1.15,1.2,1.1,1.25][i]; q=nz(snap(k,a,.17,r)); return room(mix(.24,(bell(bell(drive(q,2),480,6),1900,5),.9),(leather(i,.09,1.3*r),.22),(sweep(200*r,95*r,.08),.18)),.3,.07)
@snd('touch',-27,4)
def touch(i): r=[1.35,1.45,1.3,1.5][i]; k,a=[('536341',8.36),('536341',13.24),('536341',18.05),('536341',22.44)][i]; return mix(.12,(bell(nz(filt(snap(k,a,.09,r),110,5000)),900,6),.8),(nz(filt(snap('88499',[1.20,2.36,6.39,7.29][i],.06,1.2),300,3600)),.25))
@snd('bounce',-22,3)
def bounce(i): r=[1,.93,1.08][i]; b=nz(filt(snap('88499',[4.52,11.92,16.11][i],.16,.95*r),110,3200)); g=nz(filt(snap('48248',[.60,1.06,1.55][i],.09,1.1),1500,8000)); return room(mix(.24,(bell(b,650,4),.8),(sweep(190*r,90*r,.10),.5),(g,.16)),.25,.06)
@snd('post',-11.5,2)     # goal frame: a real metal tube, long and clear
def post(i):
    r=[1,1.07][i]; h=nz(filt(snap('369088',.05,1.2,r),180,6000)); c=nz(filt(snap('581616',[.11,2.23][i],1.0,.8*r),200,7500)); g=nz(filt(rec('244983',.0,.95,1.15*r),90,5000)); m=nz(filt(snap('531378',.03,.22,.62*r),600,6000)); f=[(523,1,1),(1391,.5,1.5),(2614,.25,2.2)]
    return room(mix(1.7,(c,.8),(h,.42),(g,.55),(m,.30),(bells([(a*r,q,z) for a,q,z in f],1.6,dec=4.4),.16)),1.2,.24,5200)
@snd('board',-16.5,3)    # advertising board: plastic panel and frame
def board(i): r=[1,.9,1.1][i]; h=nz(snap('369116',.04,.35,1.25*r)); p=nz(filt(snap('369081',.04,.4,1.5*r),160,3800)); b=nz(filt(snap('88499',[5.68,9.88,13.0-.04][i],.12,.9),200,3500)); return room(mix(.6,(drive(h,2),.5),(bell(p,520,6),.6),(b,.45),(nz(snap('189224',[2.9,6.6,9.8][i],.35)),.10,.02)),.6,.15)
@snd('net',-16.5,2)      # ball in the net: real cord swish, cloth, a shake of the frame
def net(i):
    n=nz(filt(rec('518048',[4.98,3.52][i],.8,1.1),250,9000)); c=nz(filt(rec('403655',[39.95,58.0+.0][i] if i<1 else 19.74,.45),200,7000)); fr=nz(rec('189223',[7.95,2.1][i],.9,1.1)); return room(mix(1.1,(n,.9),(c,.45,.01),(shape(move(noise(.4),5200,1100,.7),(0,0),(.05,1),(.3,.4),(1,0)),.16),(shape(fr,(0,1),(.4,.5),(1,0)),.16,.06)),.7,.13,6000)
# ================================================================= THE PLAYERS
ST=[.60,1.06,1.55,2.02,2.99,4.69]
@snd('step',-40,8)       # studs in short grass: a soft push, no crackle (user, 2026-12-28: the old ones were too bold)
def step(i): g=nz(filt(filt(snap('591162',[.34,.55,.78,1.0,1.22,1.43,1.65,1.93][i],.13,.72),160,1500),None,1900)); w=nz(filt(filt(snap('48248',ST[i%6],.12,.8),160,1200),None,1600)); return shape(mix(.15,(g,.55),(w,.40),(sweep(118+4*(i%4),72,.07),.42)),(0,0),(.07,1),(.4,.6),(1,0))
@snd('stepstone',-35,3)  # Stone is heavier, but not a drum
def sstone(i): g=nz(filt(filt(snap('48248',ST[i],.16,.7),120,1100),None,1500)); return shape(mix(.24,(g,.45),(sweep(104,56,.14),.6)),(0,0),(.05,1),(.4,.55),(1,0))
@snd('slide',-18.5,2)      # sliding tackle on turf
def slide(i): g=nz(filt(rec('530467',[1.09,23.68][i],.62),180,9000)); h=nz(filt(rec('591162',[.3,1.2][i],.5,.7),500,9000)); return room(mix(.68,(shape(g,(0,.6),(.1,1),(.6,.7),(1,0)),.9),(shape(h,(0,.2),(.2,1),(1,0)),.28),(shape(move(noise(.5),2600,900,.7),(0,0),(.12,1),(1,0)),.14),(nz(filt(snap('392008',12.85,.3),60,1200)),.30,.02)),.3,.07)
@snd('steal',-14.5,3)      # clean tackle: boot on ball, hard and short
def steal(i): r=[1,1.08,.93][i]; return room(mix(.4,(leather(i,.18,1.05*r),.8),(nz(filt(snap('88499',[14.03,18.55,20.31][i],.14,1.0*r),150,4200)),.55,.004),(nz(filt(snap('326954',[.84,4.09,11.09][i],.06,.85),700,6000)),.30),(drive(sweep(180,65,.14),2),.5),(nz(filt(snap('48248',1.06,.12),900)),.18,.03)),.35,.10)
@snd('body',-16,3)       # shoulder to shoulder, shirt and weight
def body(i): r=[1,.92,1.08][i]; return room(mix(.5,(drive(nz(snap('178831',[.48,7.45,2.35][i],.13,.9*r)),1.6),.55),(bell(nz(snap('392008',[26.63,12.85,21.25][i],.34,1.1*r)),500,6),.7),(leather(i+1,.14,.8*r),.30),(nz(filt(snap('396429',.43,.22,1.1),350,6000)),.26,.004)),.35,.09)
@snd('fall',-20,2)
def fall(i): return room(mix(.8,(bell(drive(nz(snap('392008',[26.63,40.60][i],.5)),1.8),450,5),.9),(nz(filt(snap('591162',[.78,2.70][i],.25,.75),300,7000)),.25,.05),(nz(filt(snap('396429',.43,.3,.95),400,5000)),.2,.02)),.3,.07)
# ================================================================= THE KEEPER
@snd('catch',-14.5,3)      # both gloves shut on the ball: real glove catches
def catch(i): k,a=[('164529',.14),('164526',.26),('164527',.38)][i]; g=nz(snap(k,a,.34)); return room(mix(.42,(bell(drive(g,1.8),900,4),1.),(nz(snap('164528',.26,.25,1.1)),.35),(nz(filt(snap('545523',1.22,.14,.9),150,5000)),.30,.012),(nz(filt(snap('396429',.44,.25),500,6000)),.10,.05)),.4,.10)
@snd('save',-12.5,3)       # a hard shot beaten away
def save(i): r=[1,1.07,.94][i]; return room(mix(.5,(bell(drive(nz(snap(['164533','164528','164533'][i],[.28,.26,.28][i],.35,1.05*r)),2.4),700,5),.8),(nz(snap('545523',[7.81,11.56,8.57][i],.2,.95*r)),.7),(nz(snap('164529',.14,.2,.9*r)),.45,.004),(nz(snap(['497972','496736','418552'][i],[2.06,2.13,.84][i],.2,1.1*r)),.45)),.55,.16)
# ================================================================= THE REFEREE  (real whistles)
def whis(k,a,d,r=1.): return nz(filt(fade(rec(k,a,d,r),.006,.05),900,12000))
@snd('whistle',-15)
def whistle(i): return room(mix(.8,(whis('161662',.09,.60),1)),1.3,.24,6000,.03)
@snd('short',-16.5)
def short(i): return room(mix(.4,(whis('161662',.11,.24,1.03),1)),1.0,.22,6000,.03)
@snd('end',-14.5)
def end(i): return room(mix(2.1,(whis('161662',.11,.26),1),(whis('161662',.11,.26,1.01),1,.44),(fade(whis('161662',.09,.80,.94),.002,.12),1.05,.90)),1.6,.26,6000,.03)
# ================================================================= THE CROWD  (stereo, real football and concert crowds)
def cr(k,a,d,lo=140,hi=7500,r=1.): return nz(filt(rec(k,a,d,r,True)[:, :2],lo,hi))
def stereo(x):
    if x.shape[1]<2: n=int(.017*R); x=np.stack([x[:,0],np.r_[x[n:,0],x[:n,0]]],1)
    return x
def loop(x,L,xf=1.2,pad=.12):
    """seamless: the end melts into the start; a little extra on both sides so the player can cut inside it"""
    n,f,p=int(L*R),int(xf*R),int(pad*R); w=np.sin(np.linspace(0,np.pi/2,f))[:,None]; y=x[:n].copy(); y[:f]=x[:f]*w+x[n:n+f]*np.cos(np.linspace(0,np.pi/2,f))[:,None]; return np.r_[y[-p:],y,y[:p]]
def even(x,win=1.,k=.75):
    """hold the level of a long crowd recording steady"""
    n=int(win*R); e=np.sqrt(np.convolve((x**2).mean(1),np.ones(n)/n,'same')+1e-9); return x*((e.mean()/e)**k)[:,None]
@snd('crowd',-27,cut=False)      # the calm stadium, 12 s loop
def crowd(i): a=even(stereo(cr('369419',11,14,120,5200))); b=even(stereo(cr('410866',2,13.6,120,6000)))[::1]; w=noise(14,120,700,1); return loop(wide(mix(13.4,(a,.6),(b,.5),(w,.05)),1.3),12)
@snd('crowdhot',-21,cut=False)   # attack: louder, singing, clapping, 10 s loop
def crowdhot(i): a=even(stereo(cr('426761',2,12,150,7000))); b=even(stereo(cr('369419',.3,11.6,140,7000))); d=even(stereo(cr('588617',.6,12,170,7000))); c=even(stereo(cr('57587',.1,5.5,200,7000))); c=np.r_[c,c[::-1],c][:int(11.4*R)]; return loop(wide(mix(11.4,(a,.45),(b,.55),(d,.40),(c,.12)),1.3),10)
@snd('ooh',-15.5,3)        # near miss: "Oooh!"
def ooh(i): a=stereo(cr('324890',[.75,5.75,11.85][i],[2.3,2.4,2.0][i],130,4500)); b=stereo(cr('324890',[5.80,11.9,.80][i],2.2,130,4000,.90)); c=stereo(cr('324890',[11.9,.8,5.8][i],2.0,150,4500,1.12)); return room(shape(wide(mix(2.5,(a,.8),(b,.6,.03),(c,.35,.06)),1.4),(0,1),(.7,1),(1,0)),1.4,.34,3600,.03)
@snd('goal',-11,2)        # the whole stadium explodes: real fans at real goals
def goal(i):
    a=stereo(cr('241630',[.05,1.9][i],6.0,150,8000)); b=stereo(cr('619065',[.9,2.9][i],5.8,150,8000)); c=stereo(cr('528799',[3.4,7.6][i],5.8,150,8000)); s=drive(sweep(110,48,.4,4),2)
    y=mix(6.4,(shape(a,(0,.4),(.04,1),(.7,.8),(1,0)),.8),(shape(b,(0,.3),(.06,1),(.7,.75),(1,0)),.7,.02),(shape(c,(0,.1),(.12,1),(1,0)),.35,.05),(s,.16)); return room(wide(y,1.3),1.3,.10,5000,.03)
@snd('groan',-16,2)      # they scored: disappointed crowd
def groan(i): a=stereo(cr('619007',[.35,.5][i],2.6,120,4200,[.92,.84][i])); b=stereo(cr('124996',.05,1.9,120,3800,.80)); c=stereo(cr('324890',[5.8,11.9][i],2.2,110,2400,.74)); return room(shape(wide(mix(3.2,(a,.9),(b,.5,.04),(c,.30,.08)),1.4),(0,1),(.5,.9),(1,0)),1.6,.32,3000,.03)
@snd('clap',-18)         # a good save or tackle: short applause
def clap(i): a=stereo(cr('432329',2.2,2.6,250,8000)); b=stereo(cr('410868',.6,2.4,200,7000)); return shape(wide(mix(2.7,(a,.6),(b,.55)),1.3),(0,0),(.12,1),(.5,.8),(1,0))
# ================================================================= THE POWERS
ICK=[('403615',6.28,.14),('403615',21.08,.14),('403615',12.85,.12),('177214',1.35,.12),('177214',1.48,.12),('177214',1.73,.12),('177214',1.92,.12),('262635',.14,.10),('262635',.53,.10),('329744',5.01,.14),('329744',6.29,.12),('329744',6.56,.12)]
GL=[('203374',.02,.22),('203372',.02,.22),('371091',.02,.2),('244238',.5,.25)]
def chime(notes,d=1.4,gap=.05): return mix(d+gap*len(notes)+.1,*[(bells([(f,1,1),(f*2.76,.35,1.8),(f*5.4,.16,3)],d,dec=6),.5,i*gap) for i,f in enumerate(notes)])
@snd('ice',-10.5)          # Glass Pitch: slam, cracks running away, the floor freezes and rings
def ice(i):
    slam=mix(.8,(drive(sweep(130,40,.6,6),2.4),.9),(nz(rec('413219',.68,.7)),.55),(nz(snap('177214',1.48,.2,.8)),.7)); run=grains(ICK,58,1.35,(.7,1.7),(.15,1),.75,pan=1.); gr=stereo(cr('452645',4.5,2.2,300,12000)); fr=shape(move(noise(1.9),2200,8800,.8),(0,0),(.12,.9),(.5,.5),(1,0)); ring=chime([1175,1568,1760,2349,2637],1.6,.06)
    return room(mix(2.7,(slam,.9),(wide(run,1.2),.62,.04),(gr,.50,.10),(nz(fr),.12,.05),(ring,.22,.22)),1.9,.30,8000,.02)
@snd('iceend',-12.5)       # the ice breaks and is gone
def iceend(i): g=grains(GL,16,.75,(.75,1.5),(.25,1),1.6,pan=1.); b=nz(rec('244238',.48,1.0)); s=nz(rec('349905',.1,1.6,1.5)); return room(mix(1.9,(b,.6),(g,.5),(s,.30,.05),(drive(sweep(110,45,.35),2),.4),(chime([2637,2093,1568],.9,.07),.12,.12)),1.3,.24,8000)
@snd('slip',-19,2)       # a rival loses his feet on the ice
def slip(i): r=[1,1.12][i]; sq=shape(np.sin(2*np.pi*np.cumsum(np.interp(T(.26)/.26,[0,.4,1],[1500*r,2300*r,1100*r])*(1+.05*rng.standard_normal(int(.26*R)).cumsum()/200))/R),(0,0),(.2,1),(1,0)); return mix(.6,(sq,.10),(nz(shape(move(noise(.4),5200,2000,.8),(0,0),(.2,1),(1,0))),.5),(nz(snap('177214',1.92,.1,1.3)),.35,.02))
@snd('armed',-14)          # Fire lights the ball: spark, whoomp, burning
def armed(i): f=nz(rec('267887',.05,1.15,.95)); bu=nz(filt(rec('182120',1.9,1.5),160,6500)); return room(mix(1.9,(nz(filt(snap('396240',.78,.1),900)),.3),(nz(rec('386379',.0,.7,.85)),.45,.05),(bell(filt(f,70),900,6),.8,.06),(shape(bu,(0,0),(.12,.8),(.4,.5),(1,0)),.45,.12)),.9,.18,4200)
@snd('burn',-14)           # the keeper catches fire
def burn(i): return room(mix(1.3,(save(0),.5),(bell(nz(rec('267887',.08,1.0,1.2)),900,6),.7,.01),(grains([('422851',.7,.12),('422851',.85,.1)],12,.7,(.7,1.4)),.35,.05)),.8,.18)
@snd('blink',-11.5,2)      # Thunder jumps: crack, real high-voltage sparks, rolling thunder
def blink(i):
    r=[1,1.1][i]; th=nz(filt(rec('74892',1.96,1.2,1.1*r),60,7500)); ck=nz(filt(rec('361772',14.17,.5,1.2*r),200,9000)); z=nz(snap('403252',[1.69,2.27][i],.45)); e=nz(filt(rec('238596',[2.13,5.46][i],.7),500,9000))
    return room(mix(1.6,(shape(move(noise(.10),900,6000),(0,0),(1,1)),.35),(z,.75,.08),(nz(snap('512471',0.02,.18)),.35,.08),(shape(e,(0,1),(.3,.6),(1,0)),.55,.10),(ck,.7,.09),(th,.62,.09),(drive(sweep(160,42,.4),2.2),.4,.09)),1.2,.22,6500)
# Shadow melts into the ground
def _sink(i):
    d=1.15; t=T(d); f=np.interp(t/d,[0,1],[196,58]); v=sum(g*np.sin(2*np.pi*np.cumsum(f*m*(1+.004*np.sin(2*np.pi*(4+m)*t)))/R) for m,g in((1,1),(1.5,.5),(2.02,.5),(3.03,.25),(4.1,.12))); br=nz(move(noise(d),3000,220,.8)); b=nz(rec('378174',.05,1.0,.9)[::-1]); return room(mix(1.4,(shape(drive(v,.9),(0,0),(.12,1),(.7,.7),(1,0)),.45),(shape(br,(0,0),(.1,1),(1,0)),.6),(filt(b,120,3000),.25)),1.4,.34,2600)
SND['sink']=(_sink,0,-14,.89,True)
@snd('rise',-12)           # and bursts out behind you
def rise(i): d=.5; r=nz(move(noise(d),240,4200,.8)); return room(mix(1.4,(shape(r,(0,0),(.9,1),(1,0)),.55),(nz(rec('413219',.68,.8,.9)),.7,d-.10),(drive(sweep(140,40,.6),2.6),.7,d-.10),(shape(nz(move(noise(.7),2600,400,.8)),(0,1),(1,0)),.35,d-.08)),1.4,.30,3000)
# ================================================================= POWERS OF THE OTHER HEROES (2026-12-26): recordings already in raw.json + synthesis
def bub(n,d,lo=350,hi=1500): return mix(d,*[(sweep(f,f*1.9,.05,3,dec=3),g,a) for f,g,a in zip(rng.uniform(lo,hi,n),rng.uniform(.2,1,n),np.sort(rng.uniform(0,d-.08,n)))])
def roar(d,f0,f1,pts,q=.8): return nz(shape(move(noise(d),f0,f1,q),*pts))
@snd('pwave',-13)          # Water: the wave rises and rolls
def pwave(i): return room(mix(1.7,(roar(1.5,300,1700,((0,0),(.25,1),(.7,.8),(1,0))),.8),(roar(1.3,1800,5200,((0,0),(.35,1),(1,0))),.32,.1),(nz(bub(34,1.4)),.30,.05),(drive(sweep(90,44,.9,2,dec=2),2),.45,.1)),1.1,.22,7000)
@snd('splash',-13)
def splash(i): return room(mix(.8,(roar(.6,3600,700,((0,1),(.2,.7),(1,0))),.8),(nz(bub(14,.5,500,2200)),.4,.04),(drive(sweep(150,55,.2),2),.5),(leather(0,.12,.8),.25)),.7,.18)
@snd('ppaper',-17)         # Wind: a breath and a light flute
def ppaper(i): return room(mix(1.2,(roar(.9,900,4200,((0,0),(.5,1),(1,0)),1.6),.55),(shape(roar(.9,1174,1568,((0,0),(.4,1),(1,0)),24),(0,1),(1,1)),.45,.12),(pluck(1568,.4),.18,.35),(pluck(2093,.5),.16,.45)),1.3,.28,9000)
@snd('pfly',-16)           # the light ball sails
def pfly(i): return room(mix(1.2,(leather(0,.1,1.25),.45),(shape(roar(1.1,1600,900,((0,0),(.1,1),(1,0)),2.2)*(1+.5*np.sin(2*np.pi*9*T(1.1)))/1.5,(0,1),(1,1)),.7)),1.0,.24)
@snd('psand',-13.5)        # Sand: a funnel that grinds and turns
def psand(i): x=noise(2.0,500,6500); w=1+.6*np.sin(2*np.pi*np.cumsum(np.linspace(1.6,4.5,len(x)))/R); return room(mix(2.1,(nz(shape(x*w,(0,0),(.12,1),(.7,.7),(1,0))),.6),(nz(filt(rec('591162',.3,1.2,.6),200,5000)),.4,.05),(drive(sweep(70,38,1.6,1.5,dec=1.4),2.2),.55)),.8,.14)
@snd('pmag',-14)           # Iron: the magnet hums up, metal rings
def pmag(i): t=T(1.05); f=np.linspace(55,165,len(t)); h=sum(np.sin(2*np.pi*np.cumsum(f*k)/R)/k for k in(1,2,3,5)); return room(mix(1.4,(nz(shape(drive(nz(h),2.4),(0,0),(.8,1),(1,0))),.6),(nz(filt(snap('369081',.04,.4,.9),160,5000)),.6),(nz(filt(snap('369088',.04,.5,.7),160,5000)),.4,.01),(bells([(740,1,1),(1235,.6,1.3),(2090,.3,2)],1.1,dec=4),.18)),1.0,.2)
@snd('pblast',-11.5)       # and pushes everyone away
def pblast(i): return room(mix(1.2,(drive(sweep(210,38,.6,5),3),.8),(roar(.5,5200,300,((0,1),(.3,.5),(1,0))),.6),(nz(filt(snap('581616',.0,.6,.8),150,7000)),.5),(nz(snap('392008',26.63,.4,.9)),.6)),1.3,.26)
@snd('pnet',-14)           # Tree: roots crack out of the ground, leaves
def pnet(i): c=mix(.9,*[(nz(filt(snap('48248',ST[k%6],.10,r),180,4200)),g,a) for k,(r,g,a) in enumerate(zip(rng.uniform(.6,1.1,11),rng.uniform(.4,1,11),np.sort(rng.uniform(0,.55,11))))]); return room(mix(1.5,(nz(c),.8),(nz(filt(snap('346692',.49,.35,.8),60,900)),.5),(roar(1.0,4200,6500,((0,0),(.4,1),(1,0)),.9),.18,.2),(drive(sweep(80,45,.5),2),.5)),.7,.16)
@snd('procks',-12)         # Stone: rocks fly and lock into a wall
def procks(i): return room(mix(1.3,*[(nz(filt(snap('48248',ST[k%6],.18,r),110,5000)),g,.05+k*.055) for k,(r,g) in enumerate(zip([.9,.7,.8,.62,.75,.55,.5],[.5,.6,.6,.7,.7,.85,1]))],(nz(snap('392008',12.85,.5,.75)),.8,.38),(drive(sweep(120,40,.55),2.6),.7,.38)),.9,.2)
@snd('phit',-11.5)         # the ball against rock
def phit(i): return room(mix(.7,(drive(nz(snap('369116',.04,.35,.85)),2),.6),(nz(filt(snap('48248',ST[1],.2,.6),110,4500)),.6),(leather(0,.14,.8),.4),(drive(sweep(150,50,.25),2.4),.6)),.8,.18)
# ================================================================= BUTTONS  (one family: soft glass and felt)
def pluck(f,d=.22,b=.35): return bells([(f,1,1),(f*2,.35,1.7),(f*3.98,b*.5,3.2)],d,dec=6)
@snd('ui',-25)
def ui(i): return mix(.2,(pluck(880,.14),.5),(pluck(1319,.14),.4,.035),(noise(.006,2500,9000),.15))
@snd('no',-23)
def no(i): return mix(.3,(filt(pluck(262,.12),None,2500),.6),(filt(pluck(208,.18),None,2200),.7,.09))
@snd('ready',-20)        # a power is full
def ready(i): return room(mix(.9,(pluck(784,.35),.4),(pluck(1175,.4),.4,.07),(pluck(1568,.5),.45,.14),(nz(shape(move(noise(.5),1500,8000),(0,0),(.6,1),(1,0))),.08)),.8,.22,8000)
@snd('switch',-28)
def switch(i): return mix(.12,(pluck(1175,.09),.4),(noise(.004,3000),.2))
def drum(f0=150,f1=52,d=.45,i=0): r=f0/150; return mix(d,(nz(filt(snap('394583',[.49,3.17,4.79][i%3],d,r),45,4500)),.8),(drive(sweep(f0,f1,d,8,dec=6),2.4),.4),(nz(filt(snap('545523',7.81,.08,.8),300,3500)),.18))
@snd('tick',-15)         # 3, 2, 1
def tick(i): return room(mix(.6,(drum(170,60,.4),.7),(pluck(659,.3),.4),(nz(filt(snap('377784',.01,.12),500,6000)),.25)),1.0,.22)
@snd('tock',-21)         # last ten seconds
def tock(i): return room(mix(.3,(pluck(988,.12),.5),(nz(filt(snap('369116',.04,.08,2.2),500)),.35)),.5,.12)
@snd('horn',-13)         # kick-off drums on the versus screen
def horn(i): h=[(0,.9),(.36,.7),(.54,.7),(.72,1)]; return room(mix(2.0,*[(drum(150,50,.5),g,a) for a,g in h],*[(nz(filt(snap('377784',.01,.2),400,7000)),.35*g,a) for a,g in h],(nz(rec('413219',.68,1.0)),.5,.72)),1.6,.28)
# ================================================================= MUSIC  (stadium drums + synth brass, D minor, 100 bpm)
B=.6
def saw(f,d,det=.006): t=T(d); return sum(((f*(1+k*det)*t+j*.31)%1)*2-1 for j,k in enumerate((-1,-.4,.3,1)))/4
def brass(ns,d,hi=2600,a=.03): y=sum(saw(f,d)+.5*saw(f/2,d) for f in ns)/len(ns); return fade(filt(shape(y,(0,.7),(.08,1),(.7,.8),(1,.5)),110,hi),a,min(.12,d*.4))
def N(s): return 440*2**((s-69)/12)
@snd('win',-14)
def win(i): L=[([62,66,69],0,.28),([62,66,69],.3,.14),([64,69,73],.45,.28),([66,69,74,78],.75,1.7)]; return room(mix(3.0,*[(brass([N(x) for x in n],d,3800),.55,a) for n,a,d in L],*[(drum(),.7,a) for a in(0,.45,.75)],(nz(filt(noise(1.6,3500),None,12000))*np.exp(-3*T(1.6)),.12,.75),(chime([1175,1480,1760,2349],1.2,.08),.14,.8)),1.6,.26,6000)
@snd('lose',-17)
def lose(i): L=[([57,62,65],0,.42),([55,60,64],.45,.42),([53,57,62],.9,1.5)]; return room(mix(2.8,*[(brass([N(x) for x in n],d,1300),.55,a) for n,a,d in L],(drum(120,45,.7),.6,.9)),1.6,.30,3000)
@snd('music',-22,cut=False)      # menu loop, 8 bars, 19.2 s
def music(i):
    n=32; Lq=n*B; D=drum(140,50,.5); C=nz(filt(snap('377784',.01,.28),350,8000)); L=[]
    for b in range(8):
        o=b*4*B; L+=[(D,.85,o),(D,.55,o+1.5*B),(D,.8,o+2*B),(C,.42,o+1*B),(C,.48,o+3*B)]
        if b%2: L+=[(D,.45,o+3.5*B),(C,.22,o+3.75*B)]
        L+=[(shape(noise(.05,6500),(0,1),(1,0)),.05 if q%2 else .08,o+q*B/2) for q in range(8)]
    ch=[[50,57,62,65],[46,53,58,65],[53,57,60,65],[48,55,60,64]]
    for b in range(8):
        c=ch[b%4]; o=b*4*B; L+=[(filt(saw(N(c[0]-12),B*.42),50,420+60*(q%4)),.42,o+q*B/2) for q in range(8) if q not in(3,)]
        L.append((shape(filt(sum(saw(N(x),4*B+.5,.009) for x in c)/4,200,900+100*b),(0,0),(.15,1),(.85,1),(1,0)),.22,o))
    for o,p,d in[(0,74,1.5),(1.5,77,.5),(2,76,1),(3,72,1),(4,74,3),(8,77,1.5),(9.5,79,.5),(10,81,1.5),(11.5,79,.5),(12,76,3)]:
        L.append((filt(brass([N(p),N(p-12)],d*B*.95,2600),300),.26,(16+o)*B)); L.append((pluck(N(p+12),.8),.05,(16+o)*B))
    y=mix(Lq+2,*L); y=room(y,1.0,.14,5000)[:int((Lq+2)*R)]; m=int(Lq*R); y[:len(y)-m]+=y[m:]; p=int(.12*R); y=y[:m]; return np.r_[y[-p:],y,y[:p]]
if __name__=='__main__':
    print('name        sec  ch   LUFS  phone   peak')
    for n,(f,i,l,p,c) in SND.items():
        if ONLY and n not in ONLY and n.rstrip('0123456789') not in ONLY: continue
        rng=np.random.default_rng(sum(map(ord,n))*7+i); x=finish(f(i),l,p,c,HEAVY.get(n.rstrip('0123456789'),4.5)); wavfile.write(OUT+n+'.wav',R,(np.clip(x,-1,1)*32767).astype('i2')); print(f'{n:10s} {len(x)/R:5.2f}  {1 if x.ndim<2 else 2}  {KW(x):6.1f} {phone(x):6.1f}  {np.abs(x).max():.2f}')
