"""sheet.py <scratch> : all screens on one picture, art/ui/all_screens_{en,ru}.jpg (after shots.js)"""
import re,os,sys; from PIL import Image
S=sys.argv[1]+'/ui/s/'; H=os.path.dirname(os.path.abspath(__file__)); K=re.findall(r"(\w+):\['",open(H+'/screens.js').read().split('const NAMES=')[1]); D=H+'/../art/ui/'; os.makedirs(D,exist_ok=True)
for l,n in((0,'en'),(1,'ru')):
    w,h,g,c=330,715,18,9; r=-(-len(K)//c); o=Image.new('RGB',(c*(w+g)+g,r*(h+g)+g),(230,238,255))
    for i,k in enumerate(K): o.paste(Image.open(f'{S}{l}_{k}.png').convert('RGB').resize((w,h),3),(g+(i%c)*(w+g),g+i//c*(h+g)))
    o.save(D+f'all_screens_{n}.jpg',quality=90)
