"""Skeleton for the Blender Ice: rig() binds every separate piece of ice_full.blend. Control bones point along +Y, so their
location / rotation keys are plain world axes (+X rotation = lean forward, hero faces -Y, his right hand is on -X)."""
import bpy,math,numpy as np
from mathutils import Vector
P=lambda x,p,y:np.array([(x-187.5)*.01,(y-476)*.01,(812-p)*.01])      # sheet pixels -> metres
st=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
J=dict(hips=P(187.5,540,470),spine=P(187.5,505,468),chest=P(187.5,460,472),neck=P(187.5,398,477),head=P(187.5,378,480),
 sh=P(137,427,480),el=P(91,482,488),wr=P(64,527,482),hip=P(149,566,474),kn=P(134,660,478),an=P(124,748,499),ball=P(108,800,440))
def rig():
    sc=bpy.context.scene; ob=[o for o in next(c for c in bpy.data.collections if c.name in('Ice','Fire')).objects]; FIRE=bpy.data.collections.get('Fire') is not None; nm='Fire_Skeleton' if FIRE else 'Ice_Skeleton'; ad=bpy.data.armatures.new(nm); A=bpy.data.objects.new(nm,ad); sc.collection.objects.link(A); bpy.context.view_layer.objects.active=A; bpy.ops.object.mode_set(mode='EDIT'); eb=ad.edit_bones
    def bone(n,h,t=None,par=None,deform=True):
        b=eb.new(n); b.head=Vector(h); b.tail=Vector(t) if t is not None else Vector(h)+Vector((0,.3,0)); b.use_deform=deform; b.parent=eb[par] if par else None
    bone('root',(0,0,0),deform=False); bone('hips',J['hips'],par='root'); bone('spine',J['spine'],par='hips'); bone('chest',J['chest'],par='spine'); bone('neck',J['neck'],par='chest'); bone('head',J['head'],par='neck')
    for s,N in((1,'R'),(-1,'L')):
        m=np.array([s,1,1]); q={k:J[k]*m for k in('sh','el','wr','hip','kn','an')}
        bone('upper_'+N,q['sh'],q['el'],'chest'); bone('fore_'+N,q['el'],q['wr'],'upper_'+N); bone('hand_'+N,q['wr'],None,'fore_'+N); bone('thigh_'+N,q['hip'],q['kn'],'hips'); bone('shin_'+N,q['kn'],q['an'],'thigh_'+N); bone('foot_'+N,q['an'],None,'root')
        bone('ik_'+N,q['wr'],None,'root',False); bone('pole_arm_'+N,q['el']+[-.25*s,1.6,-.3],None,'root',False); bone('pole_leg_'+N,q['kn']+[-.35*s,-2.,0],None,'root',False)
    ang={}
    for N in 'RL':
        for up,lo,po in(('upper_','fore_','pole_arm_'),('thigh_','shin_','pole_leg_')):
            a,b,p=eb[up+N],eb[lo+N],eb[po+N].head; n=(b.tail-a.head).cross(p-a.head); pr=n.cross(a.tail-a.head); g=a.x_axis.angle(pr); g=-g if a.x_axis.cross(pr).angle(a.tail-a.head)<1 else g; ang[up+N]=-g
    bpy.ops.object.mode_set(mode='OBJECT')
    for N in 'RL':
        for up,lo,tg,po in(('upper_','fore_','ik_','pole_arm_'),('thigh_','shin_','foot_','pole_leg_')):
            c=A.pose.bones[lo+N].constraints.new('IK'); c.target=A; c.subtarget=tg+N; c.pole_target=A; c.pole_subtarget=po+N; c.chain_count=2; c.pole_angle=ang[up+N]; c.use_stretch=False
    for b in A.pose.bones: b.rotation_mode='XYZ'
    # pick the pole angle that leaves the resting limb untwisted
    for N in 'RL':
        for up,lo in(('upper_','fore_'),('thigh_','shin_')):
            c=A.pose.bones[lo+N].constraints['IK']; best=None
            for g in np.linspace(-math.pi,math.pi,73):
                c.pole_angle=g; bpy.context.view_layer.update(); m=A.pose.bones[up+N].matrix.to_3x3().col[0]@A.data.bones[up+N].matrix_local.to_3x3().col[0]
                if best is None or m>best[0]: best=(m,g)
            c.pole_angle=best[1]; print('POLE',up+N,round(best[0],3))
    def torso(v): # shirt and everything lying on it
        x,z=v[:,0],v[:,2]; W={}; ax=np.abs(x); q=(ax-.5)+(z-3.3)*.5; arm=st(ax,.40,.66)*st(q,.02,.13); W['upper_R']=arm*(x<0); W['upper_L']=arm*(x>=0); r=1-arm; c=st(z,3.15,3.75); h=1-st(z,2.72,3.05); W['chest']=r*c; W['hips']=r*(1-c)*h; W['spine']=r*(1-c)*(1-h); return W
    def shorts(v): x,z=v[:,0],v[:,2]; l=1-(np.clip((z-1.78)/.98,0,1)**1.15 if FIRE else st(z,2.05,2.62)); t=l*np.clip(1-np.exp(-np.abs(x)/.10)*.5,0,1); s=st(x,-.12,.12); return {'hips':1-l,'thigh_R':l*(1-s),'thigh_L':l*s}
    def limb(a,b,j,k): # blend across the joint
        def f(v,N): s=1 if N=='R' else -1; m=np.array([s,1,1]); A0,B0,C0=J[a]*m,J[b]*m,J[j]*m; n=(B0-A0)/np.linalg.norm(B0-A0)+(C0-B0)/np.linalg.norm(C0-B0); n/=np.linalg.norm(n); w=st((v-B0)@n,-.13,.13); return {k[0]+N:1-w,k[1]+N:w}
        return f
    arm=limb('sh','el','wr',('upper_','fore_')); leg=limb('hip','kn','an',('thigh_','shin_'))
    for o in ob:
        me=o.data; v=np.empty(len(me.vertices)*3,'f4'); me.attributes['rest'].data.foreach_get('vector',v); v=v.reshape(-1,3); n=o.name; N=n[-1]; k=n.split('_')[0]
        if k=='Arm':
            W=arm(v,N)
            if FIRE: h=1-st(v[:,2],2.71,2.86); W={a:b*(1-h) for a,b in W.items()}; W['hand_'+N]=h # one solid with the fist: no gap at the wrist
        elif k=='Leg': W=leg(v,N)
        elif k in('Shirt','Number','Collar','Sleeve'): W=torso(v)
        elif k=='Cuff': W={'upper_'+N:np.ones(len(v))}
        elif k in('Shorts','Stripe'): W=shorts(v)
        else: b='hand_'+N if k in('Palm','Finger','Thumb') else 'foot_'+N if k=='Boot' else 'neck' if k=='Neck' else 'head'; W={b:np.ones(len(v))}
        o.vertex_groups.clear()
        for b,w in W.items():
            g=o.vertex_groups.new(name=b); w=np.round(w*40)/40
            for u in np.unique(w):
                if u>0: g.add(np.flatnonzero(w==u).tolist(),float(u),'REPLACE')
        if 'ax0' in o.keys(): # surfaces that carry the four drawings: remember which bones turn them
            B=sorted(W,key=lambda b:-W[b].sum())[:3]; o['view_bones']=','.join(B); t=sum(W[b] for b in B)
            for j in range(3): me.attributes[f'bw{j}'].data.foreach_set('value',((W[B[j]]/t) if j<len(B) else np.zeros(len(v))).astype('f4'))
        m=o.modifiers.new('Skeleton','ARMATURE'); m.object=A; m.use_deform_preserve_volume=True; o.modifiers.move(len(o.modifiers)-1,0); M=o.matrix_world.copy(); o.parent=A; o.matrix_world=M
    sh=bpy.data.objects.get('Shorts')
    for o in ob: # stripes and seams stay on top of the cloth when the thigh lifts
        if sh and (o.name.startswith('Stripe') or o.name.startswith('Shorts_Seam')): m=o.modifiers.new('OnCloth','SHRINKWRAP'); m.target=sh; m.wrap_method='NEAREST_SURFACEPOINT'; m.wrap_mode='OUTSIDE_SURFACE'; m.offset=.010; o.modifiers.move(len(o.modifiers)-1,1)
    return A
def follow(A):
    """call after every frame change: turns the four drawings together with the bones"""
    bpy.context.view_layer.update(); R={}
    for o in bpy.data.objects:
        if 'view_bones' not in o.keys(): continue
        for j,b in enumerate(o['view_bones'].split(',')):
            if b not in R: q=A.pose.bones[b]; R[b]=(A.matrix_world@q.matrix@q.bone.matrix_local.inverted()).to_3x3().normalized()
            o[f'ax{j}']=list(R[b]@Vector((1,0,0))); o[f'ay{j}']=list(R[b]@Vector((0,1,0)))
        o.update_tag()
    bpy.context.view_layer.update()
def key(A,f,pose,interp='BEZIER'):
    """pose: bone -> (location or None, rotation in degrees or None); 'ik_/foot_/pole_' locations are world positions"""
    for b,(l,r) in pose.items():
        q=A.pose.bones[b]
        if l is not None: q.location=Vector(l)-(q.bone.head_local if b!='root' else Vector((0,0,0))); q.keyframe_insert('location',frame=f)
        if r is not None: q.rotation_euler=[math.radians(t) for t in r]; q.keyframe_insert('rotation_euler',frame=f)
