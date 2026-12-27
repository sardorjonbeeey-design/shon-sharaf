import subprocess,json
D=20.8333
# voice: file, cut from, cut to, start in film, tempo
V=[(1,0,1.46,.12,1),(2,0,.5,1.68,1.08),(2,.66,2.16,2.15,1.12),(3,0,1.24,4.02,1),(3,1.50,2.70,5.38,1),(4,0,1.0,7.03,1),(4,1.22,2.58,8.38,1),(5,0,1.07,10.08,1),(5,1.44,2.40,11.40,1),(6,0,3.74,12.50,1.03),(7,0,3.76,16.72,1)]
# game sounds: name, start, volume
X=[('step1',.05,.5),('armed',.15,.45),('comet',.62,.55),('kick5',1.60,.9),('comet',1.68,.55),('net1',3.13,.9),('goal1',3.12,.75),('blink1',3.95,.6),('step2',4.4,.5),('step5',4.7,.5),('pwave',5.30,.75),('splash',6.35,.6),('sink',6.98,.75),('armed',7.6,.35),('ice',8.30,.7),('slip1',9.0,.9),('rise',9.75,.5)]
X+=[('kick%d'%(1+i%5),10+i*7/30,.34) for i in range(10)]+[('blink1',13.9,.3),('ui',14.65,.8),('ice',14.68,.25),('pblast',16.31,.5),('goal2',16.4,.30),('touch1',16.8,.9),('ui',17.93,.9)]
inp=[];f=[];n=0
def add(p,flt):
    global n; inp.extend(['-i',p]); f.append(f'[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,{flt}[a{n}]'); n+=1; return f'[a{n-1}]'
vs=[add(f'vo/{i}.mp3',f'atrim={a}:{b},asetpts=N/SR/TB,afade=t=in:d=0.01,afade=t=out:st={b-a-.04:.3f}:d=0.04,atempo={t},adelay={int(s*1000)}:all=1') for i,a,b,s,t in V]
f.append(''.join(vs)+f'amix={len(vs)}:normalize=0,highpass=f=85,acompressor=threshold=-20dB:ratio=3.5:attack=4:release=90:makeup=2.2,equalizer=f=3200:t=q:w=1.2:g=2.5,apad,atrim=0:{D},asplit=3[v][k1][k2]')
xs=[add(f'snd/{k}.mp3',f'volume={v},adelay={int(max(0,s)*1000)}:all=1') for k,s,v in X]
c=add('snd/crowdhot.mp3','aloop=2:size=492000,volume=.5')
f.append(''.join(xs)+c+f'amix={len(xs)+1}:normalize=0,apad,atrim=0:{D}[x0]')
m=add('snd/musichot.mp3',f'atrim=0.07:{D+.07},asetpts=N/SR/TB,volume=.62,afade=t=out:st={D-.6}:d=0.6')
f.append(f'{m}[k1]sidechaincompress=threshold=.03:ratio=5:attack=8:release=220[m]'); f.append('[x0][k2]sidechaincompress=threshold=.05:ratio=3:attack=5:release=160[x]')
f.append(f'[v]volume=1.5[v2];[v2][m][x]amix=3:normalize=0,alimiter=limit=.9:level=0,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000,afade=t=out:st={D-.35}:d=0.35[o]')
subprocess.run(['ffmpeg','-y','-loglevel','error',*inp,'-filter_complex',';'.join(f),'-map','[o]','-t',str(D),'mix.wav'])
