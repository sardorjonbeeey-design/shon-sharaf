"""Sound for Glass Pitch, made from scratch. gp_sound.py <out.wav>"""
import sys,numpy as np; from scipy.signal import butter,sosfilt; from scipy.io import wavfile
SR=48000; N=int(SR*150/24)+SR//2; o=np.zeros((N,2)); r=np.random.default_rng(3); T=lambda f:(f-1)/24
def put(x,t,g,p=0.): i=int(t*SR); n=min(len(x),N-i); o[i:i+n,0]+=x[:n]*g*(1-max(p,0)); o[i:i+n,1]+=x[:n]*g*(1+min(p,0))
def bp(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
tt=lambda d:np.arange(int(d*SR))/SR
t=tt(7); w=bp(r.normal(size=len(t)),120,900); put(w*(.6+.4*np.sin(t*1.3)),0,.10); put(bp(r.normal(size=len(t)),400,2200)*(.5+.5*np.sin(t*.7))**2,0,.035)      # stadium air and crowd
t=tt(1.3); f=60+240*(t/1.3)**2; put(np.sin(2*np.pi*np.cumsum(f)/SR)*(t/1.3)**2,T(8),.22); put(bp(r.normal(size=len(t)),2500,9000)*(t/1.3)**3,T(8),.35)                       # charge
def whoosh(d,lo,hi,g,at): t=tt(d); n=r.normal(size=len(t)); e=np.sin(np.pi*t/d)**2; k=len(t)//24; x=np.concatenate([bp(n[i*k:(i+1)*k+400],lo+(hi-lo)*i/24,(lo+(hi-lo)*i/24)*2.2)[400 if i else 0:][:k] for i in range(24)]); x=np.resize(x,len(t)); put(x*e,at,g)
whoosh(.5,300,1400,1.0,T(24)); whoosh(.28,1600,400,1.3,T(34))
h=T(39); t=tt(1.8); put(np.sin(2*np.pi*(38*t+14*(1-np.exp(-t*16))))*np.exp(-t*2.6),h,1.0); put(np.tanh(r.normal(size=len(t))*2)*np.exp(-t*26),h,.55); put(bp(r.normal(size=len(t)),60,260)*np.exp(-t*3.2),h,1.6)
def crack(at,g,p): t=tt(.16); put(bp(r.normal(size=len(t)),1800,11000)*np.exp(-t*r.uniform(35,90)),at,g,p)
for _ in range(70): crack(h+.03+r.random()**1.4*1.5,r.uniform(.15,.75),r.uniform(-.8,.8))
for _ in range(46): # glassy chimes as crystals rise
    t=tt(1.5); f=r.choice([1318,1568,1976,2349,2637,3136,3951])*r.uniform(.995,1.005); put((np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*6))*np.exp(-t*r.uniform(3,8)),h+.12+r.random()*1.6,r.uniform(.02,.075),r.uniform(-.9,.9))
for k,f in enumerate((55,82.4,110,164.8,220,329.6)): t=tt(2.6); put(np.sin(2*np.pi*f*t)*np.clip(t/.5,0,1)*np.exp(-np.clip(t-1.2,0,9)*1.2),T(92),.085)
t=tt(1.4); put(np.sin(2*np.pi*46*t)*np.exp(-t*4),T(106),.6); put(bp(r.normal(size=len(t)),3000,12000)*np.exp(-t*7),T(106),.22)
for d,g in((.061,.22),(.113,.16),(.197,.11)): i=int(d*SR); o[i:]+=o[:-i][:,::-1]*g
o[-SR//2:]*=np.linspace(1,0,SR//2)[:,None]; o=np.tanh(o*1.1); o/=abs(o).max()/.92; wavfile.write(sys.argv[1],SR,(o[:int(SR*150/24)]*32767).astype('i2'))
