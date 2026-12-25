"""copy of an original hero -> <hero>_game.blend + <hero>_game.glb. assemble.py <copy.blend> <work dir/> <hero> <models dir> <out dir>"""
import bpy,sys,pickle,json,math,struct,io,numpy as np; from mathutils import Matrix,Vector,Euler; from PIL import Image; from scipy.spatial import cKDTree; from scipy.spatial.transform import Rotation as Ro, Slerp
import os; COPY,S,K,MD,OUT=sys.argv[1:6]; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),MD]; import moves as MV, stone_moves as SM, hero as HE, hemline; TT=K.title(); KEEP=K in HE.KEEPER; from match_bake import unit
bpy.ops.wm.open_mainfile(filepath=COPY); sc=bpy.context.scene; A=next(o for o in sc.objects if o.type=='ARMATURE'); D_=pickle.load(open(S+'orig.pkl','rb')); P,J=D_['P'],D_['J']; R=HE.regions(P,K); BK=pickle.load(open(S+'baked.pkl','rb')); low=BK['low']; REL=hemline.make(P,J)
for o in [o for o in bpy.data.objects if o.type=='MESH']: bpy.data.objects.remove(o)
for q in(bpy.data.meshes,bpy.data.shape_keys if hasattr(bpy.data,'shape_keys') else [],bpy.data.materials,bpy.data.images):
    for x in list(q):
        try: q.remove(x)
        except Exception: pass
# skeleton: the hero's own; the face controls leave the light copy, two helper bones carry the open hands
bpy.context.view_layer.objects.active=A; bpy.ops.object.mode_set(mode='EDIT'); eb=A.data.edit_bones
for b in [b for b in eb if b.name.split('_')[0] in('Face','Finger','Thumb')]: eb.remove(b)
for s in'RL':
    if KEEP: h=eb['hand_'+s]; b=eb.new('open_'+s); b.head=h.head.copy(); b.tail=h.tail.copy(); b.roll=h.roll; b.parent=eb['fore_'+s]; b.use_deform=True
    h=eb['upper_'+s]; b=eb.new('shoulder_'+s); b.head=h.head.copy(); b.tail=h.tail.copy(); b.roll=h.roll; b.parent=eb['chest']; b.use_deform=True
bpy.ops.object.mode_set(mode='OBJECT'); A.data.bones['root'].use_deform=True; A.name=A.data.name=TT+'_Skeleton'; [A.pose.bones['open_'+s].__setattr__('rotation_mode','XYZ') for s in'RL' if KEEP]

for s in'RL': q=A.pose.bones['shoulder_'+s]; q.rotation_mode='QUATERNION'; c=q.constraints.new('COPY_ROTATION'); c.target=A; c.subtarget='upper_'+s; c.target_space='LOCAL'; c.owner_space='LOCAL'; c.influence=.42      # the top of the shoulder follows 42% of the arm
CW_=.13; DEF=[b.name for b in A.data.bones if b.use_deform]; bi={b:i for i,b in enumerate(DEF)}
def weights(k,v):
    W=np.zeros((len(v),len(DEF)))
    if k[:4]=='open': W[:,bi['open_'+k[-1]]]=1; return W
    if k=='number': k='shirt'
    names=[n for n in R[k] if n.split('_')[0] not in('Tongue',)]; HV=np.vstack([P[n]['v'] for n in names]); HW=np.zeros((len(HV),len(DEF))); o=0
    for n in names:
        q=P[n]; m=len(q['v']); 
        for j,b in enumerate(q['bones']): HW[o:o+m,bi['hand_'+b[-1] if b.split('_')[0] in('Finger','Thumb') else b]]+=q['W'][:,j]
        o+=m
    if k[:3]=='arm':
        # the stone arm and the sleeve edge turn as one piece; only the cloth above the edge gives way towards the shoulder stones and the shirt
        s=k[-1]; ax,z,rel=np.abs(HV[:,0]),HV[:,2],REL(HV); g=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); body=HW[:,bi['chest']]+HW[:,bi['spine']]; HW[:,bi['upper_'+s]]+=body; HW[:,bi['chest']]=HW[:,bi['spine']]=0
        up=HW[:,bi['upper_'+s]].copy(); c=body*g(rel,CW_+.03,min(max(REL.edge*.95,.36),.60)); t=(1-c)*g(z,J['sh'][2]-.12,J['sh'][2]+.28); HW[:,bi['upper_'+s]]=up*(1-c-t); HW[:,bi['chest']]=up*c; HW[:,bi['shoulder_'+s]]=up*t
    d,i=cKDTree(HV).query(v,k=12,workers=-1); w=1/(d+.004); w/=w.sum(1)[:,None]; W=(HW[i]*w[...,None]).sum(1); t=np.argsort(-W,1)[:,4:]; np.put_along_axis(W,t,0,1); W[W<.012]=0; return W/W.sum(1)[:,None]
def image(name,path,data=False): I=bpy.data.images.load(path); I.name=name; I.colorspace_settings.name='Non-Color' if data else 'sRGB'; I.pack(); return I
IC=image(K+'_colour',S+K+'_colour.png'); IN=image(K+'_normal',S+K+'_normal.png',True); IT=image(K+'_team_mask',S+K+'_team_mask.png',True); IT.use_fake_user=True
def material(n):
    m=bpy.data.materials.new(n); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; B=next(x for x in N if x.type=='BSDF_PRINCIPLED'); B.inputs['Roughness'].default_value=.62; B.inputs['Specular IOR Level'].default_value=.22; return m,N,L,B
M,N,L,B=material(TT); t=N.new('ShaderNodeTexImage'); t.image=IC; L.new(t.outputs[0],B.inputs['Base Color']); L.new(t.outputs[0],B.inputs['Emission Color']); B.inputs['Emission Strength'].default_value=.40; q=N.new('ShaderNodeTexImage'); q.image=IN; nm=N.new('ShaderNodeNormalMap'); nm.uv_map='UV'; L.new(q.outputs[0],nm.inputs['Color']); L.new(nm.outputs[0],B.inputs['Normal']); q=N.new('ShaderNodeTexImage'); q.image=IT; q.label='Team mask: white = team colour'
# number: front and back patch lying on the shirt
import trimesh
sh=trimesh.Trimesh(low['shirt']['v'],low['shirt']['t'],process=False); nv,nu,nt=[],[],[]; C,RW=4,6; al=None
for i,(b,a) in BK['num'].items():
    z=-1 if i==0 else 1; x0,x1,y0,y1=[e/3 for e in b]; gx,gy=np.meshgrid(np.linspace(x0,x1,C+1)-220,812-np.linspace(y1,y0,RW+1)); m=gx.size; o=np.c_[gx.ravel()*.01*(1 if i==0 else -1),np.full(m,3.*z),gy.ravel()*.01]; loc,r,_=sh.ray.intersects_location(o,np.tile([0,-z,0.],(m,1)),multiple_hits=False); assert len(r)==m; w=np.zeros((m,3)); w[r]=loc
    # sits 1 cm above the highest point of the shirt around it, so cloth never cuts through
    hi=np.stack([sh.ray.intersects_location(o+[dx,0,dz],np.tile([0,-z,0.],(m,1)),multiple_hits=False)[0][:,1]*z for dx in(-.03,0,.03) for dz in(-.05,0,.05)]).max(0); w[:,1]=z*(np.maximum(hi,w[:,1]*z)+.010); s0=len(nv)*m; nv.append(w); u=(np.arange(m)%(C+1))/C; v=(np.arange(m)//(C+1))/RW; nu.append(np.c_[(u+(0 if i==0 else 1))/len(BK['num']),v])
    for rr in range(RW):
        for c in range(C): a0=s0+rr*(C+1)+c; q=[[a0,a0+1,a0+C+2],[a0,a0+C+2,a0+C+1]]; nt+=q
    im=np.zeros((512,256),'u1'); im=np.asarray(Image.fromarray((a*255).astype('u1')).resize((256,512),Image.LANCZOS)).astype(float)/255; im=np.clip((im-.5)*2.4+.5,0,1); im[[0,-1]]=0; im[:,[0,-1]]=0; al=im if al is None else np.c_[al,im]
rgba=np.dstack([np.full(al.shape,212),np.full(al.shape,216),np.full(al.shape,230),al*255]).astype('u1'); Image.fromarray(rgba,'RGBA').save(S+K+'_number.png'); INo=image(K+'_number',S+K+'_number.png'); MN,N,L,B=material('Number'); t=N.new('ShaderNodeTexImage'); t.image=INo; L.new(t.outputs[0],B.inputs['Base Color']); L.new(t.outputs[1],B.inputs['Alpha']); L.new(t.outputs[0],B.inputs['Emission Color']); B.inputs['Emission Strength'].default_value=.40; B.inputs['Roughness'].default_value=.8; MN.surface_render_method='BLENDED'
col=next(c for c in bpy.data.collections if c.name==TT)
def add(name,parts,mat):
    V,T,NN,U,W,o=[],[],[],[],[],0
    for k,p in parts: V.append(p['v']); T.append(p['t']+o); NN.append(p['n']); U.append(p['uv']); W.append(weights(k,p['v'])); o+=len(p['v'])
    V,T,NN,U,W=map(np.vstack,(V,T,NN,U,W)); me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],T.tolist()); uv=me.uv_layers.new(name='UV'); q=U[T.ravel()].copy(); q[:,1]=1-q[:,1]; uv.data.foreach_set('uv',q.astype('f4').ravel()); me.shade_smooth(); me.normals_split_custom_set_from_vertices(NN.astype('f4')); me.materials.append(mat); ob=bpy.data.objects.new(name,me); col.objects.link(ob)
    for b,j in bi.items():
        if W[:,j].max()>0:
            g=ob.vertex_groups.new(name=b)
            for i in np.flatnonzero(W[:,j]>0): g.add([int(i)],float(W[i,j]),'REPLACE')
    m=ob.modifiers.new('Skeleton','ARMATURE'); m.object=A; ob.parent=A; me.validate(); print(name,'triangles',len(me.polygons),'points',len(V)); return ob
from match_bake import smooth_normals
nv,nu,nt=np.vstack(nv),np.vstack(nu),np.array(nt); f=np.cross(nv[nt[:,1]]-nv[nt[:,0]],nv[nt[:,2]]-nv[nt[:,0]]); bad=f[:,1]*nv[nt[:,0],1]<0; nt[bad]=nt[bad][:,::-1]; nu[:,1]=1-nu[:,1]
O1=add(TT+'_Body',[(k,p) for k,p in low.items() if k[:4]!='open'],M); O2=add(TT+'_Hands_Open',[(k,p) for k,p in low.items() if k[:4]=='open'],M) if KEEP else None; O3=add('Number',[('number',dict(v=nv,t=nt,n=smooth_normals(nv,nt),uv=nu))],MN)
# ---------- moves
rest={b.name:np.array(b.head_local) for b in A.data.bones}; boot={s:low['boot'+s]['v']-rest['foot_'+s] for s in'RL'}; e2=lambda r:Ro.from_euler('xyz',np.radians(r)).as_matrix(); sc.render.fps=30
def fk(p):
    H=np.eye(4); H[:3,:3]=e2(p['hr']); H[:3,3]=rest['hips']+p['h']; X={'hips':H}
    for c,par,r in(('spine','hips','sp'),('chest','spine','ch')): m=np.eye(4); m[:3,:3]=e2(p[r]); m[:3,3]=rest[c]-rest[par]; X[c]=X[par]@m
    return X
def put(b,loc,rot,f,scale=None):
    q=A.pose.bones[b]
    if loc is not None: q.location=Vector(loc)-Vector(rest[b] if b!='root' else (0,0,0)); q.keyframe_insert('location',frame=f)
    if rot is not None: q.rotation_euler=[math.radians(x) for x in rot] if not isinstance(rot,Euler) else rot; q.keyframe_insert('rotation_euler',frame=f)
    if scale is not None: q.scale=[scale]*3; q.keyframe_insert('scale',frame=f)
def fcurves(a): return a.fcurves if hasattr(a,'fcurves') else [c for l in a.layers for s in l.strips for bag in s.channelbags for c in bag.fcurves]
A.animation_data_clear(); A.animation_data_create(); rep={}; clips={}
for name,PS in MV.all_moves(K,J).items():
    act=bpy.data.actions.new(name); act.use_fake_user=True; A.animation_data.action=act; prev={}
    for f,p in enumerate(PS):
        X=fk(p); put('hips',X['hips'][:3,3],p['hr'],f); put('spine',None,p['sp'],f); put('chest',None,p['ch'],f); put('head',None,p['hd'],f); put('root',(0,0,0),None,f); fw=float(p['fw'][0]); o=float(p['o'][0])
        BH=X['hips']
        for s in'RL':
            C=X['chest']; T=lambda v:(C[:3,:3]@(np.array(v)-rest['chest'])+C[:3,3]); put('ik_'+s,T(p[s]),None,f); put('pole_arm_'+s,T(p[s+'p']),None,f); put('hand_'+s,None,p[s+'r'],f,max(.001,1-o)); KEEP and put('open_'+s,None,p[s+'r'],f,max(.001,o))
            x,y,l,pi,yw=p['f'+s]; Rw=Ro.from_euler('xz',[pi,yw],degrees=True); 
            if name!='Run' and fw==0: v0,v1=(np.array(PS[max(0,min(len(PS)-1,f+d))]['f'+s]) for d in(-1,1)); sp_=(np.hypot(*(v1-v0)[:2])+abs(v1-v0)[4]*.012)/2; q_=lambda a,b:(lambda t:t*t*(3-2*t))(min(1,max(0,(sp_-a)/(b-a)))); l=max(l,.03*q_(.0004,.003)+.09*q_(.008,.05))      # a foot that travels is off the ground
            z=l-(boot[s]@Rw.as_matrix().T)[:,2].min(); pv=np.array([0,-.62 if pi>0 else .40,-.70]); sh_=Ro.from_euler('z',yw,degrees=True).as_matrix()@pv-Rw.as_matrix()@pv; Pw=np.array([x+sh_[0],y+sh_[1],z])      # rolls over the ball or the heel
            kn=np.array(p['k'+s])
            if fw>0: Rb=Ro.from_matrix(BH[:3,:3])*Ro.from_euler('xz',[22,yw],degrees=True); Pb=BH[:3,:3]@(np.array([(-.60 if s=='R' else .60)*abs(J['an'][0])/.72,.10,.88])-rest['hips'])+BH[:3,3]; Rw=Slerp([0,1],Ro.concatenate([Rw,Rb]))([fw])[0]; Pw=Pw*(1-fw)+Pb*fw; kb=BH[:3,:3]@(kn-rest['hips'])+BH[:3,3]; kn=kn*(1-fw)+kb*fw
            E=Matrix(Rw.as_matrix().tolist()).to_euler('XYZ',prev[s]) if s in prev else Matrix(Rw.as_matrix().tolist()).to_euler('XYZ'); prev[s]=E; put('foot_'+s,Pw,E,f); put('pole_leg_'+s,kn,None,f)
    act.frame_range=(0,len(PS)-1) if False else act.frame_range
    for c in fcurves(act):
        for k in c.keyframe_points: k.interpolation='LINEAR'
    if hasattr(act,'use_frame_range'): act.use_frame_range=True; act.frame_start=0; act.frame_end=len(PS)-1; act.use_cyclic=name in('Stand','Run')
    clips[name]=(act,len(PS))
def points(f): sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); V=[]
def verts(ob): dg=bpy.context.evaluated_depsgraph_get(); e=ob.evaluated_get(dg); m=e.to_mesh(); v=np.empty(len(m.vertices)*3,'f4'); m.vertices.foreach_get('co',v); e.to_mesh_clear(); return v.reshape(-1,3).astype(float)
nb=len(low['bootR']['v']); off=np.cumsum([0]+[len(p['v']) for k,p in low.items() if k[:4]!='open']); ks=[k for k in low if k[:4]!='open']; sl={k:slice(off[i],off[i+1]) for i,k in enumerate(ks)}
for name,(act,n) in clips.items(): # nothing below the grass: a dive lies exactly on it
    A.animation_data.action=act; Z=[]; bm=[]; IKe=[]
    for f in range(n):
        sc.frame_set(f); v=verts(O1); Z.append(min(v[:,2].min(),verts(O2)[:,2].min() if KEEP else 9.)); bm.append([v[sl['boot'+s]] for s in'RL']); IKe.append(max(float((A.pose.bones['fore_'+s].tail-A.pose.bones['ik_'+s].head).length) for s in'RL')+0*1); 
        for s in'RL': IKe[-1]=max(IKe[-1],float((A.pose.bones['shin_'+s].tail-A.pose.bones['foot_'+s].head).length))
    Z=np.array(Z); lift=np.zeros(n)
    if name[:4]=='Dive' or name[:5]=='GetUp' or Z.min()<-.004:
        from scipy import ndimage as nd
        lift=np.maximum(0,-Z)
        if name[:4]=='Dive': lift=np.where(np.arange(n)>=26,-Z,lift)     # after landing he rests on the ground
        if name[:5]=='GetUp': lift=-Z                  # some part of him always rests on the ground
        lift=np.where(np.arange(n)<3,lift,nd.gaussian_filter1d(lift,1.)); lift=np.maximum(lift,-Z)
        for f in range(n): q=A.pose.bones['root']; q.location=(0,0,lift[f]); q.keyframe_insert('location',frame=f)
        for c in fcurves(act):
            for k in c.keyframe_points: k.interpolation='LINEAR'
    # sliding: how far the sole points that touch the ground move from one picture to the next (Run: against the moving ground)
    rs,rd=MV.run_speed(K); sp=2*rs*(J['hip'][2]-J['an'][2])/1.73/(rd*(n-1)) if name=='Run' else 0; slide=0
    if name[:4]!='Dive':
        for f in range(1 if name[:5]!='GetUp' else SM.GETUP_PLANTED+1,n):
            for a,b in zip(bm[f-1],bm[f]): t=(a[:,2]+lift[f-1]<.02)&(b[:,2]+lift[f]<.02); slide=max(slide,float(np.linalg.norm((b-a)[t][:,:2]-[0,sp],axis=1).max()) if t.any() else 0)
    rep[name]=dict(frames=n,seconds=round((n-1)/30,2),lowest=round(float((Z+lift).min()),4),raised=round(float(lift.max()),3),slide_per_frame=round(slide,4),limb_gap=round(max(IKe),3))
    if name[:5]=='GetUp': rep[name]['ends_beside_start']=SM.GETUP_X*(1 if name[-1]=='L' else -1)
    if name=='Run': rep[name]['ground_speed_units_per_s']=round(sp*30,2)
A.animation_data.action=clips['Stand'][0]; sc.frame_start,sc.frame_end=0,clips['Stand'][1]-1; sc.frame_set(0)
print(json.dumps(rep)); json.dump(rep,open(S+'moves.json','w'))
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in(A,O1,O2,O3) if o]
for _ in range(3): bpy.data.orphans_purge(do_local_ids=True,do_recursive=True) if hasattr(bpy.data,'orphans_purge') else None
bpy.ops.wm.save_as_mainfile(filepath=OUT+f'/{K}_game.blend',compress=True)
bpy.ops.export_scene.gltf(filepath=OUT+f'/{K}_game.glb',export_format='GLB',use_selection=True,export_image_format='AUTO',export_tangents=True,export_def_bones=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_yup=True,export_skins=True,export_morph=False,export_extras=False,export_influence_nb=4,export_anim_slide_to_zero=True)
# the team mask travels inside the file as one more picture
b=open(OUT+f'/{K}_game.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); d=bytearray(b[28+n:]); 
while len(d)%4: d.append(0)
pn=open(S+K+'_team_mask.png','rb').read(); j['bufferViews'].append(dict(buffer=0,byteOffset=len(d),byteLength=len(pn))); d+=pn
while len(d)%4: d.append(0)
j['buffers'][0]['byteLength']=len(d); j['images'].append(dict(name=K+'_team_mask',mimeType='image/png',bufferView=len(j['bufferViews'])-1)); j['textures'].append(dict(source=len(j['images'])-1,sampler=0)); [a.__setitem__('extras',dict(moveHeroAtEnd=[rep[a['name']]['ends_beside_start'],0,0])) for a in j['animations'] if a['name'][:5]=='GetUp']; m=next(m for m in j['materials'] if m['name']==TT); m['extras']=dict(teamMaskTexture=dict(index=len(j['textures'])-1),teamMask='white = area that takes the team colour'); [n.__setitem__('scale',[.001]*3) for n in j['nodes'] if n.get('name','')[:5]=='open_']; q=json.dumps(j,separators=(',',':')).encode(); q+=b' '*(-len(q)%4); open(OUT+f'/{K}_game.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(q)+len(d))+struct.pack('<II',len(q),0x4E4F534A)+q+struct.pack('<II',len(d),0x004E4942)+d)
print('joints',[j['nodes'][i]['name'] for i in j['skins'][0]['joints']]); print('clips',[a['name'] for a in j['animations']],'materials',[m['name'] for m in j['materials']],'images',[i['name'] for i in j['images']])
