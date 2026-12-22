"""Contact check on every pose of the film, on the same noodle shapes the renderer gets. python src/check.py [S5 ...]
Depth = how far the noodle's own surface (radius .0208) goes into something, in mm of set (1 unit = 100 mm)."""
import sys,os,numpy as np,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import anim,solid,noodles; from scipy.spatial import cKDTree; from scipy.ndimage import map_coordinates as mc
A=np.array; RR=.0208; TOL=.010
def cat(P): Q=np.r_[P[:1]*2-P[1:2],P,P[-1:]*2-P[-2:-1]]; m=(-Q[:-3]+9*Q[1:-2]+9*Q[2:-1]-Q[3:])/16; o=np.empty((len(P)*2-1,3)); o[::2]=P; o[1::2]=m; return o
def up2(P):
    P=np.array(P,float)
    if len(P)<4: return P
    for _ in range(2): P[1:-1]=P[1:-1]*.5+(P[:-2]+P[2:])*.25
    return cat(cat(P))
def ingrid(P,n,R,o): D,lo,h=solid.grid(n); return mc(D,(((P-o)@R-lo)/h).T,order=1,mode='constant',cval=.5)
def caps(P,a,b,r): d=b-a; t=np.clip(((P-a)@d)/(d@d),0,1); return np.linalg.norm(P-a-t[:,None]*d,axis=1)-r
def cloth(x,y): X,Y=x,y; rp=np.hypot(X,Y-anim.PL[1]); fl=np.clip((rp-.75)/.6,0,1); return fl*(.010*np.sin(X*2.1+Y*3.3)*np.sin(Y*2.2-X)+.012*np.exp(-((X*.6+Y-1.0)/.05)**2)+.011*np.exp(-((X-1.35-.2*Y)/.045)**2)+.011*np.exp(-((X+1.35+.1*Y)/.045)**2))
U_=np.linspace(0,1,40); CU=[np.stack(np.broadcast_arrays(*anim.curtain(sd,*np.meshgrid(U_,np.linspace(0,1,50),indexing='ij'))),-1).reshape(-1,3) for sd in(-1,1)]
def fields(s,P,sh):
    "distance from every point to every solid"
    out={}; Rm,o=anim.headM(s); m,ax,_=anim.mouthW(s); L=solid.parts(s,spare=s.get('rack',0)>0 or sh in('S1','S2'))
    for nm,g,R,oo in L:
        d=ingrid(P,g,R,oo)
        if 'face' in nm:   # inside the open mouth is where a noodle belongs; the lips themselves are listed on their own
            q=(P-oo)@R-anim.mfile(g); rad=np.hypot(q[:,0],q[:,2]); hole=(rad<.16)&(q[:,1]>-.065); out[nm+' (lips)']=np.where(hole&(q[:,1]<.03),d,9); d=np.where(hole,9,d)
        out[nm]=d
    for i,C in enumerate(anim.arms(s)): r=solid.sleeve_r(C)-.012; d,j=cKDTree(C).query(P); out['sleeve'+'LR'[i]]=d-r[j]
    BM,BO=anim.bodyM(s); b=(P-BO)@BM; rx,ry=[np.interp(b[:,2],solid.PROF[:,0],solid.PROF[:,k]) for k in(1,2)]; e=np.sqrt((b[:,0]/rx)**2+(b[:,1]/ry)**2); out['torso']=np.where((b[:,2]>-.6)&(b[:,2]<1.17),(e-1)*np.minimum(rx,ry),9)
    v=(1.20-b[:,2])/1.02; u=b[:,0]/(.13+.36*np.clip(v*1.5,0,1)**.7); y=-ry*np.sqrt(np.clip(1-(b[:,0]/.6)**2,.05,1))-.028-.020*np.sin(u*8.5+v*2)*np.clip(v*2.2,0,1)-.012*np.sin(u*19+1)*np.exp(-v*4)-.012*np.sin(v*9+u*3); out['bib']=np.where((v>0)&(v<1)&(abs(u)<1)&(b[:,1]>y-.05)&(b[:,1]<0),y-b[:,1],9)
    r=np.hypot(P[:,0]-anim.PL[0],P[:,1]-anim.PL[1]); pz=np.interp(r,[0,.40,.50,.60,.72,.86,.90],[.030,.030,.040,.085,.145,.170,.168]); out['plate']=np.where((r<.90)&(P[:,2]>pz-.10),P[:,2]-pz,9)
    on=(r>.93)&(P[:,1]>-1.10)&(P[:,1]<.75)&(P[:,2]>-.05); out['table']=np.where(on,P[:,2]-cloth(P[:,0],P[:,1]),9)
    if s.get('wl',(0,0,0))[2]<15:
        n=['wall','wall','wall','wall','wainscot','rail','frame','frame','sill','lintel']; fl=anim.flats(s); near=P[:,1]>1.9
        for sd,c,h in solid.BOX:
            R,oo=fl[sd]; q=np.abs((P-oo)@R-c)-h; d=np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0); out['set wall and sill']=np.minimum(out.get('set wall and sill',9),np.where(near,d,9))
        for k in(0,1): R,oo=fl[k]; out['curtains']=np.minimum(out.get('curtains',9),np.where(near,cKDTree(CU[k]).query((P-oo)@R)[0]-.012-.0,9))
    k=np.linspace(0,1.2,9); out['candle and glass']=np.minimum(caps(P,A([-1.82,.42,0]),A([-1.82,.42,.35]),.235),np.minimum(caps(P,A([-1.82,.42,.35]),A([-1.82,.42,1.3]),.09),caps(P,A([-1.80,-.22,0]),A([-1.80,-.22,.46]),.165)))
    fk=s.get('fork')
    if fk is not None:
        M=fk if not isinstance(fk,tuple) else anim.forkM(s['hands'][0],fk[1]); q=(P-M[:3,3])@M[:3,:3]; bz=lambda y:.05*math.sin(2.244)-.02-.055*np.sin((np.clip(y,.5,1.)-.5)*2*np.pi); d=caps(q,A([0,-.5,-.02]),A([0,.5,.02]),.016)
        for t in(-1.5,-.5,.5,1.5): w=(q[:,1]>.68)&(q[:,1]<1.); d=np.where(w,np.minimum(d,np.hypot(q[:,0]-t*.0565,q[:,2]-bz(q[:,1]))-.010),d)
        out['fork']=d
    return out
def run(shots):
    allrows={}
    for sh in shots:
        z,F=noodles.load(sh); rows={}; gap=0; tangle=[]
        for i in range(anim.LEN[sh]):
            s=anim.pose(sh,i); Ps=[up2(P) for P,c in F[i]]; P=np.concatenate(Ps) if Ps else np.zeros((1,3))+[0,0,9.]; T=np.concatenate([np.full(len(P_),c[0]<0) for P_,(_,c) in zip(Ps,F[i])] or [np.zeros(1,bool)])
            for k,(p,c) in enumerate(F[i]):
                if len(p)>3: g_=np.linalg.norm(np.diff(p,axis=0),axis=1)/.042; j=int(g_.argmax()); g_[j]>2.2 and tangle.append((i,k,len(p),j,round(float(g_[j]),1),p[j].round(2).tolist()))
            gap=max(gap,max([np.linalg.norm(np.diff(p,axis=0),axis=1).max()/.042 for p,c in F[i] if len(p)>1]+[0]))
            for n,d in fields(s,P,sh).items():
                b=d<RR-TOL
                if b.any(): j=int(np.argmin(d)); rows.setdefault(n,[]).append((i,100*(RR-d[j]),int(b.sum()),bool(T[j]),P[j].round(2).tolist()))
        print(f'\n{sh}: {anim.LEN[sh]} poses, longest gap between beads x{gap:.2f}')
        for n,L in sorted(rows.items(),key=lambda q:-len(q[1])): w=max(L,key=lambda q:q[1]); print(f'  {n:20s} {len(L):3d} poses, worst {w[1]:.1f} mm at {sh} {w[0]}{" (long noodle)" if w[3] else ""} at {w[4]}; poses',','.join(str(q[0]) for q in L)[:150])
        if not rows: print('  clean')
        if tangle: print('  stretched',len(tangle),sorted(tangle,key=lambda q:-q[4])[:7])
        allrows[sh]=rows
    return allrows
def bodies():
    "sleeves and hands against the things on the table"
    bad={}
    for sh,n in anim.SH:
        for i in range(n):
            s=anim.pose(sh,i)
            for k,C in enumerate(anim.arms(s)):
                r=solid.sleeve_r(C)-.012
                for nm,(x,y,h,q) in dict(shaker=(2.16,.40,.58,.17),glass=(-1.80,-.22,.46,.165),candle=(-1.82,.42,.6,.235)).items():
                    d=(np.hypot(C[:,0]-x,C[:,1]-y)-q-r)[C[:,2]<h+.1]
                    if len(d) and d.min()<0: bad.setdefault(nm,[]).append((sh,i,round(-100*d.min(),1)))
    print('\nsleeves in props:',bad or 'none')
SOFT=('fork','face (lips)','spare face (lips)')   # touching is right here: the nest sits in the tines, lips close on a noodle
if __name__=='__main__':
    R_=run([a for a in sys.argv[1:] if a[0]=='S'] or [s for s,_ in anim.SH]); bodies(); W=[(sh,n,round(max(q[1] for q in L),1)) for sh,r in R_.items() for n,L in r.items() if max(q[1] for q in L)>(4. if n in SOFT else 2.)]
    print('\nGATE',W or 'passed: nothing deeper than 2 mm, lips and fork 4 mm')
    if '--gate' in sys.argv and W: sys.exit(1)
