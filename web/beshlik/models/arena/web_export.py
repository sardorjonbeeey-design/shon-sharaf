"""Light web copy of the stadium: low shapes, repeated things stored once, everything in one small binary. Used by arena.py when the view is 'web'."""
import kit,squeeze,bpy,json,gzip,numpy as np
INST=[]
_t,_b,_ball=kit.tubes,kit.box,kit.ball
def tubes(name,segs,r,m,k=8): return _t(name,segs,r,m,3 if r<.03 else 4 if r<.08 else 6)
def box(name,size,loc,m,rz=0.,bevel=0,rx=0.,ry=0.): return _b(name,size,loc,m,rz,0,rx,ry)
def ball(r,c,nu=8,nv=6,sz=1.):
    if .10<r<.14: nu,nv=6,5
    if r<.03: return np.zeros((0,3)),np.zeros((0,4),int)
    return _ball(r,c,3 if r<.06 else min(nu,8 if r<.5 else 9),3 if r<.06 else min(nv,5 if r<.5 else 6),sz)
def many(name,V,F,T,m,col=None,smooth=False):
    if name!='Seat_Legs': INST.append(dict(name=name,V=V,F=F,T=np.asarray(T,'f4').reshape(-1,5),mat=m.name,smooth=smooth))
def capsule(a,b,r0,r1,nu=8,cap=2):
    if r0<=.0501 and r1<=.0501 and r0!=.047: return np.zeros((0,3)),np.zeros((0,4),int) # shoes and neck: never seen from the pitch
    nu=6 if nu>=10 else 4; a,b=np.array(a,'f8'),np.array(b,'f8'); d=(b-a)/np.linalg.norm(b-a); u=np.cross(d,[1.,0,0] if abs(d[0])<.9 else [0,1.,0]); u/=np.linalg.norm(u); w=np.cross(d,u); A=np.arange(nu)*2*np.pi/nu; rows=[(a,r0),(b,r1),(b+d*r1*.8,.004)]
    if nu==6: rows=[(a-d*r0*.5,r0*.7)]+rows
    V=np.concatenate([c+r*(np.cos(A)[:,None]*u+np.sin(A)[:,None]*w) for c,r in rows]); return V,np.array([[i*nu+j,i*nu+(j+1)%nu,(i+1)*nu+(j+1)%nu,(i+1)*nu+j] for i in range(len(rows)-1) for j in range(nu)])
kit.tubes,kit.box,kit.ball,kit.many=tubes,box,ball,many
def seat():
    pr=[(-.23,.42),(.13,.43),(.20,.55),(.26,.82)]; us=(-1,0,1); V=[(u*.225,y-(.045*u*u if i>1 else 0),z+(.03*u*u if i<2 else 0)) for i,(y,z) in enumerate(pr) for u in us]; return np.array(V),np.array([[i*3+j,i*3+j+1,i*3+j+4,i*3+j+3] for i in range(3) for j in range(2)])
tri=lambda F:np.asarray(F).reshape(-1,3) if np.asarray(F).shape[1]==3 else np.concatenate([np.asarray(F)[:,[0,1,2]],np.asarray(F)[:,[0,2,3]]])
def save(out,S,heroes,scale):
    bpy.context.view_layer.update(); B=[]; H=dict(mats={},meshes=[],inst=[],heroes=[]); off=[0]
    def put(a): 
        a=np.ascontiguousarray(a); p=(-off[0])%4; B.append(b'\0'*p); off[0]+=p; o=off[0]; B.append(a.tobytes()); off[0]+=a.nbytes; return [o,a.size,a.dtype.str[1:]]
    def quant(V,write=1): V=np.asarray(V,'f8'); lo=V.min(0); s=max((V.max(0)-lo).max()/65535,1e-9); v=np.round((V-lo)/s).astype('u2'); return dict(**(dict(p=put(v)) if write else dict(v=v)),lo=lo.tolist(),s=float(s))
    def matd(M):
        if M.name in H['mats']: return
        i=next(q for q in M.node_tree.nodes if q.type=='BSDF_PRINCIPLED').inputs; H['mats'][M.name]=dict(c=[round(float(v),4) for v in i['Base Color'].default_value[:3]],r=round(i['Roughness'].default_value,3),m=round(i['Metallic'].default_value,3),e=round(i['Emission Strength'].default_value,3),a=round(i['Alpha'].default_value,3),win=any(q.type=='TEX_WHITE_NOISE' for q in M.node_tree.nodes))
    G={}
    for o in bpy.context.scene.objects:
        if o.type!='MESH' or not len(o.data.polygons): continue
        me=o.data; me.calc_loop_triangles(); M=me.materials[0]; matd(M); sm=bool(me.polygons[0].use_smooth); uv=me.uv_layers.active; k=(M.name,sm,uv is not None); v=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',v); W=np.array(o.matrix_world); v=v.reshape(-1,3)@W[:3,:3].T+W[:3,3]; f=np.empty(len(me.loop_triangles)*3,'i4'); g=G.setdefault(k,[[],[],[],0])
        if uv is not None: l=f.copy(); me.loop_triangles.foreach_get('loops',l); u=np.empty(len(me.loops)*2,'f4'); uv.data.foreach_get('uv',u); vi=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',vi); g[0].append(v[vi]); g[1].append(l+g[3]); g[2].append(u.reshape(-1,2)); g[3]+=len(vi)
        else: me.loop_triangles.foreach_get('vertices',f); g[0].append(v); g[1].append(f+g[3]); g[3]+=len(v)
    tr=0
    for (m,sm,uv),(V,F,U,n) in G.items():
        V=np.concatenate(V); F=np.concatenate(F); tr+=len(F)//3
        if uv: d=dict(m=m,sm=sm,i=put(F.astype('u4' if n>65535 else 'u2')),uv=put(np.concatenate(U).astype('f4')),**quant(V))
        else: q=quant(V,0); b,t=squeeze.plain(F.reshape(-1,3),q.pop('v')); d=dict(m=m,sm=sm,z=put(b),**q,**t)
        H['meshes'].append(d)
    ti=0
    for q in INST:
        F=tri(q['F']); M=bpy.data.materials[q['mat']]; matd(M); d=dict(name=q['name'],m=q['mat'],sm=q['smooth'],i=put(F.astype('u2')),T=put(q['T']),n=len(q['T']),**quant(q['V'])); ti+=len(F)*len(q['T'])
        if 'part' in q: d['part']=put(q['part'].astype('u1')); d['pal']=put((np.clip(q['pal'],0,1)**(1/2.2)*255).round().astype('u1'))
        H['inst'].append(d)
    PARTS=dict(Hair='Cap Hood Crystal Flame Wisp Leaf Puff Crystals Flames Cloud Smoke Leaves Waves Hair Turban Crown Helmet',Extra='Apple Bolt Magnet',Face='Head Eye Brow Mouth Neck',Arms='Arm Palm Finger Thumb In_Arm Scarf',Legs='Leg',Shirt='Shirt Collar In_Chest Cuff Number',Shorts='Shorts Stripe',Boots='Boot',Rock='Shoulder In_Elbow')
    def layers(z,parts): # triangles sorted by part: [layer, part name, first, count]
        g=lambda n:next((l for l,w in PARTS.items() if any(n==q or n.startswith(q+'_') for q in w.split())),'Face'); L=[g(n) for n in parts]; o=sorted(range(len(parts)),key=lambda i:(list(PARTS).index(L[i]),i)); t=z['PT'][z['F'][:,0]]; F=[];a=0;T=[]
        for i in o:
            f=z['F'][t==i]; F.append(f); T.append([L[i],parts[i],a*3,len(f)*3]); a+=len(f)
        assert a==len(z['F']); return np.concatenate(F),T
    def spheres(z,names): # one ball per bone: what a football can hit
        V,I,W=z['V']*scale,z['I'],z['W']/255.; o=[]
        for i,n in enumerate(names):
            v=V[((W*(I==i)).sum(1)>.55)]
            if len(v)>20: c=(np.percentile(v,3,0)+np.percentile(v,97,0))/2; o.append([i,*(c-z['J'][i]*scale).round(3).tolist(),round(float(np.percentile(np.linalg.norm(v-c,axis=1),70)),3)])
        return o
    def body(z,F,pt):
        q=quant(z['V']*scale,0); u1=lambda a:np.round(a).astype('u1'); c=u1(np.clip(z['C'],0,1)**(1/2.2)*255); b,s=squeeze.hero(F,pt,q.pop('v'),u1(z['NR']*127+127),np.round(z['UV'].clip(0,1)*65535).astype('u2'),c,z['I'],z['W'],z['K'],'NX' in z.files); return dict(q,z=put(b),**s)
    for k in heroes: z=np.load(f'{S}/hb/{k}_web.npz'); mt=json.loads(str(z['meta'])); mv={n:dict(m,q=put(squeeze.delta(z['q_'+n].reshape(len(z['p_'+n]),-1),2)),p=[[round(float(a)*scale,4) for a in r] for r in z['p_'+n]],speed=m.get('speed',0)*scale,toe=[v*scale for v in m.get('toe',[])]) for n,m in mt['moves'].items()}; F,pt=layers(z,mt['parts']); H['heroes'].append(dict(k=k,pt=pt,sph=spheres(np.load(f'{S}/hb/{k}_before_polish.npz') if 'NX' in z.files else z,mt['names']),names=mt['names'],par=mt['par'],J=(z['J']*scale).round(5).tolist(),mv=mv,**body(z,F,pt))); ti+=len(z['F'])
    j=json.dumps(H,separators=(',',':')).encode(); j+=b' '*((-len(j))%4); raw=np.array([len(j)],'<u4').tobytes()+j+b''.join(B); z=gzip.compress(raw,9); open(out,'wb').write(z); print('static tris',tr,'repeated',ti,'raw MB',len(raw)/1e6,'gz MB',len(z)/1e6); [print(q['name'],q['n'],q['i'][1]//3) for q in H['inst']]
