"""Clay sculpting: signed distance fields -> meshes in lib/. Every mouth is its own sculpt, like a real replacement-face kit.
python src/sculpt.py [name filter]"""
import numpy as np,sys,os,zlib
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
L=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../lib/')
F=np.float32
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
class G:
    def __init__(s,lo,hi,h):
        s.lo=np.array(lo,F); s.h=h; ax=[np.arange(a,b,h,dtype=F) for a,b in zip(lo,hi)]; s.ax=ax; s.X,s.Y,s.Z=np.meshgrid(*ax,indexing='ij',sparse=True)
    def ell(s,c,r,U=None):
        x,y,z=s.X-c[0],s.Y-c[1],s.Z-c[2]
        if U is not None: x,y,z=[x*u[0]+y*u[1]+z*u[2] for u in U]
        a=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2)+1e-6; b=np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2)+1e-6; return a*(a-1)/b
    def cap(s,a,b,ra,rb=None):
        a,b=np.array(a,F),np.array(b,F); d=b-a; x,y,z=s.X-a[0],s.Y-a[1],s.Z-a[2]; t=np.clip((x*d[0]+y*d[1]+z*d[2])/max(d@d,1e-9),0,1); return np.sqrt((x-t*d[0])**2+(y-t*d[1])**2+(z-t*d[2])**2)-(ra+t*((ra if rb is None else rb)-ra))
    def at(s,V,P,o=1): return map_coordinates(V,((P-s.lo)/s.h).T,order=o,mode='nearest')
    def mesh(s,V):
        v,f,n,_=marching_cubes(np.ascontiguousarray(V,F),0,allow_degenerate=False)
        e=np.eye(3); m=np.stack([map_coordinates(V,(v+e[k]).T,order=1,mode='nearest')-map_coordinates(V,(v-e[k]).T,order=1,mode='nearest') for k in range(3)],-1); m/=np.linalg.norm(m,axis=1)[:,None]+1e-9   # normals from the distance field: mesh normals are wrong on slivers, which left small pits in the clay
        return (v*s.h+s.lo).astype(F),f[:,::-1].astype(np.int32),m.astype(F)
rng0=np.random.default_rng(5); N0=[gaussian_filter(rng0.standard_normal((64,)*3).astype(F),q,mode='wrap') for q in (1.6,)]; N0=[n/n.std() for n in N0]
def big(v,f,n,k=260):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    e=np.r_[f[:,:2],f[:,1:]]; l=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(v),)*2),directed=False)[1]; ok=np.bincount(l)[l]>k; m=np.cumsum(ok)-1; f=f[ok[f].all(1)]; return v[ok],m[f].astype(np.int32),n[ok]
def noise(P,wl,seed=0): return map_coordinates(N0[0],(P/wl*4+np.array([seed*7.3,seed*3.1,seed*5.7])).T,order=1,mode='wrap')
def dents(P,N,n,seed,r=(.05,.11),d=.007,sel=None):
    "thumb presses: flat bottomed dimples with a slight raised lip"
    g=np.random.default_rng(seed); o=np.zeros(len(P),F); idx=np.arange(len(P)) if sel is None else np.where(sel)[0]
    for i in g.choice(idx,n):
        R=g.uniform(*r); q=np.linalg.norm(P-P[i],axis=1)/R; o-=d*g.uniform(.5,1)*(1/(1+q**6)-.45*np.exp(-((q-1.25)/.22)**2))
    return P+N*o[:,None]
def clay(P,N,seed,amp=.007,nd=22,**k): P=P+N*(amp*noise(P,.30,seed)+amp*.45*noise(P,.11,seed+1))[:,None]; return dents(P,N,nd,seed,**k)
# ---------------------------------------------------------------- mouths
D=dict(ex=2.,w=.19,hu=.006,hl=.006,c=.02,z0=-.31,jaw=0,ql=0,qr=0,smile=0,puck=0,skew=0,tong=0,lr=1,wave=0)
M={'rest':dict(c=.035,w=.20,smile=.25),'smile':dict(c=.085,w=.245,smile=.8),'grin':dict(c=.10,w=.285,hu=.022,hl=.115,smile=1.1,jaw=.03),'oh':dict(w=.085,hu=.055,hl=.075,c=0,jaw=.06,puck=.35),
 'open':dict(w=.18,hu=.09,hl=.16,c=.01,jaw=.15,tong=1,smile=.2),'huge':dict(w=.225,hu=.13,hl=.225,c=.0,jaw=.24,tong=1,smile=.2,z0=-.28),
 'chewA':dict(ql=.75,qr=.15,skew=.045,w=.15,c=.0,puck=.15),'chewB':dict(ql=.6,qr=.25,skew=.0,w=.13,c=-.02,jaw=.05,puck=.35),'chewC':dict(ql=.55,qr=.35,skew=-.035,w=.16,c=.02,jaw=.02,puck=.1),
 # lips made to measure: hold* close on eight strands in two rows, slB* on a round bundle of eight, slM on three, sl* on one
 'holdA':dict(ex=4.,w=.110,hu=.041,hl=.047,c=0,puck=.30,ql=.70,qr=.40,skew=.018,jaw=.02),'holdB':dict(ex=4.,w=.106,hu=.041,hl=.047,c=0,puck=.40,ql=.55,qr=.55,jaw=.06),'holdC':dict(ex=4.,w=.110,hu=.041,hl=.047,c=0,puck=.30,ql=.40,qr=.70,skew=-.018,jaw=.02),
 'slB0':dict(w=.076,hu=.071,hl=.071,c=0,puck=1,lr=1.1,ql=.55,qr=.55),'slB1':dict(w=.076,hu=.071,hl=.071,c=0,puck=.95,lr=1.1,ql=.85,qr=.85),'slB2':dict(w=.076,hu=.071,hl=.071,c=0,puck=.9,lr=1.1,ql=1.12,qr=1.12),'slM':dict(w=.051,hu=.047,hl=.047,c=0,puck=.95,lr=1.1,ql=1.12,qr=1.12),
 'sl0':dict(w=.031,hu=.028,hl=.028,c=0,puck=1,lr=1.1),'sl1':dict(w=.031,hu=.028,hl=.028,c=0,puck=1,lr=1.1,ql=.38,qr=.38),'sl2':dict(w=.031,hu=.028,hl=.028,c=0,puck=1,lr=1.1,ql=.75,qr=.75),'sl3':dict(w=.031,hu=.028,hl=.028,c=0,puck=.95,lr=1.1,ql=1.10,qr=1.10),
 'grinM':dict(c=.07,w=.21,hu=.030,hl=.075,smile=.65,jaw=.04),
 'stuffed':dict(ql=1.15,qr=1.15,w=.12,c=-.02,puck=.35),'stuffB':dict(ql=.75,qr=.95,w=.13,c=.0,puck=.3,skew=.02),'worry':dict(w=.17,c=-.035,wave=.012),'gulp':dict(ql=.35,qr=.35,w=.13,c=-.03,puck=.2,jaw=-.02),'chewgrin':dict(ql=.5,qr=.5,c=.075,w=.21,smile=.7)}
EYE=np.array([.195,-.41,.13]); ER=.138
TEETH=('grin','grinM','open','huge')
def head(name,boil=0):
    p={**D,**M[name]}; g=G((-.95,-.88,-1.02),(.95,.68,.88),.0125); X,Y,Z=g.X,g.Y,g.Z; j=p['jaw']; s_=p['smile']; sk=p['skew']
    H=g.ell((0,.05,.20),(.50,.535,.56)); H=smin(H,g.ell((sk*.6,-.02,-.30-j*.6),(.435-j*.15,.44,.40)),.18); H=smin(H,g.ell((sk,-.30,-.60-j),(.17,.15,.12)),.12)
    H=smin(H,g.cap((-.27,-.40,.335),(.27,-.40,.335),.075),.10)
    for s,q in((-1,p['ql']),(1,p['qr'])):
        H=smin(H,g.ell((s*(.275+.02*s_),-.285-.025*s_,-.12+.035*s_),(.17+.025*s_,.14+.025*s_,.14+.015*s_)),.13)
        if q>0: H=smin(H,g.ell((s*(.30+.13*q),-.25+.02*q,-.30),(.17+.17*q,.17+.14*q,.17+.12*q)),.14)
        u=(s*.66,.75,0);n=(s*.75,-.66,0);U=(u,(0,0,1),n);c=np.array([s*.475,.06,.02])+.13*np.array(u)
        e=smin(g.ell(c,(.17,.25,.058),U),g.ell(c+np.array([-.03*s,-.03,-.2]),(.075,.075,.05),U),.05); cc=c+.052*np.array(n); e=smax(e,-smin(g.ell(cc+np.array([0,0,.03]),(.105,.165,.05),U),g.ell(cc-.05*np.array(u)-np.array([0,0,.03]),(.06,.08,.075),U),.03),.03)
        a=[c+.045*np.array(n)+np.array(u)*.035*np.cos(t)+np.array([0,0,.02+.10*np.sin(t)]) for t in np.linspace(-1.2,1.3,6)]
        for k in range(5): e=smin(e,g.cap(a[k],a[k+1],.017),.02)
        H=smin(H,e,.035)
    zn=-.075; H=smin(H,g.cap((0,-.47,.19),(0,-.60,zn+.02),.052,.088),.07); H=smin(H,g.ell((0,-.635,zn),(.118,.10,.092)),.05)
    for s in(-1,1): H=smin(H,g.ell((s*.112,-.565,zn-.015),(.072,.085,.066)),.03); H=smax(H,-g.ell((s*.062,-.625,zn-.082),(.036,.052,.035)),.02)
    for s in(-1,1):
        e=EYE*[s,1,1]; H=smax(H,-g.ell(e,(ER+.012,)*3),.035); d=g.ell(e,(ER,)*3); H=smin(H,smax(np.abs(d-.014)-.015,(Z-e[2])+.082-.022*s_-2.6*(X-e[0])**2,.022),.03)
    w,z0,c=p['w'],p['z0']-j*.35,p['c']; q=np.linspace(-1,1,90); arc=(1-np.abs(q)**p['ex'])**.6; pk=p['puck']
    mid=z0+c*q**2+p['wave']*np.sin(q*7); zu,zl=mid+p['hu']*arc,mid-p['hl']*arc; xs=sk+w*q
    H=smin(H,g.ell((sk,-.40-.05*pk,z0),(.20,.135+.035*pk,.15+j*.3)),.10)
    for s in(-1,1):   # laugh lines
        a=np.array([s*.165,0,zn+.0]);b=np.array([sk+s*(w+.085),0,z0+c+.02]); m=(a+b)/2+np.array([s*.03,0,.01]); T=np.array([(1-t)**2*a+2*t*(1-t)*m+t*t*b for t in np.linspace(0,1,24)]); d2=cKDTree(T[:,[0,2]]).query(np.stack(np.broadcast_arrays(X[:,0,:],Z[:,0,:]),-1).reshape(-1,2))[0].reshape(X.shape[0],1,-1)
        dep=.010+.014*min(s_,1.1); H=np.where(Y<0,smax(H,-(np.sqrt(d2**2+(H*.9)**2)-dep),.03),H)
    pts=np.r_[np.c_[xs,zu],np.c_[xs,zl][::-1]]; XZ=np.stack(np.broadcast_arrays(X[:,0,:],Z[:,0,:]),-1).reshape(-1,2); d2=cKDTree(pts).query(XZ)[0]
    qx=np.clip((XZ[:,0]-sk)/w,-1,1); ins=(np.abs(XZ[:,0]-sk)<w)&(XZ[:,1]<np.interp(qx,q,zu))&(XZ[:,1]>np.interp(qx,q,zl)); m2=np.where(ins,-d2,d2).reshape(X.shape[0],1,-1).astype(F); front=Y<-.05
    H0=H.copy(); lowr=1/(1+np.exp(-(z0+c*.3-Z)/.01)); rl=(.027+.011*lowr)*p['lr']*(1-.25*min(s_,1)); closed=p['hu']+p['hl']<.02; lip=np.where(front,np.sqrt(np.abs(m2)**2+((H-.004-.032*pk)*.85)**2)-rl,1.); 
    if closed:   # shut lips are two soft rolls that meet in one crease
        tp=1-.5*q**4; roll=[]
        for o_,r_ in((.0205,.0240),(-.0245,.0305)): d_,k_=cKDTree(np.c_[xs,mid+o_*tp]).query(XZ); sh=(X.shape[0],1,-1); roll.append(np.where(front,np.sqrt(d_.reshape(sh)**2+((H0-.003-.032*pk)*.85)**2)-(r_*tp)[k_].reshape(sh),1.))
        lip=smin(roll[0],roll[1],.008).astype(F); line=cKDTree(np.c_[xs,mid]).query(XZ)[0].reshape(X.shape[0],1,-1).astype(F)
    H=smin(H,lip,.016)
    if closed: H=np.where(front,smax(H,-(np.sqrt(line**2+((H0-.012-.02*pk)*.8)**2)-.0095),.006),H).astype(F)
    else: H=np.where(front,smax(H,-np.maximum(m2,-H0-.30),.012),H)
    tn=np.full_like(H,1.)
    if p['tong']: ys=g.ax[1][np.argmax(H0[np.argmin(abs(g.ax[0]-sk)),:,np.argmin(abs(g.ax[2]-(z0-.05)))]<0)]; tn=g.ell((sk,ys+.20,z0-p['hl']*.80),(w*.66,.15,.07)); tn=np.maximum(tn,.0-(np.sqrt((X-sk)**2+(Z-(z0-p['hl']*.80+.085))**2)-.022)); H=smin(H,tn,.012)
    v,f,n=g.mesh(H); sd=zlib.crc32(name.encode())%99
    lm=np.clip(1-g.at(lip,v)/.014,0,1); inner=np.clip(-(g.at(np.broadcast_to(m2,H.shape),v))/.012,0,1)*np.clip((-g.at(H0,v)-.012)/.02,0,1)*(v[:,1]<-.05); tm=np.clip(1-g.at(tn,v)/.012,0,1)
    if closed: inner=.75*np.clip(1.25-g.at(np.broadcast_to(line,H.shape),v)/.0095,0,1)*(v[:,1]<-.05)*(g.at(H0,v)>-.05)
    mz=(v[:,1]<0)&(v[:,2]<-.02)&(np.abs(v[:,0])<.75); v2=clay(v,n,3); v2=np.where((inner>.3)[:,None],v,v2); keep=np.exp(-((np.abs(v[:,0])-EYE[0])**2+(v[:,2]-EYE[2])**2)/.19**2*1.0)*(v[:,1]<-.2); v2=v+(v2-v)*(1-.9*keep)[:,None]
    v2=dents(v2,n,7,100+boil*17+sd,r=(.045,.09),d=.005,sel=mz&(inner<.1))+n*(.0022*noise(v,.16,30+boil*5+sd))[:,None]*(1-keep)[:,None]
    out=dict(v=v2.astype(F),f=f,col=np.c_[lm,inner,tm,mz*1.].astype(F))
    # teeth
    if name in TEETH:   # a pursed mouth never has teeth
        zt=np.interp(np.clip((X-sk)/w,-1,1),q,zu); T=np.maximum(np.maximum(np.abs(H0+.062)-.030,np.abs(Z-(zt-.012))-(.062 if name=='grin' else .05)),np.abs(X-sk)-w*1.02)
        gx=(X-sk)/.066; gr=np.abs(gx-np.round(gx))*.066 if 1 else 0; gr=np.abs(((X-sk)/.068)-np.round((X-sk)/.068))*.068; T=np.where(front,smax(T,-(np.sqrt(gr**2+(H0+.028)**2)-.011),.012),1.); T=T-.006; a,b,c_=g.mesh(T); a=a+c_*(.0025*noise(a,.08,2))[:,None]; out.update(tv=a.astype(F),tf=b)
    # moustache and goatee: a thin sheet of dark clay pressed on around the mouth
    mw=max(w,.12)*.66+.085; ztop=max(np.interp(0,q,zu)+.082,z0+.09); t=np.linspace(-1,1,60); mx=sk*.6+mw*t; mzc=ztop-.055*np.abs(t)**2.2+c*.75*t**2+.010*(1-np.exp(-(t/.09)**2)); zb=zl.min()-.15
    side=[np.c_[np.linspace(s*mw+sk*.6,s*.135+sk,20),np.linspace(mzc[0],zb,20)]+np.c_[s*(.035+.026*closed)*np.sin(np.linspace(0,np.pi,20)),np.zeros(20)] for s in(-1,1)]
    A=cKDTree(np.c_[mx,mzc]).query(XZ)[0]-.027*(1-.45*np.abs(np.clip((XZ[:,0]-sk*.6)/mw,-1,1))); B=np.minimum(*[cKDTree(k).query(XZ)[0] for k in side])-.0125; gx,gz=XZ[:,0]-sk,XZ[:,1]-(zb-.02); C=(np.sqrt((gx/.125)**2+(gz/.082)**2)-1)*.08; S=np.hypot(gx*1.1,XZ[:,1]-(zl.min()-.085))-.026
    R=smin(smin(smin(A,B,.02),C,.03),S,.03).reshape(X.shape[0],1,-1).astype(F); W=np.where(front&(Y<-.12),smax(np.broadcast_to(R,H.shape),np.abs(H-.002)-.018,.018),1.); W=smax(W,-(lip-.012),.010); a,b,c_=big(*g.mesh(W)); a=a+c_*(.0025*noise(a,.10,4+boil))[:,None]; out.update(bv=a.astype(F),bf=b)
    if boil==0:   # the same solid, kept for the pasta to collide with
        ky,kz=int((.50+.88)/g.h),int((.36+1.02)/g.h); np.savez(L+f'../cache/sdf_{name}.npz',d=np.minimum(H,W)[:,:ky,:kz].astype(np.float16),lo=g.lo,h=g.h)
    if name=='rest' and boil==0: ip=np.argmax(H<0,axis=1); np.savez(L+'front.npz',y=np.where((H<0).any(1),g.ax[1][ip]-g.h*np.clip(np.take_along_axis(H,ip[:,None],1)[:,0]/(np.take_along_axis(H,ip[:,None],1)[:,0]-np.take_along_axis(H,np.maximum(ip-1,0)[:,None],1)[:,0]-1e-6),0,1),0.).astype(F),x=g.ax[0],z=g.ax[2])
    iy=np.argmin(abs(g.ax[0]-sk)),slice(None),np.argmin(abs(g.ax[2]-z0)); out['mouth']=np.array([sk,g.ax[1][np.argmax(H0[iy]<0)]-.03*pk,z0],F)
    np.savez(L+f'head_{name}_{boil}.npz',**out); print(name,boil,len(v),flush=True)
def hair():
    g=G((-.72,-.72,-.35),(.72,.78,1.0),.011); X,Y,Z=g.X,g.Y,g.Z; H=g.ell((0,.05,.20),(.50,.535,.56)); top=smin(g.ell((0,.05,.215),(.532,.568,.585)),g.ell((0,.06,.36),(.475,.51,.485)),.08)
    line=.535-.20*np.clip((np.abs(X)-.30)/.13,0,1)**1.0; side=np.where(Y>-.31+0*X,-.12+.0*X,line); fr=line+(-.30-line)*np.clip((Y+.33)/.06,0,1); ear=np.sqrt((Y-.10)**2+(Z-.0)**2)-.30
    W=smax(top,fr-Z,.02); W=np.maximum(W,-(H+.02)); W=smax(W,np.where(np.abs(X)>.36,-ear,-1.).astype(F),.02); v,f,n=g.mesh(W); v=v+n*(.007*noise(v,.055,8)+.006*noise(v,.2,2))[:,None]; np.savez(L+'hair.npz',v=v.astype(F),f=f)
def small():
    g=G((-.2,-.2,-.2),(.2,.2,.2),.0065); d=g.ell((0,0,0),(ER+.020,)*3); W=smax(np.abs(d+.004)-.013,-g.Z+.0,.012); v,f,n=g.mesh(W); v=clay(v,n,9,.0025,6,d=.003); np.savez(L+'lid.npz',v=v.astype(F),f=f)
    for i in range(2):
        g=G((-.22,-.1,-.12),(.22,.1,.12),.007); pts=[(-.150,.010,-.012),(-.085,-.004,.014),(.01,-.010,.030),(.10,.004,.018),(.160,.035,-.022)]; rr=[.028,.036,.036,.030,.017]; W=np.full((len(g.ax[0]),len(g.ax[1]),len(g.ax[2])),9.,F)
        for k in range(4): W=smin(W,g.cap(pts[k],pts[k+1],rr[k],rr[k+1]),.012)
        v,f,n=g.mesh(W); v=v+n*(.006*noise(v,.06,i+3))[:,None]; v[:,1]*=.75; np.savez(L+f'brow{i}.npz',v=v.astype(F),f=f)
    for i in range(3):
        g=G((-.2,-.2,-.2),(.2,.2,.2),.008); v,f,n=g.mesh(g.ell((0,0,0),(.135,.135,.125))+0*g.X); v=v+n*(.012*noise(v,.12,i)+.009*noise(v,.045,i+4)+.004*noise(v,.025,i+9))[:,None]; np.savez(L+f'ball{i}.npz',v=v.astype(F),f=f)
    for i in range(4):
        g=G((-.12,-.12,-.1),(.12,.12,.34),.006); a=.02*np.sin(i*2.1); W=smin(g.ell((0,0,.02),(.048,.048,.06)),g.cap((0,0,.05),(a,.01*np.cos(i*3),.17+.03*(i%2)),.040,.005),.03); v,f,n=g.mesh(W); np.savez(L+f'flame{i}.npz',v=v.astype(F),f=f)
HP={'grip':dict(c=(78,95,60),sp=0,th=1),'open':dict(c=(6,10,8),sp=11,th=0),'relax':dict(c=(24,30,22),sp=5,th=.3),'flat':dict(c=(9,14,-16),sp=9,th=.1),'point':dict(c=(78,95,60),sp=0,th=1,idx=1),'fist':dict(c=(82,98,66),sp=0,th=1)}
def hand(name,boil=0):
    p=HP[name]; g=G((-.16,-.42,-.42),(.82,.46,.30),.0095); W=smin(g.cap((-.12,0,0),(.06,0,0),.092,.085),g.ell((.18,0,-.005),(.185,.175,.078)),.07)
    for i,y in enumerate((-.128,-.045,.042,.125)):
        c=np.radians(np.array(p['c'])*(1+.05*np.sin(i*2.3))); 
        if p.get('idx') and i==3: c=np.radians([2,4,3])
        sp=np.radians(p['sp']*(i-1.5)); P=np.array([.285+.016*(1-abs(i-1.7)),y,.004]); a=0; r=.053-.006*(i==0); ln=np.array([.125,.095,.07])*(1.03 if i in(1,2) else .9)
        pts=[P.copy()]; 
        for k in range(3): a+=c[k]; P=P+ln[k]*np.array([np.cos(a)*np.cos(sp),np.cos(a)*np.sin(sp),-np.sin(a)]); pts.append(P.copy())
        d=smin(smin(g.cap(pts[0],pts[1],r,r*.97),g.cap(pts[1],pts[2],r*.97,r*.93),.012),g.cap(pts[2],pts[3],r*.93,r*.86),.012); d=smin(d,g.ell(pts[0],(.062,.052,.058)),.03); W=smin(W,d,.022)
    t=p['th']; A=np.array([.06,.13,-.015]); B0,C0,E0=np.array([.15,.235,-.03]),np.array([.245,.285,-.045]),np.array([.32,.30,-.055]); B1,C1,E1=np.array([.15,.215,-.09]),np.array([.25,.19,-.175]),np.array([.32,.10,-.215]); B,C,E=[a*(1-t)+b*t for a,b in((B0,B1),(C0,C1),(E0,E1))]
    d=smin(smin(g.cap(A,B,.07,.062),g.cap(B,C,.06,.056),.02),g.cap(C,E,.056,.046),.015); W=smin(W,d,.03); boil or np.savez(L+f'../cache/sdf_hand_{name}.npz',d=W.astype(np.float16),lo=g.lo,h=g.h); v,f,n=g.mesh(W); v=clay(v,n,20+boil*0,.005,14,r=(.03,.06),d=.005); v=dents(v,n,5,60+boil,r=(.03,.05),d=.004); np.savez(L+f'hand_{name}_{boil}.npz',v=v.astype(F),f=f,col=np.zeros((len(v),4),F)); print('hand',name,len(v),flush=True)
if __name__=='__main__':
    from multiprocessing import Pool
    flt=sys.argv[1] if len(sys.argv)>1 else ''
    with Pool(6) as P:
        J=[P.apply_async(head,(n,b)) for n in M for b in(0,1,2) if flt in 'head_'+n]+[P.apply_async(hand,(n,b)) for n in HP for b in(0,1) if flt in 'hand_'+n]+([P.apply_async(hair),P.apply_async(small)] if flt in 'hair small' else [])
        for q in J: q.get()
