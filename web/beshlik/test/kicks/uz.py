"""uz.py: puts the Uzbek texts (uz_text.py) into the COPY of the game that build.py makes. t(en, ru) becomes t(en, ru, uz), a list [en, ru] gets its third name. A text without Uzbek stops the build."""
import re,glob,os
import uz_text as X
rd=lambda s:dict(l.split('=',1) for l in s.split('\n') if l.strip() and '=' in l)
def pairs(s): # the English text may itself hold = signs: the first = after which Uzbek starts
    D={}
    for l in s.split('\n'):
        if not l.strip(): continue
        d=0;k=None
        for i,c in enumerate(l):
            if c=='{':d+=1
            elif c=='}':d-=1
            elif c=='=' and d==0 and not(l[i-1]==' ' and l[i+1:i+2]==' '): k=i;break
        D[l[:k]]=l[k+1:]
    return D
T,P=pairs(X.T),pairs(X.P);Q={a:(b,c) for a,b,c in(l.split('=') for l in X.Q.split('\n') if l.strip())}
def lit(s,i): # one string literal from place i -> its end
    q=s[i];j=i+1
    while s[j]!=q:
        if s[j]=='\\': j+=2;continue
        if q=='`' and s[j:j+2]=='${':
            n=1;j+=2
            while n:
                if s[j] in '\'"`': j=lit(s,j);continue
                n+=(s[j]=='{')-(s[j]=='}');j+=1
            continue
        j+=1
    return j+1
js=lambda v,q:q+(v if q=='`' else v.replace('\\','\\\\').replace(q,'\\'+q))+q
RU=re.compile('[А-Яа-яЁё]')
def file(s,miss):
    out=[];i=0
    for m in re.finditer(r"(?<![\w$.])t\((?=['\"`])",s): # t(en, ru)
        a=m.end();b=lit(s,a)
        if s[b]!=',' : continue
        en=s[a+1:b-1];d=0;j=b+1
        while d or s[j] not in ')':
            if s[j] in '\'"`': j=lit(s,j);continue
            d+=(s[j] in '([{')-(s[j] in ')]}');j+=1
        if not RU.search(s[b:j]): continue
        v=T.get(en.replace("\\'","'"))
        if v is None: miss.append(en);continue
        out.append((j,','+js(v,s[a])))
    L=r"""'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*"|`[^`]*`"""
    for m in re.finditer(r"\[('[\w]+',)?("+L+"),("+L+r")(?:,("+L+"),("+L+"))?(,'[a-z]*')?\\]",s): # lists of names
        en,ru,e2,r2=m[2],m[3],m[4],m[5];k=en[1:-1].replace("\\'","'")
        if RU.search(en) or k in('English','goals','assists','tackles'): continue # done by hand in run()
        if e2 and RU.search(ru) and RU.search(r2):
            v=Q.get(k)
            if not v: miss.append(k);continue
            out.append((m.end()-1,''.join(','+js(x,"'") for x in v)))
        elif e2 and not RU.search(ru) and RU.search(e2) and RU.search(r2): miss.append(k)
        elif not e2 and RU.search(ru):
            v=P.get(k)
            if v is None: miss.append(k);continue
            out.append((m.end()-1,','+js(v,en[0])))
    for at,x in sorted(out,reverse=True): s=s[:at]+x+s[at:]
    return s,len(out)
def run(M):
    def sub(f,L):
        s=open(M+f).read()
        for a,b,n in L: assert s.count(a)==n,(f,s.count(a),a);s=s.replace(a,b)
        open(M+f,'w').write(s)
    # the five tasks of the practice: [en, text, ru, text, button]
    s=open(M+'hud.js').read();i=s.index('const TASK=[[');j=s.index(';\n',i);R=s[i:j]
    for k,(a,b) in Q.items():
        if f"[['{k}'," in R or f",['{k}'," in R: p=R.index(f"['{k}',");e=R.index(']',p);R=R[:e]+f',{js(a,chr(39))},{js(b,chr(39))}'+R[e:]
    s=s[:i]+'/*UZTASK*/'+s[j:];miss=[];n=0
    open(M+'hud.js','w').write(s)
    for p in sorted(glob.glob(M+'*.js')):
        s,k=file(open(p).read(),miss);n+=k;open(p,'w').write(s)
    assert not miss,('no Uzbek text for',miss)
    sub('hud.js',[('/*UZTASK*/',R,1),('t(q[0],q[2])','t(q[0],q[2],q[5])',1),('t(q[1],q[3])','t(q[1],q[3],q[6])',1),('export const t=(e,r)=>U.L?r:e;','export const t=(e,r,z)=>U.L===2?z??e:U.L?r:e;export const nm3=a=>a?a[U.L]??a[0]:"";',1)])
    for p in glob.glob(M+'*.js'):
        s=open(p).read()
        s=re.sub(r'\b(INFO|STYLE)(\[\w+\])\[2\+U\.L\]',r'\1\2[U.L===2?5:2+U.L]',s);s=re.sub(r'\b(INFO|STYLE|POW)(\[[\w.]+\]|\.\w+)\[U\.L\]',r'\1\2[U.L===2?4:U.L]',s)
        open(p,'w').write(s)
    sub('hud.js',[("'голов']","'голов','gol']",1),("'передач']","'передач','pas']",1),("'отборов']","'отборов','olingan to‘p']",1),("f[U.L?(n%10===1","f[U.L===2?5:U.L?(n%10===1",1),
      ("'Play','Игра']","'Play','Игра','O‘yin']",1),("'Heroes','Герои']","'Heroes','Герои','Hero']",1),("'Modes','Режимы']","'Modes','Режимы','O‘yinlar']",1),("'Shop','Магазин']","'Shop','Магазин','Do‘kon']",1),("'Profile','Профиль']","'Profile','Профиль','Profil']",1),(".map(([k,i,a,b])=>`<button data-a",".map(([k,i,a,b,c])=>`<button data-a",1),("<span>${t(a,b)}</span>","<span>${t(a,b,c)}</span>",1),
      ("['English','Русский']","['EN','RU','UZ']",1),("U.L=s.L??(/^ru/i.test(navigator.language||'')?1:0)","U.L=s.L??(/^uz/i.test(navigator.language||'')?2:/^ru/i.test(navigator.language||'')?1:0)",1),
      # the commentator speaks the chosen language. Old players on an Uzbek phone, who were never asked, keep their Uzbek voice
      ("U.cl>=0?U.cl:/^uz/i.test(navigator.language||'')?2:","U.cl>=0?U.cl:U.L===2||(/^uz/i.test(navigator.language||'')&&!localStorage.getItem('rblang'))?2:",1)])
    sub('game.js',[("U.L?'ru':'en'","['en','ru','uz'][U.L]",2)])
    for p in glob.glob(M+'*.js'): # t(0,1) = the number of the language
        s=open(p).read()
        if re.search(r'(?<![\w$.])t\(0,1\)',s): open(p,'w').write(re.sub(r'(?<![\w$.])t\(0,1\)','t(0,1,2)',s))
    # names saved on the phone before Uzbek came have only two languages
    sub('hud.js',[('m.rv[U.L]','nm3(m.rv)',2),('L[0][2][U.L]','nm3(L[0][2])',1)])
    return n
