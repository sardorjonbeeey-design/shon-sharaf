from PIL import Image; import numpy as np, onnxruntime as ort
S='/tmp/claude-0/s/568634199091/scratchpad/'
s=ort.InferenceSession(S+'look4/m/isnet.onnx',providers=['CPUExecutionProvider']); i=s.get_inputs()[0]
a=Image.open(S+'ux/0_05.png').convert('RGB'); print(a.size); f=a.width/556
im=a.crop([round(v*f) for v in(178,60,312,244)]); x=np.asarray(im.resize((1024,1024),2)).astype('f4')/255-.5
y=s.run(None,{i.name:x.transpose(2,0,1)[None]})[0][0,0]; y=(y-y.min())/(y.max()-y.min())
r=im.convert('RGBA'); r.putalpha(Image.fromarray((y*255).astype('u1')).resize(im.size,3)); r=r.crop(r.getbbox()); r.save(S+'look4/cup.png'); print(r.size)
for k in('c_ice','s_ice'):
    q=np.asarray(Image.open(S+f'look4/{k}.png')).copy(); h=q.shape[0]/1448; q[int(1325*h):,int(884*h):,3]=0; Image.fromarray(q).save(S+f'look4/{k}.png')
o=Image.new('RGB',(900,600),(40,80,160)); r.thumbnail((400,590)); o.paste(r,(0,0),r); q=Image.open(S+'look4/c_ice.png').resize((440,587)); o.paste(q,(440,0),q); o.save(S+'z.png')
