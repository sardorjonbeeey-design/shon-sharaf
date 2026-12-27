from PIL import Image; import numpy as np, glob, os
from scipy import ndimage as N
import colorsys
S='/tmp/claude-0/s/568634199091/scratchpad/look4/'
nm=dict(zip('01 02 03 04 05 06 07 08 09 10'.split(),'ice fire stone lightning water wind sand shadow tree iron'.split()))
for f in sorted(glob.glob('/workspace/shon-sharaf/web/beshlik/art/element_[01]*.jpg')):
    k=nm[os.path.basename(f)[8:10]]; a=np.asarray(Image.open(S+k+'.png')).copy()
    if k in('fire','shadow','lightning'):
        al=a[...,3]/255; m=N.binary_fill_holes(N.binary_closing(al>.35,iterations=7)); m=N.binary_opening(m,iterations=3); m[(930 if k!='fire' else 1448):]=False
        a[...,3]=np.maximum(al,np.clip(N.gaussian_filter(m.astype(float),1.6)*1.6-.6,0,1))*255
    a[int(a.shape[0]*.975):,:,3]=0
    im=Image.fromarray(a); im.save(S+'c_'+k+'.png'); im.resize((543,724),3).save(S+'s_'+k+'.png')
a=np.asarray(Image.open(S+'c_fire.png')).astype(float); r,g,b=a[...,0],a[...,1],a[...,2]
m=np.clip((b-r*1.05-18)/40,0,1)*(b>45); yy=np.arange(a.shape[0])[:,None]; m=m*(yy>480)*(yy<920); l=np.clip(b/190,0,1.35)
for n,c in dict(white='#F4F6FA',black='#232A40',sky='#39C4FF',violet='#8A3CF0',yellow='#FFD21E',gold='#E09A12').items():
    c=np.array([int(c[i:i+2],16) for i in(1,3,5)],float); q=a.copy(); t=np.clip(c*(.25+.75*l[...,None]),0,255); 
    q[...,:3]=a[...,:3]*(1-m[...,None])+t*m[...,None]
    if n in('white','yellow','sky'): # number must stay readable
        z=(a[...,:3].min(2)>150)&(np.arange(a.shape[1])[None]>560)&(np.arange(a.shape[1])[None]<700)&(yy>570)&(yy<730); z=N.gaussian_filter(z.astype(float),.8)[...,None]; q[...,:3]=q[...,:3]*(1-z)+np.array([16,36,107.])*z
    im=Image.fromarray(q.astype('u1')); im.save(S+f'f_{n}.png'); im.crop((400,470,830,860)).save(S+f't_{n}.png')
Image.fromarray(a.astype('u1')).crop((400,470,830,860)).save(S+'t_blue.png')
o=Image.new('RGB',(1800,900),(235,235,235)); x=0
for i,n in enumerate(['c_fire','c_shadow','c_lightning','f_white','f_violet','f_gold']): q=Image.open(S+n+'.png').resize((300,400)); o.paste(q,(i*300,0),q)
for i,n in enumerate(['blue','white','black','sky','violet','yellow','gold']): q=Image.open(S+f't_{n}.png').resize((250,227)); o.paste(q,(i*255,450),q)
o.save(S+'../z.png')
