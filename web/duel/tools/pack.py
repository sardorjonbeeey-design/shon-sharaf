"""Game heroes for the page: same shape and skin weights, pictures as WebP, old moves left out. python pack.py <models/game> <out dir> hero..."""
import sys,json,struct,io
from PIL import Image
for h in sys.argv[3:]:
    b=open(f'{sys.argv[1]}/{h}/{h}_game.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; g=json.loads(b[20:20+n]); B=b[28+n:]; g.pop('animations',None); out=b''; V=g['bufferViews']; used=set()
    for m in g['meshes']:
        for p in m['primitives']: used|={g['accessors'][a]['bufferView'] for a in [*p['attributes'].values(),p['indices']]}
    used|={g['accessors'][s['inverseBindMatrices']]['bufferView'] for s in g['skins']}; img={i['bufferView']:i for i in g['images']}; new={}; NV=[]
    for i,v in enumerate(V):
        d=B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]
        if i in img: o=io.BytesIO(); Image.open(io.BytesIO(d)).save(o,'WEBP',quality=88,method=6); d=o.getvalue(); img[i]['mimeType']='image/webp'
        elif i not in used: continue
        out+=b'\0'*(-len(out)%4); v=dict(v,byteOffset=len(out),byteLength=len(d)); new[i]=len(NV); NV.append(v); out+=d
    A=[]; am={}
    for i,a in enumerate(g['accessors']):
        if a.get('bufferView') in new and a['bufferView'] in used: am[i]=len(A); A.append(dict(a,bufferView=new[a['bufferView']]))
    for m in g['meshes']:
        for p in m['primitives']: p['attributes']={k:am[v] for k,v in p['attributes'].items()}; p['indices']=am[p['indices']]
    for s in g['skins']: s['inverseBindMatrices']=am[s['inverseBindMatrices']]
    for i in g['images']: i['bufferView']=new[i['bufferView']]
    for t in g['textures']: t['extensions']={'EXT_texture_webp':{'source':t.pop('source')}}
    g['extensionsUsed']=sorted(set(g.get('extensionsUsed',[]))|{'EXT_texture_webp'}); g['extensionsRequired']=['EXT_texture_webp']; g['accessors']=A; g['bufferViews']=NV; out+=b'\0'*(-len(out)%4); g['buffers']=[{'byteLength':len(out)}]
    j=json.dumps(g,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); open(f'{sys.argv[2]}/{h}.glb','wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(out))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(out),b'BIN\0')+out); print(h,len(out)//1000,'KB',[ (m['name'],m.get('extras'),m.get('emissiveTexture'),m['pbrMetallicRoughness']) for m in g['materials']])
