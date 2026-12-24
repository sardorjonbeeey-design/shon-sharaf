"""Write separate named objects + skeleton + moves into one standard GLB file."""
import json,struct,io,numpy as np
from PIL import Image
def quat(e):
    """three.js XYZ euler -> quaternion"""
    c,s=np.cos(np.asarray(e)/2),np.sin(np.asarray(e)/2); return [s[0]*c[1]*c[2]+c[0]*s[1]*s[2],c[0]*s[1]*c[2]-s[0]*c[1]*s[2],c[0]*c[1]*s[2]+s[0]*s[1]*c[2],c[0]*c[1]*c[2]-s[0]*s[1]*s[2]]
class Glb:
    def __init__(s): s.b=bytearray(); s.j=dict(asset=dict(version='2.0',generator='shon-sharaf'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],accessors=[],bufferViews=[],buffers=[],skins=[],animations=[],images=[],textures=[],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)]); s.mat={}
    def view(s,d,t=None):
        while len(s.b)%4: s.b.append(0)
        v=dict(buffer=0,byteOffset=len(s.b),byteLength=len(d)); s.b+=d
        if t: v['target']=t
        s.j['bufferViews'].append(v); return len(s.j['bufferViews'])-1
    def acc(s,a,ty,t=None,mm=False,norm=False):
        c={'f':5126,'I':5125,'B':5121,'H':5123}[a.dtype.char]; q=dict(bufferView=s.view(a.tobytes(),t),componentType=c,count=len(a),type=ty)
        if norm: q['normalized']=True
        if mm: q['min'],q['max']=(np.atleast_1d(f(a,0)).astype(float).tolist() for f in(np.min,np.max))
        s.j['accessors'].append(q); return len(s.j['accessors'])-1
    def image(s,im,q=93):
        f=io.BytesIO(); im.save(f,'JPEG',quality=q,subsampling=0); s.j['images'].append(dict(bufferView=s.view(f.getvalue()),mimeType='image/jpeg')); s.j['textures'].append(dict(source=len(s.j['images'])-1,sampler=0)); return len(s.j['textures'])-1
    def material(s,name,color=(1,1,1),rough=.6,metal=0.,tex=None,glow=0.,glowc=None,double=False,extra=None):
        if name in s.mat: return s.mat[name]
        m=dict(name=name,pbrMetallicRoughness=dict(baseColorFactor=[*map(float,color),1.],roughnessFactor=rough,metallicFactor=metal),doubleSided=double)
        if tex is not None: m['pbrMetallicRoughness']['baseColorTexture']=dict(index=tex)
        if glow: m['emissiveFactor']=[float(glow)*c for c in(glowc or color)]; 
        if glow and tex is not None: m['emissiveTexture']=dict(index=tex)
        if extra: m['extras']=extra
        s.j['materials'].append(m); s.mat[name]=len(s.j['materials'])-1; return s.mat[name]
    def bones(s,B):
        """B: name -> (parent, position)"""
        s.names=list(B); s.bi={}
        for k,(p,x) in B.items(): s.bi[k]=len(s.j['nodes']); s.j['nodes'].append(dict(name=k,translation=[float(a) for a in(np.array(x)-(B[p][1] if p else 0))],rotation=[0,0,0,1]))
        for k,(p,x) in B.items():
            if p: s.j['nodes'][s.bi[p]].setdefault('children',[]).append(s.bi[k])
        root=len(s.j['nodes']); s.j['nodes'].append(dict(name='Armature',children=[s.bi[k] for k,(p,_) in B.items() if not p])); s.root=root; s.j['scenes'][0]['nodes'].append(root)
        I=np.stack([np.eye(4,dtype='f4') for _ in B]); 
        for i,(k,(p,x)) in enumerate(B.items()): I[i,3,:3]=-np.array(x)
        s.j['skins'].append(dict(name='Skeleton',joints=[s.bi[k] for k in B],inverseBindMatrices=s.acc(I.reshape(-1,16).astype('f4'),'MAT4'),skeleton=root))
    def add(s,name,m,mat,W,uv=None):
        """W: (n,4) bone ids and (n,4) weights"""
        ix,w=W; at=dict(POSITION=s.acc(m.v.astype('f4'),'VEC3',34962,True),NORMAL=s.acc(m.n.astype('f4'),'VEC3',34962),JOINTS_0=s.acc(ix.astype('u1'),'VEC4',34962),WEIGHTS_0=s.acc(w.astype('f4'),'VEC4',34962))
        if uv is not None: at['TEXCOORD_0']=s.acc(uv.astype('f4'),'VEC2',34962)
        s.j['meshes'].append(dict(name=name,primitives=[dict(attributes=at,indices=s.acc(m.f.astype('u4').ravel(),'SCALAR',34963),material=mat)])); s.j['nodes'].append(dict(name=name,mesh=len(s.j['meshes'])-1,skin=0)); s.j['scenes'][0]['nodes'].append(len(s.j['nodes'])-1)
    def clip(s,name,t,rot,pos=None,turn=None):
        """rot: bone -> (T,3) eulers; pos: (T,3) offset of the hips"""
        ti=s.acc(np.asarray(t,'f4'),'SCALAR',mm=True); a=dict(name=name,channels=[],samplers=[])
        def ch(node,path,x,ty): a['samplers'].append(dict(input=ti,output=s.acc(np.asarray(x,'f4'),ty),interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers'])-1,target=dict(node=node,path=path)))
        for k,e in rot.items():
            q=np.array([x if len(x)==4 else quat(x) for x in e],'f8'); 
            for i in range(1,len(q)):
                if q[i]@q[i-1]<0: q[i]*=-1
            ch(s.bi[k],'rotation',q,'VEC4')
        if turn is not None: ch(s.root,'rotation',np.array(turn,'f8'),'VEC4')
        if pos is not None: ch(s.root,'translation',pos,'VEC3')
        s.j['animations'].append(a)
    def save(s,path):
        for k in('images','textures','animations'): 
            if not s.j[k]: del s.j[k]
        while len(s.b)%4: s.b.append(0)
        s.j['buffers']=[dict(byteLength=len(s.b))]; J=json.dumps(s.j,separators=(',',':')).encode(); J+=b' '*(-len(J)%4); open(path,'wb').write(struct.pack('<III',0x46546C67,2,28+len(J)+len(s.b))+struct.pack('<II',len(J),0x4E4F534A)+J+struct.pack('<II',len(s.b),0x004E4942)+s.b)
