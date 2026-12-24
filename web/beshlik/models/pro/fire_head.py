# Fire's face surface measured from the sheet: front widths, side profile, depth of the cheeks
nd_=sheet_paint.nd; FY=CY-6 # the side view of this sheet stands 6 px further left than Ice's
MS=np.array([(150,5,486,504),(160,14,458,508),(180,32,424,530),(200,51,407,546),(220,65,395,557),(240,75,389,564),(260,83,384.5,566),(280,87,382.5,564),(300,87,384,558),(318,86,388.5,550),(330,83,394,542),(345,78,395.5,532),(355,73,397.5,524),(365,64,402,514),(373,52,407,505),(379,34,412,480),(383,12,418,448)],'f8'); NP,NT=300,640
fp_=PchipInterpolator(MS[:,0],MS[:,1:]); fp=lambda p:fp_(np.clip(p,150,383)); Gs=PchipInterpolator([0,.05,.17,.35,.56,.71,.80,.92,.98,1.],[0,.022,.115,.27,.44,.58,.675,.82,.92,1.]); sm_=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1))
def face_y(x,py,off=0.):
    x=np.asarray(x,'f8')-CX; py=np.asarray(py,'f8'); q=fp(py); s=np.clip(np.abs(x)/q[...,0],0,1); mid=(q[...,1]+q[...,2])/2; g=(1-np.sqrt(1-s*s)); k=sm_((py-236)/44); g=g*(1-k)+Gs(np.clip(np.sqrt(s*s+.0081)-.09*(1-s),0,1))*k; return q[...,1]+(mid-q[...,1])*g-FY-off-5.2*np.exp(-(x/9.)**2-((py-341.)/6.)**2)
