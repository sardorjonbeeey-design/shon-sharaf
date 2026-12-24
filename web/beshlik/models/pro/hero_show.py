"""Checks a rigged hero: hero_show.py <rig.blend> <out dir> <id> [--faces a,b] [--poses a,b] [--spp 5] [--h 460]"""
import sys,os,argparse,math,json; import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from hero_rig import *
Q=argparse.ArgumentParser(); [Q.add_argument(a) for a in('blend','out','k')]; Q.add_argument('--faces'); Q.add_argument('--poses'); Q.add_argument('--spp',type=int,default=5); Q.add_argument('--h',type=int,default=460); G=Q.parse_args(); os.makedirs(G.out,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=G.blend); sc=bpy.context.scene; A=next(o for o in sc.objects if o.type=='ARMATURE'); J={a:np.array(b) for a,b in json.loads(A['joints']).items()}
JF=dict(sh=(-.505,.04,3.85),wr=(-1.235,.06,2.85),hip=(-.385,-.02,2.46),an=(-.635,.23,.64),hips=(0,-.06,2.72)); arm=lambda q:np.linalg.norm(np.subtract(q['sh'],q['wr'])); ra=arm(J)/arm(JF); rl=(J['hip'][2]-J['an'][2])/(JF['hip'][2]-JF['an'][2]); BIG=G.k in('stone','iron')
def P_(hips,hr,spine,chest,head,ikR,ikL,fR,fL,hR=(0,0,0),hL=(0,0,0),rR=(0,0,0),rL=(0,0,0),paR=None,paL=None,plR=None,plL=None):
    mir=lambda a,s:np.array([a[0]*s,a[1],a[2]]); dh=np.array([0,hips[1]*rl,(hips[2]-2.72)*rl]); H=J['hips']+dh
    W=lambda p,s:tuple(mir(J['sh'],s)+dh+(np.array(p)-mir(JF['sh'],s)-[0,hips[1],hips[2]-2.72])*ra+(np.array([-.16*s,0,.0]) if BIG else 0)); Ft=lambda p,s:(p[0]*J['an'][0]/JF['an'][0]*1.0,J['an'][1]+(p[1]-.23)*rl,J['an'][2]+(p[2]-.64)*rl)
    d=dict(hips=(tuple(H),hr),spine=(None,spine),chest=(None,chest),head=(None,head),ik_R=(W(ikR,1),None),ik_L=(W(ikL,-1),None),foot_R=(Ft(fR,1),rR),foot_L=(Ft(fL,-1),rL),hand_R=(None,hR),hand_L=(None,hL)); c=np.array([0,hips[1],hips[2]])
    d['pole_arm_R']=(paR or tuple(c+[-1.6,1.6,.7]),None); d['pole_arm_L']=(paL or tuple(c+[1.6,1.6,.7]),None); d['pole_leg_R']=(plR or (fR[0]-.4,fR[1]-3.,1.4),None); d['pole_leg_L']=(plL or (fL[0]+.4,fL[1]-3.,1.4),None); return d
POSE=dict(
 stand=P_((0,.05,2.66),(5,0,-8),(4,0,-3),(3,0,-4),(-6,0,12),(-1.08,-.45,2.70),(1.06,-.32,2.64),(-.78,.30,.64),(.74,.56,.64),rR=(0,0,-6),rL=(0,0,14)),
 run=P_((0,0,2.74),(16,0,10),(8,0,4),(4,0,10),(-20,0,-20),(-1.0,-1.05,3.20),(1.16,.85,2.90),(-.42,1.35,1.35),(.40,-.9,1.05),hR=(-60,0,0),hL=(30,0,0),rR=(62,0,0),rL=(-16,0,0),plR=(-.5,-2.6,1.6),plL=(.5,-4.,2.6)),
 kick=P_((0,.12,2.66),(-10,0,24),(-4,0,-10),(4,0,-22),(10,0,6),(-1.50,.50,3.45),(1.25,-.65,3.35),(-.10,-1.65,1.55),(.48,.40,.64),hR=(20,0,0),hL=(-50,0,0),rR=(-34,0,6),rL=(0,0,20),plR=(-.6,-4.,3.4)),
 win=P_((0,0,2.64),(-2,0,6),(-3,0,2),(-9,0,3),(2,0,-8),(-1.58,-.45,4.42),(1.14,-.55,3.0),(-.80,.25,.64),(.80,.25,.64),hR=(0,108,0),hL=(-60,0,0),rR=(0,0,-16),rL=(0,0,16),paR=(-2.4,.9,2.6)))
FACES=dict(neutral={},blink=dict(Blink=1.),wink=dict(Blink_R=1.,Smile_R=.8,Cheek_Up_R=1.,Brow_Up_L=.7),shout=dict(Open_L=1.,Jaw_Open=1.,Brow_Angry=1.,Squint=.5,Cheek_Up=.8),surprise=dict(Open_L=1.,Jaw_Open=.75,Mouth_Narrow=1.,Brow_Up=.8,Brow_Sad=.7),sad=dict(Open_L=.8,Lips_Close=1.,Smile=-1.,Brow_Sad=1.,Blink=.30,Look_Down=1.),closed=dict(Lips_Close=1.,Smile=.5,Look_Left=1.,Brow_Up_R=.8),puff=dict(Open_L=1.,Lips_Close=1.,Cheek_Puff=1.,Mouth_Narrow=.6,Look_Right=1.,Squint=.6))
WITH=dict(stand='neutral',run='closed',kick='shout',win='shout')
lin=lambda c:tuple(((x/255+.055)/1.055)**2.4 for x in c); w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(*lin((205,206,208)),1); bg.inputs[1].default_value=.62
for loc,sz,e in(((-4,-9,9),5,620),((5,-8,5),6,200)): q=bpy.data.lights.new('L','AREA'); q.size=sz; q.energy=e; o=bpy.data.objects.new('L',q); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector((0,0,3.3))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
c=bpy.data.cameras.new('C'); co=bpy.data.objects.new('C',c); sc.collection.objects.link(co); sc.camera=co; r=sc.render; r.engine='CYCLES'; sc.cycles.samples=G.spp; sc.cycles.use_denoising=True; r.use_persistent_data=True; sc.view_settings.view_transform='Standard'; r.film_transparent=True
def shot(n,at,az,lens,wd,hh,dist=15,up=0):
    a=math.radians(az); co.location=(at[0]+dist*math.sin(a),at[1]-dist*math.cos(a),at[2]+up); co.rotation_euler=(Vector(at)-co.location).to_track_quat('-Z','Y').to_euler(); c.lens=lens; r.resolution_x,r.resolution_y=wd,hh; r.filepath=f'{G.out}/{G.k}_{n}.png'; bpy.ops.render.render(write_still=True); print('SHOT',n)
E=[bpy.data.objects[n] for n in('Eye_R','Eye_L')]; mid=sum((sum((Vector(b) for b in o.bound_box),Vector())/8 for o in E),Vector())/2; f=1
if G.faces is not None:
    for n in(G.faces.split(',') if G.faces else FACES): face(A,f,**FACES[n]); sc.frame_set(f); follow(A); shot('f_'+n,(mid.x,0,mid.z-(.12 if G.k!='stone' else .1)),-14,(265 if G.k!='stone' else 380),G.h,G.h); f+=20
if G.poses is not None:
    f=1001
    for n in(G.poses.split(',') if G.poses else POSE): key(A,f,POSE[n]); face(A,f,**FACES[WITH[n]]); sc.frame_set(f); follow(A); shot('p_'+n,(0,0,3.35),dict(stand=-24,run=-48,kick=-40,win=14)[n],62,int(G.h*.8),G.h); f+=20
