# run.sh <scratch> [b]: (build) and look: wide penalty -> z.png, tall keeper -> z1.png
S=$1; D=$(dirname $0)/..; [ -n "$2" ] && { python3 $D/build.py $S 2>&1 | grep -iE "error|assert" ; }
rm -f $S/kicks/sh/*; (timeout 100 node $D/check/look.js $S/kicks/sh ${3:-852 393 0 pen} & timeout 100 node $D/check/look.js $S/kicks/sh ${4:-393 852 1 keep} & wait)
python3 - $S <<'P'
from PIL import Image;import glob,sys
S=sys.argv[1]+'/kicks/sh/';G={}
for f in glob.glob(S+'*'): G.setdefault('_'.join(f.split('/')[-1].split('_')[:3]),[]).append(f)
for o,(k,f) in zip(('z.png','z1.png'),sorted(G.items(),key=lambda x:int(x[0].split('_')[1]),reverse=True)):
    f.sort(key=lambda x:int(x.split('_')[-2]));a=Image.open(f[0]);w=568 if a.width>a.height else 280;h=round(w*a.height/a.width);c=3 if w>300 else 6;im=Image.new('RGB',(w*c,h*-(-len(f)//c)))
    for i,x in enumerate(f): im.paste(Image.open(x).convert('RGB').resize((w,h)),(i%c*w,i//c*h))
    im.save(sys.argv[1]+'/kicks/'+o)
P
