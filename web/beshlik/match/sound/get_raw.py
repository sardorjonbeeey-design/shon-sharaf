"""get_raw.py <raw dir> : downloads the CC0 recordings listed in raw.json (needs pyarrow, requests, ffmpeg). Then: make.py <raw dir> <wav dir>, pack.py <wav dir> pack.json, ../build.py"""
import io,sys,os,json,subprocess,requests; import pyarrow.parquet as pq
O=sys.argv[1]; os.makedirs(O,exist_ok=True); H='https://huggingface.co/datasets/'
class RF(io.RawIOBase):
    def __init__(s,u): s.S=requests.Session(); r=s.S.head(u,allow_redirects=True,timeout=25); r.raise_for_status(); s.n=int(r.headers['content-length']); s.url=r.url; s.p=0
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s,o,w=0): s.p=o if w==0 else s.p+o if w==1 else s.n+o; return s.p
    def size(s): return s.n
    def read(s,n=-1):
        n=s.n-s.p if n<0 else n
        if not n: return b''
        r=s.S.get(s.url,headers={'Range':f'bytes={s.p}-{min(s.n,s.p+n)-1}'},timeout=60); r.raise_for_status(); s.p+=len(r.content); return r.content
for k,w in json.load(open(os.path.dirname(os.path.abspath(__file__))+'/raw.json')).items():
    f=f'{O}/{k}.wav'
    if os.path.exists(f): continue
    if w[0]=='fsd50k': open(f,'wb').write(requests.get(H+'Fhrozen/FSD50k/resolve/main/'+w[1],timeout=60).content)
    else:
        a=pq.ParquetFile(RF(H+'benjamin-paine/freesound-laion-640k/resolve/main/'+w[1])).read_row_group(w[2],columns=['audio.bytes'],use_threads=False).column(0)[w[3]].as_py()['bytes']
        subprocess.run(['ffmpeg','-v','error','-y','-i','-','-ac','2','-ar','44100','-t','60','-sample_fmt','s16',f],input=a,check=True)
    print(k,flush=True)
