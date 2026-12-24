"""Fire on his skeleton: fire_poses.py <fire_full.blend> <out dir> [--save rig.blend] [--spp 6] [--size 520 700] [--only a,b] -> one picture per pose"""
import sys,os,argparse,math; import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from ice_rig import *
Q=argparse.ArgumentParser(); Q.add_argument('blend'); Q.add_argument('out'); Q.add_argument('--save'); Q.add_argument('--spp',type=int,default=6); Q.add_argument('--size',type=int,nargs=2,default=[520,700]); Q.add_argument('--only'); Q.add_argument('--run'); G=Q.parse_args()
bpy.ops.wm.open_mainfile(filepath=G.blend); sc=bpy.context.scene; [bpy.data.objects.remove(o) for o in list(sc.objects) if o.type in('CAMERA','LIGHT','EMPTY')]; A=rig()
def P_(hips,hr,spine,chest,head,ikR,ikL,fR,fL,hR=(0,0,0),hL=(0,0,0),rR=(0,0,0),rL=(0,0,0),paR=None,paL=None,plR=None,plL=None):
    d=dict(hips=(hips,hr),spine=(None,spine),chest=(None,chest),head=(None,head),ik_R=(ikR,None),ik_L=(ikL,None),foot_R=(fR,rR),foot_L=(fL,rL),hand_R=(None,hR),hand_L=(None,hL)); c=np.array(hips)
    d['pole_arm_R']=(paR or tuple(c+[-1.6,1.6,.7]),None); d['pole_arm_L']=(paL or tuple(c+[1.6,1.6,.7]),None); d['pole_leg_R']=(plR or (fR[0]-.4,fR[1]-3.,1.4),None); d['pole_leg_L']=(plL or (fL[0]+.4,fL[1]-3.,1.4),None); return d
POSE=dict(
 stand=P_((0,.05,2.62),(5,0,-8),(4,0,-3),(3,0,-4),(-6,0,12),(-1.05,-.45,2.64),(1.0,-.32,2.58),(-.78,.10,.64),(.74,.46,.64),rR=(0,0,-6),rL=(0,0,14)),
 run=P_((0,0,2.74),(16,0,10),(8,0,4),(4,0,10),(-20,0,-20),(-1.0,-1.15,3.15),(1.12,.85,2.85),(-.42,1.25,1.35),(.40,-1.0,1.05),hR=(-60,0,0),hL=(30,0,0),rR=(62,0,0),rL=(-16,0,0),plR=(-.5,-2.6,1.6),plL=(.5,-4.,2.6)),
 kick=P_((0,.12,2.66),(-10,0,24),(-4,0,-10),(4,0,-22),(10,0,6),(-1.55,.55,3.35),(1.20,-.70,3.30),(-.10,-1.75,1.55),(.48,.30,.64),hR=(20,0,0),hL=(-50,0,0),rR=(-34,0,6),rL=(0,0,20),plR=(-.6,-4.,3.4)),
 win=P_((0,0,2.62),(-2,0,6),(-3,0,2),(-9,0,3),(2,0,-8),(-1.66,-.45,4.62),(1.12,-.55,2.95),(-.80,.15,.64),(.80,.15,.64),hR=(0,108,0),hL=(-60,0,0),rR=(0,0,-16),rL=(0,0,16),paR=(-2.4,.9,2.6)))
CAM=dict(stand=(-24,4.),run=(-48,3.6),kick=(-40,3.),win=(14,3.2))
for loc,e,sz in(((-3,-7,9),420,5),((5,-5,6),240,5),((0,7,8),300,4),((-6,3,5),180,4)):
    d=bpy.data.lights.new('L','AREA'); d.energy=e; d.size=sz; o=bpy.data.objects.new('L',d); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector((0,0,3.5))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
sc.world=sc.world or bpy.data.worlds.new('W'); sc.world.use_nodes=True; b=sc.world.node_tree.nodes.get('Background'); b.inputs[0].default_value=(.62,.64,.68,1); b.inputs[1].default_value=.75
bpy.ops.mesh.primitive_plane_add(size=60); fl=bpy.context.object; fl.name='Studio_Floor'; m=bpy.data.materials.new('Studio'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.42,.44,.48,1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9; fl.data.materials.append(m)
c=bpy.data.cameras.new('C'); c.lens=62; co=bpy.data.objects.new('C',c); sc.collection.objects.link(co); sc.camera=co; sc.render.engine='CYCLES'; sc.cycles.samples=G.spp; sc.cycles.use_denoising=True; sc.render.resolution_x,sc.render.resolution_y=G.size; sc.view_settings.view_transform='Standard'
os.makedirs(G.out,exist_ok=True)
def run(f,T=16):
    a=2*math.pi*f/T; S=math.sin; C=math.cos
    def leg(p): return (-1.02*C(p)+.1,.64+.80*max(0,-S(p))**.9+.05*max(0,C(p))),-16*max(0,C(p))**3+72*S(math.pi*max(0,((p%(2*math.pi))-math.pi)/math.pi)**.55)
    (yr,zr),rr=leg(a); (yl,zl),rl=leg(a+math.pi); arm=lambda p:(.80*C(p)-.12,2.86+.34*max(0,-C(p)))
    (ar,hr),(al,hl)=arm(a),arm(a+math.pi)
    return P_((0,0,2.60+.10*C(2*a+.5)),(15,3*S(a),9*C(a)),(6,0,-5*C(a)),(4,0,-12*C(a)),(-19+3*C(2*a),0,8*C(a)),(-1.10+.18*max(0,-C(a)),ar,hr),(1.10-.18*max(0,C(a)),al,hl),(-.40,yr,zr),(.40,yl,zl),hR=(-45*max(0,-C(a)),0,0),hL=(-45*max(0,C(a)),0,0),rR=(rr,0,0),rL=(rl,0,0),plR=(-.5,-4.,2.),plL=(.5,-4.,2.))
if G.run:
    a0,b0=map(int,G.run.split(',')); co.data.lens=58
    for f in range(a0,b0): key(A,f+1,run(f),0)
    for f in range(a0,b0): sc.frame_set(f+1); follow(A); a=math.radians(-52); co.location=(15*math.sin(a),-15*math.cos(a),3.5); co.rotation_euler=(Vector((0,0,3.2))-co.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'{G.out}/r{f:02d}.png'; bpy.ops.render.render(write_still=True)
    sys.exit()
for k,(n,p) in enumerate(POSE.items()): key(A,1+k*20,p)
for k,n in enumerate(POSE):
    if G.only and n not in G.only.split(','): continue
    sc.frame_set(1+k*20); follow(A); a,h=CAM[n]; a=math.radians(a); co.location=(15*math.sin(a),-15*math.cos(a),h); co.rotation_euler=(Vector((0,0,3.25 if n!='win' else 3.55))-co.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'{G.out}/{n}.png'; bpy.ops.render.render(write_still=True); print('POSE',n)
if G.save: sc.frame_set(1); follow(A); bpy.ops.wm.save_as_mainfile(filepath=G.save)
