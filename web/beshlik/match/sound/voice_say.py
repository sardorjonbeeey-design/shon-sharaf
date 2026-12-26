import torch,sys,json,time,soundfile as sf,os
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4)
jobs=json.load(open(sys.argv[1])); os.makedirs(sys.argv[2],exist_ok=True); lim=float(sys.argv[3]) if len(sys.argv)>3 else 1e9; T=time.time()
M=Qwen3TTSModel.from_pretrained('m',device_map='cpu',dtype=torch.bfloat16,attn_implementation='sdpa'); print('loaded',round(time.time()-T,1),flush=True)
for n,lang,spk,ins,txt in jobs:
    p=f'{sys.argv[2]}/{n}.wav'
    if os.path.exists(p) or time.time()-T>lim: continue
    t=time.time(); torch.manual_seed(abs(hash(n))%9999 if 0 else sum(map(ord,n)))
    w,sr=M.generate_custom_voice(text=txt,language=lang,speaker=spk,instruct=ins,max_new_tokens=140); sf.write(p,w[0],sr); print(n,round(len(w[0])/sr,2),'s audio in',round(time.time()-t,1),flush=True)
print('ALL',round(time.time()-T),flush=True)
