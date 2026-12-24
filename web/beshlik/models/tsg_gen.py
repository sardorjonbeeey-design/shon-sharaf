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
@torch.no_grad()
def dec(k,x,d=6,h=8):
    t0=time.time(); f=lambda p:torch.cat([vae.decode(x,sampled_points=q).sample for q in p.split(20000,1)],1) ; v,t=hierarchical_extract_geometry(f,torch.device('cpu'),bounds=(-1.005,)*3+(1.005,)*3,dense_octree_depth=d,hierarchical_octree_depth=h)[0]; np.savez(f'{R}/out/{k}.npz',v=v,t=t); print(k,v.shape,t.shape,v.min(0),v.max(0),'decode',round(time.time()-t0),flush=True)
for k in ids: gen(k)
