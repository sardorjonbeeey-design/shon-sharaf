"""The Dec 24 models, repaired: same solids, faces, hair and colours, but the colour is FIXED on the surface (no camera term)
and the shirt, shorts, number and boots are the clean 3D pieces from models/one.
fix.py <scratch> <id> <out prefix> az,az.. [--kit 1] [--w 480 --h 640 --spp 8] [--z 350 --scale 7.2] [--blend file]"""
import sys,os,re
HERE=os.path.dirname(os.path.abspath(__file__)); PRO=HERE+'/../pro'; sys.path[:0]=[PRO,HERE+'/../one']
import argparse; Q=argparse.ArgumentParser(); [Q.add_argument(a) for a in('S','k','out','az')]; Q.add_argument('--kit',type=int,default=1); Q.add_argument('--fat',type=int,default=1); Q.add_argument('--w',type=int,default=480); Q.add_argument('--h',type=int,default=640); Q.add_argument('--spp',type=int,default=8); Q.add_argument('--z',type=float,default=342); Q.add_argument('--scale',type=float,default=7.2); Q.add_argument('--blend'); Q.add_argument('--el',type=float,default=0); O=Q.parse_args()
sys.argv=['hero_full.py',O.S,O.k]
src=open(PRO+'/hero_full.py').read(); src=src.replace('/hull_','/hull2_') if os.path.exists(f'{O.S}/hull2_{O.k}.pkl') else src; src=src.replace('os.path.abspath(__file__)',repr(PRO+'/hero_full.py'))
def r(a,b):
    global src; assert a in src,a[:60]; src=src.replace(a,b)
r("KS=PT.keeps(d);","pre(d); KS=PT.keeps(d);")
r("O_SPLIT","O_SPLIT") if 0 else None
import numpy as np
from scipy import ndimage as nd
def pre(d):
    k=d['k']
    if k=='tree': # apples leave the drawing, they come back as real apples
        for i in range(4):
            v=d['v'][i]; m=(v[...,0]>118)&(v[...,0]-v[...,1]>58)&(v[...,2]<120)&(np.arange(v.shape[0])[:,None]<384)&~((np.abs(np.arange(v.shape[1])-220)<(82 if i in(0,2) else 0))&(np.arange(v.shape[0])[:,None]>272)&(i==0)); m=nd.binary_dilation(nd.binary_opening(m,iterations=2),iterations=6); l,n=nd.label(m); gr=(v[...,1]>v[...,0]+12)
            for j,sl in enumerate(nd.find_objects(l)):
                q=l==j+1; P,X=np.nonzero(q); ring=nd.binary_dilation(q,iterations=3)&~q&gr; rp,rx=np.nonzero(ring); best=None
                for dp in range(-70,71,7):
                    for dx in range(-90,91,7):
                        a,b=P+dp,X+dx
                        if a.min()<0 or b.min()<0 or a.max()>=v.shape[0] or b.max()>=v.shape[1] or m[a,b].any() or gr[a,b].mean()<.97: continue
                        e=np.abs(v[np.clip(rp+dp,0,v.shape[0]-1),np.clip(rx+dx,0,v.shape[1]-1)]-v[rp,rx]).mean()
                        if best is None or e<best[0]: best=(e,dp,dx)
                if best: w=v.copy(); w[P,X]=v[P+best[1],X+best[2]]; v=w
                else: idx=nd.distance_transform_edt(~(gr&~m),return_distances=False,return_indices=True); w=v.copy(); w[P,X]=v[idx[0][P,X],idx[1][P,X]]; v=w
            d['v'][i]=v
    if k=='wind': # both eyes open: his own open eye, mirrored
        v=d['v'][0].copy(); X=np.arange(v.shape[1]); c=220+15.5; w=FPm('27,276 46,276 72,276 78,290 78,322 60,322 34,320 24,308 24,290'); w=nd.binary_dilation(w,iterations=2)
        idx=nd.distance_transform_edt(w,return_distances=False,return_indices=True); sk=nd.gaussian_filter(v[idx[0],idx[1]],(5,5,0)); v=np.where(w[...,None],sk,v)
        src=FPm('-47,268 -30,266 -12,270 0,278 9,292 12,310 -2,316 -18,316 -36,309 -44,298'); a=nd.gaussian_filter(src.astype('f4'),1.6)
        mx=np.clip(np.round(2*c-X).astype(int),0,v.shape[1]-1); a=a[:,mx][...,None]; d['v'][0]=v*(1-a)+d['v'][0][:,mx]*a
def FPm(t): import faceparts as F_; return F_.mask(t)
import faceparts as F0
F0.F['wind'].update(eL=' '.join(f"{31-float(q.split(',')[0])},{q.split(',')[1]}" for q in F0.F['wind']['eR'].split()),bL=' '.join(f"{31-float(q.split(',')[0])},{q.split(',')[1]}" for q in F0.F['wind']['bR'].split()))
# the only change to the paint: weights come from the surface direction alone
r("sv=[ax('ax'),ax('ay')];","sv=[1.,1.];")
r("l.new(M('ABSOLUTE',sv[0]),mr.inputs[0]); side_=mr.outputs[0]","mr.inputs[0].default_value=0.; side_=mr.outputs[0]")
r("l.new(M('ABSOLUTE',sv[1]),mr2.inputs[0])","mr2.inputs[0].default_value=0.")
r("a=M('ADD',M('MAXIMUM',M('MULTIPLY',sv[a_],sg),0.),.04); ","a=1.; ")
r("w_=M('MULTIPLY',M('POWER',a,6. if g=='head' else 5.),M('POWER',b,12.))","w_=M('POWER',b,12.)")
r("a=M('ADD',M('MAXIMUM',up(),0.),.04); ",""); r("M('MULTIPLY',M('POWER',a,6.),M('POWER',b,12.))","M('POWER',b,12.)")
src=src.split("if A.views:")[0]
sp=open(PRO+'/hero_split.py').read(); a_="('Arm',~sl&~cu&~hd)"; assert a_ in sp; sp=sp.replace(a_,"('Arm',~hd&armcut(c,s,p,L['a0'],wh|bl))"); src=src.replace("open(os.path.dirname("+repr(PRO+'/hero_full.py')+")+'/hero_split.py').read()","sp"); assert ",'hero_split.py'" in src and "sp,'hero_split.py'" in src
import pickle
BODY=pickle.load(open(f"{O.S}/{dict(wind='wb').get(O.k,O.k+'_body')}.pkl",'rb'))
if O.k not in('stone','iron'): # the arm is cut square to its own axis, just inside the sleeve
    V_=BODY['Arm_R']['V'].astype('f8'); z1,z2=np.percentile(V_[:,2],[45,80]); sl_=lambda z_:(lambda q:np.r_[(q[:,:2].min(0)+q[:,:2].max(0))/2,z_])(V_[np.abs(V_[:,2]-z_)<6]); ACARM,c2=sl_(z1),sl_(z2); AXARM=(c2-ACARM)/np.linalg.norm(c2-ACARM); TCUT=float(np.percentile((BODY['Cuff_R']['V']-ACARM)@AXARM,1))+5
CUTS={}; SIZE=1.28 if O.k=='stone' else .90 # Stone is the biggest and strongest, the others are a bit shorter
def armcut(c,s,p,a0,kit):
    if O.k in('stone','iron'): return p>a0+7
    q=c*[s,1,1]-ACARM; t=q@AXARM; rad=np.linalg.norm(q-t[:,None]*AXARM,axis=1); z=t[kit&(p<a0+16)&(rad<48)]; CUTS[s]=max(min(TCUT,(np.percentile(z,3) if len(z)>50 else TCUT)-11,TCUT-17),TCUT-46); print('CUT',s,round(TCUT,1),round(CUTS[s],1)); return (t<CUTS[s])&((rad<34)|(t<TCUT-40))
exec(compile(src,'hero_full_fixed.py','exec'))
import pickle
OLD_=[o for o in col.objects]
KIT=('Shirt','Collar','Cuff','Number','Shorts','Stripe','Boot')
if O.kit:
    for o in list(col.objects):
        if o.name.startswith(KIT+('Sleeve',)): bpy.data.objects.remove(o)
    lin_=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); MM={}
    def kmat(k):
        if k in MM: return MM[k]
        m=bpy.data.materials.new('Kit_'+k); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; b=next(q for q in n if q.type=='BSDF_PRINCIPLED').inputs; a=n.new('ShaderNodeAttribute'); a.attribute_name='Col'; l.new(a.outputs['Color'],b['Base Color']); b['Roughness'].default_value=dict(cloth=.62,print=.5,boot=.42,apple=.22,bolt=.4).get(k,.5); b['Specular IOR Level'].default_value=dict(cloth=.1,print=.1,boot=.3,apple=.5).get(k,.2); k=='bolt' and (l.new(a.outputs['Color'],b['Emission Color']),setattr(b['Emission Strength'],'default_value',.5)); MM[k]=m; return m
    ADD={}; k_=O.k
    drop=lambda *n:[bpy.data.objects.remove(o) for o in list(col.objects) if o.name.startswith(n)]
    paintp=lambda nm,g,e:part(nm,MA[g],e['V'].astype('f8'),e['N'].astype('f8'),e['T'].astype('i8'),e['N'].astype('f8'))
    for nm,e in BODY.items():
        if nm.startswith(KIT) and not(nm.startswith('Number_Back') and k_ not in('stone','shadow')): ADD[nm]=e
        elif k_=='stone' and nm.startswith('Elbow'):
            V_=e['V'].astype('f8'); c=(V_.min(0)+V_.max(0))/2; N_=e['N'].astype('f8'); part('In_'+nm,MA['arm'],(V_-c)*[.96,1.0,1.25]+c+[0,0,30],N_,e['T'].astype('i8'),N_,rest=np.c_[V_[:,:2],282+(V_[:,2]-287)*.8])
        elif k_=='stone' and nm.startswith('Shoulder') and not nm.endswith('Moss'): # boulders wear the rock of his own arm
            V_=e['V'].astype('f8'); N_=e['N'].astype('f8'); part(nm,MA['arm'],V_,N_,e['T'].astype('i8'),N_,rest=np.c_[np.sign(V_[:,0])*(92+(np.abs(V_[:,0])-40)*.69),(V_[:,1]-22)*.8+20,(V_[:,2]-384)*1.02+186])
        elif nm in('Arm_R','Arm_L','Elbow_R','Elbow_L','Chest'): # the arm goes on inside the sleeve
            e=dict(e); V_=e['V'].astype('f8'); t=e['T']; m_=np.array([-1. if nm.endswith('_L') else 1.,1,1])
            if nm=='Chest': pass
            elif k_=='iron': e['T']=t[(V_[t][:,:,2]>GR-L['a0']-12).all(1)]
            else: # same skin as his forearm, slimmer inside the sleeve
                cu_=CUTS[int(m_[0])]; q=V_*m_-ACARM; t_=q@AXARM; ft=t_[:,None]*AXARM; Vn=(ACARM+ft+(q-ft)*(np.interp(t_,[cu_-15,cu_-2,cu_+12],[.70,.83,.95])-.24*np.clip((t_-TCUT+2)/12,0,1))[:,None])*m_; T_=t[(t_[t]>cu_-15).all(1)]; N_=e['N'].astype('f8'); part('In_'+nm,MA['arm'],Vn,N_,T_,N_,rest=(V_*m_-AXARM*(34+TCUT-cu_))*m_); continue
            ADD['In_'+nm]=e
        elif k_=='stone' and nm.startswith('Shoulder'): ADD[nm]=e
    if k_=='iron':
        drop('Head','Eye','Brow','Mouth','Helmet','Ears','Magnet')
        for nm,e in BODY.items():
            if nm in('Head','Face_Plate') or nm.startswith(('Ear_','Magnet','Clamp')): paintp(nm,'head',e)
    if k_=='lightning':
        drop('Bolt')
        for nm,e in pickle.load(open(O.S+'/lightning_hair.pkl','rb')).items():
            if nm.startswith('Bolt'): e=dict(e); e['V']=e['V']-[0,0,24]; ADD[nm]=e
    if k_=='tree':
        HV=d['parts']['head'][0]; ce=np.array([0,25.,545.]); hv=HV-ce; hr=np.linalg.norm(hv,axis=1); hu=hv/hr[:,None]; AP=pickle.load(open(O.S+'/tree_hair.pkl','rb')); E1=AP['Apple_1'],AP['Apple_Stem_1']; c0=(E1[0]['V'].min(0)+E1[0]['V'].max(0))/2
        for j,u in enumerate(((-.80,-.55,.28),(.55,-.62,.58),(-.93,-.30,-.28),(.93,-.28,-.15),(.85,.45,.38),(-.80,.55,.40),(-.25,.95,.32),(.45,.88,-.22),(-.62,.72,-.30),(.05,.10,1.))[:9]):
            u=np.array(u)/np.linalg.norm(u); q=hu@u; rr=np.percentile(hr[q>.985],60); p_=ce+u*(rr-3)
            for nm,e in zip(('Apple','Apple_Stem'),E1): e=dict(e); e['V']=(e['V']-c0)*.80+p_; ADD[f'{nm}_{j+1}']=e
    for nm,e in ADD.items():
        T=e['T']; me=bpy.data.meshes.new(nm); me.vertices.add(len(e['V'])); me.vertices.foreach_set('co',(e['V']*U).astype('f4').ravel()); me.loops.add(T.size); me.loops.foreach_set('vertex_index',T.astype('i4').ravel()); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start',np.arange(0,T.size,3,'i4')); me.update(calc_edges=True); me.shade_smooth(); me.materials.append(kmat(e['mat'])); c=me.attributes.new('Col','FLOAT_COLOR','POINT'); c.data.foreach_set('color',np.c_[lin_(np.clip(e['C'],0,1)),np.ones(len(e['C']))].astype('f4').ravel()); col.objects.link(bpy.data.objects.new(nm,me))
for o in col.objects:
    if o.name.startswith('Neck') and O.k not in('stone','iron'): # nothing of the neck comes out over the collar
        v=np.empty(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); lo=v[:,2]<(GR-L['col']+16)*U; c=np.array([.03,.07]); q=v[:,:2]-c; rr=np.linalg.norm(q,axis=1); v[lo,:2]=(c+q*np.minimum(1,.25/np.maximum(rr,1e-3))[:,None])[lo]; o.data.vertices.foreach_set('co',v.ravel()); o.data.update()
if O.k=='stone': # sleeves close round the arm; the biggest and strongest of the ten
    for o in col.objects:
        if o.name.startswith(('Shirt','Cuff')):
            v=np.empty(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3)
            for sg in(-1,1):
                c0=np.array([sg*.92,.24,4.16]); c1=np.array([sg*1.20,.24,3.70]); a=(c1-c0)/np.linalg.norm(c1-c0); q=v-c0; t=q@a; m=(v[:,0]*sg>.70)&(t>-.10); w_=np.clip((t+.10)/.42,0,1)*np.clip((v[:,0]*sg-.70)/.16,0,1); w_=w_*w_*(3-2*w_); ft=c0+t[:,None]*a; v[m]=(ft+(v-ft)*(1-.20*w_)[:,None])[m]
            o.data.vertices.foreach_set('co',v.ravel()); o.data.update()
if O.k=='stone': # thighs stay inside the shorts
    for o in col.objects:
        if o.name.startswith('Leg'):
            v=np.empty(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); zt=(GR-L['sb'])*U; t=np.clip((v[:,2]-zt+.10)/.10,0,1)[:,None]; c=(v[v[:,2]>zt,:2].min(0)+v[v[:,2]>zt,:2].max(0))/2; v[:,:2]=c+(v[:,:2]-c)*(1-.16*t); o.data.vertices.foreach_set('co',v.ravel()); o.data.update()
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import skeleton as SKL; JT=SKL.joints(L,O.k,d['parts'],FIST); SKL.bind(col,L,O.k,JT)
def chubby(v):
    """Stone: round belly, thicker legs, normal shoulders, same height (user, 2026-12-25). One smooth warp of space, so every part stays attached."""
    x,y,z=v[:,0],v[:,1],v[:,2]; sg,ax=np.sign(x),np.abs(x); ss=lambda a,b,q:(lambda t:t*t*(3-2*t))(np.clip((q-a)/(b-a),0,1)); I=lambda *p:np.interp(z,[q[0] for q in p],[q[1] for q in p])
    side=I((0,.03),(.9,.05),(1.5,.13),(2.1,.22),(2.7,.29),(3.1,.30),(3.5,.24),(3.9,.10),(4.3,0)); front=I((0,0),(1.2,.05),(2.0,.20),(2.5,.40),(3.0,.50),(3.4,.42),(3.8,.18),(4.2,0)); back=I((0,0),(1.2,.05),(2.0,.16),(2.6,.20),(3.2,.12),(3.8,0)); mid=1-ss(.72,1.15,ax)
    X=ax+side*np.minimum(ax/.85,1)-.20*ss(.5,1.15,ax)*ss(3.75,4.5,z)+.03*ss(4.2,4.4,z)*np.minimum(ax/.3,1)*(ax<.45); Y=y*(1+np.where(y<0,front,back)*mid)-.03*mid*front; hi=ss(.40,.62,ax); Z=np.where(z>4.2,4.2+(z-4.2)*(1-.30*hi),z); return np.stack([sg*X,Y,Z],1)
if O.k=='stone' and O.fat:
    gv=lambda o:(lambda v:(o.data.vertices.foreach_get('co',v),v.reshape(-1,3))[1])(np.empty(len(o.data.vertices)*3,'f4')); BC={o.name:(gv(o).min(0)+gv(o).max(0))/2 for o in col.objects if o.name.startswith('Shoulder') and not o.name.endswith('_Moss')}
    for o in col.objects:
        v=gv(o); b=o.name.removesuffix('_Moss')
        if b in BC: # boulders move as whole rocks; the two upper ones become small, so the shoulders look normal
            c=BC[b]; up_=b.startswith(('Shoulder_Peak','Shoulder_Top')); sg_=np.sign(c[0]); n_=chubby(c[None])[0]; k_=np.array([.70,.74,.62]) if up_ else np.array([.90,.96,.86]); n_=n_+np.array([sg_*(.10 if b.startswith('Shoulder_Top') else -.02 if up_ else 0),0,-.16 if up_ else .02]); v=n_+(v-c)*k_
        else: v=chubby(v)
        o.data.vertices.foreach_set('co',v.astype('f4').ravel()); o.data.update()
if O.k=='stone' and O.fat: JT={n:(chubby(np.array([p],'f8'))[0] if n!='root' else p) for n,p in JT.items()}
SKL.build(col,O.k,JT,SIZE)
if O.blend: bpy.ops.wm.save_as_mainfile(filepath=O.blend)
lin=lambda c:tuple(((x/255+.055)/1.055)**2.4 for x in c); r=sc.render; r.engine='CYCLES'; sc.cycles.samples=O.spp; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'; w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(*lin((205,206,208)),1); bg.inputs[1].default_value=.74
cam=bpy.data.cameras.new('C'); co=bpy.data.objects.new('C',cam); sc.collection.objects.link(co); sc.camera=co; cam.type='ORTHO'; cam.ortho_scale=O.scale; r.resolution_x,r.resolution_y=O.w,O.h; r.film_transparent=True; r.use_persistent_data=True; key=bpy.data.objects.new('R',None); sc.collection.objects.link(key)
for loc,sz,e in(((-4,-9,9),5,620),((5,-8,5),6,200)): q=bpy.data.lights.new('L','AREA'); q.size=sz; q.energy=e; o=bpy.data.objects.new('L',q); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector((0,0,3.3))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.parent=key
for i,az in enumerate(O.az.split(',')):
    q=math.radians(float(az)); el=math.radians(O.el); co.location=(math.sin(q)*20*math.cos(el),-math.cos(q)*20*math.cos(el),O.z*.01+20*math.sin(el)); co.rotation_euler=(math.pi/2-el,0,q); key.rotation_euler=(0,0,q); r.filepath=f'{O.out}{i:03d}.png'; bpy.ops.render.render(write_still=True)
