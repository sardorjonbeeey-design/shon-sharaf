"""Hero -> raw parts for the web page: export_web.py <rig.blend> <out dir> <id>. Meshes, skin weights, drawings (cropped atlases) and face shapes."""
import bpy,sys,json,os,numpy as np; from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
src,out,k=sys.argv[1:4]; os.makedirs(out,exist_ok=True); bpy.ops.wm.open_mainfile(filepath=src); A=next(o for o in bpy.data.objects if o.type=='ARMATURE'); W,H,CX,GR=440,860,220,812
MAP={'hips':{'hips':1},'spine':{'hips':.5,'chest':.5},'chest':{'chest':1},'neck':{'chest':.5,'head':.5},'head':{'head':1}}
for N in 'RL':
    MAP.update({'upper_'+N:{'arm'+N:1},'fore_'+N:{'fore'+N:1},'hand_'+N:{'fist'+N:1},'thigh_'+N:{'leg'+N:1},'shin_'+N:{'shin'+N:1},'foot_'+N:{'boot'+N:1},'Thumb_'+N:{'thumb'+N:1}}); MAP.update({f'Finger_{i}_{N}':{f'fin{i}{N}':1} for i in(1,2,3,4)})
par=dict(hips=None,chest='hips',head='chest'); src_b=dict(hips='hips',chest='chest',head='neck')
for N in 'RL':
    par.update({'arm'+N:'chest','fore'+N:'arm'+N,'fist'+N:'fore'+N,'leg'+N:'hips','shin'+N:'leg'+N,'boot'+N:'shin'+N,'thumb'+N:'fist'+N}); src_b.update({'arm'+N:'upper_'+N,'fore'+N:'fore_'+N,'fist'+N:'hand_'+N,'leg'+N:'thigh_'+N,'shin'+N:'shin_'+N,'boot'+N:'foot_'+N,'thumb'+N:'Thumb_'+N})
    for i in(1,2,3,4): par[f'fin{i}{N}']='fist'+N; src_b[f'fin{i}{N}']=f'Finger_{i}_{N}'
B={}
for b,p in par.items(): h=A.data.bones[src_b[b]].head_local; B[b]=dict(parent=p,pos=[round(h.x,4),round(h.z,4),round(-h.y,4)])
names=list(B); MO=['Blink','BlinkMid','Jaw_Open','Lips_Close','Brow_Up','Brow_Angry','Smile','Squint']
if 'Open_L' in A: MO+=['Open','OpenMid']
buf=[]; off=0; parts=[]
def put(a):
    global off; b=a.tobytes(); b+=b'\0'*(-len(b)%4); buf.append(b); o=off; off+=len(b); return o
sw=lambda v:np.stack([v[:,0],v[:,2],-v[:,1]],1)
for o in sorted((o for o in bpy.data.objects if o.type=='MESH' and len(o.data.polygons)),key=lambda o:o.name):
    me=o.data; n=len(me.vertices); g3=lambda a:(lambda z:(me.attributes[a].data.foreach_get('vector',z),z.reshape(-1,3))[1])(np.empty(n*3,'f4')); v=np.empty(n*3,'f4'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)
    me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,'i4'); me.loop_triangles.foreach_get('vertices',t); cn=np.empty(len(me.loops)*3,'f4'); me.corner_normals.foreach_get('vector',cn); lv=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',lv); N=np.zeros((n,3)); np.add.at(N,lv,cn.reshape(-1,3)); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
    ff=np.zeros(n,'f4'); me.attributes['ff'].data.foreach_get('value',ff); w=np.zeros((n,len(names)),'f4'); gn=[g.name for g in o.vertex_groups]
    for i,vv in enumerate(me.vertices):
        for g in vv.groups:
            for b,q in MAP[gn[g.group]].items(): w[i,names.index(b)]+=g.weight*q
    if o.name.startswith('Shorts'): # soft crotch and hem: average the weights over the neighbours
        ed=np.empty(len(me.edges)*2,'i4'); me.edges.foreach_get('vertices',ed); ed=ed.reshape(-1,2); dg=np.bincount(ed.ravel(),minlength=n)[:,None]+1.
        from scipy.sparse import coo_matrix,identity
        Q=coo_matrix((np.ones(len(ed)*2),(np.r_[ed[:,0],ed[:,1]],np.r_[ed[:,1],ed[:,0]])),(n,n)).tocsr()+identity(n)
        for _ in range(260): w=(Q@w)/dg
        w=w.astype('f4')
    ix=np.argsort(-w,1)[:,:4]; ww=np.take_along_axis(w,ix,1); ww/=ww.sum(1,keepdims=True)+1e-9
    m=me.materials[0]; e=dict(name=o.name,n=n,t=len(t)//3,mat=m.name,pos=put(sw(v).astype('f4')),rest=put(sw(g3('rest')).astype('f4')),nor=put(sw(N).astype('f4')),wn=put(sw(g3('wn')).astype('f4')),ff=put(ff),ji=put(ix.astype('u4')),jw=put(ww.astype('f4')),idx=put(t.astype('u4')),morph={})
    if 'UV' in me.attributes:
        a=me.attributes['UV']; z=np.empty(len(a.data)*2,'f4'); a.data.foreach_get('vector',z); z=z.reshape(-1,2)
        if a.domain=='CORNER': uv=np.zeros((n,2),'f4'); uv[lv]=z
        else: uv=z
        e['uv']=put(uv.astype('f4'))
    if me.shape_keys:
        K=me.shape_keys.key_blocks; base=np.empty(n*3,'f4'); K[0].data.foreach_get('co',base); D={}
        for q in K[1:]:
            z=np.empty(n*3,'f4'); q.data.foreach_get('co',z); nm=q.name[:-2] if q.name[-2:] in('_R','_L') else q.name
            if nm in MO: D[nm]=D.get(nm,0)+(z-base)
        for nm,z in D.items():
            z=z.reshape(-1,3)
            if np.abs(z).max()>.004: e['morph'][nm]=put(sw(z).astype('f4'))
    if not m.name.startswith('Painted'):
        im=next((q.image for q in m.node_tree.nodes if q.type=='TEX_IMAGE'),None); bs=next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED').inputs
        if im: e['img']=im.name
        else: e['col']=[round(x,4) for x in bs['Base Color'].default_value[:3]]
    parts.append(e)
open(out+'/raw.bin','wb').write(b''.join(buf)); tex={}
def image(I): w_,h_=I.size; a=np.empty(w_*h_*4,'f4'); I.pixels.foreach_get(a); return (a.reshape(h_,w_,4)[::-1,:,:3]*255+.5).clip(0,255).astype('u1')
R={}
for e in parts:
    if e['mat'].startswith('Painted'):
        g=e['mat'][8:]; p=np.frombuffer(buf_:=b''.join(buf) if not R else buf_,'f4',e['n']*3,e['rest']).reshape(-1,3); R.setdefault(g,[]).append(np.r_[p.min(0),p.max(0)])
    elif e.get('img') and e['img'] not in tex: a=image(bpy.data.images[e['img']]); Image.fromarray(a).save(f"{out}/{e['img']}.webp",quality=93); tex[e['img']]=dict(file=e['img']+'.webp')
for g,r in R.items(): # four views in a 2x2 sheet: each is the same crop of the 440 x 860 drawing
    r=np.array(r); lo,hi=r[:,:3].min(0)*100,r[:,3:].max(0)*100; m=5; hw=int(min(CX,np.ceil(max(abs(lo[0]),abs(hi[0]),abs(lo[2]),abs(hi[2])))+m)); p0=int(max(0,np.floor(GR-hi[1])-m)); p1=int(min(H,np.ceil(GR-lo[1])+m)); a=image(bpy.data.images['Atlas_'+g]); s=a.shape[1]//(4*W)
    def sheet(a): q=[a[p0*s:p1*s,(i*W+CX-hw)*s:(i*W+CX+hw)*s] for i in range(4)]; return np.concatenate([np.concatenate(q[:2],1),np.concatenate(q[2:],1)],0)
    Image.fromarray(sheet(a)).save(f'{out}/{g}.webp',quality=90,method=5); tex['Painted_'+g]=dict(file=g+'.webp',hw=hw,p0=p0,p1=p1,size=sheet(a).shape[:2])
    if g=='head': Image.fromarray(image(bpy.data.images['Atlas_head_top'])).save(f'{out}/headtop.webp',quality=90,method=5); tex['Painted_head']['file3']='headtop.webp'
    b=dict(head='Atlas_head_side',shorts='Atlas_shorts_plain').get(g)
    if b: Image.fromarray(sheet(image(bpy.data.images[b]))).save(f'{out}/{g}2.webp',quality=88,method=5); tex['Painted_'+g]['file2']=g+'2.webp'
top=max(np.frombuffer(buf_,'f4',e['n']*3,e['pos']).reshape(-1,3)[:,1].max() for e in parts); B['_']=dict(top=round(float(top),3),end={},sole=0)
json.dump(dict(id=k,bones=B,names=names,parts=parts,tex=tex,morphs=MO),open(out+'/raw.json','w')); print('EXPORT',k,len(parts),sum(e['t'] for e in parts),{g:t.get('size') for g,t in tex.items() if 'size' in t})
