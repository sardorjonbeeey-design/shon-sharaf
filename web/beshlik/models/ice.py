#!/usr/bin/env python3
"""Ice (Muz / Лёд), number 10: cut-crystal skin and spiky crystal hair on the shared athlete -> ice_hero.bin. LITE=.. for the match version."""
from athlete import *
def skin(t,v):
    """facet colour: deep blue to pale ice, fading softly across the facet"""
    t=np.clip(t[0]*.85+.08+.16*noise(v.astype(F),1.6,4)+.1*(v[:,1]-v[:,1].mean())/.3,0,1)[:,None]; a,b,c=V(.015,.16,.72),V(.09,.45,1.),V(.42,.8,1.); return np.where(t<.5,a+(b-a)*2*t,b+(c-b)*(2*t-1))
bb=lambda b:(lambda q:(q.min(0)-.12,q.max(0)+.12))((lambda g:g[b(g)<.05])(np.stack(np.meshgrid(np.arange(-1.9,1.9,.06),np.arange(-.1,5.4,.06),np.arange(-1.,1.1,.06),indexing='ij'),-1).reshape(-1,3).astype(F)))
def gems(bodies,n,seed,**k): return Facets([poly(b,*bb(b),m,seed+i,**k) for i,(b,m) in enumerate(zip(bodies,n))])
def hair():
    """broad crystals swept up and to his right, in layers, rooted on the forehead; tips measured from the art"""
    Z=(0,0,1); H=[ # root, tip, half width, facing.  front layer
     ((.16,4.6,.6),(-1.02,6.12,.1),.44,(.2,.3,1)),((.42,4.8,.48),(-.04,6.1,-.08),.4,(.3,.2,1)),((-.1,4.68,.62),(-1.05,5.42,.34),.27,(-.1,.5,1)),((.5,4.78,.45),(.55,5.75,.1),.33,(.5,.2,1)),
     # his right side (left in the picture)
     ((-.34,4.72,.52),(-1.5,5.2,.05),.34,(-.4,.5,1)),((-.2,4.85,.3),(-1.2,5.62,-.12),.32,(-.3,.4,1)),((-.56,4.55,.36),(-1.62,4.5,-.12),.3,(-.6,.2,1)),((-.6,4.3,.2),(-1.36,4.08,-.22),.22,(-.7,0,1)),((-.55,4.12,.1),(-1.08,3.76,-.3),.19,(-.7,-.1,1)),((-.4,4.0,-.05),(-.72,3.55,-.4),.17,(-.7,-.2,1)),
     # his left side
     ((.56,4.7,.38),(1.0,5.66,-.1),.31,(.6,.2,1)),((.58,4.56,.3),(1.27,5.08,-.2),.27,(.7,.2,1)),((.6,4.38,.16),(1.2,4.56,-.28),.22,(.8,0,1)),((.6,4.22,.05),(1.06,4.12,-.34),.19,(.8,-.1,1)),((.5,4.08,-.08),(.86,3.72,-.42),.17,(.8,-.2,1)),
     # crown and back, same sweep
     ((.25,4.7,.1),(-.55,5.95,-.5),.42,(0,.6,-1)),((.45,4.7,.0),(.3,5.8,-.7),.38,(.2,.6,-1)),((-.2,4.7,.0),(-1.1,5.3,-.75),.38,(-.4,.6,-1)),((.1,4.7,-.2),(-.4,5.35,-1.2),.42,(0,.7,-1)),((.45,4.6,-.15),(.85,5.15,-1.),.36,(.5,.5,-1)),((-.45,4.5,-.1),(-1.15,4.6,-1.),.34,(-.6,.3,-1)),((.1,4.55,-.35),(-.05,4.65,-1.35),.4,(0,1,-.6)),((.45,4.35,-.2),(1.0,4.45,-1.),.32,(.7,.3,-1)),((-.25,4.25,-.35),(-.55,4.0,-1.1),.32,(-.4,.4,-1)),((.25,4.25,-.35),(.42,4.0,-1.1),.32,(.4,.4,-1)),((0,4.1,-.35),(-.05,3.55,-.85),.28,(0,.3,-1))]
    g=Facets([leaf(a,b,w,300+i,f) for i,(a,b,w,f) in enumerate(H)]); g.edge=.007; g.lift=.05; g.line=(.5,.84,1.); return g
def skull(): return Skin(gems([face0]+[(lambda p,c=c,r=r:ell(p,c,r)) for c,r in BUMPS],[80,14,20,20,18],21,jit=.09,sink=.022).q)
def ear(s):
    """smooth round ear with a hollow, standing a little forward of the hair"""
    def f(p):
        q=p*V(s,1,1)-V(.765,4.27,.17); a=.6; x=q[:,0]*np.cos(a)+q[:,2]*np.sin(a); z=-q[:,0]*np.sin(a)+q[:,2]*np.cos(a); y=q[:,1]; r=np.sqrt((x/.19)**2+((y-.02)/.25)**2); d=(np.sqrt(r**2+(z/.12)**2)-1)*.12
        return smax(d,-(np.sqrt(((x-.02)/.125)**2+((y-.03)/.17)**2+((z-.13)/.1)**2)-1)*.1,.035)
    return f
def earskin(f,v,n):
    ao,e=shade(f,v,n); t=np.clip(.55+.3*noise(v,3.5,4)+.35*np.clip(e,-1,1),0,1)[:,None]; a,b,c=V(.01,.16,.75),V(.06,.4,1.),V(.36,.76,1.); return np.where(t<.5,a+(b-a)*2*t,b+(c-b)*(2*t-1))*np.clip(.35+.75*ao,0,1)[:,None]
def hand(s): g=Facets(fist(s)); g.edge=.006; g.lift=.05; g.groove=.075; g.line=(.42,.8,1.); return g
def seat(g,n):
    """shins run straight down into the boot and stop flat inside it"""
    if n[:4] in('shin','ankl'): N,o,t=g.q[0]; k=N[:,1]>-.5; g.q[0]=(np.vstack([N[k],[[0,-1,0]]]).astype(F),np.r_[o[k],-.2].astype(F),np.r_[t[k],.3].astype(F))
    return g
P=kit('10')+features((.02,.42,.95),(.006,.018,.085))
bx2=lambda f:(lambda q:(q.min(0)-.12,q.max(0)+.12))((lambda g:g[f(g)<.06])(np.stack(np.meshgrid(np.arange(-1.9,1.9,.05),np.arange(-.1,6.3,.05),np.arange(-1.5,1.2,.05),indexing='ij'),-1).reshape(-1,3).astype(F)))
def part(n,b,f,h,k): P.append((n,b,f,*bx2(f),h,k,skin,'ice'))
part('skull','head',skull(),.013,24000); P.extend(('ear'+SG[s],'head',ear(s),(min(s*.5,s*1.15),3.9,-.1),(max(s*.5,s*1.15),4.65,.6),.009,5000,earskin,'ice') for s in(-1,1)); part('hair','head',hair(),.014,46000); part('neck','chest',gems([lambda p:cap(p,(0,3.35,-.02),(0,3.95,.0),.31,.29)],[26],41),.016,3000)
for s in(-1,1):
    for i,(n,b,B) in enumerate(limbs(s)): part(n,b,seat(gems(B,[34,30,20][:len(B)],60+7*i+s,sink=.02,jit=.16),n),.0125,9000)
    part('ankle'+SG[s],'boot'+SG[s],seat(gems([lambda p,s=s:cap(p,(s*.42,.28,-.055),(s*.415,.47,-.05),.262,.25)],[30],140+s,sink=.004,jit=.06),'ankle'),.0125,3000)   # fills the boot opening however the foot turns
    part('fist'+SG[s],'fist'+SG[s],hand(s),.0095,16000)
if __name__=='__main__': build('ice',P)
