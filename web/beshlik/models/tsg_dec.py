import sys,time,numpy as np,torch
R=sys.argv[1]; sys.path.insert(0,R+'/src'); torch.set_num_threads(4)
from scipy import ndimage as nd
from skimage import measure
from triposg.models.autoencoders import TripoSGVAEModel
vae=TripoSGVAEModel.from_pretrained(R+'/w/vae',torch_dtype=torch.float32).eval(); B=1.005; D=int(sys.argv[2])
@torch.no_grad()
def run(k):
    t0=time.time(); x=torch.from_numpy(np.load(f'{R}/out/{k}_lat.npy')).float(); q=lambda idx,n:vae._decode(x,torch.from_numpy((idx/n*2*B-B).astype('f4'))[None],num_chunks=40000).sample[0,:,0].numpy()
    n=64; g=np.stack(np.meshgrid(*[np.arange(n+1)]*3,indexing='ij'),-1).reshape(-1,3); L=q(g,n).reshape((n+1,)*3); print('coarse',round(time.time()-t0),L.min(),L.max(),flush=True)
    while n<D:
        n*=2; H=nd.zoom(L,(n+1)/L.shape[0],order=1,grid_mode=False); s=L>0; e=nd.maximum_filter(s,3)!=nd.minimum_filter(s,3); e|=np.abs(L)<.35*np.abs(L).max() if n==128 else False
        if n>128: pass
        else: e=nd.binary_dilation(e)
        e=np.repeat(np.repeat(np.repeat(e,2,0),2,1),2,2)[:n+1,:n+1,:n+1]; i=np.argwhere(e); H[tuple(i.T)]=q(i,n); L=H; print(n,len(i),round(time.time()-t0),flush=True)
    s=1 if L[0,0,0]<0 else -1; v,t,_,_=measure.marching_cubes(L*s,0); v=v/n*2*B-B; np.savez(f'{R}/out/{k}.npz',v=v.astype('f4'),t=t.astype('i4')); print(k,v.shape,t.shape,v.min(0),v.max(0),'decode',round(time.time()-t0),flush=True)
for k in sys.argv[3:]: run(k)
