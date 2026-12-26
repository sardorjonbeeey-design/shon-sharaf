"""more.py <music dir> <voice dir> <chosen.json> : the free music and the commentator into pack.json (the other sounds stay as they are).
music dir: the two files named in MUS (see SOURCES.md). voice dir + chosen.json: takes from voice_say.py and the list picked by voice_check.py --pick.
Every file starts with .12 s from the end of its loop (PAD in sfx.js) so a phone never clicks at the join."""
import sys,json,base64,subprocess,os,numpy as np,tempfile; from scipy.io import wavfile
M,V,C=sys.argv[1:4]; P=os.path.dirname(os.path.abspath(__file__))+'/pack.json'; D=json.load(open(P)); PAD=.12; R=44100
MUS=dict(music=('Of_Far_Different_Nature_-_Bouncer_(CC0).wav',24.376,60.),musichot=('fever_stadium_climax_bpm180_0.ogg',0.,53.3333))
ff=lambda *a,i=None:subprocess.run(['ffmpeg','-v','error',*a],input=i,capture_output=True,check=True).stdout
def mp3(x,r,*q):
    with tempfile.NamedTemporaryFile(suffix='.wav') as f: wavfile.write(f.name,r,(np.clip(x,-1,1)*32767).astype('i2')); return base64.b64encode(ff('-i',f.name,'-c:a','libmp3lame',*q,'-f','mp3','-')).decode()
for k in[k for k in D if k.startswith(('music','en_','ru_'))]: del D[k]
for n,(f,s,L) in MUS.items():
    x=np.frombuffer(ff('-i',f'{M}/{f}','-af','loudnorm=I=-17:TP=-1.5:LRA=11','-ar',str(R),'-ac','2','-f','f32le','-'),'f4').reshape(-1,2); a,l,p,e=round(s*R),round(L*R),round(PAD*R),round(.25*R); y=x[a:a+l].copy()
    c=round(.012*R); w=np.linspace(0,1,c)[:,None]
    if a>=c: y[-c:]=y[-c:]*(1-w)+x[a-c:a]*w           # the last 12 ms melt into what comes before the first beat
    else: y[-c:]*=1-w*.6
    o=np.concatenate([y[-p:],y,y[:e]]); D[n]=[0.,mp3(o,R,'-b:a','112k')]; print(n,round(len(o)/R,2),'s',len(D[n][1])//1365,'KB')
AF='silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse,highpass=f=130,equalizer=f=3000:t=q:w=1:g=4,acompressor=threshold=-20dB:ratio=4:attack=4:release=90:makeup=3,aecho=0.85:0.6:70|130:0.16|0.08'
t=0
for n,f in json.load(open(C)).items():
    x=np.frombuffer(ff('-i',f'{V}/{f}.wav','-af',AF,'-ar',str(R),'-ac','1','-f','f32le','-'),'f4').copy(); q=np.sqrt(np.mean(np.sort(np.abs(x))[len(x)//2:]**2)); x=np.tanh(x*.30/q*1.05)*.92; x=np.concatenate([np.zeros(round(.02*R)),x]); a=np.abs(x); D[n]=[round(float(np.argmax(a>a.max()*.1)/R),4),mp3(x,R,'-b:a','72k')]; t+=len(D[n][1])
print(len(json.load(open(C))),'lines',t//1365,'KB'); json.dump(D,open(P,'w')); print('all',round(sum(len(v[1]) for v in D.values())/1e6,2),'MB')
