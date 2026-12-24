"""Any hero's turnaround sheet -> four aligned views (front, side facing left, back, side facing right) on one canvas.
Canvas: 440 wide, 860 high, body axis at x=220, ground at row 812, one scale for the whole hero. K = pixels per canvas pixel."""
import numpy as np,os; from PIL import Image; from scipy import ndimage as nd
HERE=os.path.dirname(os.path.abspath(__file__)); W,H,CX,GR,K=440,860,220,812,3
XR=dict(stone=((0,400),(400,593),(580,985),(965,1165)),iron=((0,388),(388,570),(580,965),(982,1150)))
SLIM=((0,370),(371,634),(612,945),(918,1190)); COLLAR=dict(stone=300,iron=330)
def fg(a,small=250):
    bg=np.median(np.r_[a[4:60,4:-4].reshape(-1,3),a[-60:-4,4:-4].reshape(-1,3)],0); d=np.abs(a-bg).max(-1); g=nd.gaussian_gradient_magnitude(a.mean(-1),.8); near=(d<9)&(g<5); l,n=nd.label(near); s=nd.sum(near,l,range(1,n+1)); out=np.isin(l,1+np.flatnonzero(s>small)); m=~out; m=nd.binary_opening(m,iterations=2); l,n=nd.label(m); s=nd.sum(m,l,range(1,n+1)); return np.isin(l,1+np.flatnonzero(s>150))
def classes(a):
    r,g,b=a[...,0],a[...,1],a[...,2]; mx,mn=a.max(-1),a.min(-1); return (b-r>75)&(g>r+8)&(g<140)&(b-g>60),(mn>165)&(mx-mn<46)
def load(k):
    a=np.asarray(Image.open(f'{HERE}/../../art/turn/{k}.jpg').convert('RGB')).astype('f4'); M=fg(a,250 if k not in('shadow','lightning','tree') else 45); V=[]
    for x0,x1 in XR.get(k,SLIM):
        m=np.zeros_like(M); m[:,x0:x1]=M[:,x0:x1]; l,n=nd.label(nd.binary_dilation(m,iterations=2)); l=np.where(m,l,0); s=nd.sum(m,l,range(1,n+1)); b=int(np.argmax(s)); B=nd.find_objects(l); keep=[b+1]+[i+1 for i in range(n) if i!=b and s[i]>150 and B[i] and B[i][1].start>x0+3 and B[i][1].stop<x1-3]; V.append(np.isin(l,keep))
    return a,V
def rows(a,m):
    bl,wh=classes(a); bl&=m; r=np.flatnonzero(bl.sum(1)>25); r=r[(r>250)]; run=np.split(r,np.flatnonzero(np.diff(r)>6)+1); y=np.flatnonzero(m.sum(1)>3); return y[0],y[-1],max(run,key=len)[0],max(run,key=len)[-1]
if __name__=='__main__':
    import sys
    S=sys.argv[1]; T=[]
    for k in('stone','lightning','water','wind','sand','shadow','tree','iron'):
        a,V=load(k); print(k,[tuple(int(v) for v in rows(a,m))+tuple(int(q) for q in np.flatnonzero(m.any(0))[[0,-1]]) for m in V]); u=np.any(V,0); bl,wh=classes(a); o=np.where(u[...,None],a,(255,0,255)); o[bl&u]=(0,255,255); o[wh&u]=(255,255,0); T.append(Image.fromarray(o.astype('u1')[100:820,:1200]).resize((800,480)))
    o=Image.new('RGB',(1600,1920)); [o.paste(t,((i%2)*800,i//2*480)) for i,t in enumerate(T)]; o.save(S+'/z.jpg',quality=88)
