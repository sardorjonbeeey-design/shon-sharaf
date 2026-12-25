import bpy,pickle,numpy as np
S='/tmp/claude-0/s/263859103369/scratchpad/mocap/';out={}
Q=np.array([[1,0,0],[0,0,1],[0,-1,0]],float)   # z-up to y-up
K='hip abdomen chest neck head rCollar rShldr rForeArm rHand lCollar lShldr lForeArm lHand rThigh rShin rFoot lThigh lShin lFoot'.split()
for f in '09_01 09_05 11_01 10_06 140_06 143_07 140_03 127_05'.split():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=S+f+'.fbx')
    A=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; a,b=map(int,A.animation_data.action.frame_range); sc=bpy.context.scene; W=np.array(A.matrix_world.to_3x3());
    un=lambda M:(lambda U,_,V:U@V)(*np.linalg.svd(np.array(M)))
    rest={k:un(W@np.array(A.data.bones[k].matrix_local.to_3x3())) for k in K}; rd={k:Q@(W@np.array((A.data.bones[k].tail_local-A.data.bones[k].head_local))) for k in K}
    R=[];P=[]
    for t in range(a,b+1):
        sc.frame_set(t); R.append([Q@(un(W@np.array(A.pose.bones[k].matrix.to_3x3()))@rest[k].T)@Q.T for k in K]); P.append([Q@np.array(A.matrix_world@A.pose.bones[k].head) for k in K])
    out[f]=dict(R=np.array(R),P=np.array(P),K=K,rd=rd); print(f,np.array(R).shape,{k:np.round(rd[k]/np.linalg.norm(rd[k]),2).tolist() for k in('lShldr','rShldr','lThigh','lFoot','head')})
pickle.dump(out,open(S+'rot.pkl','wb'))
