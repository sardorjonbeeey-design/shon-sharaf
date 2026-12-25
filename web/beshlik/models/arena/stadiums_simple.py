"""stadiums.py <out dir> <name> [w h spp] [blend] : six real, buildable 3v3 stadiums from kit.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit import *
def goals(L=30.,**k): goal(-L/2,-1,**k); goal(L/2,1,**k)
BL=((30,84,200),); NIGHT=((8,12,34),(38,48,92),.55)
def street():
    sky(*NIGHT); ground(mat('asphalt',(58,60,68),.85,noise=.25,scale=.8,bump=.3)); pitch(kind='court'); goals(); R=ring(17,10.5,.6); boards(R,-.25,.9,((210,60,40),(240,170,40),(40,110,220)),.25,14); fence(R,0,4.2)
    for x,y in((-17.6,-11.2),(17.6,-11.2),(-17.6,11.2),(17.6,11.2)): mast(x,y,8,(0,0,0),(2,2),16,False)
    for y,n in((13.2,(0,1)),): stand(line((-8,y),(8,y),n),4,.35,seats=((240,150,40),),crowd=.65,aisle=15)
    for x,y,w,d,h in((-24,24,14,9,15),(-8,27,13,9,22),(8,26,14,9,17),(24,25,13,9,25),(-33,8,9,14,19),(33,8,9,14,14),(-33,-8,9,13,12)): box('House',(w,d,h),(x,y,h/2),windows('w%d'%(int(h)%4),((112,76,66),(76,82,104),(128,112,92),(70,74,86))[int(h)%4]),bevel=0)
    return dict(loc=(-25,-29,17),to=(1,1.5,.6),lens=33,exp=.55)
def town():
    sky((96,158,226),(214,226,236),.75,(3.6,(1,.93,.80),(52,8,-38))); ground(mat('meadow',(104,146,74),.95,noise=.25,scale=.5,bump=.5)); pitch(); goals(); mesh('Path',[(-22,-15,.01),(22,-15,.01),(22,15,.01),(-22,15,.01)],[(0,1,2,3)],mat('paving',(186,180,168),.85,noise=.1,scale=2.)); mesh('Green',[(-17.5,-11,.015),(17.5,-11,.015),(17.5,11,.015),(-17.5,11,.015)],[(0,1,2,3)],mat('grass0'))
    R=ring(17.4,10.9,1.5); rail(R,0,0,1.); P=line((-13,12.4),(13,12.4),(0,1)); o,z=stand(P,7,.9,seats=((30,84,200),(240,244,250)),crowd=.6,aisle=12)
    m=mat('white',(240,242,246),.35); S=[]
    for x in np.linspace(-13,13,7): S+=[((x,12.4+o,0),(x,12.4+o,7.6)),((x,12.4+o,7.6),(x,12.0,7.0)),((x,12.4+o,5.6),(x,14.6,7.15))]
    tubes('Roof_Frame',S,.09,m,10); sweep('Roof',line((-13.8,12.4),(13.8,12.4),(0,1)),[(-.9,7.05),(-.9,7.2),(o+.8,7.95),(o+.8,7.8)],mat('roofblue',(40,92,190),.4,.3))
    stand(line((8,-12.6),(-8,-12.6),(0,-1)),3,.4,seats=((30,84,200),),crowd=.55,aisle=14); dugout(-12,-12.2,PI,4.); dugout(12,-12.2,PI,4.,(210,50,44)); box('Clubhouse',(9,6,4),(24.5,17,2),windows('club',(226,214,192),2.2,3.2,.2,.3),0,.05); box('Club_Roof',(10,7,.35),(24.5,17,4.2),mat('roofblue'),0,.08)
    for x in(-19,19): mast(x,12.6,10,(0,0,0),(3,2),2)
    for x,y in((-26,20),(-21,24),(-14,25),(-5,26),(4,25),(12,26),(33,24),(-28,8),(-29,-3),(29,4),(31,-6),(-25,-14),(27,-15)): tree(x,y,rng.uniform(5,7.5))
    return dict(loc=(-25,-28,17.5),to=(1,2,.6),lens=33,exp=-.25)
def rooftop():
    sky((38,44,104),(246,150,110),.75,(1.6,(1,.62,.42),(74,0,62))); H=0; ground(mat('streetfar',(26,30,48),.9),300).__class__; bpy.data.objects['Ground'].location.z=-42; box('Tower',(46,34,42),(0,0,-21.02),windows('tower',(66,74,98),1.8,1.7,1.4,.4),bevel=0); box('Roof_Floor',(46,34,.1),(0,0,-.03),mat('roofdeck',(120,124,134),.8,noise=.1,scale=1.)); sweep('Parapet',ring(23,17,.5),[(-.5,0),(-.5,1.1),(0,1.1),(0,0)],mat('parapet',(176,180,190),.7)); pitch(kind='court'); goals(); R=ring(17,10.5,.8); fence(R,0,4.6); boards(R,-.25,.8,((0,190,210),(250,90,120),(250,250,255)),.7,12)
    for x,y in((-17.7,-11.2),(17.7,-11.2),(-17.7,11.2),(17.7,11.2)): mast(x,y,7.5,(0,0,0),(2,2),10,False)
    stand(line((-9,12.0),(9,12.0),(0,1)),4,.3,seats=((0,150,170),),crowd=.6,aisle=16); box('Stair_House',(5,4,3.4),(19.6,13.6,1.7),mat('parapet'),0,.05); box('AC_1',(2.2,1.6,1.4),(-20.4,14.4,.7),mat('acbox',(198,202,210),.5,.3)); box('AC_2',(2.2,1.6,1.4),(-20.4,11.6,.7),mat('acbox'))
    k=np.random.default_rng(3)
    for i in range(54):
        a=k.uniform(0,2*PI); r=k.uniform(48,150); x,y=r*math.cos(a),r*math.sin(a); h=k.uniform(24,74) if y>0 else k.uniform(14,34); box('City',(k.uniform(12,20),k.uniform(12,20),h),(x,y,-42+h/2),windows('city%d'%(i%3),((58,64,92),(84,76,96),(48,58,82))[i%3],2.2,2.1,2.2,.42),k.uniform(0,.5)*0,0)
    return dict(loc=(-27,-31,20),to=(2,3,-.5),lens=30,exp=.35)
def indoor():
    sky((60,66,80),(60,66,80),.35); ground(mat('hallfloor',(120,126,138),.5,noise=.05,scale=1.)); pitch(kind='hall'); goals(); R=ring(16.6,10.1,1.4); boards(R,0,1.05,((20,70,220),(250,250,255),(0,170,220)),.8,14); wl=mat('hallwall',(206,212,222),.7); LX,LY,HH=25,20.5,9.
    for y,n in((11.6,(0,1)),): stand(line((-15,y),(15,y),n),7,1.1,seats=((210,50,44),(240,244,250)),crowd=.7,aisle=13)
    stand(line((18.6,-8),(18.6,8),(1,0)),5,1.1,seats=((210,50,44),),crowd=.6,aisle=14); box('Wall_N',(2*LX,.4,HH),(0,LY,HH/2),wl,bevel=0); box('Wall_E',(.4,2*LY,HH),(LX,0,HH/2),wl,bevel=0); [box('Wall_Panel',(2*LX,.1,.5),(0,LY-.26,z),mat('panelred',(210,50,44),.5),bevel=0) for z in(6.4,)]; m=mat('truss',(236,238,242),.35,.3); S=[]
    for x in np.linspace(-22,22,8):
        y=np.linspace(-LY,LY,15); zt=HH+2.8*np.cos(y/LY*PI/2); zb=zt-1.1; S+=[((x,y[i],zt[i]),(x,y[i+1],zt[i+1])) for i in range(14)]+[((x,y[i],zb[i]),(x,y[i+1],zb[i+1])) for i in range(14)]+[((x,y[i],zb[i]),(x,y[i+(1 if i%2 else 0)] if i<14 else y[i],zt[min(i+(1 if i%2 else 0),14)])) for i in range(15)]+[((x,LY-.4,0),(x,LY-.4,HH))]
    tubes('Truss',S,.09,m,8); yy=np.linspace(-LY*.15,LY,14); V=[(u,y_,HH+2.8*math.cos(y_/LY*PI/2)+.12) for u in(-LX,LX) for y_ in yy]; mesh('Hall_Roof',V,[(i,i+1,15+i,14+i) for i in range(13)],mat('roofgrey',(150,158,172),.6,.2),True)
    for x in(-15,-5,5,15):
        for y in(-6,2,10): zz=HH+2.8*math.cos(y/LY*PI/2)-1.5; box('Hall_Lamp',(3.2,.5,.14),(x,y,zz),mat('halllamp',(255,250,240),.4,e=9),0,.03); area((x,y,zz-.2),(x,y,0),2.4,330,(1,.97,.92))
    screen(-9,LY-1.1,6.6,6,3,0,False); return dict(loc=(-27,-26,15.5),to=(2,2.4,1.2),lens=33,exp=.1)
def bowl():
    sky((6,10,32),(30,42,92),.5); ground(mat('plaza',(74,80,98),.7,noise=.1,scale=.6)); pitch(); goals(); mesh('Green',[(-18.6,-12.2,.015),(18.6,-12.2,.015),(18.6,12.2,.015),(-18.6,12.2,.015)],[(0,1,2,3)],mat('grass0')); R=ring(18.8,12.4,5.); boards(R,-.7,.85,e=1.1,seg=12); F_=((40,96,220),(240,244,250),(120,170,250),(250,190,40))
    o,z=stand(R,9,1.1,seats=((30,84,200),(30,84,200),(240,244,250)),crowd=.82,aisle=20,fans=F_); sweep('Ribbon',R,[(o-.1,z+1.0),(o-.1,z+1.9),(o+.1,z+1.9),(o+.1,z+1.0)],mat('ribbon',(30,110,255),.4,e=1.6)); o2,z2=stand(R,8,z+2.0,off=o+.2,rise=.55,seats=((30,84,200),(30,84,200),(240,244,250)),crowd=.8,aisle=20,fans=F_,wall=False); rw=mat('roofwhite',(232,236,244),.45,.1); zr=z2+3.4; sweep('Roof',R,[(o+1.5,zr+1.1),(o+1.5,zr+1.35),(o2+2.4,zr+.35),(o2+2.4,zr)],rw); sweep('Roof_Light',R,[(o+1.45,zr+.95),(o+1.45,zr+1.1),(o+1.9,zr+1.05),(o+1.9,zr+.9)],mat('rooflight',(255,248,232),.4,e=8)); sweep('Facade',R,[(o2+.6,0),(o2+1.7,zr-.6),(o2+1.9,zr-.6),(o2+.8,0)],mat('facade',(70,104,190),.4,.4)); P,N,_=R; S=[]
    for i in range(0,len(P),7): q=lambda a,zz:(*(P[i]+N[i]*a),zz); S+=[(q(o2+2.2,0),q(o2+2.2,zr+2.4)),(q(o2+2.2,zr+2.4),q(o+1.7,zr+1.3)),(q(o2+2.2,zr+.3),q(o+1.7,zr+1.3))]
    tubes('Roof_Truss',S,.10,mat('steel',(190,196,206),.3,.8),8)
    for i in range(0,len(P),12): a=P[i]+N[i]*(o+2.0); area((*a,zr+.8),(0,0,0),1.6,1500,(1,.96,.90))
    for sx in(-1,1): screen(sx*(18.8+o+1.4),0,zr-1.6,8,3.4,-sx*PI/2,False)
    box('Tunnel',(3.2,2.6,2.3),(0,13.6,1.15),mat('dark',(24,28,40),.4),0,.08); box('Tunnel_Light',(2.7,.1,.12),(0,12.25,2.05),mat('rooflight'),0,.02); dugout(-6,11.6,0,4.); dugout(6,11.6,0,4.,(210,50,44))
    return dict(loc=(-32,-43,36),to=(1.5,1.5,1.5),lens=34,exp=.5)
def beach():
    sky((64,150,232),(222,236,244),.8,(4.2,(1,.95,.84),(44,6,-30))); ground(mat('sand',(236,206,154),.95,noise=.08,scale=.7,bump=.7)); pitch(kind='sand'); goals(net=(250,150,60)); s=mat('sea',(18,132,176),.08,noise=.25,scale=.25,bump=.5); mesh('Sea',[(-140,31,.06),(140,31,.06),(140,140,.06),(-140,140,.06)],[(0,1,2,3)],s); mesh('Foam',[(-140,29.6,.05),(140,29.6,.05),(140,31.4,.07),(-140,31.4,.07)],[(0,1,2,3)],mat('foam',(248,252,255),.7)); R=ring(17,10.6,1.); boards(R,0,.8,((0,170,200),(250,250,250),(250,140,50)),.15,14); w=(196,148,96)
    stand(line((-12,12.4),(12,12.4),(0,1)),6,.9,seats=((0,160,190),(250,250,250),(250,140,50)),crowd=.62,aisle=13,concrete=w); stand(line((19,-7),(19,7),(1,0)),4,.7,seats=((250,140,50),),crowd=.55,aisle=12,concrete=w); m=mat('white',(240,242,246),.35)
    for x in(-9,-3,3,9): c=[(x-3,12,6.4),(x+3,12,6.4),(x+3,18,5.5),(x-3,18,5.5),(x,15,7.4)]; mesh('Shade_Sail',c,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],mat('sail%d'%((x+9)//6%2),((250,250,250),(0,170,200))[int((x+9)//6%2)],.8)); tubes('Sail_Post',[((x-3,12,0),(x-3,12,6.4)),((x+3,12,0),(x+3,12,6.4)),((x-3,18,0),(x-3,18,5.5)),((x+3,18,0),(x+3,18,5.5))],.07,m,8)
    lf=mat('palm',(70,140,62),.7,noise=.2)
    for x,y in((-24,16),(-27,6),(-21,24),(26,17),(29,8),(22,25),(-27,-10),(28,-11)):
        h=rng.uniform(6.5,8.5); b=rng.uniform(-1.2,1.2); p=[(x+b*(t**2),y,h*t) for t in np.linspace(0,1,9)]; tubes('Palm',list(zip(p[:-1],p[1:])),.16,mat('bark',(134,100,70),.9),9); c=p[-1]
        for k in range(11):
            a=2*PI*k/11+rng.uniform(-.2,.2); L=rng.uniform(2.4,3.1); t=np.linspace(0,1,8); X=c[0]+np.cos(a)*L*t; Y=c[1]+np.sin(a)*L*t; Z=c[2]+.9*np.sin(t*PI*.75)-1.7*t**2; wd=.38*np.sin(np.clip(t*PI*.9+.25,0,PI)); nx,ny=-math.sin(a),math.cos(a); V=np.r_[np.c_[X+nx*wd,Y+ny*wd,Z-.12],np.c_[X,Y,Z],np.c_[X-nx*wd,Y-ny*wd,Z-.12]]; mesh('Palm_Leaf',V,[(i,i+1,9+i,8+i) for i in range(7)]+[(8+i,9+i,17+i,16+i) for i in range(7)],lf,True)
    for x in(-18.6,18.6): mast(x,12.8,9,(0,0,0),(3,2),2,False)
    return dict(loc=(-25,-29,17.5),to=(1,2.4,.6),lens=32,exp=-.35)
if __name__=='__main__':
    out,n=sys.argv[1:3]; a=sys.argv[3:]; w,h,s=(int(q) for q in a[:3]) if len(a)>2 else (960,640,32); reset(); c=globals()[n](); 
    if len(a)>3: bpy.ops.wm.save_as_mainfile(filepath=a[3])
    shoot(f'{out}/{n}.png',w=w,h=h,spp=s,**c)
