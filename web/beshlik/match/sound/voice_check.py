"""voice_check.py <lines.json> <dir> [chosen.json] : read every take back with Whisper; with a third argument, keep the best take of each line."""
import sys,glob,json,torch,librosa,difflib,re,os,numpy as np
from transformers import WhisperForConditionalGeneration as W,WhisperProcessor as P
torch.set_num_threads(2);p=P.from_pretrained('w');m=W.from_pretrained('w');J={j[0]:j for j in json.load(open(sys.argv[1]))}
K=lambda s:re.sub(r'[^a-zа-я0-9]','',re.sub(r'(.)\1+',r'\1',s.lower().replace('ё','е').replace('10','ten' if 'en' in LG else 'десять')))
best={}
for f in sorted(glob.glob(sys.argv[2]+'/*.wav')):
    n=f.split('/')[-1][:-4]
    if n not in J: continue
    LG='en' if J[n][1]=='English' else 'ru'; y,_=librosa.load(f,sr=16000); d=len(y)/16000; i=m.generate(p(y,sampling_rate=16000,return_tensors='pt').input_features,language=LG,task='transcribe',max_new_tokens=50); h=p.batch_decode(i,skip_special_tokens=True)[0]
    f0=librosa.yin(y,fmin=70,fmax=600,sr=16000); r=librosa.feature.rms(y=y)[0]; v=float(np.median(f0[:len(r)][r[:len(f0)]>r.max()*.3])); a=difflib.SequenceMatcher(None,K(J[n][4]),K(h)).ratio(); want=.6+len(J[n][4])*.075; s=a-.12*max(0,d/want-1.25)-.1*max(0,want/d-1.6)+min(v,330)/3300
    print(n,'%.1fs'%d,'pitch %d'%v,'words %.2f'%a,'score %.2f'%s,'|',J[n][4],'->',h.strip()[:70],flush=True); g=n.split('~')[0]; best.setdefault(g,[]).append((s,a,n))
if len(sys.argv)>3:
    C={}
    for g,L in best.items():
        L.sort(reverse=True); G2=[q for q in L if q[1]>.72][:2] if re.search('_(goal|save|post|against)',g) else []
        if len(G2)>1:
            for i,q in enumerate(G2): C[g+str(i+1)]=q[2]     # two good takes: the game takes turns
        else: C[g]=L[0][2]
        print('PICK' if max(L)[1]>.72 else 'WEAK',g,max(L)[2],round(max(L)[1],2))
    old=json.load(open(sys.argv[3])) if os.path.exists(sys.argv[3]) else {}; old.update(C); json.dump(old,open(sys.argv[3],'w'),indent=0)
