"""canva.py <layers dir> <lang> : compact text data for the Canva pages. Style = size|colour|weight|italic, then rows page: style,x,y,w,align,text"""
import sys,json; D,l=sys.argv[1:3]; T=json.load(open(f'{D}/{l}.json')); W={600:'s',700:'b',800:'u',900:'h'}
for n,(k,v) in enumerate(T.items(),1):
    r=[]
    for e in v:
        c=e['a']=='center'; m=e['n']>1; pad=(3 if m else 9) if c else 0; w=e['w']+(2*pad if c else (3 if m else max(8,e['w']*.05))); y=e['y']-(max(0,e['lh']-1.2)*e['s']/2 if m else 0)
        r.append(f"{round(e['x']-pad)},{round(y,1):g},{round(w)},{e['s']:g},{e['c'][1:]},{W.get(e['b'],'s')}{'i' if e['i'] else ''}{'c' if c else ''}{'m' if m else ''}{'o' if e['o']<1 else ''},{e['t']}")
    print(n,k,'|'.join(r))
