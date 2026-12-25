"""pose_sheet.py <hero.blend> <id> <out_prefix> <Move:frame,...> [azimuth] : pictures of a hero in his moves, on his own skeleton"""
import bpy,sys,os,json,math,numpy as np; from mathutils import Quaternion,Matrix,Vector
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import moves as MV
src,k,out,what=sys.argv[1:5]; az=float((sys.argv[5:] or ['0'])[0]); bpy.ops.wm.open_mainfile(filepath=src); sc=bpy.context.scene; A=next(o for o in bpy.data.objects if o.type=='ARMATURE'); size=A.scale[0]
J={a:np.array(b) for a,b in json.loads(A['joints']).items()}; names=[b.name for b in A.data.bones]; par={b.name:(b.parent.name if b.parent else None) for b in A.data.bones}
def weights():
    V=[];I=[];W=[]
    for o in bpy.data.objects:
        if o.type!='MESH' or not o.vertex_groups or not len(o.data.vertices): continue
        n=len(o.data.vertices); v=np.empty(n*3,'f4'); o.data.vertices.foreach_get('co',v); w=np.zeros((n,len(names)),'f4'); g=[names.index(q.name) for q in o.vertex_groups]; st=max(1,n//4000)
        for i in range(0,n,st):
            for q in o.data.vertices[i].groups: w[i,g[q.group]]=q.weight
        w=w[::st]; ix=np.argsort(-w,1)[:,:4]; V.append(v.reshape(-1,3)[::st]); I.append(ix); W.append(np.take_along_axis(w,ix,1))
    return np.concatenate(V),np.concatenate(I),np.concatenate(W)
P=MV.outline(names,J,par,*weights()); M=MV.sample(k,J,P,names,par); print({n:(len(m['q']),{a:b for a,b in m.items() if a not in('q','p')}) for n,m in M.items()})
def pose(m,i):
    q,p=m['q'][i],m['p'][i]
    for j,n in enumerate(names):
        b=A.pose.bones[n]; [b.constraints.remove(c) for c in list(b.constraints)]; r=b.bone.matrix_local.to_quaternion(); b.rotation_mode='QUATERNION'; b.rotation_quaternion=r.inverted()@Quaternion((q[j][3],*q[j][:3]))@r
        if n=='root': b.location=b.bone.matrix_local.to_3x3().inverted()@Vector(p)
if __name__=='__main__':
    sc.render.engine='CYCLES'; sc.cycles.samples=int(os.environ.get('SPP','4')); sc.cycles.use_denoising=True; r=sc.render; PX=int(os.environ.get('PX','360')); r.resolution_x,r.resolution_y=PX,round(PX*400/360); r.film_transparent=True; r.resolution_percentage=100
    cam=bpy.data.cameras.new('C'); co=bpy.data.objects.new('C',cam); sc.collection.objects.link(co); sc.camera=co; cam.type='ORTHO'; cam.ortho_scale=8.6*size/.9; a=math.radians(az); co.location=(math.sin(a)*24,-math.cos(a)*24,3.4*size); co.rotation_euler=(math.pi/2,0,a)
    print('lights',[o.name for o in bpy.data.objects if o.type=='LIGHT'],'world',sc.world and sc.world.name)
    if not any(o.type=='LIGHT' for o in bpy.data.objects): l=bpy.data.lights.new('S','SUN'); l.energy=3.2; wd=bpy.data.worlds.new('W'); wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(.75,.82,1,1); wd.node_tree.nodes['Background'].inputs[1].default_value=.75; sc.world=wd; o=bpy.data.objects.new('S',l); o.rotation_euler=(.7,.2,a-.5); sc.collection.objects.link(o)
    for i,w in enumerate(what.split(',')):
        n,f=w.split(':'); f=int(f); pose(M[n],f); bpy.context.view_layer.update(); hp=(A.matrix_world@A.pose.bones['chest'].head) if n[:4]=='Dive' else Vector((0,0,0)); co.location.x=math.sin(a)*24+hp.x*abs(math.cos(a)); co.location.z=(hp.z+1.2) if n[:4]=='Dive' else 3.4*size; r.filepath=f'{out}{i:02d}.png'; bpy.ops.render.render(write_still=True)
