"""Skeleton for every hero: joints measured on his own solids, named parts bound to it, face controls that drive the shape keys.
rig(...) -> armature. follow(A) after every frame change. key(A,f,pose) body, face(A,f,Blink_R=1,Jaw_Open=.6,...) face."""
import bpy,math,json,numpy as np
from mathutils import Vector
from ice_rig import follow,key,st
FACE={ # movement -> (control bone, axis, sign): .3 m of travel = 1
 'Blink_R':('Face_Lid_R',2,-1),'Blink_L':('Face_Lid_L',2,-1),'Squint_R':('Face_LidLow_R',2,1),'Squint_L':('Face_LidLow_L',2,1),'Look_Right':('Face_Eyes',0,-1),'Look_Left':('Face_Eyes',0,1),'Look_Up':('Face_Eyes',2,1),'Look_Down':('Face_Eyes',2,-1),
 'Brow_Up_R':('Face_Brow_R',2,1),'Brow_Up_L':('Face_Brow_L',2,1),'Brow_Angry_R':('Face_Brow_R',2,-1),'Brow_Angry_L':('Face_Brow_L',2,-1),'Brow_Sad_R':('Face_Brow_R',0,1),'Brow_Sad_L':('Face_Brow_L',0,-1),
 'Open_L':('Face_Lid_L',2,1),'Jaw_Open':('Face_Jaw',2,-1),'Lips_Close':('Face_Lips',2,-1),'Mouth_Narrow':('Face_Lips',0,1),'Smile_R':('Face_Mouth_R',2,1),'Smile_L':('Face_Mouth_L',2,1),'Cheek_Puff_R':('Face_Cheek_R',1,-1),'Cheek_Puff_L':('Face_Cheek_L',1,-1),'Cheek_Up_R':('Face_Cheek_R',2,1),'Cheek_Up_L':('Face_Cheek_L',2,1)}
BOTH={'Smile_R','Smile_L'}
def joints(L,k,parts):
    G=812; U=.01
    def cen(g,row,side=True): V=parts[g][0]; s=V[np.abs(V[:,2]-(G-row))<2.2]; return np.array([(s[:,0].min()+s[:,0].max())/2,(s[:,1].min()+s[:,1].max())/2,G-row])*U
    big=k in('stone','iron'); wr=L['a1']-(46 if not big else 58); sh=L['col']+(42 if not big else 46); el=(sh+wr)//2+2; J={}
    c=cen('arm',sh); J['sh']=np.array([-L['tw'][L['arm']]*U*(.80 if not big else .98),c[1],c[2]]); J['el']=cen('arm',el)+[0,.05,0]; J['wr']=cen('arm',wr)
    top=L['sb']+14; h=cen('leg',top); J['hip']=np.array([h[0],h[1],(G-L['hem']-30)*U]); J['kn']=cen('leg',(L['sb']+L['bt'])//2)+[0,-.05,0]; J['an']=cen('leg',L['bt']-3); J['an'][2]=(G-L['bt']-22)*U
    t=lambda r:cen('torso',r)[1]
    J['hips']=np.array([0,t(L['hem']-6),(G-L['hem']-8)*U]); J['spine']=np.array([0,t(L['hem']-28),(G-L['hem']+30)*U]); J['chest']=np.array([0,t(L['arm']),(G-L['arm']+4)*U]); J['neck']=np.array([0,t(L['col']+12),(G-L['col']-8)*U]); J['head']=np.array([0,J['neck'][1],(G-L['col']+14)*U]); return J
def rig(col,L,k,parts,SHAPES,FIST={}):
    sc=bpy.context.scene; J=joints(L,k,parts); U=.01; G=812; ob=list(col.objects); ad=bpy.data.armatures.new(k.title()+'_Skeleton'); A=bpy.data.objects.new(k.title()+'_Skeleton',ad); sc.collection.objects.link(A); bpy.context.view_layer.objects.active=A; bpy.ops.object.mode_set(mode='EDIT'); eb=ad.edit_bones; R3=lambda a:np.array([[float(q) for q in v] for v in a])
    def bone(n,h,t=None,par=None,deform=True): b=eb.new(n); b.head=Vector(h); b.tail=Vector(t) if t is not None else Vector(h)+Vector((0,.3,0)); b.use_deform=deform; b.parent=eb[par] if par else None
    bone('root',(0,0,0),deform=False); [bone(n,J[n],par=p) for n,p in(('hips','root'),('spine','hips'),('chest','spine'),('neck','chest'),('head','neck'))]
    for s,N in((1,'R'),(-1,'L')):
        m=np.array([s,1,1]); q={j:J[j]*m for j in('sh','el','wr','hip','kn','an')}
        bone('upper_'+N,q['sh'],q['el'],'chest'); bone('fore_'+N,q['el'],q['wr'],'upper_'+N); bone('hand_'+N,q['wr'],None,'fore_'+N); bone('thigh_'+N,q['hip'],q['kn'],'hips'); bone('shin_'+N,q['kn'],q['an'],'thigh_'+N); bone('foot_'+N,q['an'],None,'root')
        bone('ik_'+N,q['wr'],None,'root',False); bone('pole_arm_'+N,q['el']+[-.25*s,1.6,-.3],None,'root',False); bone('pole_leg_'+N,q['kn']+[-.35*s,-2.,0],None,'root',False)
    for s,N in((1,'R'),(-1,'L')):
        for n_,p_ in FIST.items(): bone(f'{n_}_{N}',p_*[s,1,1],None,'hand_'+N)
    fz={}; ox=lambda n:R3([v.co for v in bpy.data.objects[n].data.vertices]).mean(0) if n in bpy.data.objects else None; E=[ox('Eye_R'),ox('Eye_L')]; M=ox('Mouth_Upper'); M=ox('Mouth') if M is None else M; f=min(E[0][1],E[1][1])-.6; w=abs(E[0][0]-E[1][0])/2; z=(E[0][2]+E[1][2])/2; c=(E[0][0]+E[1][0])/2
    for n,p in(('Face_Eyes',(c,z)),('Face_Lid_R',(E[0][0],z+.1)),('Face_Lid_L',(E[1][0],z+.1)),('Face_LidLow_R',(E[0][0],z-.12)),('Face_LidLow_L',(E[1][0],z-.12)),('Face_Brow_R',(E[0][0],z+.32)),('Face_Brow_L',(E[1][0],z+.32)),('Face_Jaw',(M[0],M[2]-.3)),('Face_Lips',(M[0],M[2])),('Face_Mouth_R',(M[0]-w,M[2])),('Face_Mouth_L',(M[0]+w,M[2])),('Face_Cheek_R',(M[0]-w*1.5,M[2]+.08)),('Face_Cheek_L',(M[0]+w*1.5,M[2]+.08))): bone(n,(p[0],f,p[1]),(p[0],f+.08,p[1]),'head',False)
    bpy.ops.object.mode_set(mode='OBJECT')
    for b in A.pose.bones: b.rotation_mode='XYZ'
    for N in 'RL':
        for up,lo,tg,po in(('upper_','fore_','ik_','pole_arm_'),('thigh_','shin_','foot_','pole_leg_')):
            c=A.pose.bones[lo+N].constraints.new('IK'); c.name='IK'; c.target=A; c.subtarget=tg+N; c.pole_target=A; c.pole_subtarget=po+N; c.chain_count=2; c.use_stretch=False; best=None
            for g in np.linspace(-math.pi,math.pi,73):
                c.pole_angle=g; bpy.context.view_layer.update(); m=A.pose.bones[up+N].matrix.to_3x3().col[0]@A.data.bones[up+N].matrix_local.to_3x3().col[0]
                if best is None or m>best[0]: best=(m,g)
            c.pole_angle=best[1]; print('POLE',up+N,round(best[0],3))
    tw=L['tw'][L['arm']]*U; z0=(G-L['arm'])*U; f_=tw/.62; zh=(G-L['hem'])*U; zc=(G-L['col'])*U; big=k in('stone','iron')
    def torso(v):
        x,z=v[:,0],v[:,2]; ax=np.abs(x); q=(ax-.5*f_)+(z-(z0-.02))*.5; arm=st(ax,.42*f_,.70*f_)*st(q,.02,.15); arm=arm if not big else st(ax,.60*f_,.86*f_)*st(q,.10,.26); r=1-arm; c=st(z,zh+.30,zh+.95); h=1-st(z,zh-.10,zh+.28); return {'upper_R':arm*(x<0),'upper_L':arm*(x>=0),'chest':r*c,'hips':r*(1-c)*h,'spine':r*(1-c)*(1-h)}
    sb=(G-L['sb'])*U
    def shorts(v): x,z=v[:,0],v[:,2]; l=1-np.clip((z-sb)/(zh-sb),0,1)**1.15; t=l*np.clip(1-np.exp(-np.abs(x)/.10)*.5,0,1); s=st(x,-.12,.12); return {'hips':1-t,'thigh_R':t*(1-s),'thigh_L':t*s}
    def bend(v,N,a,b,j,r=.14): m=np.array([1 if N=='R' else -1,1,1]); A0,B0,C0=J[a]*m,J[b]*m,J[j]*m; n=(B0-A0)/np.linalg.norm(B0-A0)+(C0-B0)/np.linalg.norm(C0-B0); n/=np.linalg.norm(n); return st((v-B0)@n,-r,r)
    def arm(v,N):
        W=torso(v); u='upper_'+N; o='upper_'+('L' if N=='R' else 'R'); below=1-st(v[:,2],z0-.22,z0+.02); full=np.maximum(W[u],np.maximum(below*st(np.abs(v[:,0]),tw*.75,tw*1.0),st(np.abs(v[:,0]),tw*1.0,tw*1.25))); rest=1-full; t=sum(W[b] for b in('chest','spine','hips'))+1e-9; e=bend(v,N,'sh','el','wr',.14 if not big else .22); h=1-st(v[:,2],J['wr'][2]-.08,J['wr'][2]+.08); return {u:full*(1-e)*(1-h),'fore_'+N:full*e*(1-h),'hand_'+N:full*h,'chest':rest*W['chest']/t,'spine':rest*W['spine']/t,'hips':rest*W['hips']/t}
    def leg(v,N): e=bend(v,N,'hip','kn','an',.16); a=1-st(v[:,2],J['an'][2]-.12,J['an'][2]+.14); return {'thigh_'+N:(1-e),'shin_'+N:e*(1-a*.75),'foot_'+N:e*a*.75}
    def head(v): x,y,z=v[:,0],v[:,1],v[:,2]; core=(1-st(np.hypot(x-J['neck'][0],(y-J['neck'][1])*.9),.30,.42)); low=1-st(z,zc+.04,zc+.22); w=core*low; c=w*(1-st(z,zc-.12,zc+.06)); return {'head':1-w,'neck':w-c,'chest':c}
    for o in ob:
        me=o.data; v=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); n=o.name; N=n[-1]; q=n.split('_')[0]
        if q in('Finger','Thumb') and n in ad.bones: W={n:np.ones(len(v))}
        elif q in('Arm','Sleeve','Cuff','Palm','Finger','Thumb'): W=arm(v,N)
        elif q=='Leg': W=leg(v,N)
        elif q in('Shirt','Number','Collar'): W=torso(v)
        elif q in('Shorts','Stripe'): W=shorts(v)
        elif q=='Boot': W={'foot_'+N:np.ones(len(v))}
        elif q=='Scarf': t=st(v[:,2],zc-.45,zc-.05); W={'neck':.5*t,'chest':1-.5*t}
        elif q in('Head','Neck') or n in('Crystals','Flames','Cloud','Waves','Hair','Turban','Smoke','Leaves','Crown','Helmet'): W=head(v)
        else: W={'head':np.ones(len(v))}
        o.vertex_groups.clear(); tot=sum(W.values())
        for b,w in W.items():
            w=w/tot
            if w.max()<.01: continue
            g=o.vertex_groups.new(name=b); w=np.round(w*50)/50; order=np.argsort(w,kind='stable'); u,i=np.unique(w[order],return_index=True)
            for a,idx in zip(u,np.split(order,i[1:])):
                if a>0: g.add(idx.tolist(),float(a),'REPLACE')
        B=sorted(W,key=lambda b:-W[b].sum())[:3]; o['view_bones']=','.join(B); t=sum(W[b] for b in B)+1e-9
        for j in range(3): me.attributes[f'bw{j}'].data.foreach_set('value',((W[B[j]]/t) if j<len(B) else np.zeros(len(v))).astype('f4'))
        m=o.modifiers.new('Skeleton','ARMATURE'); m.object=A; m.use_deform_preserve_volume=True; o.parent=A
    # controls -> shape keys
    for n,obs in SHAPES.items():
        mid='Mid' in n; b,a,s=FACE[n.replace('Mid','')]
        for on in obs:
            K=bpy.data.objects[on].data.shape_keys.key_blocks[n]; dr=K.driver_add('value').driver; dr.type='SCRIPTED'; va=dr.variables.new(); va.name='v'; va.type='TRANSFORMS'; t=va.targets[0]; t.id=A; t.bone_target=b; t.transform_type='LOC_'+'XYZ'[a]; t.transform_space='LOCAL_SPACE'
            e=f'v*{s/.3:.4f}'; dr.expression=f'4*min(max({e},0),1)*(1-min(max({e},0),1))' if mid else (f'min(max({e},-1),1)' if n in BOTH else f'min(max({e},0),1)')
    if 'Open_L' in SHAPES: A['Open_L']=1
    A['joints']=json.dumps({a:list(map(float,b)) for a,b in J.items()}); bpy.context.view_layer.update(); return A
def face(A,f,**k):
    L={}
    for b in A.pose.bones:
        if b.name.startswith('Face_'): L[b.name]=[0.,0.,0.]
    for n,v in k.items():
        if n=='Open_L' and 'Open_L' not in A: continue
        for m in([n] if n in FACE else [n+'_R',n+'_L']): b,a,s=FACE[m]; L[b][a]+=.3*s*v
    for b,l in L.items(): q=A.pose.bones[b]; m=q.bone.matrix_local.to_3x3().inverted(); q.location=Vector(l); q.keyframe_insert('location',frame=f)
