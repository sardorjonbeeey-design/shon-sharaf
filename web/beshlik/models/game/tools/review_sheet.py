"""review sheets of one hero from o_*, n_*, m_* pictures"""
import sys; from PIL import Image,ImageDraw,ImageFont
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
for k in sys.argv[1:]:
    N='Thunder' if k=='lightning' else k.title(); W=Image.new('RGB',(4*440+550,2*550+110),(255,255,255)); d=ImageDraw.Draw(W)
    for j,(p,t) in enumerate((('o',f'{N}: Blender original'),('n',f'{N}: game version'))):
        y=j*605; d.text((14,y+10),t,fill=(20,30,80),font=F(30))
        for i,v in enumerate(('front','side','back','q','face')): a=Image.open(f'H/{k}/{p}_{v}.png').convert('RGB').resize((440,550) if v!='face' else (550,550),Image.LANCZOS); W.paste(a,(i*440,y+55))
    W.save(f'H/{k}/out/review_original_vs_game.jpg',quality=90)
    L=open(f'H/{k}/frames.txt').read().split(); R=(len(L)+6)//7; W=Image.new('RGB',(7*300,R*300)); 
    for i,f in enumerate(L): n,x=f.split(':'); a=Image.open(f'H/{k}/m_{n}_{x}.png').convert('RGB'); ImageDraw.Draw(a).text((8,6),n.replace('_',' '),fill=(10,20,60),font=F(16)); W.paste(a,(i%7*300,i//7*300))
    W.save(f'H/{k}/out/review_moves.jpg',quality=90)
