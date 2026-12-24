"""Football kit sculpted by code, cut into separate pieces with exact borders. Shared by all slim characters.
shirt -> Shirt, Collar, Cuff, CuffEdge, Hem, Number (chest + back); shorts -> Shorts, Waistband, Stripes, HemS"""
import numpy as np
from skimage.measure import marching_cubes
from scipy.interpolate import PchipInterpolator as Pc
from body2 import *
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def grid(lo,hi,r): A=[np.arange(l,h,r) for l,h in zip(lo,hi)]; return A,np.stack(np.meshgrid(*A,indexing='ij'),-1).reshape(-1,3).astype('f4')
def surface(f,lo,hi,r):
    A,p=grid(lo,hi,r); d=np.concatenate([f(p[i:i+400000]) for i in range(0,len(p),400000)]).reshape([len(a) for a in A]); v,t,_,_=marching_cubes(d,0.); m=M(v*r+np.array(lo),t); 
    if m.tm().volume<0: m.f=m.f[:,::-1]
    return m
def capsule(p,a,b,ra,rb): e=b-a; t=np.clip((p-a)@e/(e@e),0,1); return np.linalg.norm(p-a-t[:,None]*e,axis=1)-(ra+(rb-ra)*t),t
SH=R['sho']+[.12,-.04,0]; EL=R['elb']; SD=(EL-SH)/np.linalg.norm(EL-SH); SL=.80   # sleeve axis and length
Y=[2.5,2.72,2.95,3.25,3.55,3.80,4.0,4.15,4.28,4.40,4.6]
W_=Pc(Y,[.755,.745,.71,.71,.775,.84,.81,.67,.50,.41,.36]); F_=Pc(Y,[.55,.545,.52,.515,.545,.555,.50,.44,.385,.34,.30]); K_=Pc(Y,[.53,.52,.48,.47,.50,.52,.50,.46,.41,.37,.33])
def torso(p,g=0.):
    x,y,z=p.T; w=W_(y)+g; d=np.where(z>0,F_(y),K_(y))+g; n=2.5; return ((np.abs(x)/w)**n+(np.abs(z)/d)**n)**(1/n)*np.minimum(w,d)-np.minimum(w,d)
def neckline(p):
    """>0 above the neck opening: a V in front, a shallow curve at the back"""
    x,y,z=p.T; ax=np.abs(x); t=st(-.12,.22,z); front=4.15+.66*np.sqrt(ax*ax+.0016); back=4.33+.22*ax**2; return y-(back+(front-back)*t)
def shirt_f(p):
    q=p.copy(); q[:,0]=-np.abs(p[:,0]); x,y,z=p.T; ax=np.abs(x)
    d=torso(p)-.05*np.exp(-((ax-.34)/.24)**2-((y-3.74)/.17)**2)*(z>0)-.03*np.exp(-((ax-.36)/.22)**2-((y-3.80)/.25)**2)*(z<0)+.022*np.exp(-(x/.10)**2)*np.exp(-((y-3.7)/.35)**2)
    s,t=capsule(q,SH,SH+SD*SL,.325,.385); u=(q-SH)@SD; s=smax(s,u-SL,.03); d=smin(d,s,.16)
    # folds: from the armpit across the chest, on the sleeve, and gathered above the hem
    a=np.array([-.70,3.52]); vx,vy=ax-.70,y-3.52; r=np.hypot(vx,vy); th=np.arctan2(vy,-vx); d=d+.009*np.sin(th*7+2.4*np.sin(r*3))*np.exp(-((r-.32)/.22)**2)*(ax<.75)
    d=d+.012*np.sin(u*26+5*np.arctan2(z,y-3.7))*np.exp(-((u-.42)/.2)**2)*(ax>.8)+.012*np.sin(y*24+np.cos(x*5+1.)*2.2+z*3)*np.exp(-((y-2.93)/.13)**2)
    d=smax(d,2.55-y+.02*np.cos(x*3),.03); d=smax(d,neckline(p),.02)
    # hollow openings, so sleeves, neck and hem have real cloth thickness
    s2,_=capsule(q,SH,SH+SD*(SL+.3),.29,.36); d=np.maximum(d,-np.maximum(s2,SL-.16-u)); d=np.maximum(d,-np.maximum(torso(p,-.045),y-2.72)); d=np.maximum(d,-np.maximum(np.hypot(x/.97,z/.92)-.315,3.95-y)); return d
def shorts_f(p):
    x,y,z=p.T; ax=np.abs(x); w=Pc([1.7,2.3,2.6,2.75,2.9,3.1],[.74,.72,.66,.64,.62,.60])(y); d0=Pc([1.7,2.3,2.6,2.9,3.1],[.46,.46,.45,.43,.42])(y); n=2.6; hip=((ax/w)**n+(np.abs(z)/d0)**n)**(1/n)*.46-.46; hip=smax(hip,2.27-y-.10*ax,.10)
    q=np.stack([-ax,y,z],1); A,Bq=np.array([-.33,2.62,.0]),np.array([-.490,1.75,.03]); l,t=capsule(q,A,Bq,.35,.475); e=(Bq-A)/np.linalg.norm(Bq-A); u=(q-A)@e; L=np.linalg.norm(Bq-A); l=smax(l,u-L,.025); l=np.maximum(l,.022-ax)
    d=smin(hip,l,.24); d=smax(d,y-2.80,.02)
    d=d+.014*np.sin((y-2.3)*15+ax*9+z*4)*np.exp(-((y-2.25)/.2)**2-((ax-.15)/.17)**2)+.010*np.sin(np.arctan2(z,ax-.45)*7)*np.exp(-((y-1.98)/.16)**2)
    s2,_=capsule(q,A,Bq+e*.3,.29,.49); d=np.maximum(d,-np.maximum(s2,L-.26-u)); return d
def patch(m,sel,off): """a raised copy of a cut-out piece"""; return shell(m,off,.012)
def cloth(m,TX,base,G,name,rough=.72,pat=0.,tris=60000):
    """woven fabric: plain colour + darker creases + fine weave + faint tone-on-tone eight-pointed stars"""
    m=simp(m,tris); ao=hollow(m,.09,2.2); u=unwrap(m); u.ao=ao[u.src]*.9; u.aoc=(.45,.42,.34); b=np.array(base,'f8')
    def fn(p,n,z):
        a=np.where(np.abs(n[:,2])>.5,p[:,0],p[:,2]); y=p[:,1]; c=b*(1+.05*(fbm(p,3.)-.5)*2)[:,None]
        if pat:
            s=.26; g1,g2=((a/s+.5)%1-.5)*s,((y/s+.5)%1-.5)*s; sq=np.minimum(np.maximum(np.abs(g1),np.abs(g2)),(np.abs(g1)+np.abs(g2))/1.414); k=np.exp(-((sq-.074)/.006)**2); c=c*(1-pat*k*(np.abs(n[:,1])<.75))[:,None]
        return c*(1+.035*np.sin(a*330)*np.sin(y*330))[:,None]
    return u,G.material(name,tex=G.image(paint(u,TX,fn)),rough=rough)
def simp(m,n):
    import fast_simplification as fs
    if len(m.f)<=n: return m
    v,f=fs.simplify(m.v.astype('f4'),m.f.astype('u4'),target_count=n); return M(v,f)
def wshirt(m):
    ax=np.abs(m.v[:,0]); q=m.v.copy(); q[:,0]=-ax; u=(q-R['sho'])@SD; low=st(3.65,3.28,m.v[:,1]); lo=.54+.21*low; a=st(-.12,.24,u)*st(0,1,(ax-lo)/(.34-.19*low)); h=st(3.36,2.86,m.v[:,1])*(1-a); R_=m.v[:,0]<0; return W(m,armR=a*R_,armL=a*~R_,hips=h,chest=1-a-h)
def wshorts(m):
    y=m.v[:,1]; k=st(2.72,2.18,y); r=st(.07,-.07,m.v[:,0]); return W(m,hips=1-k,legR=k*r,legL=k*(1-r))
def split(m): L=[]; [L.append((s,M(m.v,m.f[(m.v[m.f][:,:,0].mean(1)*g)>0]).tidy())) for g,s in((-1,'R'),(1,'L'))]; return L
def build(G,add,num,font,blue=(8,52,178),white=(226,232,246),res=.0100):
    m=surface(shirt_f,(-1.5,2.5,-.72),(1.5,4.62,.78),res); m.smooth(6); v=m.v; ax=np.abs(v[:,0]); q=v.copy(); q[:,0]=-ax; u=(q-SH)@SD; arm=ax>.80
    # collar band, sleeve band with a blue edge under it, hem band
    nk=neckline(v); col=np.maximum(-nk-.085,ax-.55); c,m1=cut(m,col); v=m1.v; ax=np.abs(v[:,0]); q=v.copy(); q[:,0]=-ax; u=(q-SH)@SD; band=np.maximum(np.maximum(SL-.20-u,u-SL+.075),.78-ax); cu,m2=cut(m1,band)
    u,t=cloth(m2,4096,blue,G,'Shirt_Blue',pat=0.,tris=130000); add('Shirt',u,t,wshirt(u),u.uv)
    wm=G.material('Cloth_White',tuple((np.array(white)/255)**2.2),.7)
    cu=shell(cu,.012); c=shell(c,.014); add('Collar',c,wm,wshirt(c)); [add('Cuff_'+s,k,wm,wshirt(k)) for s,k in split(cu)]
    base=m2; g=__import__('blocknum').field(num)
    e=np.abs(base.v[:,1]-2.735)-.006; k=cut(base,np.where(np.abs(base.v[:,0])>.95,1,np.where(base.n[:,1]<-.6,1,e)))[0]; k=shell(k,.007); add('Shirt_Seam',k,G.material('Seam_Blue',tuple((np.array(blue)/255*.62)**2.2),.8),wshirt(k))
    for nm,z,size,cy in(('Number_Front',1,.60,3.44),('Number_Back',-1,.80,3.50)):
        side=base.n[:,2]*z>.15; d=np.where(side&(np.abs(base.v[:,0])<.8)&(np.abs(base.v[:,1]-cy)<size),g(np.stack([base.v[:,0]*z,base.v[:,1]-cy],1)/size)*size if 0 else 9.,9.); i=np.where(d==9.)[0]; i=i[side[i]&(np.abs(base.v[i,0])<.62)&(np.abs(base.v[i,1]-cy)<size*.7)&(base.v[i,2]*z>.1)]; d[i]=g(np.stack([base.v[i,0]*z,base.v[i,1]-cy],1)/size)*size
        k=cut(base,d)[0]; k=shell(k,.014); add(nm,k,wm,wshirt(k))
    s=surface(shorts_f,(-1.15,1.5,-.72),(1.15,3.1,.76),res); s.smooth(6); v=s.v; ax=np.abs(v[:,0])
    # two stripes down each side: measured around the leg, so they stay parallel
    y=v[:,1]; cx=.36+.115*(2.62-y)/.78; a=np.arctan2(v[:,2]-.01,ax-cx)*.45; hemy=1.965; out=(ax>cx)
    f=np.minimum(np.abs(a-.135),np.abs(a+.015))-.045; f=np.where(out,np.maximum(np.maximum(f,y-2.95),-9),1.); inside=((s.n[:,0]*np.sign(v[:,0]))<.05); f=np.where(inside,np.maximum(f,.02),f); st_,s1=cut(s,f)
    u,t=cloth(s1,2048,white,G,'Shorts_White',tris=90000); add('Shorts',u,t,wshorts(u),u.uv); bm=G.material('Cloth_Blue',tuple((np.array(blue)/255)**2.2),.7)
    [add('Stripe_'+k,q,bm,wshorts(q)) for k,q in split(shell(st_,.008))]
    # stitched seam line above the hem
    v=s1.v; e=np.abs(v[:,1]-1.875)-.006; e=np.where(s1.n[:,1]<-.6,1,e); k=cut(s1,e)[0]; k=shell(k,.008); add('Shorts_Seam',k,G.material('Seam',(.55,.62,.80),.8),wshorts(k))
