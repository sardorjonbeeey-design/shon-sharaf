"""voice_cut.py <out dir> : cut voice/<lang>_<n>.mp3 (ElevenLabs v4, bought through Poyo: voice Liam, Uzbek = the Zamin FK voice) into one wav per line, by the pauses. LINES = what is said, in order."""
import sys,os,glob,json,numpy as np,subprocess; from scipy.io import wavfile
D=os.path.dirname(os.path.abspath(__file__))+'/voice/'; O=sys.argv[1]; os.makedirs(O,exist_ok=True); R=44100
LINES=['goal_fire save1 ten post2','goal_ice goal_lightning goal_water goal_wind goal_sand','goal_shadow goal_tree goal_iron goal_stone champ','kickoff1 kickoff2 save2 save3 post1','against1 against2 tackle1 tackle2 pass1','golden win1 win2 lose1 draw1','kickoff1 against1']; C={}   # the last one: said again, clearer (Arabic only)
for l in('en','ru','uz','ar'):
    for i,N in enumerate(LINES):
        if not os.path.exists(f'{D}{l}_{i}.mp3'): continue
        N=N.split(); x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{D}{l}_{i}.mp3','-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4'); h=R//100; e=np.sqrt(np.add.reduceat(x[:len(x)//h*h]**2,np.arange(0,len(x)//h*h,h))/h); on=e>.012; g=[]; s=None
        for k,v in enumerate(on):
            if not v and s is None: s=k
            if v and s is not None: g.append((k-s,s,k)); s=None
        g=[q for q in g if q[1]>0]; cut=sorted(sorted(g,reverse=True)[:len(N)-1],key=lambda q:q[1]); small=sorted(g,reverse=True)[len(N)-1:len(N)]
        a=int(np.argmax(on)); z=len(on)-int(np.argmax(on[::-1])); E=[a]+[v for q in cut for v in(q[1],q[2])]+[z]
        print(l,i,'pauses',[round(q[0]/100,2) for q in cut],'next',[round(q[0]/100,2) for q in small])
        for n,j in zip(N,range(0,len(E),2)):
            y=x[max(0,E[j]*h-R//50):E[j+1]*h+R//12].copy(); f=R//100; y[-f*4:]*=np.linspace(1,0,f*4); wavfile.write(f'{O}/{l}_{n}.wav',R,(np.clip(y,-1,1)*32767).astype('i2')); C[f'{l}_{n}']=f'{l}_{n}'
json.dump(C,open(O+'/ch.json','w')); print(len(C),'lines')
