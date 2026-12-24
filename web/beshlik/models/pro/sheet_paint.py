"""Colours taken from the hero's own turnaround sheet: every vertex looks up the view it faces (front, side, back, other side)."""
import numpy as np; from PIL import Image; from scipy import ndimage as nd
class Sheet:
    def __init__(s,path,keep,cx=183.,back=775.,side2=1534.,dy=0.,blur=.45):
        a=np.asarray(Image.open(path).convert('RGB')).astype('f4'); ok=keep(a); ok=nd.binary_erosion(ok,iterations=2); idx=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True); a=a[idx[0],idx[1]]; b=nd.gaussian_filter(a,(.35,.35,0)); s.a=np.clip(b+.8*(b-nd.gaussian_filter(a,(2.2,2.2,0))),0,255); s.cx,s.bk,s.s2,s.dy=cx,back,side2,dy
    def at(s,x,y): return np.stack([nd.map_coordinates(s.a[...,c],[np.clip(y,1,850),x],order=1,mode='nearest') for c in range(3)],-1)
    def __call__(s,X,Y,P,N,dy=0.,pw=3.,Xb=None):
        """X from the centre, Y side pixel, P sheet row, N normals (X, back, up)"""
        d=s.dy+dy; C=[s.at(np.clip(s.cx+X,14,352),P),s.at(np.clip(Y+d,378,612),P),s.at(np.clip(s.bk-(X if Xb is None else Xb),np.where(P>430,612,640),np.where(P>430,936,897)),P),s.at(np.clip(s.s2-(Y+d),921,1158),P)]; w=np.stack([np.clip(-N[:,1],0,1),np.clip(N[:,0],0,1),np.clip(N[:,1],0,1),np.clip(-N[:,0],0,1)],1)**pw+1e-5; w/=w.sum(1,keepdims=True); c=sum(w[:,k:k+1]*C[k] for k in range(4))/255; return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def four(s,X,Y,P,Xb=None):
    """the same point as drawn in all four views: front, side, back, other side (sRGB 0..1)"""
    return [s.at(np.clip(s.cx+X,14,352),P)/255,s.at(np.clip(Y,378,612),P)/255,s.at(np.clip(s.bk-(X if Xb is None else Xb),np.where(P>430,612,640),np.where(P>430,936,897)),P)/255,s.at(np.clip(s.s2-Y,921,1158),P)/255]
Sheet.four=four
fire=lambda a:(a[...,0]>205)&(a[...,2]<150)&(a[...,0]-a[...,2]>95)
