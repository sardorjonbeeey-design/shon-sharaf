"""Take the stripes off the shorts of the ten cut-out drawings (no brand look). Run after prep.py and prep2.py.
Each band is drawn by hand (hem: left, middle, right; leg opening: right, middle, left) and filled with the white cloth just right of it."""
from PIL import Image,ImageDraw; import numpy as np,os
from scipy import ndimage as N
S='/tmp/claude-0/s/568634199091/scratchpad/look4/'
Q=dict(ice=[(88,104),(112,94),(136,92),(93,154),(72,157),(46,168)],fire=[(126,79),(145,69),(166,67),(128,118),(106,121),(82,131)],stone=[(106,44),(140,36),(170,35),(111,181),(85,185),(58,189)],lightning=[(112,146),(140,136),(165,136),(116,198),(88,201),(58,204)],water=[(110,110),(142,99),(170,97),(107,204),(80,208),(52,214)],wind=[(158,86),(182,73),(206,69),(173,132),(150,137),(122,149)],sand=[(128,88),(155,79),(176,77),(128,133),(106,137),(80,148)],shadow=[(122,66),(155,55),(188,51),(147,118),(115,121),(78,128)],tree=[(86,106),(112,96),(137,93),(97,153),(72,158),(48,168)],iron=[(128,126),(148,119),(169,116),(100,242),(84,244),(68,246)])
o=Image.new('RGB',(5*360,2*400),(90,90,90))
for i,(k,q) in enumerate(Q.items()):
    q=q[:1]+[(q[1][0],q[1][1]-4)]+q[2:4]+[(q[4][0],q[4][1]+1)]+q[5:]
    im=Image.open(S+f'orig/c_{k}.png'); a=np.asarray(im).astype(float).copy(); H,W=a.shape[:2]
    M=Image.new('L',(W*2,H*2)) ; ImageDraw.Draw(M).polygon([(2*(x+360),2*(y+700)) for x,y in q],fill=255); m=N.gaussian_filter(np.asarray(M.resize((W,H),4)).astype(float)/255,.8)
    A,B=np.array(q[2],float)+(360,700),np.array(q[3],float)+(360,700); d=B-A; L=np.hypot(*d); d/=L; n=np.array([-d[1],d[0]]); n*=np.sign(n[0])
    y,x=np.nonzero(m>.002); P=np.stack([x,y],1)-A; v=np.clip(P@d,9,L-15); u=np.clip(-(P@n)/46,0,1.6)
    col=0
    for off in(5,8,11): T=A+v[:,None]*d+off*n; col=col+np.stack([N.map_coordinates(N.gaussian_filter(a[...,j],.7) if off==5 else a[...,j],[T[:,1],T[:,0]],order=1) for j in range(3)],1)/3
    col*=(1-.07*u)[:,None]; w=m[y,x][:,None]; a[y,x,:3]=a[y,x,:3]*(1-w)+col*w; a[y,x,3]=np.maximum(a[y,x,3],255*w[:,0])
    im=Image.fromarray(np.clip(a,0,255).astype('u1')); im.save(S+f'c_{k}.png'); im.resize((543,724),3).save(S+f's_{k}.png'); c=im.crop((360,700,720,1080)); o.paste(c,(i%5*360,i//5*400),c)
o.save(S+'../z.png')
