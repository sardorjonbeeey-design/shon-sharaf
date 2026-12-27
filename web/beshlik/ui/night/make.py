"""make.py <look4 folder with c_<hero>.png (ui/looks4: matte, prep, prep2, stripes)> : the heroes of the menu, 1100 high, and what can change on them.
<hero>.webp the picture. <hero>_m.png three masks in one: red the shirt, green the boots, blue the number."""
import sys,os; from PIL import Image,ImageDraw; import numpy as np
from scipy import ndimage as N; from skimage.morphology import convex_hull_image as hull
L=sys.argv[1]+'/'; D=os.path.dirname(os.path.abspath(__file__))+'/'; K='ice fire stone lightning water wind sand shadow tree iron'.split()
big=lambda m,n=1:(lambda l,c:np.isin(l,1+np.argsort(-N.sum(m,l,range(1,c+1)))[:n]) if c else m)(*N.label(m))
# where the two boots are in the 1086 x 1448 drawings: left, top, right, bottom. Inside, everything that is pale is the boot
BOOT=dict(ice=[(255,1015,505,1168),(560,1170,890,1385)],fire=[(255,970,510,1150),(575,1175,900,1385)],stone=[(170,1140,488,1388),(590,1165,978,1388)],lightning=[(190,1160,422,1402),(645,1200,924,1382)],water=[(222,1165,468,1388),(563,1185,898,1388)],wind=[(320,995,522,1168),(563,1190,874,1383)],sand=[(255,1000,498,1168),(558,1195,884,1383)],shadow=[(250,995,508,1168),(558,1185,884,1383)],tree=[(255,1015,503,1168),(558,1190,884,1388)],iron=[(183,1155,512,1398),(585,1195,953,1393)])
# the right boot has its heel in the shadow: drawn by hand
HEEL=dict(ice=[(575,1222),(668,1180),(750,1180),(872,1310),(872,1365),(578,1370)],fire=[(582,1218),(690,1182),(757,1182),(888,1315),(885,1372),(578,1372)],stone=[(598,1222),(725,1170),(812,1172),(975,1320),(970,1380),(592,1380)],lightning=[(655,1240),(740,1212),(800,1212),(918,1320),(918,1372),(652,1372)],water=[(575,1235),(690,1192),(755,1192),(892,1320),(890,1375),(570,1372)],wind=[(575,1238),(670,1198),(722,1198),(866,1310),(866,1365),(572,1372)],sand=[(575,1232),(685,1200),(745,1200),(880,1325),(880,1372),(565,1372)],shadow=[(568,1230),(685,1190),(750,1190),(880,1320),(880,1370),(562,1372)],tree=[(572,1232),(672,1198),(735,1198),(880,1320),(880,1375),(565,1375)],iron=[(592,1235),(725,1205),(800,1210),(948,1330),(945,1390),(590,1390)])
o=Image.new('RGB',(5*400,2*540),(120,120,120))
for i,k in enumerate(K):
    im=Image.open(L+f'c_{k}.png'); a=np.asarray(im).astype(float); r,g,b,al=[a[...,j] for j in range(4)]; mx,mn=a[...,:3].max(2),a[...,:3].min(2)
    s=(b>48)&(g<.56*b)&(r<.33*b)&(al>90); s=N.binary_opening(s,iterations=3); T=big(s); y,x=np.nonzero(T); e=30; z=np.zeros_like(s); z[y.min()-e:y.max(),x.min()-e:x.max()+(e if k in('shadow','iron','stone') else 90)]=1; l,c=N.label(s&z); w=N.sum(s,l,range(1,c+1)); s=T if k in('shadow','iron','stone') else np.isin(l,[j+1 for j in range(c) if w[j]>450]); s=N.binary_dilation(s,iterations=4)&(b>40)&(g<.66*b)&(r<.5*b); f=N.binary_fill_holes(s); num=N.binary_opening(f&~s,iterations=1)
    l,c=N.label(num); z=N.sum(num,l,range(1,c+1)); num=np.isin(l,[j+1 for j in range(c) if z[j]>900])
    bt=np.zeros_like(s); pale=(mx-mn<.30*mx)&(mx>95)&(al>90)
    for x0,y0,x1,y1 in BOOT[k]:
        q=np.zeros_like(s); q[y0:y1,x0:x1]=pale[y0:y1,x0:x1]; bt|=hull(big(N.binary_opening(N.binary_closing(q,iterations=3),iterations=3)))&(al>90)
    P=Image.new('L',im.size); ImageDraw.Draw(P).polygon(HEEL[k],fill=255); bt|=(np.asarray(P)>0)&(al>90)
    M=np.dstack([N.gaussian_filter(x.astype(float),1.1)*255 for x in(s,bt,num)]).astype('u1'); size=(825,1100)
    im.resize(size,3).save(D+k+'.webp',quality=84,method=6,alpha_quality=88); Image.fromarray(M).resize((412,550),2).save(D+k+'_m.png',optimize=True)
    t=im.resize((400,533)); o.paste(t,(i%5*400,i//5*540),t); v=np.asarray(o).copy(); y,x=i//5*540,i%5*400; m=np.asarray(Image.fromarray(M).resize((400,533))).astype(float)/255; v[y:y+533,x:x+400]=v[y:y+533,x:x+400]*(1-.6*m.max(2)[...,None])+m*255*.6; o=Image.fromarray(v)
o.save(sys.argv[2]); print(sum(os.path.getsize(D+f) for f in os.listdir(D))//1024,'KB')
