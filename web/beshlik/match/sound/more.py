"""more.py <music dir> <voice dir> <chosen.json> : the free music and the commentator into pack.json (the other sounds stay as they are).
music dir: the two files named in MUS (see SOURCES.md). voice dir + chosen.json: made by voice_cut.py (ch.json).
Every file starts with .12 s from the end of its loop (PAD in sfx.js) so a phone never clicks at the join."""
import sys,json,base64,subprocess,os,numpy as np,tempfile; from scipy.io import wavfile
M,V,C=sys.argv[1:4]; P=os.path.dirname(os.path.abspath(__file__))+'/pack.json'; D=json.load(open(P)); PAD=.12; R=44100
MUS=dict(music=('Of_Far_Different_Nature_-_Bouncer_(CC0).wav',24.376,60.),musichot=('fever_stadium_climax_bpm180_0.ogg',0.,53.3333))
ff=lambda *a,i=None:subprocess.run(['ffmpeg','-v','error',*a],input=i,capture_output=True,check=True).stdout
def mp3(x,r,*q):
    with tempfile.NamedTemporaryFile(suffix='.wav') as f: wavfile.write(f.name,r,(np.clip(x,-1,1)*32767).astype('i2')); return base64.b64encode(ff('-i',f.name,'-c:a','libmp3lame',*q,'-f','mp3','-')).decode()
for k in[k for k in D if k.startswith(('music','en_','ru_','uz_','ar_'))]: del D[k]
for n,(f,s,L) in MUS.items():
    x=np.frombuffer(ff('-i',f'{M}/{f}','-af','loudnorm=I=-17:TP=-1.5:LRA=11','-ar',str(R),'-ac','2','-f','f32le','-'),'f4').reshape(-1,2); a,l,p,e=round(s*R),round(L*R),round(PAD*R),round(.25*R); y=x[a:a+l].copy()
    c=round(.012*R); w=np.linspace(0,1,c)[:,None]
    if a>=c: y[-c:]=y[-c:]*(1-w)+x[a-c:a]*w           # the last 12 ms melt into what comes before the first beat
    else: y[-c:]*=1-w*.6
    o=np.concatenate([y[-p:],y,y[:e]]); D[n]=[0.,mp3(o,R,'-b:a','112k')]; print(n,round(len(o)/R,2),'s',len(D[n][1])//1365,'KB')
t=0
for n,f in json.load(open(C)).items():      # the voice stays as recorded: only a low cut and one loudness (sad lines a little softer)
    x=np.frombuffer(ff('-i',f'{V}/{f}.wav','-af','highpass=f=90','-ar',str(R),'-ac','1','-f','f32le','-'),'f4').copy(); q=np.sqrt(np.mean(np.sort(np.abs(x))[len(x)//2:]**2)); x*=(.21 if any(k in n for k in('against','lose','post2')) else .26)/q; a=np.abs(x); k=.75; x=np.where(a>k,np.sign(x)*(k+(1-k)*np.tanh((a-k)/(1-k))),x)*.97; x=np.concatenate([np.zeros(round(.02*R)),x]); a=np.abs(x); D[n]=[round(float(np.argmax(a>a.max()*.1)/R),4),mp3(x,R,'-b:a','96k')]; t+=len(D[n][1])
print(len(json.load(open(C))),'lines',t//1365,'KB'); json.dump(D,open(P,'w')); print('all',round(sum(len(v[1]) for v in D.values())/1e6,2),'MB')
