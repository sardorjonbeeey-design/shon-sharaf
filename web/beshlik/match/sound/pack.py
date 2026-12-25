"""pack.py <wav dir> <pack.json> : every sound to mp3 + where its first loud sample is, as one json for build.py"""
import sys,os,glob,json,base64,subprocess,numpy as np; from scipy.io import wavfile; from concurrent.futures import ThreadPoolExecutor
W,O=sys.argv[1:3]
def one(f):
    n=os.path.basename(f)[:-4]; r,x=wavfile.read(f); a=np.abs((x if x.ndim<2 else x[:,0]).astype('f8')); long=n in('crowd','crowdhot','music'); q=['-b:a','96k'] if long else ['-q:a','3' if x.ndim>1 else '4']
    d=subprocess.run(['ffmpeg','-v','error','-i',f,'-c:a','libmp3lame',*q,'-f','mp3','-'],capture_output=True,check=True).stdout; return n,[round(float(np.argmax(a>a.max()*.1)/r),4),base64.b64encode(d).decode()]
with ThreadPoolExecutor(4) as p: D=dict(p.map(one,sorted(glob.glob(W+'/*.wav'))))
json.dump(D,open(O,'w')); print(len(D),'sounds',round(sum(len(v[1]) for v in D.values())/1e6,2),'MB')
