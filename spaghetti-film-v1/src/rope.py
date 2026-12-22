"""Cooked spaghetti: position based ropes with contact and friction, in numba. 1 unit = 10 cm of set."""
import numpy as np
from numba import njit
from solid import push
RAD=.0225; SP=.042
PR=np.array([0,.40,.50,.60,.72,.86,.90]); PZ=np.array([.030,.030,.040,.085,.145,.170,.168])
@njit(cache=True,fastmath=True)
def pz(r):
    if r>.92: return 0.
    for k in range(6):
        if r<PR[k+1]: t=(r-PR[k])/(PR[k+1]-PR[k]); return PZ[k]*(1-t)+PZ[k+1]*t
    return PZ[6]
@njit(cache=True,fastmath=True)
def step(X,V,W,nx,sid,RL,B,BV,BW,cx,cy,n,dt,g,damp,mu,bend,caps,C,solid,RC=99.,free=-1):
    """X pos, V vel, W inverse mass (0 = held by the animator), nx index of the next bead (-1 = end), B balls xyzr, caps: moving fork tines [ax ay az bx by bz r]"""
    N=len(X); P=np.empty_like(X); cell=.05; H=1<<15; head=np.empty(H,np.int64); nxt=np.empty(N,np.int64); D=2*RAD
    for it in range(n):
        for i in range(N):
            if W[i]>0:
                V[i,2]-=g*dt
                for k in range(3): V[i,k]*=damp
                s=(V[i,0]**2+V[i,1]**2+V[i,2]**2)**.5
                if s>9.:
                    for k in range(3): V[i,k]*=9./s
            for k in range(3): P[i,k]=X[i,k]+V[i,k]*dt
        for b in range(len(B)):
            if BW[b]>0: BV[b,2]-=g*dt
            for k in range(3): BV[b,k]*=damp*.985; B[b,k]+=BV[b,k]*dt
        if it%3==0:
            head[:]=-1
            for i in range(N): h=(int(np.floor(P[i,0]/cell))*73856093^int(np.floor(P[i,1]/cell))*19349663^int(np.floor(P[i,2]/cell))*83492791)&(H-1); nxt[i]=head[h]; head[h]=i
        for sw in range(2):
            for q in range(N):
                i=q if sw==0 else N-1-q; j=nx[i]
                if j<0: continue
                w=W[i]+W[j]
                if w>0:
                    d0,d1,d2=P[j,0]-P[i,0],P[j,1]-P[i,1],P[j,2]-P[i,2]; L=(d0*d0+d1*d1+d2*d2)**.5+1e-9; c=(L-RL[i])/L/w
                    P[i,0]+=W[i]*c*d0;P[i,1]+=W[i]*c*d1;P[i,2]+=W[i]*c*d2;P[j,0]-=W[j]*c*d0;P[j,1]-=W[j]*c*d1;P[j,2]-=W[j]*c*d2
                k=nx[j]
                if k<0 or RL[i]!=SP or RL[j]!=SP: continue
                w=W[i]+W[k]
                if w>0:
                    d0,d1,d2=P[k,0]-P[i,0],P[k,1]-P[i,1],P[k,2]-P[i,2]; L=(d0*d0+d1*d1+d2*d2)**.5+1e-9
                    if L<1.93*SP: c=bend*(L-1.93*SP)/L/w; P[i,0]+=W[i]*c*d0;P[i,1]+=W[i]*c*d1;P[i,2]+=W[i]*c*d2;P[k,0]-=W[k]*c*d0;P[k,1]-=W[k]*c*d1;P[k,2]-=W[k]*c*d2
        for i in range(N):
            a0,a1,a2=int(np.floor(P[i,0]/cell)),int(np.floor(P[i,1]/cell)),int(np.floor(P[i,2]/cell))
            for u in range(-1,2):
                for v in range(-1,2):
                    for z in range(-1,2):
                        j=head[((a0+u)*73856093^(a1+v)*19349663^(a2+z)*83492791)&(H-1)]
                        while j>=0:
                            if j>i and not(sid[i]==sid[j] and abs(i-j)<3):
                                d0,d1,d2=P[j,0]-P[i,0],P[j,1]-P[i,1],P[j,2]-P[i,2]; q2=d0*d0+d1*d1+d2*d2; w=W[i]+W[j]
                                if q2<D*D and w>0:
                                    L=q2**.5+1e-9; c=(L-D)/L/w*.8; P[i,0]+=W[i]*c*d0;P[i,1]+=W[i]*c*d1;P[i,2]+=W[i]*c*d2;P[j,0]-=W[j]*c*d0;P[j,1]-=W[j]*c*d1;P[j,2]-=W[j]*c*d2
                                    e0,e1,e2=d0/L,d1/L,d2/L; r0,r1,r2=(P[j,0]-X[j,0])-(P[i,0]-X[i,0]),(P[j,1]-X[j,1])-(P[i,1]-X[i,1]),(P[j,2]-X[j,2])-(P[i,2]-X[i,2]); s=r0*e0+r1*e1+r2*e2; f=mu/w; r0-=s*e0;r1-=s*e1;r2-=s*e2
                                    P[i,0]+=W[i]*f*r0;P[i,1]+=W[i]*f*r1;P[i,2]+=W[i]*f*r2;P[j,0]-=W[j]*f*r0;P[j,1]-=W[j]*f*r1;P[j,2]-=W[j]*f*r2
                            j=nxt[j]
            if W[i]<=0: continue
            for b in range(len(B)):
                d0,d1,d2=P[i,0]-B[b,0],P[i,1]-B[b,1],P[i,2]-B[b,2]; L=(d0*d0+d1*d1+d2*d2)**.5+1e-9; q=B[b,3]+RAD-L
                if q>0:
                    e0,e1,e2=d0/L,d1/L,d2/L; s=.75; P[i,0]+=e0*q*s;P[i,1]+=e1*q*s;P[i,2]+=e2*q*s
                    if BW[b]>0: s=.05; B[b,0]-=e0*q*s;B[b,1]-=e1*q*s;B[b,2]-=e2*q*s; BV[b,0]-=e0*q*s/dt*.4;BV[b,1]-=e1*q*s/dt*.4;BV[b,2]-=e2*q*s/dt*.4
            for c in range(len(caps)):
                a=caps[c]; b0,b1,b2=a[3]-a[0],a[4]-a[1],a[5]-a[2]; t=((P[i,0]-a[0])*b0+(P[i,1]-a[1])*b1+(P[i,2]-a[2])*b2)/(b0*b0+b1*b1+b2*b2); t=min(1.,max(0.,t)); d0,d1,d2=P[i,0]-a[0]-t*b0,P[i,1]-a[1]-t*b1,P[i,2]-a[2]-t*b2; L=(d0*d0+d1*d1+d2*d2)**.5+1e-9; q=a[6]+RAD-L
                if q>0: P[i,0]+=d0/L*q;P[i,1]+=d1/L*q;P[i,2]+=d2/L*q
            if solid and push(P,i,RAD,C):
                for k in range(3): P[i,k]-=(P[i,k]-X[i,k])*.12
            r=((P[i,0]-cx)**2+(P[i,1]-cy)**2)**.5
            if RC<9. and sid[i]!=free:
                rc=max(.17,RC-.80*max(0.,P[i,2]-.16)) if RC>.59 else RC
                if r>rc: P[i,0]=cx+(P[i,0]-cx)*rc/r; P[i,1]=cy+(P[i,1]-cy)*rc/r
            if r<.90: f=pz(r)+RAD
            elif P[i,1]>.78 or P[i,1]<-1.13: f=-9.
            else: f=max(.020,.168*(1.-(r-.90)/.09))+RAD
            if f<-8 and P[i,2]<0 and P[i,2]>-.15 and P[i,1]<.82 and P[i,1]>0: P[i,1]=.82
            if P[i,2]<f:
                P[i,2]=f; k=.55 if r<.9 else .30; P[i,0]-=(P[i,0]-X[i,0])*k; P[i,1]-=(P[i,1]-X[i,1])*k
                if .5<r<.86 and sid[i]!=free: P[i,0]-=(P[i,0]-cx)/r*.0009; P[i,1]-=(P[i,1]-cy)/r*.0009
        for b in range(len(B)):
            if BW[b]<=0: continue
            r=((B[b,0]-cx)**2+(B[b,1]-cy)**2)**.5; f=pz(r)+B[b,3]*.96
            if B[b,2]<f: B[b,2]=f; BV[b,2]=0; BV[b,0]*=.9;BV[b,1]*=.9
            if .4<r<.9: BV[b,0]-=(B[b,0]-cx)/r*.02; BV[b,1]-=(B[b,1]-cy)/r*.02
            for c in range(len(B)):
                if c!=b:
                    d0,d1,d2=B[b,0]-B[c,0],B[b,1]-B[c,1],B[b,2]-B[c,2]; L=(d0*d0+d1*d1+d2*d2)**.5+1e-9; q=B[b,3]+B[c,3]-L
                    if q>0: B[b,0]+=d0/L*q*.5;B[b,1]+=d1/L*q*.5;B[b,2]+=d2/L*q*.5
        for i in range(N):
            if W[i]>0:
                for k in range(3): V[i,k]=(P[i,k]-X[i,k])/dt; X[i,k]=P[i,k]
            else:
                for k in range(3): X[i,k]=P[i,k]
