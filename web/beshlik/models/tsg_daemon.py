import sys,time,os,numpy as np,torch
sys.path.insert(0,sys.argv[1]+'/src'); R=sys.argv[1]; steps=int(sys.argv[2]); ids=sys.argv[3:]
torch.set_num_threads(4)
from PIL import Image
from transformers import Dinov2Model,BitImageProcessor
from triposg.pipelines.pipeline_triposg import TripoSGPipeline
from triposg.models.autoencoders import TripoSGVAEModel
from triposg.models.transformers import TripoSGDiTModel
from triposg.schedulers import RectifiedFlowScheduler
from triposg.inference_utils import hierarchical_extract_geometry
W=R+'/w'; t=time.time()
tr=TripoSGDiTModel.from_pretrained(W+'/transformer',torch_dtype=torch.bfloat16); vae=TripoSGVAEModel.from_pretrained(W+'/vae',torch_dtype=torch.float32); en=Dinov2Model.from_pretrained(W+'/image_encoder_dinov2',torch_dtype=torch.bfloat16); fe=BitImageProcessor.from_pretrained(W+'/feature_extractor_dinov2'); sc=RectifiedFlowScheduler.from_pretrained(W+'/scheduler')
print('loaded',round(time.time()-t),flush=True)
@torch.no_grad()
def gen(k,seed=42,g=7.):
    im=Image.open(f'{R}/in/{k}.png').convert('RGB'); e=en(fe(im,return_tensors='pt').pixel_values.to(torch.bfloat16)).last_hidden_state; e=torch.cat([torch.zeros_like(e),e]); sc.set_timesteps(steps); x=torch.randn((1,2048,tr.config.in_channels),generator=torch.Generator().manual_seed(seed)); t0=time.time()
    for i,t in enumerate(sc.timesteps):
        n=tr(torch.cat([x]*2).to(torch.bfloat16),t.expand(2),encoder_hidden_states=e,return_dict=False)[0].float(); u,c=n.chunk(2); x=sc.step(u+g*(c-u),t,x,return_dict=False)[0].float()
        if i in(0,4): print(k,'step',i,round(time.time()-t0,1),flush=True)
    np.save(f'{R}/out/{k}_lat.npy',x.numpy()); print(k,'latent',round(time.time()-t0),flush=True); return x

from scipy import ndimage as nd
from skimage import measure
B=1.005
@torch.no_grad()
def dec(k,x,D):
    t0=time.time(); x=x.float(); q=lambda i,n:vae._decode(x,torch.from_numpy((i/n*2*B-B).astype('f4'))[None],num_chunks=40000).sample[0,:,0].numpy()
    n=64; L=q(np.stack(np.meshgrid(*[np.arange(n+1)]*3,indexing='ij'),-1).reshape(-1,3),n).reshape((n+1,)*3)
    while n<D:
        n*=2; H=nd.zoom(L,(n+1)/L.shape[0],order=1); s=L>0; e=nd.maximum_filter(s,3)!=nd.minimum_filter(s,3)
        if n==128: e|=np.abs(L)<.35*np.abs(L).max(); e=nd.binary_dilation(e)
        e=np.repeat(np.repeat(np.repeat(e,2,0),2,1),2,2)[:n+1,:n+1,:n+1]; i=np.argwhere(e); H[tuple(i.T)]=q(i,n); L=H.astype('f4')
    v,t,_,_=measure.marching_cubes(L if L[0,0,0]<0 else -L,0); np.savez(f'{R}/out/{k}.npz',v=(v/n*2*B-B).astype('f4'),t=t[:,::-1].astype('i4')); print(k,v.shape,'decode',D,round(time.time()-t0),flush=True)
# queue.txt: one "<id> <grid>" per line, re-read every time so the order can be changed while it runs
while True:
    todo=[l.split() for l in open(R+'/queue.txt') if l.strip()]; todo=[a for a in todo if not os.path.exists(f'{R}/out/{a[0]}_{a[1]}.done')]
    if not todo: time.sleep(4); continue
    k,D=todo[0]; f=f'{R}/out/{k}_lat.npy'; dec(k,torch.from_numpy(np.load(f)) if os.path.exists(f) else gen(k),int(D)); open(f'{R}/out/{k}_{D}.done','w').close()
