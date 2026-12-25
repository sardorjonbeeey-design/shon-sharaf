"""size_sheet.py <scratch> <out.jpg> : goal and heroes to scale, old and new"""
import sys; from PIL import Image,ImageDraw,ImageFont
S,out=sys.argv[1:3]; K=132; HS=.37; F=lambda s,w='800ExtraBold':ImageFont.truetype(f'/workspace/shon-sharaf/ZAMIN_FK/web/city/assets/fonts/Montserrat_{w}.ttf',s)
W,H=1960,1290; o=Image.new('RGB',(W,H),(12,24,74)); d=ImageDraw.Draw(o)
def hero(k,x,y,mul=1.):
    if k=='stone': a=Image.open(S+'/big_000.png').convert('RGBA'); f=HS*mul/(640/8.862)
    else: a=Image.open(f'{S}/tn/{k}_000.png').convert('RGBA'); f=HS*.90*mul/(520/7.2)
    a=a.crop(a.getchannel('A').point(lambda v:255*(v>90)).getbbox()); h=a.height*f; a=a.resize((round(a.width*f*K),round(h*K)),3); o.paste(a,(round(x-a.width/2),round(y-a.height)),a); return h,a.width/K
def goal(x,y,w,h,t,col):
    w_,h_=w*K,h*K; [d.line((x+i*w_/round(w/.2),y-h_,x+i*w_/round(w/.2),y),fill=(52,72,140)) for i in range(round(w/.2)+1)]; [d.line((x,y-j*h_/round(h/.2),x+w_,y-j*h_/round(h/.2)),fill=(52,72,140)) for j in range(round(h/.2)+1)]; d.line((x,y,x,y-h_,x+w_,y-h_,x+w_,y),fill='white',width=16,joint='curve'); d.text((x+w_/2,y-h_-86),t,font=F(38),fill=col,anchor='mm'); d.text((x+w_/2,y-h_-40),f'{w:.1f} m wide × {h:.1f} m high',font=F(28,'600SemiBold'),fill='white',anchor='mm')
y=640; d.rectangle((0,y,W,y+60),fill=(48,140,60)); goal(80,y,5,2.9,'Before',(255,170,150)); h,_=hero('stone',80+2.5*K,y+8); d.text((80+2.5*K,y+34),f'Stone {h:.2f} m',font=F(28),fill='white',anchor='mm'); x=W-80-6*K; goal(x,y,6,3.2,'Now',(255,214,70)); h,_=hero('stone',x+3*K,y+8,1.08); d.text((x+3*K,y+34),f'Stone {h:.2f} m',font=F(28),fill='white',anchor='mm')
y=1130; d.rectangle((0,y,W,H),fill=(48,140,60)); [ (d.line((0,y-m*K,W,y-m*K),fill=(44,64,130),width=2),d.text((14,y-m*K-20),f'{m} m',font=F(22,'600SemiBold'),fill=(150,175,240),anchor='lm')) for m in(1,2)]
N=dict(stone='Stone',fire='Fire',wind='Wind',shadow='Shadow',lightning='Thunder',sand='Sand',ice='Ice',tree='Tree',water='Water',iron='Iron'); x=240
for i,(k,n) in enumerate(N.items()): h,w=hero(k,x,y+10,1.08 if k=='stone' else 1.); d.text((x,y+48),n,font=F(27),fill='white',anchor='mm'); d.text((x,y+86),f'{h:.2f} m',font=F(25,'600SemiBold'),fill=(255,236,150),anchor='mm'); x+=212 if i==0 else 172
o.save(out,quality=94)
