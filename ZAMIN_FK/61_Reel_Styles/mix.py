import subprocess,sys
v=int(sys.argv[1]);N={5:442,6:352,7:382,8:505,1:367,2:365,3:430,4:400}[v];D=N/30
# voice: file, from, to, start, tempo.  sounds: name, start, volume
CT=lambda f:[(7,0,3.76,f/30+.17,1)]
E_=lambda f:[('pblast',f/30,.5),('ui',f/30+1.38,.8)]
V={6:[(6,.04,1.46,.04,1),(6,1.74,2.42,1.58,1),(6,4.04,5.07,2.68,1),(6,6.18,7.37,4.56,1),(6,8.48,9.57,6.62,1),(6,9.78,10.57,7.9,1)],7:CT(272),8:CT(395),5:[(5,.04,1.5,.04,1),(5,3.0,3.97,1.74,1),(5,4.18,5.05,2.86,1),(5,6.38,7.18,3.76,1.06),(5,7.33,8.95,4.52,1.1),(5,10.05,10.8,7.5,1.05),(5,10.88,11.72,8.28,1.05),(5,11.8,13.2,9.2,1)]+CT(322),1:CT(247),2:[(2,0,1.72,.1,1),(2,1.76,2.3,2.0,1),(2,2.36,2.95,2.67,1),(2,3.14,3.58,3.33,1),(2,3.88,4.88,4.33,1)]+CT(245),
3:[(3,0,1.31,.08,1),(3,1.33,2.04,1.42,1),(3,2.12,3.63,2.03,1.1),(3,3.65,4.38,3.36,1),(3,4.44,5.86,3.98,1.1),(3,5.87,6.65,5.28,1),(3,6.69,7.9,6.0,1.15),(3,7.97,8.66,7.08,1),(3,8.69,10.02,7.7,1.15),(3,10.03,11.12,8.93,1.05)]+CT(310),
4:[(4,0,2.02,.08,1),(4,2.03,3.88,2.12,1),(4,3.95,5.8,4.02,1),(4,5.83,7.52,5.98,1)]+CT(276)}[v]
X={6:[('comet',.0,.5),('body1',.1,.8),('pblast',1.55,.5),('comet',2.6,.7),('kick5',2.65,.8),('net1',3.75,1),('goal1',3.75,.6),('ice',4.5,1),('slip1',5.1,.7),('fall1',5.4,.6),('pblast',6.5,.7),('blink1',7.5,.7),('blink2',7.77,.7),('ui',8.0,.8)],
7:[('blink1',.0,1.3),('pblast',.03,1.1),('step1',.5,1),('kick3',.9,1),('step5',1.2,1),('pwave',1.62,1.5),('splash',1.8,1.5),('bounce1',2.6,1),('ice',3.4,1.7),('slip1',4.2,1.3),('fall1',4.5,1.1),('pfly',5.3,1.4),('burn',5.35,1.5),('kick5',5.9,1.3),('comet',6.0,1.4),('net1',7.53,1.7),('pblast',7.55,1.5),('goal1',7.6,1.1),('fall2',7.9,1.2),('pfly',7.9,1.2)]+E_(272),
8:[('ui',a/30,.9) for a in (6,32,62,80,122,150,296,320,342,366)]+[('tock',184/30,.8),('tock',192/30,.8),('pfly',7.1,.6),('kick5',8.3,.9),('comet',8.35,.6),('net1',9.03,1),('pblast',9.05,.6),('goal1',9.05,.8)]+E_(395),5:[('burn',.0,.8),('comet',.05,.5),('pfly',.3,.5),('blink1',1.67,.6),('ui',2.87,.6),('pblast',3.72,.75),('pfly',3.8,.7),('burn',3.9,.7),('comet',4.9,.8),('net1',5.95,1),('goal1',5.97,.85),('fall1',6.2,.7),('goal2',6.5,.5),('blink2',7.45,.6)]+[('ui',7.47+.043*i,.35) for i in range(10)]+[('kick%d'%(1+i%5),8.27+i*4/30,.5) for i in range(7)]+[('slip1',9.25,.7),('slip2',9.5,.7)]+E_(322),1:[('comet',.02,.4),('step1',.1,.5),('kick5',.72,.95),('comet',.78,.5),('net1',1.95,.9),('goal1',1.97,.8),('step2',2.6,.5),('ice',2.55,.8),('slip1',3.0,.8),('fall1',3.3,.6),('step5',3.6,.5),('kick4',4.35,.95),('net2',5.08,.9),('goal2',5.1,.7),('kick5',6.02,.95),('net1',6.38,.9),('goal1',6.40,.8)]+E_(247),
2:[('comet',.0,.5),('kick5',.30,1),('sink',1.75,.5),('tick',2.0,1),('tick',2.67,1),('tick',3.33,1),('comet',3.95,.8),('net1',4.42,1),('goal1',4.42,.7),('ooh1',4.6,.5),('kick5',5.9,.95),('net2',7.45,.9),('goal2',7.45,.7)]+E_(245),
3:[('blink1',.02,.5),('ui',.27,.7),('ice',1.42,.8),('slip1',2.2,.7),('comet',3.33,.5),('kick5',3.7,.9),('blink1',5.27,.8),('step2',5.8,.5),('sink',7.07,.8),('rise',7.9,.6),('ui',8.9,.8),('pblast',8.9,.35)]+E_(310),
4:[('sink',.1,.6),('rise',.9,.4),('ui',2.07,.7),('step1',2.5,.6),('step2',2.97,.6),('step5',3.43,.6),('ui',4.0,.7),('whistle',4.1,.35),('pblast',5.93,.8),('comet',5.95,.6),('net1',6.95,.9),('goal1',6.95,.7),('ice',7.45,.6),('ui',8.07,.8)]+E_(276)}[v]
inp=[];f=[];n=0
def add(p,flt):
    global n; inp.extend(['-i',p]); f.append(f'[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,{flt}[a{n}]'); n+=1; return f'[a{n-1}]'
vs=[add(f'vo/{i}.mp3',f'atrim={a}:{b},asetpts=N/SR/TB,afade=t=in:d=0.01,afade=t=out:st={b-a-.04:.3f}:d=0.04,atempo={t},adelay={int(s*1000)}:all=1') for i,a,b,s,t in V]
f.append(''.join(vs)+f'amix={len(vs)}:normalize=0,highpass=f=85,acompressor=threshold=-20dB:ratio=3.5:attack=4:release=90:makeup=2.2,equalizer=f=3200:t=q:w=1.2:g=2.5,apad,atrim=0:{D},asplit=3[v][k1][k2]')
xs=[add(f'snd/{k}.mp3',f'volume={q},adelay={int(max(0,s)*1000)}:all=1') for k,s,q in X]
c=add('snd/crowdhot.mp3','aloop=2:size=492000,volume=.5')
f.append(''.join(xs)+c+f'amix={len(xs)+1}:normalize=0,apad,atrim=0:{D}[x0]')
m=add('snd/musichot.mp3',f'atrim=0.07:{D+.07},asetpts=N/SR/TB,volume={ {1:.45,7:.0001,8:.34}.get(v,.6)},afade=t=out:st={D-.6}:d=0.6')
f.append(f'{m}[k1]sidechaincompress=threshold=.03:ratio=5:attack=8:release=220[m]'); f.append('[x0][k2]sidechaincompress=threshold=.05:ratio=3:attack=5:release=160[x]')
f.append(f'[v]volume=1.5[v2];[v2][m][x]amix=3:normalize=0,alimiter=limit=.9:level=0,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000,afade=t=out:st={D-.35}:d=0.35[o]')
subprocess.run(['ffmpeg','-y','-loglevel','error',*inp,'-filter_complex',';'.join(f),'-map','[o]','-t',str(D),f'mix{v}.wav'],check=True)
