"""street_sheet.py <scratch> <out.jpg> : puts the three views (str/f_game, f_low, f_wide .png) on one sheet, with a soft glow round the lights"""
import sys,numpy as np; from PIL import Image,ImageFilter
S=sys.argv[1]+'/str/'
def glow(n):
    a=Image.open(S+f'f_{n}.png').convert('RGB'); x=np.asarray(a).astype(float); l=x.max(2,keepdims=True); b=Image.fromarray((x*np.clip((l-225)/30,0,1)).astype('u1')); w=a.width; g=sum(np.asarray(b.filter(ImageFilter.GaussianBlur(w*r))).astype(float)*k for r,k in((.004,.30),(.014,.34)))*np.array([1,.78,.5]); return Image.fromarray((255-(255-x)*(255-g.clip(0,255))/255).astype('u1'))
o=Image.new('RGB',(1600,1195),(10,16,48)); o.paste(glow('game').resize((1600,738),3),(0,0)); [o.paste(glow(n).resize((793,443),3),(i*807,752)) for i,n in enumerate(('low','wide'))]; o.save(sys.argv[2],quality=92)
