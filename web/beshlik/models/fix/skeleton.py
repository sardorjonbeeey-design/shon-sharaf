"""Skeleton for the repaired heroes (models/fix). bind() gives every named part its weights, build() makes the Blender armature.
Same bones and names for all ten: root hips spine chest neck head + sho upper fore hand Finger_1..4 Thumb thigh shin foot for R and L."""
import bpy,json,numpy as np; from mathutils import Vector
U=.01; GR=812
def st(x,a,b): t=np.clip((x-a)/(b-a+1e-9),0,1); return t*t*(3-2*t)
PAR=dict(root=None,hips='root',spine='hips',chest='spine',neck='chest',head='neck')
for N_ in 'RL': PAR.update({'sho_'+N_:'chest','upper_'+N_:'chest','fore_'+N_:'upper_'+N_,'hand_'+N_:'fore_'+N_,'thigh_'+N_:'hips','shin_'+N_:'thigh_'+N_,'foot_'+N_:'shin_'+N_,**{f'{f}_{N_}':'hand_'+N_ for f in('Finger_1','Finger_2','Finger_3','Finger_4','Thumb')}})
def joints(L,k,parts,FIST):
    import hero_rig; J=hero_rig.joints(L,k,parts); O={'root':np.zeros(3),**{n:J[n] for n in('hips','spine','chest','neck','head')}}
    for s,N in((1,'R'),(-1,'L')):
        m=np.array([s,1,1]); O.update({'sho_'+N:(J['sh']*.62+np.array([0,J['sh'][1],J['sh'][2]])*.38)*m,'upper_'+N:J['sh']*m,'fore_'+N:J['el']*m,'hand_'+N:J['wr']*m,'thigh_'+N:J['hip']*m,'shin_'+N:J['kn']*m,'foot_'+N:J['an']*m})
        for n,p in FIST.items(): O[f'{n}_{N}']=np.asarray(p)*m
    return O
def bind(col,L,k,J):
    big=k in('stone','iron'); G=GR; tw=L['tw'][L['arm']]*U; z0=(G-L['arm'])*U; f=tw/.62; zh=(G-L['hem'])*U; zc=(G-L['col'])*U; sb=(G-L['sb'])*U
    def armw(v): ax=np.abs(v[:,0]); q=(ax-.5*f)+(v[:,2]-(z0-.02))*.5; return st(ax,.42*f,.70*f)*st(q,.02,.15) if not big else st(ax,.60*f,.86*f)*st(q,.10,.26)
    def split(a,x): # chest -> shoulder -> arm
        o={}
        for N,m in(('R',x<0),('L',x>=0)): o['sho_'+N]=m*np.where(a<.5,2*a,2-2*a); o['upper_'+N]=m*np.clip(2*a-1,0,1)
        return o,1-np.minimum(2*a,1)
    def torso(v): a=armw(v); o,r=split(a,v[:,0]); z=v[:,2]; c=st(z,zh+.30,zh+.95); h=1-st(z,zh-.10,zh+.28); o.update(chest=r*c,hips=r*(1-c)*h,spine=r*(1-c)*(1-h)); return o
    def shorts(v): x,z=v[:,0],v[:,2]; l=1-np.clip((z-sb)/(zh-sb),0,1)**1.15; t=l*np.clip(1-np.exp(-np.abs(x)/.10)*.5,0,1); s=st(x,-.12,.12); return {'hips':1-t,'thigh_R':t*(1-s),'thigh_L':t*s}
    def bend(v,a,b,j,r): A,B,C=J[a],J[b],J[j]; n=(B-A)/np.linalg.norm(B-A)+(C-B)/np.linalg.norm(C-B); n/=np.linalg.norm(n); return st((v-B)@n,-r,r)
    def arm(v,N):
        a=armw(v); below=1-st(v[:,2],z0-.22,z0+.02); ax=np.abs(v[:,0]); full=np.maximum(a,np.maximum(below*st(ax,tw*.75,tw),st(ax,tw,tw*1.25))); o,r=split(full,v[:,0]); up=o.pop('upper_'+N); o.pop('upper_'+('L' if N=='R' else 'R')); e=bend(v,'upper_'+N,'fore_'+N,'hand_'+N,.14 if not big else .22); h=1-st(v[:,2],J['hand_'+N][2]-.08,J['hand_'+N][2]+.08); o.update({'upper_'+N:up*(1-e)*(1-h),'fore_'+N:up*e*(1-h),'hand_'+N:up*h,'chest':r}); return o
    def leg(v,N): e=bend(v,'thigh_'+N,'shin_'+N,'foot_'+N,.16); a=1-st(v[:,2],J['foot_'+N][2]-.12,J['foot_'+N][2]+.14); return {'thigh_'+N:1-e,'shin_'+N:e*(1-a*.75),'foot_'+N:e*a*.75}
    def head(v): x,y,z=v.T; n=J['neck']; core=1-st(np.hypot(x-n[0],(y-n[1])*.9),.30,.42); w=core*(1-st(z,zc+.04,zc+.22)); c=w*(1-st(z,zc-.12,zc+.06)); return {'head':1-w,'neck':w-c,'chest':c}
    one=lambda b:(lambda v:{b:np.ones(len(v))})
    for o in col.objects:
        if o.type!='MESH' or not len(o.data.vertices): continue
        me=o.data; v=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); n=o.name.removesuffix('_Moss').removeprefix('In_'); N=n[-1]; q=n.split('_')[0]
        if n in J: W=one(n)(v)
        elif q=='Shoulder': W={'sho_'+N:np.full(len(v),.85),'chest':np.full(len(v),.15)}
        elif q in('Arm','Sleeve','Cuff','Elbow'): W=arm(v,N)
        elif q in('Palm','Finger','Thumb'): W=one('hand_'+N)(v)
        elif q=='Leg': W=leg(v,N)
        elif q in('Shirt','Number','Collar','Chest'): W=torso(v)
        elif q in('Shorts','Stripe'): W=shorts(v)
        elif q=='Boot': W=one('foot_'+N)(v)
        elif q=='Scarf': t=st(v[:,2],zc-.45,zc-.05); W={'neck':.5*t,'chest':1-.5*t}
        elif q in('Head','Neck','Crystals','Flames','Cloud','Waves','Hair','Turban','Smoke','Leaves','Crown','Helmet'): W=head(v)
        else: W=one('head')(v)
        o.vertex_groups.clear(); tot=sum(W.values())+1e-9
        for b,w in W.items():
            w=np.round(w/tot*60)/60
            if w.max()<.016: continue
            g=o.vertex_groups.new(name=b); order=np.argsort(w,kind='stable'); u,i=np.unique(w[order],return_index=True)
            for a,idx in zip(u,np.split(order,i[1:])):
                if a>0: g.add(idx.tolist(),float(a),'REPLACE')
def build(col,k,J,size):
    sc=bpy.context.scene; ad=bpy.data.armatures.new(k.title()+'_Skeleton'); A=bpy.data.objects.new(k.title()+'_Skeleton',ad); sc.collection.objects.link(A); bpy.context.view_layer.objects.active=A; bpy.ops.object.mode_set(mode='EDIT')
    nxt={'hips':'spine','spine':'chest','chest':'neck','neck':'head',**{f'{a}_{N}':f'{b}_{N}' for N in 'RL' for a,b in(('upper','fore'),('fore','hand'),('thigh','shin'),('shin','foot'))}}
    for n,p in PAR.items():
        if n not in J: continue
        b=ad.edit_bones.new(n); h=Vector(J[n]); b.head=h; b.tail=Vector(J[nxt[n]]) if n in nxt else h+Vector((0,-.3,0) if n[:4]=='foot' else (0,0,.35) if n in('root','head') else (0,0,-.22)); b.parent=ad.edit_bones[p] if p and p in ad.edit_bones else None; b.use_deform=n!='root'
    bpy.ops.object.mode_set(mode='OBJECT')
    for b in A.pose.bones: b.rotation_mode='XYZ'
    for N in 'RL': c=A.pose.bones['sho_'+N].constraints.new('COPY_ROTATION'); c.target=A; c.subtarget='upper_'+N; c.influence=.42; c.target_space=c.owner_space='LOCAL'
    for o in list(col.objects):
        if o.type=='MESH': m=o.modifiers.new('Skeleton','ARMATURE'); m.object=A; m.use_deform_preserve_volume=True; o.parent=A
    A.scale=(size,)*3; A['joints']=json.dumps({a:[round(float(q),4) for q in b] for a,b in J.items()}); return A
