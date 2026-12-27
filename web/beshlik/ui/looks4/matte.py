from PIL import Image; import numpy as np, onnxruntime as ort, glob, os
from scipy import ndimage as N
S='/tmp/claude-0/s/568634199091/scratchpad/'
s=ort.InferenceSession(S+'look4/m/isnet.onnx',providers=['CPUExecutionProvider']); i=s.get_inputs()[0]
nm=dict(zip('01 02 03 04 05 06 07 08 09 10'.split(),'ice fire stone lightning water wind sand shadow tree iron'.split()))
o=Image.new('RGB',(5*330,2*440),(240,240,240))
for f in sorted(glob.glob('/workspace/shon-sharaf/web/beshlik/art/element_[01]*.jpg')):
    k=nm[os.path.basename(f)[8:10]]; im=Image.open(f).convert('RGB')
    x=np.asarray(im.resize((1024,1024),2)).astype('f4')/255-.5
    y=s.run(None,{i.name:x.transpose(2,0,1)[None]})[0][0,0]; y=(y-y.min())/(y.max()-y.min())
    al=np.asarray(Image.fromarray((y*255).astype('u1')).resize(im.size,3)).astype(float)/255
    r=Image.fromarray(np.dstack([np.asarray(im),al*255]).astype('u1')); r.save(S+'look4/'+k+'.png')
    n=list(nm.values()).index(k); r=r.copy(); r.thumbnail((326,436)); o.paste(r,(n%5*330,n//5*440),r)
o.save(S+'z.png')
