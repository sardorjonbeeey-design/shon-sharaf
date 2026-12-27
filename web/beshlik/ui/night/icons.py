"""icons.py <ic3 folder> <look4 folder> <preview.png> : the menu icons and the coin (96 px) and the cup as small files. The heroes icon is the head of Fire from the approved drawings"""
import sys; from PIL import Image; import os
A,L,D=sys.argv[1]+'/',sys.argv[2]+'/',os.path.dirname(os.path.abspath(__file__))+'/'
def fit(a,n=96): a=a.crop(a.getbbox()); k=(n-4)/max(a.size); a=a.resize((round(a.width*k),round(a.height*k)),3); o=Image.new('RGBA',(n,n)); o.paste(a,((n-a.width)//2,(n-a.height)//2)); return o
c=Image.open(A+'cup.png'); b=c.getbbox(); c.crop(b).save(D+'cup.webp',quality=88,method=6)
h=Image.open(L+'c_fire.png').crop((230,0,850,530))
I=dict(home=Image.open(A+'ball.png'),heroes=h,cup=c,shop=Image.open(A+'bag.png'),profile=Image.open(A+'badge.png'),coin=Image.open(A+'coin.png')); o=Image.new('RGB',(1300,520),(8,16,46)); t=c.crop(b); t.thumbnail((520,500)); o.paste(t,(20,10),t)
for i,(n,a) in enumerate(I.items()): a=fit(a); a.save(D+f'i_{n}.webp',quality=90,method=6); o.paste(a,(560+i*120,60),a); q=a.resize((34,34),3); o.paste(q,(590+i*120,220),q)
o.save(sys.argv[3])
