"""Runs the pasta: settle, twirl, bite, slurp. Writes lib/n_SHOT.npz, one state per exposure. python src/noodles.py [settle|S3|S4|S5]"""
import numpy as np,sys,os,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import anim,rope,solid; from rope import SP,RAD
L=anim.R+'lib/'; PL=anim.PL; DT=1/12.; NS=36; G=26.; Z0=np.zeros((0,7))
class Pile:
    def __init__(s,strands,cols,vel=None): s.set(strands,cols,vel)
    def set(s,st,cols,vel=None):
        s.n=np.array([len(a) for a in st]); s.o=np.r_[0,np.cumsum(s.n)]; s.X=np.concatenate(st).astype(float); s.V=np.zeros_like(s.X) if vel is None else np.concatenate(vel); s.W=np.ones(len(s.X)); s.sid=np.repeat(np.arange(len(st)),s.n); s.nx=np.arange(1,len(s.X)+1); s.nx[s.o[1:]-1]=-1; s.cols=list(cols); s.RL=np.full(len(s.X),SP)
    def st(s,k): return s.X[s.o[k]:s.o[k+1]]
    def run(s,B,BV,BW,n=NS,dt=DT/NS,g=G,damp=.985,mu=.35,bend=.25,caps=Z0,RC=99.,C=None,free=-1): rope.step(s.X,s.V,s.W,s.nx,s.sid,s.RL,B,BV,BW,PL[0],PL[1],n,dt,g,damp,mu,bend,np.asarray(caps,float).reshape(-1,7),C if C is not None else C0,C is not None,RC,free)
C0=solid.col(anim.pose('S1',0))
def sauce(tops,rs=.33,th=.05,seed=1,smear=0.,cx=0.,cy=0.):
    n=176; q_=n/110; ax=np.linspace(-.62,.62,n); Z=np.full((n,n),0.); X,Y=np.meshgrid(ax,ax,indexing='ij'); R=np.hypot(X,Y); base=np.vectorize(rope.pz)(R)
    from scipy.ndimage import gaussian_filter as gf,maximum_filter as mf
    H=base.copy(); q=tops-PL; i=np.round((q[:,0]+.62)/1.24*(n-1)).astype(int); j=np.round((q[:,1]+.62)/1.24*(n-1)).astype(int); ok=(i>=0)&(i<n)&(j>=0)&(j<n); np.maximum.at(H,(i[ok],j[ok]),q[ok,2]+RAD); H=mf(H,int(5*q_)|1); H=gf(H,2.1*q_); g=np.random.default_rng(seed); nz=gf(g.standard_normal((n,n)),7*q_); nz/=nz.std(); fz=gf(g.standard_normal((n,n)),2.*q_); fz/=fz.std(); a=np.arctan2(Y-cy,X-cx); r=np.hypot(X-cx,Y-cy); ed=rs*(1+.22*np.sin(a*3+1)+.13*np.sin(a*5+2)+.09*np.sin(a*9))+.02*nz; T=np.clip(1-(r/np.maximum(ed,1e-3))**2,-1,1)*(th*2.2); T=np.minimum(T,th)+np.where(T>0,.008*fz+.006*nz,0); f1=H+T-.012*(T<=0)
    if smear>0: t2=.010*np.clip(nz+.5*fz+.35-(r/.46)**4*1.5,-1,1)*smear; f2=base+t2; use=(T<=0)&(H<base+.05); f1=np.where(use,f2,f1); T=np.where(use,t2,T)
    k=T>.0; v=np.stack([X+PL[0],Y+PL[1],f1+PL[2]+.004],-1).reshape(-1,3); I,J=np.meshgrid(np.arange(n-1),np.arange(n-1),indexing='ij'); keep=(k[:-1,:-1]|k[1:,:-1]|k[1:,1:]|k[:-1,1:]).ravel(); f=np.stack([I*n+J,(I+1)*n+J,(I+1)*n+J+1,I*n+J+1],-1).reshape(-1,4)[keep]; v[:,2]-=np.where(k.ravel(),0,.016); u,inv=np.unique(f,return_inverse=True); return v[u].astype(np.float32),inv.reshape(-1,4).astype(np.int32),H
class Rec:
    def __init__(s): s.P=[];s.l=[];s.c=[];s.fo=[0];s.ex={}
    def add(s,lines): 
        for P,c in lines: s.P.append(np.asarray(P,np.float32)); s.l.append(len(P)); s.c.append(c)
        s.fo.append(len(s.l))
    def put(s,k,v): s.ex.setdefault(k,[]).append(v)
    def save(s,n):
        d={}
        for k,v in s.ex.items():
            if isinstance(v[0],tuple): 
                for i,(a,b) in enumerate(v): d[f'{k}_{i}_v']=a; d[f'{k}_{i}_f']=b
            else: d[k]=np.array(v)
        np.savez(L+f'n_{n}.npz',P=np.concatenate(s.P) if s.P else np.zeros((0,3),np.float32),l=np.array(s.l,int),c=np.array(s.c,np.float32).reshape(-1,2),fo=np.array(s.fo),**d); print(n,'saved',flush=True)
def load(n):
    z=np.load(L+f'n_{n}.npz'); z={k:z[k] for k in z.files}; P=z['P']; o=np.r_[0,np.cumsum(z['l'])]; fo=z['fo']; return z,[[(P[o[k]:o[k+1]],z['c'][k]) for k in range(fo[i],fo[i+1])] for i in range(len(fo)-1)]
LONG=(-1.,.35)   # colour code of the long noodle: shoot.py tints it by distance from its far end
def low(X,q=97,m=.05): "beads that lie on the pile, not the ones being lifted"; return X[X[:,2]<np.percentile(X[:,2],q)+m]
def resample(P,d=SP): s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=max(int(round(s[-1]/d)),2); u=np.linspace(0,s[-1],n+1); return np.stack([np.interp(u,s,P[:,k]) for k in range(3)],-1)
def smooth(P,n):
    P=P.copy()
    for _ in range(n): P[1:-1]=P[1:-1]*.5+(P[:-2]+P[2:])*.25
    return P
def longline():
    "the noodle that leaves the plate, crosses the table, climbs the sill and ends in the mouth of a spare head"
    s=anim.pose('S1',0); m,o,_=anim.spare(s); P=smooth(resample(np.array([[.02,-.34,.44],[.36,-.52,.40],[.60,-.68,.28],[.72,-.78,.25],[.95,-.92,.06],[1.25,-.93,.05],[1.55,-.72,.05],[1.70,-.35,.05],[1.60,.05,.05],[1.66,.42,.05],[1.70,.80,.05],[1.64,1.25,-.15],[1.56,1.75,.25],[1.51,2.02,.95],[1.50,2.13,1.27],[1.49,2.36,1.265],[1.50,2.52,1.25],[1.9,3.1,1.10],*(m+o*q for q in(.35,.02,-.06))]),.02),60); P=resample(P); p=Pile([P],[LONG]); B=np.array([[0,0,9,.1]]); r=np.hypot(P[:,0]-PL[0],P[:,1]-PL[1]); C=solid.col(s)
    for i in range(70): p.W[:]=1; p.W[-4:]=0; p.W[r<.86]=0; p.V[p.W==0]=0; p.run(B,B[:,:3]*0,B[:,0]*0,damp=.95 if i>30 else .98,C=C,mu=.3)
    print('long',len(P),'highest on table',p.X[(p.X[:,1]<.7)&(r>1)][:,2].max(),'lowest hang',p.X[:,2].min(),flush=True); return p.X.copy()
def settle():
    g=np.random.default_rng(12); st=[]; cols=[]; N=118; lg=longline(); s=anim.pose('S2',0); C=solid.col(s)
    for k in range(N):
        n=g.integers(54,72); a0=g.uniform(0,6.28); r=g.uniform(.10,.36); c=g.normal(0,.10,2); t=np.arange(n)*SP/r*g.choice([-1,1]); rr=r*(1+.25*np.sin(t*.37+a0)); st.append(np.c_[c[0]+rr*np.cos(t+a0),c[1]+rr*np.sin(t+a0),.35+k*.017+.03*np.sin(t*1.3+a0)]+PL)
    p=Pile(st+[lg],[(0,0)]*N+[LONG]); a=p.o[N]; held=a+np.where(np.hypot(lg[:,0]-PL[0],lg[:,1]-PL[1])>.70)[0]; B=np.zeros((3,4)); B[:]=[[0,0,9,.13]]*3; BV=np.zeros((3,3)); BW=np.zeros(3); p.W[held]=0
    for i in range(72):
        if i==50:
            q=p.X[:a]-PL; BW[:]=1; BV[:]=0
            for b,(x,y) in enumerate(((-.02,.12),(.15,-.05),(-.15,-.04))): B[b]=[x+PL[0],y+PL[1],q[np.hypot(q[:,0]-x,q[:,1]-y)<.12][:,2].max()+.15,.13]
        p.V[held]=0; p.run(B,BV,BW,damp=.98 if i<34 else .95,RC=.56 if i<26 else .60+.10*min((i-26)/20,1),free=N,C=C)
    X=p.X[:a]; q=X-PL; print('pile top',q[:,2].max(),'spread',np.percentile(np.hypot(q[:,0],q[:,1]),[50,95,100]),'balls',B.round(2).tolist()); g=np.random.default_rng(2); cols=[]
    for k in range(N): x=p.st(k)-PL; c=np.clip(.80-np.hypot(x[:,0],x[:,1]).mean()*1.0+(x[:,2].mean()-.2)*.9,0,1); cols.append((np.clip(c+g.normal(0,.16),.02,.95),g.random()))
    r=Rec(); r.add([(p.st(k),(cols+[LONG])[k]) for k in range(N+1)]); v,f,H=sauce(X); r.put('sauce',(v,f)); r.put('B',B); r.save('settle')
    for sh in('S1','S2'):
        r=Rec(); lg=p.st(N); n=len(lg); j=np.arange(n,dtype=float); y=lg[:,1]; j0=int(np.argmax((j>40)&(y>-.2))); j1=int(np.argmax(y>1.3))
        for i in range(anim.LEN[sh]): w=np.clip((j-j0)/(j1-j0),0,1); u=np.clip(j+anim.pose(sh,i).get('slip',0)*w*w*(3-2*w),0,n-1); r.add([(p.st(k),cols[k]) for k in range(N)]+[(np.stack([np.interp(u,j,lg[:,c]) for c in range(3)],-1),LONG)])
        r.put('sauce',(v,f)); r.put('B',B); r.save(sh)
def wound(k,j,Rw,th,ax,side,layer):
    "position of a bead j steps from the grab point, in fork frame (x,z across, y along the tines): a solid nest, every strand on its own radius"
    d=j*SP; a=layer['a']+(0 if side>0 else math.pi)+(th-d/Rw); r=layer['r']*(1+.18*math.sin(d*2.1+layer['p'])); y=layer['y']+layer['h']*math.sin(d*3.3+layer['p'])*min(1,d/.25); return np.array([r*math.cos(a),y,r*math.sin(a)*.9])
def fork_frame(s): f=s['f']; x=np.cross(f,[0,0,1.]); x/=np.linalg.norm(x); return np.stack([x,f,np.cross(x,f)],1),s['T']-f*.02
def S3():
    z,F=load('settle'); st=[a.astype(float) for a,_ in F[0]]; cols=[tuple(c) for _,c in F[0]]; N=len(st)-1; p=Pile(st,cols); B=z['B'][0].copy(); BV=np.zeros((3,3)); BW=np.ones(3); tip=anim.PILE; d=[]
    for k in range(N):
        q=np.linalg.norm((p.st(k)-tip)*[1,1,.6],axis=1); n=len(q); ok=np.zeros(n,bool); ok[12:24]=1; ok[n-24:n-12]=1; q=np.where(ok,q,9); d.append((q.min(),k,int(q.argmin())))
    sel=sorted(d)[:8]; g=np.random.default_rng(6); lay={}
    for a,(_,k,i0) in enumerate(sel): n=p.n[k]; sh=[17,40] if i0>n/2 else [40,17]; lay[k]=dict(a=a*2.4,r=.022+.080*((a*.618)%1),y=-.05+.10*(a%4)/3,h=g.uniform(.03,.06),p=g.uniform(0,6.28),mx=[40,17] if i0<n/2 else [17,40]); lay[k]['mx']=[17,40] if i0>n/2 else [40,17]
    r=Rec(); used=[k for _,k,_ in sel]; held=p.o[N]+np.where(np.hypot(st[N][:,0]-PL[0],st[N][:,1]-PL[1])>.80)[0]; cap=None
    for i in range(anim.LEN['S3']):
        s0,s1=[anim.pose('S3',q) for q in(max(i-1,0),i)]; sub=12; C=solid.col(s1)
        for u in range(1,sub+1):
            t=u/sub; T=s0['T']*(1-t)+s1['T']*t; tw=s0['tw']*(1-t)+s1['tw']*t; s=dict(f=s1['f'],T=T); M,o=fork_frame(s); th=math.radians(tw); p.W[:]=1; p.W[held]=0; p.V[held]=0
            if tw>0:
                for _,k,i0 in sel:
                    for sd in(1,-1):   # mx[0] steps towards bead 0, mx[1] towards the last bead
                        for j in range(0 if sd>0 else 1,lay[k]['mx'][(sd+1)//2]):
                            b=p.o[k]+i0+sd*j
                            if not p.o[k]<=b<p.o[k+1]: break
                            if j*SP>.075*th-.02*(j>0): break
                            tg=o+M@wound(k,j,.070,th,0,sd,lay[k]); v=(tg-p.X[b])/(DT/sub); nv=np.linalg.norm(v); vm=9. if j*SP<.075*th-.25 else 5.; p.W[b]=0; p.V[b]=v*min(1,vm/max(nv,1e-6))
            c=[]
            for q in(-1.5,-.5,.5,1.5): e=M@np.array([q*.0565*math.cos(th),0,q*.0565*math.sin(th)]); c.append([*(o+e-s['f']*.30),*(o+e+s['f']*.10),.012])
            p.run(B,BV,BW,n=4,dt=DT/sub/4,caps=c if s1['T'][2]<anim.PILE[2]+.1 else Z0,damp=.975,mu=.2,C=C)
        r.add([(p.st(k).copy(),cols[k]) for k in range(len(p.n))]); rest=np.concatenate([p.st(k) for k in range(N) if k not in used]); zcap=np.percentile(rest[:,2],99) if i==0 else zcap; rest=rest[rest[:,2]<zcap+.02]; v,f,_=sauce(rest,rs=.31,cx=.03,cy=.09); r.put('sauce',(v,f)); r.put('B',B.copy())
    M,o=fork_frame(anim.pose('S3',anim.LEN['S3']-1)); r.save('S3'); np.savez(L+'n_spool.npz',**{f's{a}':(p.st(k)-o)@M for a,(_,k,_) in enumerate(sel)},w=np.array([[max(0,i0-lay[k]['mx'][0]+1),min(p.n[k]-1,i0+lay[k]['mx'][1]-1)] for _,k,i0 in sel]),c=np.array([cols[k] for _,k,_ in sel])); np.savez(L+'n_left.npz',keep=np.array([k for k in range(N) if k not in used])); print('tails',[(int(a),int(p.n[k]-1-b)) for (a,b),(_,k,_) in zip(np.load(L+'n_spool.npz')['w'],sel)])
HOLD=[np.array([x,0,z]) for z in(.0195,-.0195) for x in(-.0632,-.0211,.0211,.0632)]
RING=[np.zeros(3)]+[np.array([math.cos(a),0,math.sin(a)])*.0482 for a in np.arange(7)*2*math.pi/7+.3]
def inmouth(p,j,idx,f,tip,oo,sub): tg=tip-oo*np.minimum((f-idx)*SP,.26)[:,None]; p.W[j]=0; p.V[j]=(tg-p.X[j])/(DT/sub)
def S4():
    z=np.load(L+'n_spool.npz'); m=len(z['c']); w=z['w']; cols=z['c']; s=anim.pose('S4',0); M,o=fork_frame(s); loc=[z[f's{a}'] for a in range(m)]; p=Pile([o+q@M.T for q in loc],cols); B=np.zeros((0,4)); BV=np.zeros((0,3)); BW=np.zeros(0); r=Rec(); feed=None; lg=[q for q in load('S2')[1][-1]][-1]
    for i in range(-10,anim.LEN['S4']):
        s0,s1=[anim.pose('S4',max(q,0)) for q in(i-1,i)]; sub=12
        if i==anim.BITE:  # the nest is in his mouth: every strand now runs from inside, between the lips, into its own tail
            mm,oo,Rm=anim.mouthW(s1); st=[]
            for a in range(m):
                x=p.st(a); t0,t1=x[:w[a][0]+1][::-1],x[w[a][1]:]; x=t0 if len(t0)>len(t1) else t1; q=(x-mm)@oo; e=int(np.argmax(q>-.02)) if (q>-.02).any() else 0; x=x[e:]; st.append(np.r_[[mm-oo*SP*q for q in range(9,0,-1)],resample(np.r_[[mm+oo*.03],smooth(x,2)]) if len(x)>1 else [mm+oo*.03]])
            order=np.argsort([(q[-1]-mm)@Rm[:,0] for q in st]); st=[st[a] for a in order]; cc=[cols[a] for a in order]; sl=[HOLD[a] for a in(0,4,1,5,2,6,3,7)]; rg=sorted(RING,key=lambda q:q[0]); p=Pile(st,cc); feed=np.full(m,9.); print('hanging beads',[len(q)-9 for q in st])
        for u in range(1,sub+1):
            t=u/sub; p.W[:]=1; C=solid.col(s1,s0,t)
            if feed is None:
                Ma,oa=fork_frame(s0); Mb,ob=fork_frame(s1); om=oa*(1-t)+ob*t; Mm=solid.ortho(Ma*(1-t)+Mb*t)
                for a in range(m): i0,i1=p.o[a]+w[a][0],p.o[a]+w[a][1]+1; tg=om+loc[a][w[a][0]:w[a][1]+1]@Mm.T; p.W[i0:i1]=0; p.V[i0:i1]=(tg-p.X[i0:i1])/(DT/sub)
            else:
                m0,o0,R0=anim.mouthW(s0); m1,o1,R1=anim.mouthW(s1); mm,oo=m0*(1-t)+m1*t,o0*(1-t)+o1*t; Rm=R0*(1-t)+R1*t; a=min(max((i-anim.SUCK+1+t)/2,0),1); left=max(p.n-9); rate=0 if i<anim.SUCK+1 else np.interp(i,[anim.SUCK+1,35,40],[1.5,left/6.5,left/4.6])
                for k in range(m): feed[k]+=rate*(1+.10*math.sin(k*2.1))/sub; hi=min(int(feed[k])+1,p.n[k]); idx=np.arange(0,hi); inmouth(p,p.o[k]+idx,idx,feed[k],mm+Rm@(sl[k]*(1-a)+rg[k]*a)+oo*.02,oo,sub)
            p.run(B,BV,BW,n=4,dt=DT/sub/4,damp=.97,C=C)
        if i>=0:
            if feed is None: r.add([(p.st(k).copy(),p.cols[k]) for k in range(m)]+[lg])
            else: r.add([(p.st(k)[max(int(feed[k])-2,0):].copy(),p.cols[k]) for k in range(m) if p.n[k]-int(feed[k])>=2]+[lg])
    r.save('S4')
def tense(s,cut=None):
    "the last noodle under tension: out of his lips, round the bend, straight through the window, into the spare head"
    m,o,_=anim.mouthW(s); q,oq,_=anim.spare(s); a,b=m+o*.02,q+oq*.02; e0,e1=a+o*.05,b+oq*.05; d=anim.unit(e1-e0); f0,f1=e0+o*.03+d*.20,e1+oq*.03-d*.20; t=np.linspace(0,1,14)[1:,None]; bz=lambda a,o_,f:a*(1-t)**2+(a+o_*.10)*2*t*(1-t)+f*t*t; A_=bz(a,o,f0); B_=bz(b,oq,f1)[::-1]; w=np.linspace(0,1,170)[1:-1,None]; P=np.r_[[m-o*.10,m-o*.05,a],A_,f0*(1-w)+f1*w,B_,[b,q-oq*.05,q-oq*.10]]; n=len(P); pin=np.zeros(n); pin[:3]=pin[-3:]=2; pin[3:16]=pin[-16:-3]=1; C=solid.col(s); solid.relax(P,pin,RAD-.0006,60,.5,C)
    x=np.clip((np.arange(n)-15)/(n-31),0,1); en=np.sin(np.pi*x); P[:,2]-=s.get('sag',0)*4*x*(1-x); v=s.get('vib',0); P[:,2]+=v*np.sin(x*np.pi*4)*en**.3; P[:,0]+=v*.5*np.sin(x*np.pi*3); solid.relax(P,pin,RAD-.0006,6,.2,C); return P
TF=[55,46,47,48,49,50.5,52.5,54]   # pose (counted from S5) at which each lane swallows its last short strand
def S5(M_=8,NS_=32):
    z,F=load('S3'); keep=np.load(L+'n_left.npz')['keep']; E=F[-1]; keep=sorted(keep,key=lambda k:E[k][0][:,2].mean())[:NS_]; st=[E[k][0].astype(float) for k in keep]+[E[-1][0].astype(float)]; cols=[(min(1,E[k][1][0]+.25),E[k][1][1]) for k in keep]+[LONG]; n0=NS_; del z,F,E
    p=Pile(st,cols); B=np.array([[0,0,9,.1]]); BV=np.zeros((1,3)); BW=np.zeros(1); lg=st[-1]; far=np.hypot(lg[:,0]-PL[0],lg[:,1]-PL[1]); held=p.o[n0]+np.where(far>.80)[0]
    for i in range(30): p.W[:]=1; p.W[held]=0; p.V[held]=0; p.run(B,BV,BW,damp=.95,C=solid.col(anim.pose('S5',0)))
    def rev(k): a,b=p.o[k],p.o[k+1]; p.X[a:b]=p.X[a:b][::-1].copy(); p.V[a:b]=p.V[a:b][::-1].copy()
    order=sorted(range(n0),key=lambda k:-p.st(k)[[0,-1],2].max()); queue=order[M_:]; chain=[]; cnt=[1]*M_; f=np.full(M_,-1.); link=[]
    for k in order[:M_]:
        if p.st(k)[-1,2]>p.st(k)[0,2]: rev(k)
        chain.append(np.arange(p.o[k],p.o[k+1]))
    st0=None; slot=np.array(RING); T0,T1=anim.DIVE-2,anim.DIVE+1; Hz=None; gone=np.zeros(len(p.X),bool); R5,R6=Rec(),Rec(); n5=anim.LEN['S5']; taut=None
    for i in range(0,n5+anim.TW):
        P_=lambda q:anim.pose('S5',max(q,0)) if q<n5 else anim.pose('S6',q-n5); s0,s1=P_(i-1),P_(i); sub=12; m0,o0,R0=anim.mouthW(s0); m1,o1,R1=anim.mouthW(s1)
        if i==T0: st0=[p.X[c[0]].copy() for c in chain]
        for l in range(M_):   # tie on the next strand while the tail of this one is still on the plate
            if f[l]>0 and len(chain[l])-f[l]<34 and (cnt[l]<NS_//M_ or (l==0 and cnt[0]==NS_//M_)):
                t=p.X[chain[l][-1]]
                if cnt[l]<NS_//M_:
                    d=[(min(np.linalg.norm(p.st(k)[0]-t),np.linalg.norm(p.st(k)[-1]-t)),k) for k in queue]; k=min(d)[1]; queue.remove(k)
                    if np.linalg.norm(p.st(k)[-1]-t)<np.linalg.norm(p.st(k)[0]-t): rev(k)
                else: k=n0; held=held[:0]
                a=chain[l][-1]; p.nx[a]=p.o[k]; dd=np.linalg.norm(p.X[p.o[k]]-p.X[a]); p.RL[a]=max(SP+1e-6,dd); link.append([a,dd,i]); chain[l]=np.r_[chain[l],np.arange(p.o[k],p.o[k+1])]; cnt[l]+=1
        for u in range(1,sub+1):
            t=u/sub; p.W[:]=1; p.W[held]=0; p.V[held]=0; C=solid.col(s1,s0,t); mm,oo,Rm=m0*(1-t)+m1*t,anim.unit(o0*(1-t)+o1*t),R0*(1-t)+R1*t
            for a,dd,b in link: p.RL[a]=max(SP,dd*(1-(i+t-b)/1.8)) if i+t-b<1.8 else SP
            if i>=T0:
                act=[l for l in range(M_) if f[l]<len(chain[l])+1]; n=len(act); tgt=np.zeros((M_,3))
                for a,l in enumerate(sorted(act,key=lambda l:l!=0)): tgt[l]=RING[l] if n>3 else (np.zeros(3) if n==1 else .0245*np.array([math.cos(a*2*math.pi/n+.5),0,math.sin(a*2*math.pi/n+.5)]))
                slot+=(tgt-slot)*.12
                for l in range(M_):
                    c=chain[l]; tip=mm+Rm@slot[l]+oo*.02
                    if i<T1: e=anim.ease(min(1,(i-T0+t)/(T1-T0))); a=c[0]; tg=st0[l]*(1-e)+tip*e+np.array([0,-.10,0])*math.sin(np.pi*e); p.W[a]=0; p.V[a]=(tg-p.X[a])/(DT/sub); continue
                    if f[l]<0: f[l]=0
                    if l==0 and cnt[0]>NS_//M_:
                        sh=len(c)-p.n[n0]
                        if taut is None or f[l]<sh: rate=max((sh+2-f[l])/max(TF[0]-i-t,.5),6.)
                        if f[l]>=sh:
                            q=anim.pose('S6',anim.TW); LT=np.linalg.norm(np.diff(tense(q),axis=0),axis=1).sum()-.30 if taut is None else taut; taut=LT; end=len(c)-LT/SP; T=n5+anim.TW-1; v=(end-f[l])/max(T-(i+t)+.3,.3); rate=min(v*1.25,v*(1.5 if i<T-6 else 1.),11)
                    else: tot=len(c)+(NS_//M_-cnt[l])*63; rate=(tot+2-f[l])/max(TF[l]-i-t,.4)*(1+.15*math.sin(l*2.1+i*.5)*(i<TF[l]-4)); rate=min(rate,13)
                    f[l]+=rate/sub; hi=min(int(f[l])+1,len(c)); idx=np.arange(0,hi); inmouth(p,c[:hi],idx,f[l],tip,oo,sub)
            p.run(B,BV,BW,n=4,dt=DT/sub/4,damp=.972,mu=.22,C=C)
        out=[]; pr={}
        for l in range(M_):
            for a,c in enumerate(chain[l]): pr[c]=a-f[l] if i>=T1 else 1
        for k in range(n0+1):
            a,b=p.o[k],p.o[k+1]; x=p.X[a:b]; h=pr.get(a); x=x[max(0,int(math.ceil(-h))-2):] if h is not None and h<0 else x
            if len(x)>=2: out.append((x.copy(),cols[k]))
        lying=[p.st(k) for k in range(n0) if p.o[k] not in pr]; S_=np.concatenate(lying+[p.X[c][p.X[c][:,2]<.13] for c in chain]+[PL[None]+[0,0,.03]]); S_=S_[S_[:,2]<PL[2]+.075+.30*max(0,min(1,sum(map(len,lying))/1500))]; S_=S_[np.hypot(S_[:,0]-PL[0],S_[:,1]-PL[1])<.75]; left=min(1,sum(map(len,lying))/1000) if i>=T0 else 1; v,fc,_=sauce(low(S_,80,.03),rs=.15+.18*left,th=.012+.030*left,cx=.03,cy=.05,smear=min(1,.35+(1-left)*1.2)); r=R5 if i<n5 else R6; r.add(out)
        if i<n5+13: r.put('sauce',(v,fc))
        if i%6==0: print(i,'fed',f.round().tolist(),'left %.2f'%left,'queue',len(queue),'min z',p.X[:,2].min().round(2),flush=True)
    R5.save('S5'); s=anim.pose('S6',anim.TW-1); print('last slack pose: length over taut %.3f'%((np.linalg.norm(np.diff(out[-1][0],axis=0),axis=1).sum())/np.linalg.norm(np.diff(tense(s),axis=0),axis=1).sum()))
    for i in range(anim.TW,anim.LEN['S6']): R6.add([(tense(anim.pose('S6',i)),LONG)])
    R6.save('S6')
def S7(): r=Rec(); [r.add([(tense(anim.pose('S7',i)),LONG)]) for i in range(anim.LEN['S7'])]; r.save('S7')
def S8():
    r=Rec(); K=anim.SNAP; p=None; B=np.array([[0,0,9,.1]])
    for i in range(anim.LEN['S8']):
        s0,s1=anim.pose('S8',max(i-1,0)),anim.pose('S8',i)
        if i<K: P=tense(s1); r.add([(P,LONG)]); continue
        if p is None:
            Q=resample(P); h=len(Q)//2; a,b=Q[:h],Q[h:][::-1]; p=Pile([a,b],[LONG]*2,vel=[np.outer(np.linspace(0,1,h)**1.5,anim.unit(a[0]-a[-1])*5+[0,0,1.6]),np.outer(np.linspace(0,1,len(b))**1.5,anim.unit(b[0]-b[-1])*5+[0,0,1.2])]); f=np.array([3.,3.]); sub=12
        for u in range(1,sub+1):
            t=u/sub; C=solid.col(s1,s0,t); p.W[:]=1
            for k,mw in enumerate((anim.mouthW,anim.spare)):
                m0,o0,_=mw(s0); m1,o1,_=mw(s1); mm,oo=m0*(1-t)+m1*t,o0*(1-t)+o1*t; f[k]+=(np.interp(i,[K,K+1,K+3,K+5],[5,7,11,14]) if k==0 else np.interp(i,[K,K+3],[7,14]))/sub; hi=min(int(f[k])+1,p.n[k]); idx=np.arange(hi); inmouth(p,p.o[k]+idx,idx,f[k],mm+oo*.02,oo,sub)
            p.run(B,B[:,:3]*0,B[:,0]*0,n=4,dt=DT/sub/4,damp=.985,C=C)
        r.add([(p.st(k)[max(int(f[k])-2,0):].copy(),(0.,.35)) for k in(0,1) if p.n[k]-int(f[k])>=2])
    r.save('S8')
if __name__=='__main__':
    for n in(sys.argv[1:] or ['settle','S3','S4','S5','S7','S8']): globals()[n]()
