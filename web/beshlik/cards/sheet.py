"""png shots -> webp cards + one sheet per language"""
from PIL import Image
import os
K='ice fire stone lightning water wind sand shadow tree iron'.split(); D=os.path.dirname(os.path.abspath(__file__))+'/'
for l in('en','ru'):
    o=Image.new('RGB',(2100,1204),(10,16,44))
    for i,k in enumerate(K):
        p=f'{D}{k}_{l}.png'; c=Image.open(p); c.save(p[:-3]+'webp',quality=92); os.remove(p); c=c.resize((420,602),3); o.paste(c,((i%5)*420,i//5*602),c)
    o.save(f'{D}all_{l}.jpg',quality=93)
