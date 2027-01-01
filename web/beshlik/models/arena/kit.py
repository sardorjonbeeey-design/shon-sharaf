"""Stadium building kit for Blender (bpy). Units are metres. Every function adds real, reusable parts."""
import bpy,math,numpy as np; from mathutils import Vector
rng=np.random.default_rng(7); PI=math.pi
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); return bpy.context.scene
MATS={}
lin=lambda c:tuple(((x/255)/12.92 if x/255<=.04045 else ((x/255+.055)/1.055)**2.4) for x in c)
def mat(n,c=(200,200,200),r=.55,m=0.,e=0.,noise=0.,scale=6.,bump=0.,alpha=1.,attr=False,coat=0.):
    if n in MATS: return MATS[n]
    M=bpy.data.materials.new(n); M.use_nodes=True; N,L=M.node_tree.nodes,M.node_tree.links; B=next(q for q in N if q.type=='BSDF_PRINCIPLED'); i=B.inputs; k=(*lin(c),1); i['Base Color'].default_value=k; i['Roughness'].default_value=r; i['Metallic'].default_value=m; i['Coat Weight'].default_value=coat
    if attr: a=N.new('ShaderNodeAttribute'); a.attribute_name='Col'; L.new(a.outputs['Color'],i['Base Color'])
    if e: i['Emission Color'].default_value=k; i['Emission Strength'].default_value=e
    if alpha<1: i['Alpha'].default_value=alpha
    if noise or bump:
        g=N.new('ShaderNodeNewGeometry'); t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=6; L.new(g.outputs['Position'],t.inputs['Vector'])
        if noise: x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[6].default_value=(*[q*(1-noise) for q in k[:3]],1); x.inputs[7].default_value=(*[min(q*(1+noise),1) for q in k[:3]],1); L.new(t.outputs['Fac' if 'Fac' in t.outputs else 0],x.inputs[0]); L.new(x.outputs[2],i['Base Color'])
        if bump: b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=.05; L.new(t.outputs[0],b.inputs['Height']); L.new(b.outputs[0],i['Normal'])
    MATS[n]=M; return M
def windows(n,wall=(60,66,84),sx=1.6,sy=1.5,e=1.6,lit=.45):
    """facade: rows of windows, some of them lit"""
    if n in MATS: return MATS[n]
    M=mat(n,wall,.7); N,L=M.node_tree.nodes,M.node_tree.links; B=next(q for q in N if q.type=='BSDF_PRINCIPLED').inputs; g=N.new('ShaderNodeNewGeometry'); s=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],s.inputs[0])
    def ma(o,a,b=None,c=None):
        q=N.new('ShaderNodeMath'); q.operation=o
        for j,v in enumerate((a,b,c)):
            if v is None: continue
            if isinstance(v,(int,float)): q.inputs[j].default_value=v
            else: L.new(v,q.inputs[j])
        return q.outputs[0]
    h=ma('ADD',s.outputs[0],s.outputs[1]); u=ma('DIVIDE',h,sx); v=ma('DIVIDE',s.outputs[2],sy); fu,fv=ma('FRACT',u),ma('FRACT',v); inside=ma('MULTIPLY',ma('MULTIPLY',ma('GREATER_THAN',fu,.2),ma('LESS_THAN',fu,.8)),ma('MULTIPLY',ma('GREATER_THAN',fv,.25),ma('LESS_THAN',fv,.8)))
    nz=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Normal'],nz.inputs[0]); inside=ma('MULTIPLY',inside,ma('LESS_THAN',ma('ABSOLUTE',nz.outputs[2]),.5))
    c=N.new('ShaderNodeCombineXYZ'); L.new(ma('FLOOR',u),c.inputs[0]); L.new(ma('FLOOR',v),c.inputs[1]); w=N.new('ShaderNodeTexWhiteNoise'); L.new(c.outputs[0],w.inputs[0]); on=ma('MULTIPLY',inside,ma('LESS_THAN',w.outputs['Value'],lit))
    x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[6].default_value=(*lin(wall),1); x.inputs[7].default_value=(*lin((30,40,62)),1); L.new(inside,x.inputs[0]); L.new(x.outputs[2],B['Base Color']); B['Emission Color'].default_value=(*lin((255,205,130)),1); L.new(ma('MULTIPLY',on,e),B['Emission Strength']); return M
def mesh(name,V,F,m,smooth=False,col=None):
    V=np.asarray(V,'f4').reshape(-1,3); me=bpy.data.meshes.new(name)
    if isinstance(F,np.ndarray): k=F.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.astype('i4').ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,k,'i4')); me.update(calc_edges=True)
    else: me.from_pydata(V.tolist(),[],F); me.update()
    if col is not None: a=me.attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[col,np.ones(len(col))].astype('f4').ravel())
    me.materials.append(m); me.polygons.foreach_set('use_smooth',np.full(len(me.polygons),smooth)); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
CV=np.array([[x,y,z] for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)]); CF=np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]])
def box(name,size,loc,m,rz=0.,bevel=.03,rx=0.,ry=0.):
    o=mesh(name,CV*np.array(size),CF,m); o.location=loc; o.rotation_euler=(rx,ry,rz)
    if bevel: b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=3; b.limit_method='NONE'; o.data.polygons.foreach_set('use_smooth',np.ones(6,bool)); o.modifiers.new('n','WEIGHTED_NORMAL')
    return o
def tubes(name,segs,r,m,k=8):
    """many round bars as one object: segs = [(p0,p1),..]"""
    P=np.asarray(segs,'f8').reshape(-1,2,3); P=P[np.linalg.norm(P[:,1]-P[:,0],axis=1)>1e-6]; d=P[:,1]-P[:,0]; d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; u=np.cross(d,np.where(np.abs(d[:,2:])>.9,[[1.,0,0]],[[0,0,1.]])); u/=np.linalg.norm(u,axis=1,keepdims=True); w=np.cross(d,u); a=np.arange(k)*2*PI/k; ring=(np.cos(a)[None,:,None]*u[:,None]+np.sin(a)[None,:,None]*w[:,None])*r; V=np.concatenate([P[:,0,None]+ring,P[:,1,None]+ring],1); n=len(P); j=np.arange(k); q=np.stack([j,(j+1)%k,(j+1)%k+k,j+k],1); F=(q[None]+np.arange(n)[:,None,None]*2*k).reshape(-1,4); return mesh(name,V.reshape(-1,3),F,m,True)
def many(name,V,F,T,m,col=None,smooth=False):
    """copies of a small shape at transforms T=(x,y,z,rotz,scale) as one object"""
    T=np.asarray(T,'f8').reshape(-1,5); c,s=np.cos(T[:,3]),np.sin(T[:,3]); X=V[None]*T[:,4,None,None]; Q=np.stack([X[...,0]*c[:,None]-X[...,1]*s[:,None]+T[:,0,None],X[...,0]*s[:,None]+X[...,1]*c[:,None]+T[:,1,None],X[...,2]+T[:,2,None]],-1); G=(F[None]+np.arange(len(T))[:,None,None]*len(V)).reshape(-1,F.shape[1]); return mesh(name,Q.reshape(-1,3),G,m,smooth,None if col is None else np.repeat(col,len(V),0))
def join(*P): # [(V,F)..] -> one
    V,F,n=[],[],0
    for v,f in P: V.append(v); F.append(f+n); n+=len(v)
    return np.concatenate(V),np.concatenate(F)
bx=lambda s,c:(CV*np.array(s)+np.array(c),CF)
def ball(r,c,nu=8,nv=6,sz=1.):
    a=np.arange(nu)*2*PI/nu; b=np.linspace(-PI/2,PI/2,nv); V=np.array([[r*math.cos(t)*math.cos(p),r*math.cos(t)*math.sin(p),r*sz*math.sin(t)] for t in b for p in a])+np.array(c); F=np.array([[i*nu+j,i*nu+(j+1)%nu,(i+1)*nu+(j+1)%nu,(i+1)*nu+j] for i in range(nv-1) for j in range(nu)]); return V,F
SEAT=join(bx((.44,.42,.06),(0,0,.40)),bx((.44,.06,.44),(0,.21,.62)),bx((.08,.30,.38),(0,.05,.19)))
FAN=join(ball(.19,(0,0,.62),8,6,1.5),ball(.13,(0,0,1.03),8,6),ball(.08,(-.22,-.10,.70),6,4,1.8),ball(.08,(.22,-.10,.70),6,4,1.8))
FANUP=join(ball(.19,(0,0,.78),8,6,1.7),ball(.13,(0,0,1.24),8,6),ball(.07,(-.24,0,1.28),6,4,2.8),ball(.07,(.24,0,1.28),6,4,2.8))
# ---------------------------------------------------------------- paths: straight sides or a rounded ring
def ring(hx,hy,r,step=.55):
    """closed rounded rectangle: points and outward normals"""
    P=[]; N=[]
    for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for a in np.radians(np.linspace(a0,a0+90,max(int(r*PI/2/step),6))): P.append((sx*(hx-r)+r*math.cos(a),sy*(hy-r)+r*math.sin(a))); N.append((math.cos(a),math.sin(a)))
    P=np.array(P+P[:1]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=int(L[-1]/step); t=np.linspace(0,L[-1],n,endpoint=False); Q=np.stack([np.interp(t,L,P[:,j]) for j in(0,1)],1); M=np.array(N+N[:1]); M=np.stack([np.interp(t,L,M[:,j]) for j in(0,1)],1); return Q,M/np.linalg.norm(M,axis=1,keepdims=True),True
def line(p0,p1,n,step=.55):
    p0,p1=np.array(p0,'f8'),np.array(p1,'f8'); k=int(np.linalg.norm(p1-p0)/step)+1; t=np.linspace(0,1,k)[:,None]; return p0+(p1-p0)*t,np.repeat(np.array([n],'f8'),k,0),False
def sweep(name,path,prof,m,smooth=False,caps=True):
    """profile (out,z) points pushed along a path"""
    P,N,cl=path; prof=np.asarray(prof,'f8'); k=len(prof); n=len(P); V=np.concatenate([np.repeat(P[:,None],k,1)+N[:,None]*prof[None,:,:1],np.repeat(prof[None,:,1:],n,0)],2).reshape(-1,3); i=np.arange(n if cl else n-1); j=np.arange(k); I,J=np.meshgrid(i,j,indexing='ij'); a=I*k+J; b=((I+1)%n)*k+J; c=((I+1)%n)*k+(J+1)%k; d=I*k+(J+1)%k; F=np.stack([a,b,c,d],-1).reshape(-1,4).tolist()
    if not cl and caps: F+= [list(range(k))[::-1],[(n-1)*k+q for q in range(k)]]
    return mesh(name,V,F,m,smooth)
# ---------------------------------------------------------------- parts
def pitch(L=30.,W=18.,kind='grass',goalw=4.):
    if kind=='sand': mesh('Pitch',[(-L/2-2,-W/2-2,.02),(L/2+2,-W/2-2,.02),(L/2+2,W/2+2,.02),(-L/2-2,W/2+2,.02)],[(0,1,2,3)],mat('sandpitch',(226,190,132),.95,noise=.10,scale=2.,bump=.9))
    else:
        C=dict(grass=((62,142,48),(80,165,58)),court=((36,92,170),(36,92,170)),hall=((196,140,84),(196,140,84)))[kind]; n=12 if kind=='grass' else 1
        for i in range(n): x0,x1=-L/2+i*L/n,-L/2+(i+1)*L/n; e=1.2; x0-=e*(i==0); x1+=e*(i==n-1); mesh('Pitch',[(x0,-W/2-e,.02),(x1,-W/2-e,.02),(x1,W/2+e,.02),(x0,W/2+e,.02)],[(0,1,2,3)],mat(f'{kind}{i%2}',C[i%2],.9 if kind=='grass' else .35,noise=.22 if kind=='grass' else .05,scale=22 if kind=='grass' else 3,bump=.7 if kind=='grass' else .02,coat=0 if kind=='grass' else .3))
    m=mat('lines',(248,248,248),.6); w=.10; q=lambda x0,x1,y0,y1:mesh('Line',[(x0,y0,.035),(x1,y0,.035),(x1,y1,.035),(x0,y1,.035)],[(0,1,2,3)],m)
    for y in(-W/2,W/2): q(-L/2,L/2,y-w/2,y+w/2)
    for x in(-L/2,0,L/2): q(x-w/2,x+w/2,-W/2,W/2)
    def arc(cx,cy,r,a0,a1): a=np.radians(np.linspace(a0,a1,64)); V=np.r_[np.c_[cx+(r-w/2)*np.cos(a),cy+(r-w/2)*np.sin(a),0*a+.036],np.c_[cx+(r+w/2)*np.cos(a),cy+(r+w/2)*np.sin(a),0*a+.036]]; mesh('Line',V,[(i,64+i,65+i,i+1) for i in range(63)],m)
    arc(0,0,2.6,0,360); arc(-L/2,0,goalw*.95+.8,-90,90); arc(L/2,0,goalw*.95+.8,90,270)
def goal(x,s,w=4.,h=2.3,d=1.3,frame=(245,246,250),net=(235,238,245),glow=0.):
    """s=+1: net behind on +x"""
    m=mat('goal'+str(frame),frame,.25,coat=.6,e=glow); r=.075; a,b=(x,-w/2,0),(x,w/2,0); at,bt=(x,-w/2,h),(x,w/2,h); X=x+s*d; X2=x+s*.55; tubes('Goal',[(a,at),(b,bt),(at,bt)],r,m,16); [mesh('Goal_Corner',*ball(r,c,16,10),m,True) for c in(at,bt)]; tubes('Goal_Frame',[(at,(X2,-w/2,h)),(bt,(X2,w/2,h)),((X2,-w/2,h),(X,-w/2,.05)),((X2,w/2,h),(X,w/2,.05)),((X,-w/2,.05),(X,w/2,.05)),(a[:2]+(.05,),(X,-w/2,.05)),(b[:2]+(.05,),(X,w/2,.05))],.035,mat('goalbar',(190,196,206),.35,.6),10); g=.16; S=[]
    ny,nz=int(w/g),int(h/g)
    for i in range(ny+1): y=-w/2+w*i/ny; S+=[((x,y,h),(X2,y,h)),((X2,y,h),(X,y,.05))]
    for j in range(nz+1): t=j/nz; px=X+(X2-X)*t; z=.05+(h-.05)*t; S+=[((px,-w/2,z),(px,w/2,z))]+[((x,yy,z),(px,yy,z)) for yy in(-w/2,w/2)]
    for i in range(1,8): px=x+(X-x)*i/8; zt=h if abs(px-x)<.55 else .05+(h-.05)*(X-px)/(X-X2); S+=[((px,yy,.05),(px,yy,zt)) for yy in(-w/2,w/2)]
    tubes('Net',S,.011,mat('net',net,.6),4)
def stand(path,rows=8,base=1.2,off=0.,rise=.42,dep=.82,seats=((30,84,200),),crowd=.0,aisle=16,concrete=(172,176,184),fans=((40,96,220),(240,244,250),(225,60,50),(250,190,40)),up=.35,wall=True,seat=True):
    """steps, seats, aisles, front wall and people"""
    P,N,cl=path; mc=mat('concrete'+str(concrete),concrete,.8,noise=.08,scale=1.5); pr=[(off,0),(off,base)]
    for i in range(rows): pr+=[(off+i*dep,base+i*rise),(off+(i+1)*dep,base+i*rise)]
    pr+=[(off+rows*dep,base+rows*rise+.9),(off+rows*dep+.2,base+rows*rise+.9),(off+rows*dep+.2,0)]; sweep('Stand',path,pr,mc)
    if wall: sweep('Stand_Wall',path,[(off-.12,0),(off-.12,base+.75),(off+.04,base+.75),(off+.04,0)],mat('wall'+str(seats[0]),tuple(int(q*.55) for q in seats[0]),.5))
    T=[[] for _ in seats]; A=[]; B=[]; Ca=[]; Cb=[]
    for i in range(rows):
        k=off+(i+.52)*dep; L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P+N*k,axis=0),axis=1))]; n=int(L_[-1]/.56); t=(np.arange(n)+.5)*L_[-1]/n; q=np.stack([np.interp(t,L_,(P+N*k)[:,j]) for j in(0,1)],1); nn=np.stack([np.interp(t,L_,N[:,j]) for j in(0,1)],1); s0=np.interp(t,L_,np.arange(len(P))); keep=(s0%aisle)>1.6; rz=np.arctan2(nn[:,1],nn[:,0])-PI/2; z=base+i*rise
        for c,r_,kp,u in zip(q,rz,keep,s0):
            if not kp: continue
            T[int(u//aisle+(i>rows/2)*(len(seats)>2))%len(seats)].append((*c,z,r_,1.))
            if rng.random()<crowd: (A if rng.random()>up else B).append((*c,z+(.0),r_,rng.uniform(.92,1.1))); (Ca if len(A)>len(Ca) else Cb).append(np.array(lin(fans[rng.integers(len(fans))]))*rng.uniform(.75,1.1))
    if seat: [many('Seats',*SEAT,t,mat('seat'+str(c),c,.4,coat=.2)) for t,c in zip(T,seats) if t]
    mf=mat('fans',attr=True,r=.7)
    if A: many('Fans',*FAN,A,mf,np.array(Ca),True)
    if B: many('Fans_Up',*FANUP,B,mf,np.array(Cb),True)
    return off+rows*dep,base+rows*rise
def rail(path,off,z,h=1.,every=3,m=None):
    P,N,cl=path; Q=P+N*off; m=m or mat('steel',(190,196,206),.3,.8); n=len(Q); S=[((*Q[i],z),(*Q[i],z+h)) for i in range(0,n,every)]; k=range(n if cl else n-1); S+=[((*Q[i],z+t*h),(*Q[(i+1)%n],z+t*h)) for i in k for t in(1.,.55)]; tubes('Rail',S,.03,m,6)
def boards(path,off,h=.85,cols=((20,70,220),(0,190,230),(250,250,255)),e=1.4,seg=8):
    """LED advertising boards, blank"""
    P,N,cl=path; sweep('Board_Back',path,[(off+.05,0),(off+.05,h+.05),(off+.16,h+.05),(off+.16,0)],mat('dark',(24,28,40),.4)); n=len(P)
    for a in range(0,n-(0 if cl else 1),seg):
        i=[(a+j)%n for j in range(seg+1)] if cl else list(range(a,min(a+seg+1,n))); q=(P[i],N[i],False); c=cols[(a//seg)%len(cols)]; sweep('Board_LED',q,[(off,.08),(off,h),(off+.05,h),(off+.05,.08)],mat('led'+str(c),c,.4,e=e),caps=True)
def mast(x,y,h=12.,face=None,lamps=(4,3),e=22.,lattice=True,col=(205,210,218)):
    """floodlight: lattice tower with a lamp panel turned to the pitch"""
    m=mat('mast'+str(col),col,.35,.7); S=[]; b,t=.55,.22
    if lattice:
        nz=int(h/1.1); w=lambda z:b+(t-b)*z/h; C=[(-1,-1),(1,-1),(1,1),(-1,1)]
        for i in range(nz):
            z0,z1=h*i/nz,h*(i+1)/nz
            for j in range(4): a,c=C[j],C[(j+1)%4]; S+=[((x+a[0]*w(z0),y+a[1]*w(z0),z0),(x+a[0]*w(z1),y+a[1]*w(z1),z1)),((x+a[0]*w(z0),y+a[1]*w(z0),z0),(x+c[0]*w(z1),y+c[1]*w(z1),z1)),((x+a[0]*w(z1),y+a[1]*w(z1),z1),(x+c[0]*w(z1),y+c[1]*w(z1),z1))]
        tubes('Mast',S,.045,m,6)
    else: tubes('Mast',[((x,y,0),(x,y,h))],.12,m,14)
    f=Vector(face or (0,0,0)); d=(f-Vector((x,y,h))).normalized(); q=d.to_track_quat('-Y','Z'); nx,nz=lamps; W,H=nx*.62,nz*.62; o=mesh('Lamp_Panel',CV*np.array((W+.2,.12,H+.2)),CF,mat('dark',(24,28,40),.4)); o.location=(x,y,h+H/2); o.rotation_euler=q.to_euler()
    for i in range(nx):
        for j in range(nz): V,F=ball(.24,(0,0,0),14,8); V=V*[1,.45,1]; l=mesh('Lamp',V+np.array([(i-(nx-1)/2)*.62,-.09,(j-(nz-1)/2)*.62]),F,mat('lamp',(255,246,226),.3,e=e),True); l.location=o.location; l.rotation_euler=o.rotation_euler
    s=bpy.data.lights.new('Flood','SPOT'); s.energy=e*h*h*1.6; s.spot_size=1.5; s.spot_blend=.8; s.color=(1,.95,.86); s.shadow_soft_size=.8; L=bpy.data.objects.new('Flood',s); bpy.context.scene.collection.objects.link(L); L.location=Vector((x,y,h+H/2))+d*.5; L.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
def dugout(x,y,rz,w=4.,col=(30,84,200)):
    """team bench under a curved clear roof"""
    c,s=math.cos(rz),math.sin(rz); R=lambda V:np.c_[V[:,0]*c-V[:,1]*s+x,V[:,0]*s+V[:,1]*c+y,V[:,2]]; a=np.linspace(0,PI/2*1.15,14); pr=np.c_[.75-1.5*np.sin(a)*1.0,2.0*np.cos(a)*0+.25+1.85*np.sin(np.clip(a,0,PI/2))]; pr=np.array([(.75-.0,.0)]+[(.75-1.55*(1-math.cos(t)),2.05*math.sin(t)) for t in np.linspace(0,PI/2,12)]); n=len(pr); V=np.array([(u*w/2,p,z) for u in(-1,1) for p,z in pr]); mesh('Dugout_Roof',R(V),[(i,i+1,n+i+1,n+i) for i in range(n-1)],mat('glass',(170,215,255),.08,alpha=.35,coat=1.),True)
    for u in(-1,-.33,.33,1): tubes('Dugout_Rib',[(R(np.array([(u*w/2,*pr[i])]))[0],R(np.array([(u*w/2,*pr[i+1])]))[0]) for i in range(n-1)],.04,mat('white',(240,242,246),.35),8)
    k=int(w/.62); T=[(*R(np.array([((i-(k-1)/2)*.62,.30,0)]))[0],rz,1.1) for i in range(k)]; many('Dugout_Seats',*SEAT,T,mat('seat'+str(col),col,.4,coat=.2)); b=box('Dugout_Base',(w+.2,1.7,.1),(x,y,.05),mat('concrete2',(150,154,162),.8),rz)
def screen(x,y,z,w=6.,h=3.2,rz=0.,legs=True,tilt=0.):
    box('Screen_Frame',(w+.35,.35,h+.35),(x,y,z),mat('dark',(24,28,40),.4),rz,.06,tilt); c,s=math.cos(rz),math.sin(rz)
    for i,cc in enumerate(((18,60,200),(24,90,235),(18,60,200))): dx=(i-1)*w/3; box('Screen',(w/3-.03,.06,h),(x+dx*c+.19*s,y+dx*s-.19*c,z),mat('scr'+str(i),cc,.3,e=1.3),rz,0,tilt)
    if legs: [tubes('Screen_Leg',[((x+u*w/3*c,y+u*w/3*s,0),(x+u*w/3*c,y+u*w/3*s,z))],.12,mat('steel',(190,196,206),.3,.8),12) for u in(-1,1)]
def fence(path,off,h=4.,z=0.,g=.22,col=(196,204,214)):
    """chain-link cage"""
    P,N,cl=path; Q=P+N*off; L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[Q,Q[:1]] if cl else Q,axis=0),axis=1))]; QQ=np.r_[Q,Q[:1]] if cl else Q; at=lambda t:np.array([np.interp(t,L_,QQ[:,0]),np.interp(t,L_,QQ[:,1])]); S=[]; n=int(L_[-1]/g); k=8
    for i in range(n):
        for d in(1,-1):
            for j in range(k): t0,t1=i*g+d*h*j/k*.8,i*g+d*h*(j+1)/k*.8; S+=[((*at(t0),z+h*j/k),(*at(t1),z+h*(j+1)/k))] if 0<=min(t0,t1) and max(t0,t1)<=L_[-1] else []
    tubes('Fence_Wire',S,.009,mat('wire',col,.4,.7),3); T=np.arange(0,L_[-1]+.01,3.); p=mat('post',(58,66,84),.35,.6); tubes('Fence_Post',[((*at(t),z),(*at(t),z+h)) for t in T]+[((*at(a),z+zz),(*at(b),z+zz)) for zz in(h,h*.5,.06) for a,b in zip(T[:-1],T[1:])],.05,p,8)
def tree(x,y,h=4.5,c=(66,130,58)):
    tubes('Trunk',[((x,y,0),(x+.1,y,h*.5))],.13,mat('bark',(104,74,50),.9),8); m=mat('leaf'+str(c),c,.85,noise=.35,scale=3.,bump=1.)
    for i in range(7): a=rng.uniform(0,2*PI); r=rng.uniform(0,h*.18); mesh('Leaves',*ball(h*rng.uniform(.17,.25),(x+r*math.cos(a),y+r*math.sin(a),h*rng.uniform(.52,.88)),12,8),m,True)
def ground(m,s=140): mesh('Ground',[(-s,-s,0),(s,-s,0),(s,s,0),(-s,s,0)],[(0,1,2,3)],m)
def sky(top,hor,e=1.,sun=None):
    sc=bpy.context.scene; w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; N,L=w.node_tree.nodes,w.node_tree.links; bg=N.get('Background') or N.new('ShaderNodeBackground'); out=next((q for q in N if q.type=='OUTPUT_WORLD'),None) or N.new('ShaderNodeOutputWorld'); L.new(bg.outputs[0],out.inputs[0]); t=N.new('ShaderNodeTexCoord'); s=N.new('ShaderNodeSeparateXYZ'); L.new(t.outputs['Generated'],s.inputs[0]); r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=0.; r.color_ramp.elements[0].color=(*lin(hor),1); r.color_ramp.elements[1].position=.45; r.color_ramp.elements[1].color=(*lin(top),1); L.new(s.outputs[2],r.inputs[0]); L.new(r.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=e
    if sun: (en,col,rot)=sun; l=bpy.data.lights.new('Sun','SUN'); l.energy=en; l.color=col; l.angle=.03; o=bpy.data.objects.new('Sun',l); sc.collection.objects.link(o); o.rotation_euler=[math.radians(q) for q in rot]
def area(loc,to,size,en,col=(1,1,1)):
    l=bpy.data.lights.new('A','AREA'); l.size=size; l.energy=en; l.color=col; o=bpy.data.objects.new('A',l); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def shoot(path,loc,to,lens=32,w=960,h=640,spp=32,exp=0.,look='AgX - Medium High Contrast',view='AgX'):
    sc=bpy.context.scene; c=bpy.data.cameras.new('C'); c.lens=lens; c.clip_end=600; o=bpy.data.objects.new('C',c); sc.collection.objects.link(o); sc.camera=o; o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); r=sc.render; r.engine='CYCLES'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.max_bounces=5; sc.cycles.transparent_max_bounces=48; sc.cycles.sample_clamp_indirect=4; r.resolution_x,r.resolution_y=w,h; sc.view_settings.view_transform=view
    try: sc.view_settings.look=look
    except Exception: pass
    sc.view_settings.exposure=exp; r.filepath=path; bpy.ops.render.render(write_still=True)
