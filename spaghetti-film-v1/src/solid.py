"""Everything a noodle can bump into, for one pose: faces and hands as distance grids, sleeves, torso, bib, set wall. Shared by the pasta and by the contact check."""
import numpy as np,math,anim
from numba import njit
A=np.array; F=np.float32; SHP=(152,112,112); GS={}; BOX=anim.setboxes()
PROF=A([[-.7,.50,.40],[-.2,.55,.44],[.3,.575,.45],[.7,.575,.42],[.92,.535,.375],[1.04,.44,.32],[1.12,.32,.27],[1.17,.235,.225]])
def grid(n):
    if n not in GS:
        z=np.load(anim.R+f'cache/sdf_{n}.npz'); d=z['d'].astype(F)[:SHP[0],:SHP[1],:SHP[2]]; D=np.full(SHP,.5,F); D[:d.shape[0],:d.shape[1],:d.shape[2]]=d; GS[n]=(D,z['lo'].astype(float),float(z['h']))
    return GS[n]
def handR(h,i): return anim.basis(h[2],h[3])@np.diag([1.,1. if i==0 else -1.,1.])
def sleeve_r(P): s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; q=s/s[-1]; r=.185-.055*np.clip(q*1.15,0,1); r=r*np.sqrt(np.clip(1-(1-np.clip(s/.17,0,1))**2,.0004,1)); e=s[-1]-s; return np.where(e<.17,.143,r)+.012
def parts(s,spare=None):
    "list of (name, grid name, rotation, origin)"
    Rm,o=anim.headM(s); L=[('face','%s'%s['mouth'],Rm,o)]
    for i in(0,1): h=s['hands'][i]; L.append((f'hand{"LR"[i]}',f'hand_{h[0]}',handR(h,i),A(h[1],float)))
    if spare is None: spare=True
    if spare: m=dict(s['rackset'])[10]['mouth']; L.append(('spare face',m,anim.rot('z',anim.RYAW[10])@anim.rot('x',-s.get('yank',0)),anim.rackpos(10)))
    return L
LAST={}
def col(s,s0=None,t=1.,walls=True):
    "arrays for numba; with s0 the rigid parts are blended from pose s0 to pose s at time t"
    L=parts(s); key=tuple(p[1] for p in L)
    if LAST.get('k')!=key: LAST.update(k=key,g=np.stack([grid(n)[0] for n in key]))
    lo=np.stack([grid(n)[1] for n in key]); h=A([grid(n)[2] for n in key]); R=np.stack([p[2] for p in L]); O=np.stack([p[3] for p in L]).astype(float); AP=np.stack(anim.arms(s)); BM,BO=anim.bodyM(s); fl=anim.flats(s)
    if s0 is not None and t<1:
        L0=parts(s0); R=np.stack([ortho(a[2]*(1-t)+b*t) for a,b in zip(L0,R)]); O=np.stack([a[3] for a in L0])*(1-t)+O*t; AP=np.stack(anim.arms(s0))*(1-t)+AP*t; B0,b0=anim.bodyM(s0); BM=ortho(B0*(1-t)+BM*t); BO=b0*(1-t)+BO*t
    return (LAST['g'],lo,h,R,O,AP.astype(float).copy(),np.stack([sleeve_r(p) for p in AP]),BM.copy(),BO.astype(float).copy(),PROF,np.stack([f[0] for f in fl]),np.stack([f[1] for f in fl]).astype(float),A([b[0] for b in BOX]) if walls else np.zeros(0,int),np.stack([b[1] for b in BOX]),np.stack([b[2] for b in BOX]))
def ortho(M): U,_,V=np.linalg.svd(M); return U@V
@njit(cache=True,fastmath=True)
def tri(G,a,b,c):
    i,j,k=int(a),int(b),int(c); a-=i;b-=j;c-=k
    return ((G[i,j,k]*(1-a)+G[i+1,j,k]*a)*(1-b)+(G[i,j+1,k]*(1-a)+G[i+1,j+1,k]*a)*b)*(1-c)+((G[i,j,k+1]*(1-a)+G[i+1,j,k+1]*a)*(1-b)+(G[i,j+1,k+1]*(1-a)+G[i+1,j+1,k+1]*a)*b)*c
@njit(cache=True,fastmath=True)
def push(P,i,r,C):
    "move bead i out of every solid; returns True if it touched one"
    GD,GL,GH,GR,GO,AP,AR,BM,BO,PF,FR,FO,BS,BC,BH=C; hit=False
    for g in range(len(GH)):
        x,y,z=P[i,0]-GO[g,0],P[i,1]-GO[g,1],P[i,2]-GO[g,2]
        if x*x+y*y+z*z>1.7: continue
        R=GR[g]; h=GH[g]; a=(R[0,0]*x+R[1,0]*y+R[2,0]*z-GL[g,0])/h; b=(R[0,1]*x+R[1,1]*y+R[2,1]*z-GL[g,1])/h; c=(R[0,2]*x+R[1,2]*y+R[2,2]*z-GL[g,2])/h; n0,n1,n2=GD.shape[1:]
        if a<1 or b<1 or c<1 or a>=n0-2 or b>=n1-2 or c>=n2-2: continue
        G=GD[g]; d=tri(G,a,b,c)
        if d<r+(.010 if g==0 else 0.):
            u,v,w=tri(G,a+1,b,c)-tri(G,a-1,b,c),tri(G,a,b+1,c)-tri(G,a,b-1,c),tri(G,a,b,c+1)-tri(G,a,b,c-1); L=(u*u+v*v+w*w)**.5+1e-9; q=min(r+(.010 if g==0 else 0.)-d,.05)/L; u*=q;v*=q;w*=q; hit=True
            P[i,0]+=R[0,0]*u+R[0,1]*v+R[0,2]*w;P[i,1]+=R[1,0]*u+R[1,1]*v+R[1,2]*w;P[i,2]+=R[2,0]*u+R[2,1]*v+R[2,2]*w
    if P[i,2]<1.6 and P[i,1]>-.9 and P[i,1]<1.7 and abs(P[i,0])<1.6:
        for g in range(2):
            A_=AP[g]; m=1e9; jm=0
            for j in range(0,len(A_)):
                d=(P[i,0]-A_[j,0])**2+(P[i,1]-A_[j,1])**2+(P[i,2]-A_[j,2])**2
                if d<m: m=d; jm=j
            m=m**.5; q=AR[g,jm]+r-m
            if q>0: q/=m+1e-9; P[i,0]+=(P[i,0]-A_[jm,0])*q;P[i,1]+=(P[i,1]-A_[jm,1])*q;P[i,2]+=(P[i,2]-A_[jm,2])*q; hit=True
        x,y,z=P[i,0]-BO[0],P[i,1]-BO[1],P[i,2]-BO[2]; a=BM[0,0]*x+BM[1,0]*y+BM[2,0]*z; b=BM[0,1]*x+BM[1,1]*y+BM[2,1]*z; c=BM[0,2]*x+BM[1,2]*y+BM[2,2]*z
        if -.6<c<1.30:
            k=0
            while k<6 and PF[k+1,0]<c: k+=1
            t=min(1.,(c-PF[k,0])/(PF[k+1,0]-PF[k,0])); rx=PF[k,1]*(1-t)+PF[k+1,1]*t; ry=PF[k,2]*(1-t)+PF[k+1,2]*t
            if c>1.08: rx=max(rx,.30); ry=max(ry,.29)
            e=((a/rx)**2+(b/ry)**2)**.5+1e-9; w=1+(r+.02)/min(rx,ry); moved=False
            if e<w: a*=w/e; b*=w/e; moved=True
            v=(1.20-c)/1.02
            if 0<v<1 and b<0 and abs(a)<.13+.36*min(1.,v*1.5)**.7+.01:
                yb=-ry*max(1-(a/.60)**2,.05)**.5-.028-.03
                if b>yb-r: b=yb-r; moved=True
            if moved: P[i,0]=BO[0]+BM[0,0]*a+BM[0,1]*b+BM[0,2]*c; P[i,1]=BO[1]+BM[1,0]*a+BM[1,1]*b+BM[1,2]*c; P[i,2]=BO[2]+BM[2,0]*a+BM[2,1]*b+BM[2,2]*c; hit=True
    if FO[0,2]>-1.7 and FO[1,2]>-1.7 and P[i,1]>2.12 and P[i,1]<2.6 and P[i,2]>1.0 and P[i,2]<2.2:   # the notch in the sill
        if P[i,0]<1.25: P[i,0]=1.25
        if P[i,0]>1.60: P[i,0]=1.60
    if P[i,1]>1.95:
        for g in range(2):
            x,y,z=P[i,0]-FO[g,0],P[i,1]-FO[g,1],P[i,2]-FO[g,2]; R=FR[g]; a=R[0,0]*x+R[1,0]*y+R[2,0]*z; b=R[0,1]*x+R[1,1]*y+R[2,1]*z; c=R[0,2]*x+R[1,2]*y+R[2,2]*z
            if abs(b)>.3: continue
            for k in range(len(BS)):
                if BS[k]!=g: continue
                u,v,w=a-BC[k,0],b-BC[k,1],c-BC[k,2]; du,dv,dw=abs(u)-BH[k,0]-r-.012,abs(v)-BH[k,1]-r-.012,abs(w)-BH[k,2]-r-.012
                if du<0 and dv<0 and dw<0:
                    hit=True
                    if dw>=dv and dw>=du: c-=dw*(1 if w>0 else -1)
                    elif dv>=du: b-=dv*(1 if v>0 else -1)
                    else: a-=du*(1 if u>0 else -1)
            if hit: P[i,0]=FO[g,0]+R[0,0]*a+R[0,1]*b+R[0,2]*c; P[i,1]=FO[g,1]+R[1,0]*a+R[1,1]*b+R[1,2]*c; P[i,2]=FO[g,2]+R[2,0]*a+R[2,1]*b+R[2,2]*c
    return hit
@njit(cache=True,fastmath=True)
def relax(P,pin,r,n,k,C):
    "a tight noodle: pull straight, push out of solids, repeat"
    for it in range(n):
        for i in range(1,len(P)-1):
            if pin[i]>1: continue
            if pin[i]==0:
                for q in range(3): P[i,q]+=k*((P[i-1,q]+P[i+1,q])*.5-P[i,q])
            push(P,i,r,C)
