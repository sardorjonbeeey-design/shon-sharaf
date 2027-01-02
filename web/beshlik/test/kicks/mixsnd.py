"""mixsnd.py <out.json> : the own sounds of Fire + Wind, pure synthesis (no samples). tor_up = the whirl is born, tor_fly = it races at the goal, tor_goal = it stands in the goal, gust, ringfire"""
import sys,json,base64,subprocess,tempfile,numpy as np;from scipy.io import wavfile;from scipy.signal import butter,sosfilt
R=44100;rng=np.random.default_rng(11);T=lambda d:np.arange(int(d*R))/R
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'bp',fs=R,output='sos'),x);lp=lambda x,a:sosfilt(butter(2,a,'lp',fs=R,output='sos'),x)
def pink(n):X=np.fft.rfft(rng.standard_normal(n));X/=np.sqrt(np.maximum(np.arange(len(X)),15));x=np.fft.irfft(X,n);return x/np.abs(x).max()
def slide(x,f,q):
    """a resonant filter whose tone follows f(t): the voice of the wind"""
    y=np.zeros(len(x));l=b=0.;g=2*np.sin(np.pi*np.minimum(f,7000)/R)
    for i in range(len(x)):h=x[i]-l-q*b;b+=g[i]*h;l+=g[i]*b;y[i]=b
    return y/max(1e-9,np.abs(y).max())
env=lambda t,P:np.interp(t,[p[0] for p in P],[p[1] for p in P])
def crackle(d,rate,t0=0):
    x=np.zeros(int(d*R))
    for s in rng.uniform(t0,d-.03,int(rate*d)):n=int(rng.uniform(.002,.012)*R);i=int(s*R);x[i:i+n]+=rng.standard_normal(n)*np.exp(-np.linspace(0,6,n))*rng.uniform(.2,1)**2
    return bp(x,900,9000)
def whirl(d,F,A,turn=7.):
    t=T(d);n=len(t);f=env(t,F);w=1+.22*np.sin(2*np.pi*np.cumsum(env(t,[(0,turn*.6),(d,turn*1.4)]))/R)
    a=slide(pink(n),f*w,.16);b=slide(pink(n),f*1.98*w,.10);lo=lp(pink(n),170);rum=lo/np.abs(lo).max()*(1+.5*np.sin(2*np.pi*turn*t))
    c=crackle(d,90);return (.55*a+.28*b+.62*rum+.34*c/np.abs(c).max())*env(t,A)
def st(x,d):
    """a slow turn from ear to ear"""
    p=np.sin(2*np.pi*1.5*T(d)[:len(x)]);return np.stack([x*(1-.32*p),x*(1+.32*p)],1)
def boom(d,f0=95,f1=32):t=T(d);f=f1+(f0-f1)*np.exp(-9*t);return np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-4.2*t)
def add(x,y,at=0,g=1):i=int(at*R);n=min(len(y),len(x)-i);x[i:i+n]+=g*y[:n];return x
S={}
S['tor_up']=st(add(whirl(1.5,[(0,180),(.9,760),(1.5,420)],[(0,0),(.12,.5),(.85,1),(1.5,0)],6),boom(.9),.0,.55),1.5)
S['tor_fly']=st(whirl(2.3,[(0,260),(1.3,980),(2.3,560)],[(0,0),(.2,.55),(1.3,1),(2.3,0)],8),2.3)
g=whirl(3.2,[(0,820),(.7,540),(2.2,700),(3.2,240)],[(0,.5),(.1,1),(2.2,.9),(3.2,0)],5);add(g,boom(1.4,120,30),0,1.1);add(g,boom(1.1,70,28),.75,.6);S['tor_goal']=st(g,3.2)
S['gustw']=st(slide(pink(int(.75*R)),env(T(.75),[(0,500),(.22,2300),(.75,500)]),.35)*env(T(.75),[(0,0),(.13,1),(.3,.6),(.75,0)]),.75)
r=.5*slide(pink(int(1.1*R)),env(T(1.1),[(0,300),(.2,1100),(1.1,350)]),.5)*env(T(1.1),[(0,0),(.08,1),(.4,.45),(1.1,0)]);c=crackle(1.1,160);r+=.5*c/np.abs(c).max()*env(T(1.1),[(0,0),(.1,1),(1.1,0)]);add(r,boom(.6,110,45),0,.5);S['ringfire']=st(r,1.1)
LV=dict(tor_up=-15,tor_fly=-16,tor_goal=-13,gustw=-17,ringfire=-16);O={}
for k,x in S.items():
    x=np.tanh(x/np.abs(x).max()*1.5);x*=10**(LV[k]/20)/np.sqrt((x**2).mean());x*=min(1,.96/np.abs(x).max());f=tempfile.mktemp('.wav');wavfile.write(f,R,(x*32767).astype('i2'));a=np.abs(x[:,0])
    d=subprocess.run(['ffmpeg','-v','error','-i',f,'-c:a','libmp3lame','-q:a','4','-f','mp3','-'],capture_output=True,check=True).stdout;O[k]=[round(float(np.argmax(a>a.max()*.1)/R),4),base64.b64encode(d).decode()];print(k,round(len(x)/R,2),'s rms',round(20*np.log10(np.sqrt((x**2).mean())),1),'peak',round(float(np.abs(x).max()),2),len(d)//1000,'KB')
json.dump(O,open(sys.argv[1],'w'))
