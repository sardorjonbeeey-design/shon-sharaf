#!/usr/bin/env python3
"""Ice (Muz / Лёд), number 10: cut-crystal skin and spiky crystal hair on the shared athlete -> ice_hero.bin. LITE=.. for the match version."""
from athlete import *
def skin(t,v):
    """facet colour: deep blue to pale ice, fading softly across the facet"""
    t=np.clip(t[0]*.85+.08+.16*noise(v.astype(F),1.6,4)+.1*(v[:,1]-v[:,1].mean())/.3,0,1)[:,None]; a,b,c=V(.015,.16,.72),V(.09,.45,1.),V(.42,.8,1.); return np.where(t<.5,a+(b-a)*2*t,b+(c-b)*(2*t-1))
bb=lambda b:(lambda q:(q.min(0)-.12,q.max(0)+.12))((lambda g:g[b(g)<.05])(np.stack(np.meshgrid(np.arange(-1.9,1.9,.06),np.arange(-.1,5.4,.06),np.arange(-1.,1.1,.06),indexing='ij'),-1).reshape(-1,3).astype(F)))
def gems(bodies,n,seed,**k): return Facets([poly(b,*bb(b),m,seed+i,**k) for i,(b,m) in enumerate(zip(bodies,n))])
def hair():
    H=[ # base, tip, half width: crown
     ((-.12,4.75,.1),(-.5,6.1,-.05),.36),((.3,4.8,.05),(.42,5.95,-.1),.31),((-.42,4.72,.12),(-.72,5.6,.05),.25),((-.5,4.66,.02),(-1.08,5.52,-.05),.29),((.55,4.65,.0),(1.05,5.38,-.1),.27),((.08,4.8,-.2),(.1,5.75,-.5),.34),
     # sides, pointing out and back
     ((-.55,4.5,-.02),(-1.38,5.02,-.1),.27),((-.55,4.36,-.26),(-1.24,4.5,-.36),.21),((-.52,4.18,-.28),(-1.08,4.15,-.4),.18),((-.45,4.05,-.28),(-.86,3.86,-.42),.15),((.55,4.5,-.02),(1.3,4.86,-.1),.24),((.55,4.36,-.26),(1.2,4.45,-.36),.2),((.52,4.18,-.28),(1.05,4.12,-.4),.17),((.45,4.05,-.28),(.86,3.86,-.42),.15),
     # fringe lying on the forehead, swept up
     ((-.06,4.6,.2),(-.4,5.6,.42),.3),((.34,4.6,.18),(.5,5.5,.36),.27),((-.44,4.58,.14),(-.98,5.2,.3),.2),
     # back of the head
     ((-.3,4.7,-.4),(-.55,5.35,-1.05),.3),((.3,4.7,-.4),(.6,5.3,-1.0),.3),((0,4.5,-.5),(.02,4.85,-1.3),.32),((-.4,4.35,-.42),(-.78,4.45,-1.08),.26),((.4,4.35,-.42),(.8,4.42,-1.05),.26),((-.15,4.1,-.45),(-.25,4.0,-1.0),.24),((.25,4.12,-.45),(.3,4.05,-.98),.23),((0,3.95,-.4),(.02,3.68,-.8),.18)]
    L=[shard(a,np.array(a)+(np.array(b)-np.array(a))*1.1,w*1.32,300+i,belly=.3) for i,(a,b,w) in enumerate(H)]
    return Facets(L)
def skull(): return Skin(gems([face],[80],21,jit=.09,sink=.022).q)
def ears(): return Facets(gems([lambda p,s=s:ell(p,(s*.84,4.3,-.02),(.15,.25,.2)) for s in(-1,1)],[14,14],31).q)
def hand(s): g=Facets(fist(s)); g.edge=.006; g.lift=.05; g.groove=.075; g.line=(.42,.8,1.); return g
def seat(g,n):
    """shins run straight down into the boot and stop flat inside it"""
    if n[:4] in('shin','ankl'): N,o,t=g.q[0]; k=N[:,1]>-.5; g.q[0]=(np.vstack([N[k],[[0,-1,0]]]).astype(F),np.r_[o[k],-.2].astype(F),np.r_[t[k],.3].astype(F))
    return g
P=kit('10')+features((.02,.42,.95),(.006,.018,.085))
bx2=lambda f:(lambda q:(q.min(0)-.12,q.max(0)+.12))((lambda g:g[f(g)<.06])(np.stack(np.meshgrid(np.arange(-1.9,1.9,.05),np.arange(-.1,6.3,.05),np.arange(-1.5,1.2,.05),indexing='ij'),-1).reshape(-1,3).astype(F)))
def part(n,b,f,h,k): P.append((n,b,f,*bx2(f),h,k,skin,'ice'))
part('skull','head',skull(),.013,24000); part('ears','head',ears(),.013,2000); part('hair','head',hair(),.014,46000); part('neck','chest',gems([lambda p:cap(p,(0,3.35,-.02),(0,3.95,.0),.27,.25)],[26],41),.016,3000)
for s in(-1,1):
    for i,(n,b,B) in enumerate(limbs(s)): part(n,b,seat(gems(B,[34,30][:len(B)],60+7*i+s,sink=.02,jit=.16),n),.0125,9000)
    part('ankle'+SG[s],'boot'+SG[s],seat(gems([lambda p,s=s:cap(p,(s*.42,.28,-.055),(s*.415,.47,-.05),.262,.25)],[30],140+s,sink=.004,jit=.06),'ankle'),.0125,3000)   # fills the boot opening however the foot turns
    part('fist'+SG[s],'fist'+SG[s],hand(s),.0095,16000)
if __name__=='__main__': build('ice',P)
