"""preview.py <out> [shirt hex] [boots hex] [heroes] : the menu heroes with other clothes, painted exactly like match/night.js does it"""
import sys,os; from PIL import Image; import numpy as np
D=os.path.dirname(os.path.abspath(__file__))+'/'; h=lambda s:[int(s[i:i+2],16) for i in(0,2,4)]
def paint(k,S,N,B):
    a=Image.open(D+k+'.webp').convert('RGBA'); m=np.asarray(Image.open(D+k+'_m.png').convert('RGB').resize(a.size,2)).astype(float)/255; d=np.asarray(a).astype(float).copy()
    if S: q=m[...,0:1]; l=np.minimum(1.35,d[...,2:3]/190); f=.22+.78*l; d[...,:3]+=(np.minimum(255,np.array(S)*f)-d[...,:3])*q
    if N: q=m[...,2:3]; d[...,:3]+=(np.array(N)-d[...,:3])*q
    if B: q=m[...,1:2]; l=np.minimum(1.3,(d[...,0:1]*.3+d[...,1:2]*.5+d[...,2:3]*.2)/205); f=.12+.88*l*l; d[...,:3]+=(np.minimum(255,np.array(B)*f)-d[...,:3])*q
    return Image.fromarray(d.clip(0,255).astype('u1'),'RGBA')
if __name__=='__main__':
    K=(sys.argv[4] if len(sys.argv)>4 else 'ice,fire,stone,lightning,water,wind,sand,shadow,tree,iron').split(','); n=min(5,len(K)); o=Image.new('RGB',(n*400,-(-len(K)//n)*540),(70,50,130))
    for i,k in enumerate(K): a=paint(k,h(sys.argv[2]),[20,30,90],h(sys.argv[3])).resize((400,533),3); o.paste(a,(i%n*400,i//n*540),a)
    o.save(sys.argv[1])
