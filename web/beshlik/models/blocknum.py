"""Varsity block numbers with cut corners, like on the locked pictures -> field(p): negative inside, height 1"""
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
W,T,C=.60,.215,.13   # digit width, stroke, corner cut (height = 1)
def oct_(x0,y0,x1,y1,c): return [(x0+c,y0),(x1-c,y0),(x1,y0+c),(x1,y1-c),(x1-c,y1),(x0+c,y1),(x0,y1-c),(x0,y0+c)]
def ring(y0,y1): return [(1,oct_(0,y0,W,y1,C)),(0,oct_(T,y0+T*.86,W-T,y1-T*.86,.045))]
def digit(d):
    h=.5; t=T*.86
    if d=='0': return ring(0,1),W
    if d=='1': return [(1,[(.13,1),(.36,1),(.36,.17),(.47,.17),(.47,0),(0,0),(0,.17),(.13,.17),(.13,.74),(0,.70),(0,.86)])],.47
    if d=='7': return [(1,[(0,1),(W,1),(W,.80),(.37,0),(.12,0),(.355,.80),(.17,.80),(.17,.70),(0,.70)])],W
    if d=='8': return [(1,oct_(0,0,W,.56,C)),(1,oct_(0,.46,W,1,C)),(0,oct_(T,t,W-T,.42,.04)),(0,oct_(T,.60,W-T,1-t,.04))],W
    if d=='3': return [(1,oct_(0,0,W,.56,C)),(1,oct_(0,.46,W,1,C)),(0,[(T,t),(W-T-.04,t),(W-T,t+.04),(W-T,.38),(W-T-.04,.42),(-.1,.42),(-.1,.30),(T,.30)]),(0,[(T,1-t),(W-T-.04,1-t),(W-T,1-t-.04),(W-T,.64),(W-T-.04,.60),(-.1,.60),(-.1,.70),(T,.70)]),(0,[(-.1,.40),(.17,.40),(.17,.62),(-.1,.62)])],W
    if d=='4': return [(1,[(.30,1),(.52,1),(.52,.38),(.62,.38),(.62,.20),(.52,.20),(.52,0),(.30,0),(.30,.20),(0,.20),(0,.38)]),(0,[(.30,.38),(.30,.70),(.17,.38)])],.62
    if d=='5': return [(1,[(0,1),(W-.03,1),(W-.03,1-t),(T,1-t),(T,.62),(W-C,.62),(W,.62-C),(W,C),(W-C,0),(C,0),(0,C),(0,.30),(T,.30),(T,t),(W-T-.04,t),(W-T,t+.04),(W-T,.40),(W-T-.04,.44),(0,.44)])],W
    if d=='6': return ring(0,1)+[(0,[(W-T-.01,.60),(W+.1,.60),(W+.1,.70),(W-T-.01,.70)]),(1,oct_(0,0,W,.60,C)),(0,oct_(T,t,W-T,.60-t,.04))],W
    if d=='9': return [(a,[(W-x,1-y) for x,y in q]) for a,q in digit('6')[0]],W
def field(text,gap=.09,n=900):
    L=[digit(c) for c in text]; w=sum(l[1] for l in L)+gap*(len(L)-1); pad=.25; H=int((1+2*pad)*n); Wd=int((w+2*pad)*n); im=np.zeros((H,Wd),bool); x=pad
    for q,dw in L:
        one=Image.new('L',(Wd,H),0); dr=ImageDraw.Draw(one)
        for on,p in q: dr.polygon([((x+a)*n,(1+pad-b)*n) for a,b in p],fill=255*on)
        im|=np.asarray(one)>0; x+=dw+gap
    d=(nd.distance_transform_edt(~im)-nd.distance_transform_edt(im))/n
    def f(p): return nd.map_coordinates(d,[(.5+pad-p[:,1])*n,(p[:,0]+w/2+pad)*n],order=1,mode='nearest')
    return f
