"""height of the sleeve edge round the right arm, read from the original: rel(points) = how far a point is above the edge (minus: on the stone arm)"""
import numpy as np; from scipy.spatial import cKDTree
def make(P):
    c=P['Cuff_R']['v']; b=c[cKDTree(P['Arm_R']['v']).query(c)[0]<.004]; m=b.mean(0); t=np.arctan2(b[:,1]-m[1],b[:,0]-m[0]); g=np.linspace(-np.pi,np.pi,181)
    w=np.exp((np.cos(g[:,None]-t)-1)/.012); z=(w*b[:,2]).sum(1)/w.sum(1); u=np.clip((np.cos(g)+.05)/.5,0,1); u=u*u*(3-2*u); z=z*(1-u)+3.405*u      # next to the shirt the edge is hidden: it goes on at the height drawn beside it
    return lambda p:p[:,2]-np.interp(np.arctan2(p[:,1]-m[1],-np.abs(p[:,0])-m[0]),g,z)
