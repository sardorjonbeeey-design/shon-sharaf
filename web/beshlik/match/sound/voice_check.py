import sys,glob,json,torch,librosa,numpy as np
from transformers import WhisperForConditionalGeneration as W,WhisperProcessor as P
torch.set_num_threads(2);p=P.from_pretrained('w');m=W.from_pretrained('w');J={j[0]:j for j in json.load(open(sys.argv[1]))}
for f in sorted(glob.glob(sys.argv[2]+'/*.wav')):
    n=f.split('/')[-1][:-4]; y,_=librosa.load(f,sr=16000); f0=librosa.yin(y,fmin=70,fmax=600,sr=16000); r=librosa.feature.rms(y=y)[0]; v=f0[:len(r)][r[:len(f0)]>r.max()*.3]
    i=m.generate(p(y,sampling_rate=16000,return_tensors='pt').input_features,language='ru' if J[n][1]=='Russian' else 'en',task='transcribe',max_new_tokens=60)
    print(n,'%.1fs'%(len(y)/16000),'pitch %d'%np.median(v),'|',J[n][4],'->',p.batch_decode(i,skip_special_tokens=True)[0],flush=True)
