"""mend.py <scratch> <id> <part> <part..> : after hero_paint.py. Thin folded parts (Sand's turban end) get dark dots where the bake hit the back side; they take the colour around them."""
import sys,json,numpy as np; from PIL import Image,ImageDraw; from scipy.ndimage import binary_dilation,distance_transform_edt,gaussian_filter
S,k=sys.argv[1:3]; z=np.load(f'{S}/hb/{k}_web.npz'); P=json.loads(str(z['meta']))['parts']; p=f'{S}/hb/{k}_t0.png'; a=np.asarray(Image.open(p).convert('RGB')).copy(); H=len(a); M=Image.new('L',(H,H)); d=ImageDraw.Draw(M); pt=z['PT'][z['F'][:,0]]
for n in sys.argv[3:]:
    for f in z['F'][pt==P.index(n)]: d.polygon([(float(u)*H,(1-float(v))*H) for u,v in z['UV'][f]],fill=255)
M=np.asarray(M)>0; lum=a.max(2); ref=np.median(lum[M]); bad=binary_dilation(M&(lum<ref*.62),iterations=3)&M; ix=distance_transform_edt(bad|~M,return_distances=False,return_indices=True); b=a[ix[0],ix[1]].astype('f4'); b=np.stack([gaussian_filter(b[...,c],2) for c in range(3)],2); a[bad]=b[bad].clip(0,255).astype('u1'); Image.fromarray(a).save(p); print(k,'dots',int(bad.sum()),'of',int(M.sum()),'median',ref)
