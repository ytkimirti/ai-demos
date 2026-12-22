"""Everything seen from inside: nave shell, second dome lining, mosaics, furniture, light, people."""
from lib import *
from hagia import S,cyl,cr,sph,GN,GT
pi=math.pi; R=random.Random(11); r2=S*math.sqrt(2); D=pi/180
# ---------- tools
def ribbon(b,A,B,mt,smooth=True):
    """band between two edges; u in half widths along, v -1..1 across"""
    A=[Vector(p) for p in A];B=[Vector(p) for p in B]; w=max((a-c).length for a,c in zip(A,B))/2; u=0
    for i in range(len(A)-1):
        du=((A[i]+B[i])/2-(A[i+1]+B[i+1])/2).length/w; b.q([A[i],A[i+1],B[i+1],B[i]],[(u,-1),(u+du,-1),(u+du,1),(u,1)],mt,False); u+=du
def mould(b,path,z,prof,mt,front=None):
    """moulding along path [(x,y,nx,ny)] with profile [(depth,height)]"""
    acc=0
    for (x0,y0,a0,c0),(x1,y1,a1,c1) in zip(path,path[1:]):
        L=math.hypot(x1-x0,y1-y0); v=0
        for i,((d0,h0),(d1,h1)) in enumerate(zip(prof,prof[1:])):
            P=lambda k,d,h:((x1+a1*d,y1+c1*d,z+h) if k else (x0+a0*d,y0+c0*d,z+h)); w=math.hypot(d1-d0,h1-h0); m=front if front and h1-h0>.17 else mt
            uv=[(acc/w,0),((acc+L)/w,0),((acc+L)/w,1),(acc/w,1)] if m==front else [(acc,v),(acc+L,v),(acc+L,v+w),(acc,v+w)]
            b.q([P(0,d0,h0),P(1,d0,h0),P(1,d1,h1),P(0,d1,h1)],uv,m); v+=w
        acc+=L
def dentils(b,path,z,d,s,mt):
    for (x0,y0,a0,c0),(x1,y1,a1,c1) in zip(path,path[1:]):
        L=math.hypot(x1-x0,y1-y0); n=max(1,round(L/(2*s)))
        for i in range(n): k=(i+.5)/n; nx,ny=lerp(a0,a1,k),lerp(c0,c1,k); b.box((lerp(x0,x1,k)+nx*d/2,lerp(y0,y1,k)+ny*d/2,z),(d,s,s*1.2),mt,math.atan2(ny,nx))
BIGC=[(0,0),(.12,0),(.12,.12),(.20,.16),(.48,.46),(.48,.54),(.66,.62),(.66,.80),(.58,.86),(0,.88)]
SMALLC=[(0,0),(.08,0),(.10,.08),(.28,.28),(.36,.30),(.36,.42),(0,.44)]
def cornice2(b,path,z,k=1.,teeth=True,prof=BIGC): 
    p=[(d*k,h*k) for d,h in prof]; mould(b,path,z,p,'white','frieze')
    if teeth: dentils(b,path,z-.22*k,.34*k,.20*k,'white')
def arc(c,r,a0,a1,n,s=-1): return [(c[0]+r*math.cos(a),c[1]+r*math.sin(a),s*math.cos(a),s*math.sin(a)) for a in np.linspace(a0,a1,n)]
def archline(uc,sill,w,hs,off,n=14): return [(uc-w/2-off,sill)]+[(uc-(w/2+off)*math.cos(pi*k/n),sill+hs+(w/2+off)*math.sin(pi*k/n)) for k in range(n+1)]+[(uc+w/2+off,sill)]
def frame(b,mp,o,bw,d,mt,side='white',gap=0.):
    """band around an arched opening, standing proud of the wall (depth d is measured into the nave)"""
    uc,zb,w,hs=o[:4]; I=archline(uc,zb,w,hs,gap); O=archline(uc,zb,w,hs,gap+bw); ribbon(b,[mp(u,z,-d) for u,z in I],[mp(u,z,-d) for u,z in O],mt)
    if d>.05: ribbon(b,[mp(u,z,-d) for u,z in O],[mp(u,z,0) for u,z in O],side); ribbon(b,[mp(u,z,-d) for u,z in I],[mp(u,z,0) for u,z in I],side)
def drum(b,c,ax,r,L,mt,cap,n=14):
    ax=Vector(ax).normalized(); e=ax.cross(Vector((0,0,1))).normalized(); f=e.cross(ax); c=Vector(c); P=lambda a,l,k=1:c+(e*math.cos(a)+f*math.sin(a))*r*k+ax*l
    for i in range(n):
        a,q=2*pi*i/n,2*pi*(i+1)/n; b.q([P(a,-L/2),P(q,-L/2),P(q,L/2),P(a,L/2)],[(0,0)]*4,mt); b.q([c+ax*L/2,P(a,L/2),P(q,L/2)],[(0,0),(math.cos(a),math.sin(a)),(math.cos(q),math.sin(q))],cap)
def icol(b,x,y,z,h,r,mt='column',monogram=True):
    """column with attic base, bronze collars and a deep-cut basket capital"""
    b.box((x,y,z),(r*2.9,r*2.9,r*.45),'white'); q=r*.45; hc=r*2.1; zt=h-hc-r*.45
    b.rev((x,y,z),[(r*1.42,q),(r*1.48,q+r*.12),(r*1.40,q+r*.26),(r*1.18,q+r*.32),(r*1.16,q+r*.42),(r*1.28,q+r*.50),(r*1.24,q+r*.62),(r*1.05,q+r*.66)],'white',24)
    b.rev((x,y,z),[(r*1.10,q+r*.66),(r*1.12,q+r*.9),(r*1.02,q+r*.94)],'bronze',24); b.rev((x,y,z),[(r*lerp(1.,.88,k**1.6),lerp(q+r*.7,zt,k)) for k in np.linspace(0,1,7)],mt,24); b.rev((x,y,z),[(r*.88,zt-r*.32),(r*1.0,zt-r*.28),(r*1.0,zt-r*.08),(r*.92,zt),(r*1.05,zt+r*.06),(r*.98,zt+r*.14)],'bronze',24)
    n=40; m=9; i0=len(b.v)
    for j in range(m+1):
        t=j/m; e=lerp(2.,9.,t**1.4); rr=r*(1.0+.62*t**1.7+.16*math.sin(pi*t)); zz=z+zt+r*.10+t*hc
        for k in range(n+1):
            a=2*pi*k/n; c,s=math.cos(a),math.sin(a); f=rr/(abs(c)**e+abs(s)**e)**(1/e); p=(x+f*c,y+f*s,zz); b.v.append(p); b.uv.append((k/n*16,t*1.25)); b.ta.append(b.taf(p)); b.tb.append(b.tbf(p))
    for j in range(m):
        for k in range(n): g=i0+j*(n+1)+k; b.f.append((g,g+1,g+n+2,g+n+1)); b.mi.append(b.m('lace')); b.sm.append(True)
    top=z+zt+r*.10+hc; b.box((x,y,top-r*.02),(r*3.5,r*3.5,h-(zt+r*.10+hc)+.02),'white')
    for sx in(-1,1):
        for sy in(-1,1): drum(b,(x+sx*r*1.38,y+sy*r*1.38,top-r*.34),(sx,sy,0),r*.30,r*.5,'white','mono',10)
    if monogram:
        for ax in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0)): drum(b,(x+ax[0]*r*1.42,y+ax[1]*r*1.42,top-r*.78),ax,r*.44,r*.22,'white','mono',16)
def vault(b,x0,x1,y0,y1,z0,h,nx,ny,mt='mosaicp',g=8):
    B=lambda q:math.sqrt(max(0,1-(2*(q%1)-1)**2)); X=np.linspace(0,nx,nx*g+1); Y=np.linspace(0,ny,ny*g+1); i0=len(b.v)
    for i,u in enumerate(X):
        for j,v in enumerate(Y): p=(lerp(x0,x1,u/nx),lerp(y0,y1,v/ny),z0+h*max(B(u),B(v))); b.v.append(p); b.uv.append(p[:2]); b.ta.append(b.taf(p)); b.tb.append(b.tbf(p))
    k=len(Y)
    for i in range(len(X)-1):
        for j in range(k-1): q=i0+i*k+j; b.f.append((q,q+1,q+k+1,q+k)); b.mi.append(b.m(mt)); b.sm.append(False)
def scrollwork(b,mp,ops,ue,zt,bw,seed,disc=.5):
    """acanthus scrolls in real relief: circles are packed into the field that the arches leave free, mirrored about each pier"""
    pitch=ops[1][0]-ops[0][0]; a=ops[0][2]/2+bw+.03; zs=ops[0][1]+ops[0][3]; T=lambda u,z,h:mp(u,z,-h); W='carv'
    def leaf(x,z,th,L,w,h,mt=W):
        c,s=math.cos(th),math.sin(th); p=lambda l,e,hh:T(x+c*l-s*e,z+s*l+c*e,hh); B=p(0,0,.03);l_=p(L*.45,w,.012);t=p(L,w*.35,.02);r_=p(L*.40,-w,.012);m=p(L*.48,0,h)
        for q in((B,l_,m),(l_,t,m),(t,r_,m),(r_,B,m)): b.q(q,[(0,0),(.1,0),(.1,.1)],mt)
    def stem(P2,w,h):
        n=len(P2); E=[]
        for i,(x,z) in enumerate(P2):
            x0,z0=P2[max(0,i-1)];x1,z1=P2[min(n-1,i+1)]; l=math.hypot(x1-x0,z1-z0) or 1; k=w*(1-.55*i/n); E.append((x,z,-(z1-z0)/l*k,(x1-x0)/l*k))
        for (x,z,p,q),(X,Z,P_,Q) in zip(E,E[1:]):
            for e0,h0,e1,h1 in((-1,0,-.45,h),(-.45,h,.45,h),(.45,h,1,0)): b.q([T(x+p*e0,z+q*e0,h0),T(X+P_*e0,Z+Q*e0,h0),T(X+P_*e1,Z+Q*e1,h1),T(x+p*e1,z+q*e1,h1)],[(0,0),(.1,0),(.1,.1),(0,.1)],W)
    def rosette(x,z,r,h,n,ph,mt=W):
        for i in range(n): leaf(x,z,ph+2*pi*i/n,r,r*2.2/n,h,mt)
    def scroll(x,z,r,hand,ph,G):
        n=max(16,int(r*42)); tn=1.5*2*pi; pt=lambda k:(x+r*lerp(.90,.26,k**.8)*math.cos(ph+hand*tn*k),z+r*lerp(.90,.26,k**.8)*math.sin(ph+hand*tn*k)); stem([pt(k/n) for k in range(n+1)],.10*r+.014,.12+.06*r); m=max(6,int(7+r*5))
        for i in range(m):
            k=(i+.3)/m*.86; X,Z=pt(k); an=ph+hand*tn*k; tg=an+hand*pi/2; g=1-.5*k
            leaf(X,Z,tg-hand*.42,.66*r*g,.15*r*g+.01,.10+.06*r); leaf(X,Z,tg+hand*.55,.50*r*g,.12*r*g+.01,.09+.05*r); leaf(X,Z,tg-hand*1.0,.30*r*g,.09*r*g+.01,.08+.05*r)
        rosette(x,z,r*.25,.13,5+G.randrange(3),ph)
    for i in range(len(ops)+1):
        ax=ops[0][0]-pitch/2+pitch*i; G=random.Random(seed*31+i); half=pitch/2; s1=[k for k in(-1,1) if ue[0]-.01<=ax+k*half<=ue[1]+.01]; one=len(s1)==1
        X,Z=np.meshgrid(np.arange(0,half,.045),np.arange(zs-.02,zt,.045)); F=np.minimum(np.hypot(X-half,Z-zs)-a,np.minimum(zt-Z,Z-zs+.10)); F=np.minimum(F,half+.02-X); out=[]
        col=F[:,0].copy(); j=int(np.argmax(col)); r=min(col[j],disc*G.uniform(.8,1.1))
        if not one and r>.16: out.append((0,Z[j,0],r,'d')); F=np.minimum(F,np.hypot(X,Z-Z[j,0])-r)
        F=np.minimum(F,X+(0 if not one else -.04)); rm=G.uniform(.75,1.25)
        for _ in range(26):
            j=np.unravel_index(np.argmax(F),F.shape); r=min(F[j],rm)
            if r<.085: break
            out.append((X[j],Z[j],r,'s')); F=np.minimum(F,np.hypot(X-X[j],Z-Z[j])-r); rm*=G.uniform(.72,.98)
        kind=G.choice(('porph','porph','column')); hd=G.choice((-1,1))
        for q,(x,z,r,t) in enumerate(out):
            ph=G.uniform(0,6.28)
            for k in((1,) if t=='d' else s1):
                x_=ax+k*x; ph_=ph if k>0 else pi-ph
                if t=='d':
                    n=26; C=[(math.cos(2*pi*c/n),math.sin(2*pi*c/n)) for c in range(n+1)]
                    for (c0,c1),(d0,d1) in zip(C,C[1:]):
                        b.q([T(x_,z,.10),T(x_+c0*r*.62,z+c1*r*.62,.07),T(x_+d0*r*.62,z+d1*r*.62,.07)],[(0,0),(1,0),(1,1)],kind)
                        for r0,h0,r1,h1 in((.62,.05,.68,.15),(.68,.15,.78,.13),(.78,.13,.80,0)): b.q([T(x_+c0*r*r0,z+c1*r*r0,h0),T(x_+d0*r*r0,z+d1*r*r0,h0),T(x_+d0*r*r1,z+d1*r*r1,h1),T(x_+c0*r*r1,z+c1*r*r1,h1)],[(0,0),(.1,0),(.1,.1),(0,.1)],W)
                    for c in range(18): an=2*pi*c/18; leaf(x_+.80*r*math.cos(an),z+.80*r*math.sin(an),an+.5,.24*r+.02,.07*r+.01,.08)
                elif r>.21: scroll(x_,z,r,hd*k*(1 if q%2 else -1),ph_,G)
                else:
                    for e in(-.75,0,.75): leaf(x_-.85*r*math.cos(ph_),z-.85*r*math.sin(ph_),ph_+e,r*(1.75 if not e else 1.25),r*.34,.06+r*.35)
def sideways(s): return [(x,s*S,0,-s) for x in np.linspace(-S,S,9)]
def semidome_orn(b,sx):
    """bands and rays on a big semi dome and its arch"""
    a0=0 if sx>0 else pi; P=lambda az,el,off=.07:(sx*S+(S-off)*math.cos(el)*math.cos(a0+az),(S-off)*math.cos(el)*math.sin(a0+az),25.4+(S-off)*math.sin(el))
    for xa,xb,mt in((-.55,.70,'ornB'),(.70,1.05,'ornD'),(1.05,2.2,'ornA')):
        T=np.linspace(0,pi,49); ribbon(b,[(sx*(S+xa),15.38*math.cos(t),25.4+15.38*math.sin(t)) for t in T],[(sx*(S+xb),15.38*math.cos(t),25.4+15.38*math.sin(t)) for t in T],mt)
    for k in range(14):
        az=(-84.5+13*k)*D; E=np.linspace(3*D,70*D,18); w=lambda e:(.50*math.cos(e)+.10)/(S*max(.05,math.cos(e))); ribbon(b,[P(az-w(e),e) for e in E],[P(az+w(e),e) for e in E],'ornC')
    Z=np.linspace(-pi/2,pi/2,41)
    for e0,e1,mt in((69,73,'ornB'),(73,74.5,'ornD'),(25,27.4,'ornA')): ribbon(b,[P(a,e0*D,.10) for a in Z],[P(a,e1*D,.10) for a in Z],mt)
    mp=cyl((sx*S,0),sph(S,25.4),a0)
    for g in(-52,-26,0,26,52): frame(b,mp,(g*D*S,27,1.9,2.6),.32,.10,'ornD')
def nave(b):
    for s in(-1,1):
        m,L=straight((-S,-S),(S,-S)) if s<0 else straight((S,S),(-S,S)); lo=[(L*(i+.5)/5,7.2,5.2,0,1) for i in range(5)]; up=[(L*(i+.5)/7,16.6,3.7,0,1) for i in range(7)]
        b.panel(m,0,L,7.2,11.6,0,1.1,lo,('white','slate','white'),glass=None); b.panel(m,0,L,16.6,23.2,0,1.1,up,('white','slate','white'),glass=None); scrollwork(b,m,lo,(0,L),11.05,.34,2+s,.42); scrollwork(b,m,up,(0,L),21.62,.26,12+s,.62); b.panel(m,0,L,11.6,12.8,.2,.7,(),('white','inner','white'))
        for o in lo: frame(b,m,o,.34,.09,'frieze')
        for o in up: frame(b,m,o,.26,.08,'frieze')
        for i in range(6): icol(b,*m(L*i/5,0,.55)[:2],0,7.2,.55)
        for i in range(8): icol(b,*m(L*i/7,0,.55)[:2],11.7,4.9,.36)
        P=sideways(s); cornice2(b,P,11.35,1.); cornice2(b,P,22.75,1.1); mould(b,P,21.7,[(0,0),(.05,0),(.05,.5),(0,.5)],'white','frieze')
        # tympanum and great arch
        ty=[(L*(i+.5)/7,25.4,2.1,2.3,1) for i in range(7)]+[(L*(i+1.5)/7,31.0,2.1,2.3,1) for i in range(5)]; b.panel(m,0,L,23.2,40.8,.5,1.5,ty,('wall','mosaic','mosaicp')); mt=lambda u,z,d:m(u,z,d+.5)
        for o in ty: frame(b,mt,o,.36,.05,'ornD')
        for z0,z1,q in((24.1,25.0,'ornA'),(29.7,30.6,'ornE'),(35.3,36.2,'ornB')): h=math.sqrt(max(0,15.2**2-max(0,z1-25.4)**2)); U=np.linspace(L/2-h,L/2+h,30); ribbon(b,[mt(u,z0,-.05) for u in U],[mt(u,z1,-.05) for u in U],q)
        T=np.linspace(0,pi,49); ribbon(b,[(15.38*math.cos(t),s*(S-.55),25.4+15.38*math.sin(t)) for t in T],[(15.38*math.cos(t),s*(S+.52),25.4+15.38*math.sin(t)) for t in T],'ornB')
        ribbon(b,[mt(L/2+15.38*math.cos(t),25.4+15.38*math.sin(t),-.04) for t in T],[mt(L/2+14.5*math.cos(t),25.4+14.5*math.sin(t),-.04) for t in T],'ornA')
        m2,L2=straight((-19.4,-S),(19.4,-S)) if s<0 else straight((19.4,S),(-19.4,S))
        b.panel(m2,0,L2,23.0,41.8,1.5,4.9,[(L2/2,23.0,29.6,2.4,1)],('wall','inner','wall'),glass=None)
        from hagia import cornice
        cornice(b,(-19.4,s*(S+4.9)),(19.4,s*(S+4.9)),41.6,.5 if s<0 else -.5,.5)
        k=[(L2/2+15.6*math.cos(a),25.4+15.6*math.sin(a)) for a in np.linspace(0,pi,33)]
        for (u,z),(u2,z2) in zip(k,k[1:]):   # brick archivolt outside
            o=lambda u,z,f,d:m2(L2/2+(u-L2/2)*f,25.4+(z-25.4)*f,d); b.q([o(u,z,.95,5.1),o(u2,z2,.95,5.1),o(u2,z2,1.0,5.1),o(u,z,1.0,5.1)],[(z,0),(z2,0),(z2,.8),(z,.8)],'stone')
        ya,yb=(18.3,34.9) if s>0 else (-34.9,-18.3); vault(b,-37.9,35.9,ya,yb,8.4,2.6,9,2); vault(b,-37.9,35.9,ya,yb,19.6,2.8,9,2)
        for i in range(0,10):
            x=-37.3+72.6*i/9
            for y in(s*18.3,s*26.6):
                for z0,z1 in((0,8.4),(11.4,19.6)):
                    if abs(abs(x)-18.2)<3.2 and abs(y)<23: continue
                    b.box((x,y,z0),(1.15,1.15,z1-z0+.35),'inner'); b.box((x,y,z1-.35),(1.5,1.5,.4),'frieze'); b.box((x,y,z0),(1.45,1.45,.45),'white')
    for sx in(-1,1):
        for sy in(-1,1): b.box((sx*18.2,sy*19.2,0),(5.0,7,23.4),'inner'); b.box((sx*(S+.8),sy*(S+.8),0),(1.7,1.7,25.4),'inner')
    m,L=straight((-S,20),(-S,-20)); b.panel(m,0,L,23,41.8,0,3.4,[(L/2,23,31,2.4,1)],('wall','mosaicp','mosaicp'),glass=None)
    U=pi/2*S
    for sx,a0 in((1,0),(-1,pi)):
        mp=cyl((sx*S,0),cr(S),a0); d=lambda g:g*D*S; ops=[(d(k*50),0,10,19.0,1) for k in(-1,1)]
        if sx>0: ops+=[(0,0,11,19.0,1)]
        else: ops+=[(0,0,4.6,5.2,1),(d(17),0,2.4,3.6,1),(d(-17),0,2.4,3.6,1)]+[(d(k),12.6,2.6,4.6,1) for k in(-14,0,14)]
        b.panel(mp,-U,U,0,25.6,0,1.1,ops,('wall','inner','white'),du=1.0,glass=None,smooth=False)
        for i,o in enumerate(ops): frame(b,mp,o,(.62,.62,.62 if sx>0 else .55,.35,.35,.35,.35,.35)[i],.12,'frieze' if i>1 or sx>0 and i>1 else 'ornE')
        cornice2(b,arc((sx*S,0),S,a0-pi/2,a0+pi/2,41),24.95,1.05); hw=(18.6*D,20.6*D)
        for z in(11.35,):
            for q0,q1 in(((-90*D,-50*D-hw[0]),(-50*D+hw[0],-hw[1]),(hw[1],50*D-hw[0]),(50*D+hw[0],90*D)) if sx>0 else ((-90*D,-50*D-hw[0]),(-50*D+hw[0],50*D-hw[0]),(50*D+hw[0],90*D))): cornice2(b,arc((sx*S,0),S,a0+q0,a0+q1,max(2,int((q1-q0)*14))),z,1.)
        if sx<0: b.panel(cyl((sx*S,0),sph(S,25.4),a0),-U,U,25.4,40.9,0,.9,[(d(g),27,1.9,2.6,1) for g in(-52,-26,0,26,52)],('lead','mosaic','mosaicp'),du=1.2,dz=.8,smooth=True); semidome_orn(b,-1)
        for k in(-1,1):
            a=a0+k*50*D; c=(sx*S+S*math.cos(a),S*math.sin(a)); W=pi/2*5; mc=cyl(c,cr(5),a); lo=[(W*2*(i+.5)/3-W,6.6,4.3,0,1) for i in range(3)]; up=[(W*2*(i+.5)/5-W,15.6,2.5,0,1) for i in range(5)]
            b.panel(mc,-W,W,6.6,11.6,0,.9,lo,('white','slate','white'),du=.5,glass=None); b.panel(mc,-W,W,15.6,19.2,0,.9,up,('white','slate','white'),du=.5,glass=None); scrollwork(b,mc,lo,(-W,W),11.12,.28,40+3*sx+k,.42); scrollwork(b,mc,up,(-W,W),18.5,.20,60+3*sx+k,.36); b.panel(mc,-W,W,11.6,12.7,.1,.6,(),('white','inner','white'),du=.8)
            for o in lo: frame(b,mc,o,.28,.08,'frieze')
            for o in up: frame(b,mc,o,.20,.07,'frieze')
            A=arc(c,5,a-pi/2,a+pi/2,17); cornice2(b,A,11.35,.8); cornice2(b,A,18.75,.8)
            for i in(1,2): icol(b,*mc(W*2*i/3-W,0,.45)[:2],0,6.6,.5,'porph')
            for i in range(1,5): icol(b,*mc(W*2*i/5-W,0,.45)[:2],11.7,3.9,.33,'column',False)
            b.panel(cyl(c,sph(5,19),a),-W,W,19,23.95,0,.9,(),('lead','mosaic','white'),du=.8,dz=.5,smooth=True)
            Q=lambda az,el:(c[0]+4.93*math.cos(el)*math.cos(a+az),c[1]+4.93*math.cos(el)*math.sin(a+az),19+4.93*math.sin(el))
            for i in range(9): az=(-80+20*i)*D; E=np.linspace(9*D,66*D,10); w=lambda e:.05; ribbon(b,[Q(az-w(e),e) for e in E],[Q(az+w(e),e) for e in E],'ornC')
            b.rev((c[0],c[1],24.0),[(6.2,-1.2),(6.2,.6),(5.6,1.6),(4.2,2.6),(2.2,3.2),(.1,3.4)],'lead',20,-pi/2,pi/2,True,a)
    W=pi/2*6.6; ma=cyl((30.4,0),cr(6.6),0); ao=[(k*4.4,z,2.0,h,1) for k in(-1,0,1) for z,h in((5,4.5),(12.6,3.6))]; b.panel(ma,-W,W,-2,20,0,1.2,ao,('wall','inner','white'),du=1.)
    for o in ao: frame(b,ma,o,.30,.08,'frieze')
    A=arc((30.4,0),6.6,-pi/2,pi/2,21); cornice2(b,A,19.6,.8); cornice2(b,A,11.1,.7)
    b.panel(cyl((30.4,0),sph(6.6,20),0),-W,W,20,26.5,0,.8,(),('lead','mosaic','white'),du=.8,dz=.5,smooth=True); b.rev((30.4,0,19.6),[(7.9,0),(8.3,.2),(8.3,.6),(7.6,.8)],'stone',30,-pi/2,pi/2,False)
    # pendentives and cornice ring
    n=144; g=14; i0=len(b.v)
    for j in range(g+1):
        for k in range(n+1):
            a=2*pi*k/n; rb=S/max(abs(math.cos(a)),abs(math.sin(a))); r=lerp(S,rb,j/g); z=25.4+math.sqrt(max(0,r2*r2-r*r)); p=(r*math.cos(a),r*math.sin(a),z)
            b.v.append(p); b.uv.append((a*S,z)); b.ta.append(b.taf(p)); b.tb.append(BIG)
    for j in range(g):
        for k in range(n): q=i0+j*(n+1)+k; b.f.append((q,q+1,q+n+2,q+n+1)); b.mi.append(b.m('mosaic')); b.sm.append(True)
    ring=arc((0,0),S+.15,0,2*pi,97); cornice2(b,ring,40.35,1.15)
    # narthex vaults, door frames
    for x0,x1 in((-42.9,-39.3),(-47.9,-44.3)): vault(b,x0,x1,-30.9,30.9,8.6,2.2,1,9)
    m,L=straight((-38,35),(-38,-35)); frame(b,m,(35,0,4.6,5.2),.5,.14,'frieze'); m,L=straight((-43,31),(-43,-31)); frame(b,m,(31,0,4.6,5.2),.5,.14,'frieze')
    for k in(-4,-3,-2,-1,1,2,3,4): frame(b,m,(31+k*6.6,0,2.8,4.2),.3,.1,'frieze')
def dome_lining(b):
    """second dome: 40 ribs, hollow webs between them, medallion with a cross (called with the dome's own build times)"""
    H=14.6; q0=math.asin(4.9/H); qm=math.acos(4.75/S); n=40*8; J=26; i0=len(b.v)
    for j in range(J+1):
        q=lerp(q0,qm,j/J)
        for k in range(n+1):
            a=2*pi*k/n; o=.38*abs(math.sin(20*a))**.8*sm(q0,q0+.12,q)*(1-sm(.95,1.22,q)); r=S*math.cos(q)+o*math.cos(q); p=(r*math.cos(a),r*math.sin(a),41+H*math.sin(q)+o*math.sin(q)); b.v.append(p); b.uv.append((a*S,q*S)); b.ta.append(b.taf(p)); b.tb.append(BIG)
    for j in range(J):
        for k in range(n): q=i0+j*(n+1)+k; b.f.append((q,q+1,q+n+2,q+n+1)); b.mi.append(b.m('mosaic')); b.sm.append(True)
    b.rev((0,0,41),[(S*math.cos(q),H*math.sin(q)) for q in np.linspace(qm,pi/2-.002,10)],'medal',96)
    A=np.linspace(0,2*pi,121); Z=lambda r:41+H*math.sqrt(1-(r/S)**2)
    for ra,rb,mt in((4.70,5.30,'ornB'),(5.30,5.55,'ornD')): ribbon(b,[(ra*math.cos(a),ra*math.sin(a),Z(ra)-.12) for a in A],[(rb*math.cos(a),rb*math.sin(a),Z(rb)-.12) for a in A],mt)
    E=np.linspace(.035,math.acos(5.5/S),24)
    for i in range(40):
        a=2*pi*i/40; c,s=math.cos(a),math.sin(a); f=lambda q:.41*math.cos(q)+.05; e=lambda q:.30*(1-.6*sm(.2,1.2,q)); P=lambda q,k,d:((S-d)*math.cos(q)*c-k*s,(S-d)*math.cos(q)*s+k*c,41+(H-d)*math.sin(q))
        for g0,g1,d0,d1,mt in((-1,1,1,1,'ornC'),(-1.12,-1,0,1,'mosaicp'),(1,1.12,1,0,'mosaicp')): ribbon(b,[P(q,g0*f(q),e(q)*d0-.02) for q in E],[P(q,g1*f(q),e(q)*d1-.02) for q in E],mt)
    m=lambda u,z,d:((lambda rr:(rr*math.cos(u/S),rr*math.sin(u/S),z))((S*math.sqrt(max(1e-4,1-((z-41)/H)**2)))+d)); w=2*pi*S/40
    for i in range(40): frame(b,m,(w*(i+.5),41.45,1.55,2.75),.16,.03,'ornD')
def vis(o,f0=940,f1=1352):
    for f,h in((0,True),(f0,False),(f1,True)): o.hide_render=h; o.keyframe_insert('hide_render',frame=f)
    return o
def seraphim():
    """six winged figures: two wings folded over the head, two folded down over the body, two small ones open at the sides"""
    b=MB(); el0=34.0*D; rr=r2-.05; UV=[]
    for k in range(4):
        az0=pi/4+k*pi/2; G=random.Random(k)
        def P(x,y,off):
            el=el0+y/r2; az=az0+x/(r2*math.cos(el)); q=rr-off; return (q*math.cos(el)*math.cos(az),q*math.cos(el)*math.sin(az),25.4+q*math.sin(el))
        def feather(x,y,th,L,w,mt,off):
            c,s=math.cos(th),math.sin(th); cu=G.uniform(-.06,.06); b.taf=lambda p,d=math.hypot(x+c*L*.5,y+s*L*.5):38.15+d/6.5*1.15; sd=G.random(); pr=[(0,.55),(.45,.95),(.78,1.),(.95,.62),(1.,.15)]
            for (t0,w0),(t1,w1) in zip(pr,pr[1:]):
                pt=lambda t,e:P(x+c*L*t-s*(e*w+cu*L*t*t),y+s*L*t+c*(e*w+cu*L*t*t),off+.05*t); b.q([pt(t0,-w0),pt(t0,w0),pt(t1,w1),pt(t1,-w1)],[(t0,-1),(t0,1),(t1,1),(t1,-1)],mt); UV.extend([(t0,-1,sd),(t0,1,sd),(t1,1,sd),(t1,-1,sd)])
        def wing(A,B,Cc,w0,w1,w2,rows,n,fl,splay,mf,off,sg):
            for i in range(rows):      # from the tip to the root, so that rows overlap like tiles
                t=1-(i+.5)/rows; q=1-t; cx,cy=[A[m]*q*q+2*B[m]*q*t+Cc[m]*t*t for m in(0,1)]; tx,ty=[2*q*(B[m]-A[m])+2*t*(Cc[m]-B[m]) for m in(0,1)]; th=math.atan2(ty,tx); w=q*q*w0+2*q*t*w1+t*t*w2; m=n+(i%2)
                for j in range(m): e=2*(j+.5)/m-1; mt,kl=mf(t,e*sg); feather(cx-math.sin(th)*e*w,cy+math.cos(th)*e*w,th+splay*e*(.4+.6*t),fl*kl*G.uniform(.9,1.1),w/m*1.25+.02,mt,off+.014*i+.004*(j%2))
        for s in(-1,1):     # e*sg = +1 is the inner or trailing edge
            wing((s*.45,-.2),(s*2.0,-2.5),(s*.38,-6.3),.62,1.15,.42,19,6,.86,.16,lambda t,e:('fea1',1.1) if e>.45 and t>.12 else ('fea3',.9) if t<.16 else ('fea2',1.),.03 if s>0 else .05,-1 if s>0 else 1)
            wing((s*.45,.35),(s*2.15,1.9),(-s*.10,3.35),.55,1.0,.30,12,6,.72,.20,lambda t,e:('fea1',1.) if e>.42 and t>.2 else ('fea3',.9) if t<.18 else ('fea2',1.),.10 if s>0 else .13,1 if s>0 else -1)
            wing((s*.75,.05),(s*2.7,-.9),(s*4.35,1.55),.42,.95,.30,12,5,.78,.75,lambda t,e:('fea1',1.75) if e>.55 else ('fea1',1.3) if e>.1 and t>.35 else ('fea3',.9) if t<.2 else ('fea2',1.05),.20,-1 if s>0 else 1)
        wing((0,-.5),(0,-3.),(0,-5.9),.55,.95,.30,17,6,.80,.10,lambda t,e:('fea1',1.),.01,1); wing((0,.5),(0,1.7),(0,2.7),.55,.85,.35,8,6,.66,.12,lambda t,e:('fea1',1.),.05,1)
        for i in range(22): a=2*pi*i/22; feather(.52*math.cos(a),.05+.68*math.sin(a),a,.70,.17,'fea3' if i%2 else 'fea2',.30)
        b.taf=lambda p:38.2; n=24; R0=lambda a:(.70*math.cos(a)*(1-.12*math.sin(a)),.05+.92*math.sin(a))
        for i in range(n):
            a,q=2*pi*i/n,2*pi*(i+1)/n; b.q([P(0,.05,.42),P(*R0(a),.36),P(*R0(q),.36)],[(0,0),(math.cos(a),math.sin(a)),(math.cos(q),math.sin(q))],'face'); UV.extend([(0,0,0),(math.cos(a)*.62,math.sin(a)*.78,0),(math.cos(q)*.62,math.sin(q)*.78,0)])
    o=b.obj('seraphim'); o.data.attributes['uvm'].data.foreach_set('vector',np.asarray(UV,dtype=np.float32).ravel()); return vis(o)
def lamps():
    b=MB(); b.taf=lambda p:33.0
    for cx,cy,r,z,n in((0,0,9.6,10.2,64),(19.5,0,4.4,12.6,28),(-19.5,0,4.4,12.6,28)):
        b.rev((cx,cy,z),[(r-.03,0),(r+.03,0),(r+.03,.07),(r-.03,.07),(r-.03,0)],'gold',72,smooth=False); b.rev((cx,cy,z),[(r-.015,.07),(r-.015,.2),(r+.015,.2),(r+.015,.07)],'bronze',72)
        for i in range(n):
            a=2*pi*i/n; x,y=cx+(r+.14)*math.cos(a),cy+(r+.14)*math.sin(a); b.rev((x,y,z-.05),[(.01,-.16),(.05,-.08),(.10,.04),(.12,.14)],'bowl',8); b.rev((x,y,z+.07),[(.03,0),(.035,.05),(.004,.15)],'oil',5)
        for i in range(12):
            a=2*pi*(i+.5)/12; X,Y=cx+r*math.cos(a),cy+r*math.sin(a); T=Vector(((S-.7)*math.cos(a),(S-.7)*math.sin(a),40.6)) if not cx else Vector((math.copysign(S,cx)+.75*(X-math.copysign(S,cx)),.75*Y,25.4+11)); q=Vector((-math.sin(a),math.cos(a),0))*.012; X=Vector((X,Y,z)); b.q([X-q,X+q,T+q,T-q],[(0,0)]*4,'iron')
    vis(b.obj('oil_lamps'))
    for i,(x,y,z,e) in enumerate([(9*math.cos(a),9*math.sin(a),9.6,45) for a in np.linspace(0,2*pi,6,endpoint=False)]+[(19.5,0,12,180),(-19.5,0,12,180),(-41,-5,6.5,130),(-41,5,6.5,130),(-46,-5,6.5,110),(-46,5,6.5,110),(-28,-6,8,130),(-28,6,8,130)]+[(x,s*24,6.5,160) for s in(-1,1) for x in(-20,0,20)]+[(x,s*24,16.5,160) for s in(-1,1) for x in(-20,0,20)]):
        l=bpy.data.lights.new(f'oil{i}','POINT'); o=bpy.data.objects.new(f'oil{i}',l); C.scene.collection.objects.link(o); o.location=(x,y,z); l.energy=e; l.color=(1,.56,.24); l.shadow_soft_size=.5; o.visible_camera=False; o.visible_glossy=False; vis(o)
def furniture():
    """ambo, screen, altar canopy and seats, after the description by Paul the Silentiary (563)"""
    b=MB(); b.taf=lambda p:30.6
    for r,h in((3.1,.25),(2.9,.5)): b.rev((9,0,0),[(r*1.25,0),(r*1.25,h),(.01,h)],'white',40,sy=.8,smooth=False)
    for i in range(8): a=2*pi*(i+.5)/8; icol(b,9+3.2*math.cos(a),2.1*math.sin(a),.5,2.9,.16,'porph',False)
    b.rev((9,0,3.4),[(2.9,0),(3.75,0),(3.75,.35),(2.9,.35),(2.9,0)],'silver',40,sy=.68,smooth=False); b.rev((9,0,.5),[(1.7,0),(1.7,2.2),(2.0,2.3),(2.0,3.2),(1.85,3.2),(1.85,2.4),(.01,2.4)],'lace',36,sy=.75)
    for s in(-1,1):
        for i in range(9): b.box((9+s*(4.9-i*.36),0,0),(.36,1.5,.3+i*.27),'white')
    pts=[(19.4,y) for y in np.linspace(-6.6,6.6,9)]
    for x,y in pts: icol(b,x,y,.35,4.4,.21,'silver',False)
    b.box((19.4,0,0),(1.0,14.4,.35),'white'); b.box((19.4,0,4.75),(.75,14.2,.8),'silver')
    for y in(-4.95,-3.3,3.3,4.95): b.box((19.4,y,.35),(.14,1.35,1.15),'frieze')
    for x in(25,28):
        for y in(-1.5,1.5): icol(b,x,y,.6,4.2,.18,'silver',False)
    b.box((26.5,0,0),(5,5,.6),'white'); b.box((26.5,0,4.8),(3.9,3.9,.4),'silver'); b.rev((26.5,0,5.2),[(2.5,0),(1.7,1.0),(.8,2.4),(.12,3.6),(.12,3.8),(.3,4.0),(.02,4.3)],'silver',8,smooth=False); b.box((26.5,0,.6),(1.3,2.3,1.1),'gold')
    for i in range(6): b.rev((30.4,0,0),[(6.5-i*.55,0),(6.5-i*.55,2.6-i*.42),(6.5-(i+1)*.55,2.6-i*.42)],'white',24,-pi/2,pi/2,False)
    vis(b.obj('furniture'))
def shafts(az=523,el=41.5):
    b=MB(); CA=[];TT=[];UU=[]; th=(123-az)*D; el*=D; sun=Vector((math.cos(th)*math.cos(el),math.sin(th)*math.cos(el),math.sin(el))); d=-sun; w=2*pi/40; G=random.Random(5)
    src=[((14.9*math.cos(a*D),14.9*math.sin(a*D),43.4),(math.cos(a*D),math.sin(a*D),0),hw,1.7,st) for a,hw,st in((-83,1.5,.55),(-58,2.3,1.),(-29,1.7,.7),(3,2.0,.8))]+[((x,-S-.4,28.2),(0,-1,0),hw,2.0,st) for x,hw,st in((8.5,1.9,.9),(-3.5,1.4,.55))]
    for q,(p,n,hw,hh,k) in enumerate(src):     # the patch where each beam lands
        l=bpy.data.lights.new(f'patch{q}','SPOT'); lo=bpy.data.objects.new(f'patch{q}',l); C.scene.collection.objects.link(lo); lo.location=Vector(p)+d*1.2; lo.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); l.spot_size=2*math.atan(hw*1.05/46); l.spot_blend=.55; l.shadow_soft_size=.25; l.color=(1,.87,.66); l.energy=420000*k; lo.visible_glossy=False; vis(lo,int(33*FPS),int(44.4*FPS))
    for p,n,hw,hh,k in src:
        n=Vector(n); c=n.dot(sun)
        if c<.22: continue
        p=Vector(p); t=Vector((-n.y,n.x,0))*hw; u=Vector((0,0,hh)); L=min(60,p.z/sun.z); st=k; N=20; i0=len(b.v); nz=u.cross(d).normalized()
        for j in range(5):
            for i in range(N+1): a=2*pi*i/N; g=1+.45*j/4; q=p+t*math.cos(a)*g+u*math.sin(a)*g+d*L*j/4; b.v.append(tuple(q)); CA.append((math.cos(a),math.sin(a),0)); TT.append(tuple(u.cross(d)/t.dot(u.cross(d)))); UU.append(tuple(d.cross(t)/u.dot(d.cross(t)))); b.uv.append((st,j/4)); b.ta.append(-BIG); b.tb.append(BIG)
        flip=(t.cross(u)).dot(d)>0
        for j in range(4):
            for i in range(N): q=i0+j*(N+1)+i; f=(q,q+1,q+N+2,q+N+1); b.f.append(f if flip else f[::-1]); b.mi.append(b.m('beam')); b.sm.append(True)
    o=b.obj('shafts'); at(o.data,'bc','FLOAT_VECTOR',CA); at(o.data,'bt','FLOAT_VECTOR',TT); at(o.data,'bu','FLOAT_VECTOR',UU); o.data.attributes['uvm'].data.foreach_set('vector',np.asarray([(0,v,s) for s,v in b.uv],dtype=np.float32).ravel()); o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False; vis(o,int(33*FPS),int(44.4*FPS))
def people():
    from city import asset,scatter
    A=[]
    for v in range(5):
        b=MB(); G=random.Random(v+20); ph=G.uniform(0,6); hood=v in(0,3)
        def loft(L,mt,a0,a1,n,k1,amp,grow=0.):
            i0=len(b.v)
            for z,rx,ry,cx in L:
                fo=amp*max(.12,1-z/1.25)
                for k in range(n+1):
                    a=lerp(a0,a1,k/n); q=1+fo*(math.cos(k1*a+ph)+.55*math.cos((k1*1.7)*a+2*ph)+.3*math.sin(3*a+ph)); p=(cx+(rx+grow)*q*math.cos(a),(ry+grow)*q*math.sin(a),z); b.v.append(p);b.uv.append((a,z));b.ta.append(-BIG);b.tb.append(BIG)
            for j in range(len(L)-1):
                for k in range(n): q=i0+j*(n+1)+k; b.f.append((q,q+1,q+n+2,q+n+1)); b.mi.append(b.m(mt)); b.sm.append(True)
        body=[(0,.23,.26,.0),(.06,.235,.265,0),(.3,.205,.24,0),(.6,.175,.215,.01),(.92,.150,.190,.01),(1.0,.145,.185,.01),(1.15,.150,.205,.0),(1.27,.140,.225,-.01),(1.35,.118,.215,-.015),(1.40,.09,.165,-.015),(1.44,.065,.085,-.01),(1.50,.05,.052,.0)]
        loft(body,'robe',0,2*pi,48,9,.13)
        hem=G.choice((.12,.35,.6)); loft([(z,rx,ry,cx-.012) for z,rx,ry,cx in [(hem,.225,.262,0)]+[r for r in body if hem+.05<r[0]<1.42]],'cloak',.28*pi,1.78*pi if v%2 else 1.62*pi,40,11,.17,.030)
        for sd in(-1,1):   # arms in wide sleeves
            up=v==4; pts=[Vector((-.01,sd*.20,1.33)),Vector((.05,sd*.27,1.08)),Vector((.25,sd*(.05 if not up else .22),1.12 if not up else 1.36))]
            for a,c,ra,rb in((pts[0],pts[1],.062,.066),(pts[1],pts[2],.066,.085)):
                ax=(c-a).normalized(); e=ax.cross(Vector((.3,.1,1))).normalized(); f=ax.cross(e)
                for k in range(10): t0,t1=2*pi*k/10,2*pi*(k+1)/10; Q=lambda o,rr,t:o+(e*math.cos(t)+f*math.sin(t))*rr; b.q([Q(a,ra,t0),Q(a,ra,t1),Q(c,rb,t1),Q(c,rb,t0)],[(0,0)]*4,'robe',True)
            b.rev(tuple(pts[2]+Vector((.02,0,-.04))),[(.01,0),(.032,.03),(.03,.07),(.01,.10)],'skin',8)
        b.rev((.012,0,1.47),[(.045,0),(.05,.05),(.066,.085),(.078,.13),(.080,.18),(.066,.235),(.03,.262),(.002,.266)],'skin',16,sy=.86)
        b.box((.092,0,1.585),(.03,.022,.045),'skin',taper=.5)
        for sd in(-1,1): b.box((.083,sd*.030,1.625),(.012,.024,.010),'dark')
        if v in(1,4): b.rev((.030,0,1.45),[(.02,0),(.055,.04),(.070,.09),(.062,.12)],'hair',14,sy=.85)
        if hood: loft([(1.30,.150,.235,-.03),(1.38,.125,.185,-.03),(1.45,.105,.125,-.025),(1.53,.100,.102,-.018),(1.62,.103,.098,-.014),(1.70,.088,.082,-.014),(1.745,.052,.048,-.012),(1.76,.004,.004,-.01)],'cloak',.30*pi,1.70*pi,30,7,.10); 
        else: b.rev((-.010,0,1.55),[(.070,-.045),(.080,.0),(.088,.06),(.086,.12),(.068,.17),(.03,.196),(.002,.20)],'hair',16,sy=.92)
        A.append(asset(b,f'laity{v}'))
    for v in(1,3):     # the same figures holding a lit candle
        o=A[v]; me=o.data.copy(); b=MB(); c=(.285,.0,1.14); b.rev(c,[(.011,0),(.010,.24),(.001,.25)],'wax',6); b.rev(c,[(.001,.25),(.013,.275),(.009,.31),(.0,.345)],'flame',6); A.append(asset(b,f'candle{v}'))
    G=random.Random(3); P=[]
    def put(x,y,z=.05,a=0,vel=None,turn=.10,grp=None):
        s=G.uniform(.90,1.10)*(G.uniform(.62,.75) if G.random()<.06 else 1); w=vel or (0,0); P.append((grp if grp is not None else G.randrange(5),x,y,z,a+G.uniform(-.25,.25) if not vel else math.atan2(w[1],w[0]),s,s*G.uniform(.98,1.04),G.uniform(0,6.28),0 if vel else turn*G.uniform(.4,2.2),w[0],w[1],1 if G.random()<.16 and not vel else 0))
    x=-37.
    while x<1.5:       # two loose lines that leave a path to the west door
        x+=abs(G.gauss(.75,.5))+.15
        for s in(-1,1):
            for r in range(3):
                if G.random()<(.62,.5,.36)[r]: put(x+G.uniform(-.5,.5),s*(3.5+r*1.15+G.uniform(-.4,.4)),a=pi-s*.35+G.gauss(0,.35))
    for cx,cy,n in((-8,9,13),(-20,-8,12),(4,-10,15),(12,8,12),(-3,11,8),(14,-6,10),(16,2.6,7),(16,-2.6,7),(-13,12.5,8),(-30,9,7),(-29,-10.5,6)):
        for _ in range(n): x,y=cx+G.gauss(0,2.0),cy+G.gauss(0,1.8); put(x,y,a=math.atan2(-y,9-x) if cx>0 else pi+G.gauss(0,.6))
    for x,y,vx,vy in((-9,2.55,-.75,.02),(-15,-2.7,-.7,0),(-20,2.5,.62,0),(-27,-2.4,-.8,-.03),(-2,-2.6,-.85,.02),(-33,2.6,-.7,.02),(-12,6.9,.6,-.12),(-24,-6.8,.55,.1),(5,3.0,-.6,.05),(-6,-7.6,-.5,-.15),(10,-1.9,.5,.1),(-17,7.4,-.65,.05)): put(x,y,vel=(vx,vy))
    for _ in range(9): put(23.0+G.uniform(-1,1.3),G.uniform(-4.5,4.5),a=pi)
    for s in(-1,1):
        for _ in range(26): put(G.uniform(-14,14),s*16.25,11.75,a=-s*pi/2)
    crowd('laity',A,P,42.,940,1352); P=[]
    for cx,cy,n in((-57,6,6),(-58.5,-7,5),(-64,12.5,7),(-66,-12,6),(-75.5,7,6),(-77,-10.5,6),(-82,12,7),(-84,-3.5,4),(-60,24.8,7),(-74,25.5,8),(-84,25,6),(-68,-25.3,7),(-80,-25,6),(-90.5,7,6),(-91,-10,5)):
        for _ in range(n): x,y=cx+G.gauss(0,1.1),cy+G.gauss(0,1.0); put(x,y,-.45,a=math.atan2(cy-y,cx-x)+G.gauss(0,.5))
    for x,y,vx,vy in((-54,2.7,-.8,.05),(-55,-2.9,.7,0),(-61,-3.6,-.8,-.1),(-62,4.2,.75,-.12),(-68,8.5,-.6,.2),(-71,-7.5,.7,.15),(-79,4.5,.8,0),(-81,-7,-.6,.3),(-63,17,.7,0),(-76,17.5,-.75,0),(-59,-17,-.7,0),(-73,-17.5,.65,0),(-65,26.5,-.8,0),(-79,26,.7,0),(-64,-26,.75,0)): put(x,y,-.45,vel=(vx,vy))
    crowd('court',A,[(*p[:-1],0) for p in P],46.,1200,1600)
def crowd(name,A,P,T0,f0,f1):
    """standing people sway and turn a little, walkers move on with a step; everything is a function of time"""
    P=np.array(P,float)
    for k in range(7):
        q=P[P[:,0]==k] if k<5 else P[(P[:,0]==(1,3)[k-5])&(P[:,11]>0)]
        if not len(q): continue
        me=bpy.data.meshes.new(f'{name}{k}'); me.from_pydata(q[:,1:4],[],[]); at(me,'rz','FLOAT',q[:,4]); at(me,'scl','FLOAT_VECTOR',q[:,[5,5,6]]); at(me,'ph','FLOAT',q[:,7]); at(me,'tu','FLOAT',q[:,8]); at(me,'vel','FLOAT_VECTOR',np.c_[q[:,9:11],q[:,9]*0]); at(me,'id','INT',(P[:,7]*1e5).astype(int)[(P[:,0]==k) if k<5 else (P[:,0]==(1,3)[k-5])&(P[:,11]>0)])
        o=bpy.data.objects.new(f'{name}{k}',me); C.scene.collection.objects.link(o); g=GN(f'{name}{k}'); t=GT(g); T=t.add('GeometryNodeInputSceneTime').outputs['Seconds']; ph=t.na('ph'); mv=t.M('MINIMUM',t.V('LENGTH',t.na('vel',1)),1.); st=t.M('SUBTRACT',1,t.M('GREATER_THAN',mv,.1)); wk=t.M('GREATER_THAN',mv,.1)
        sn=lambda f,m=1.:t.M('SINE',t.M('ADD',t.M('MULTIPLY',T,f),t.M('MULTIPLY',ph,m)))
        rz=t.M('ADD',t.na('rz'),t.M('MULTIPLY',t.na('tu'),t.M('ADD',sn(.55),t.M('MULTIPLY',sn(1.27,2.3),.45)))); rx=t.M('ADD',t.M('MULTIPLY',st,t.M('MULTIPLY',sn(.9,1.7),.030)),t.M('MULTIPLY',wk,t.M('MULTIPLY',sn(5.4),.045))); ry=t.M('ADD',t.M('MULTIPLY',st,t.M('MULTIPLY',sn(.7,3.1),.018)),t.M('MULTIPLY',wk,.05))
        off=t.V('ADD',t.V('SCALE',t.na('vel',1),t.M('SUBTRACT',T,T0)),t.add('ShaderNodeCombineXYZ',{2:t.M('MULTIPLY',wk,t.M('MULTIPLY',t.M('ABSOLUTE',sn(5.4)),.035))}).outputs[0])
        sp=t.add('GeometryNodeSetPosition'); t.put(sp.inputs['Geometry'],t.add('NodeGroupInput').outputs[0]); t.put(sp.inputs['Offset'],off); oi=t.add('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value=A[k]; oi.inputs['As Instance'].default_value=True
        ip=t.add('GeometryNodeInstanceOnPoints'); t.put(ip.inputs['Points'],sp.outputs[0]); t.put(ip.inputs['Instance'],oi.outputs['Geometry']); er=t.add('FunctionNodeEulerToRotation'); t.put(er.inputs[0],t.add('ShaderNodeCombineXYZ',{0:rx,1:ry,2:rz}).outputs[0]); t.put(ip.inputs['Rotation'],er.outputs[0]); t.put(ip.inputs['Scale'],t.na('scl',1)); t.put(t.add('NodeGroupOutput').inputs[0],ip.outputs[0]); o.modifiers.new('crowd','NODES').node_group=g; vis(o,f0,f1)
# ---------- the forecourt
def atrium():
    b=MB(); b.taf=lambda p:18.6+max(0,p[2])/9*1.5; b.tbf=lambda p:56.6+(9-p[2])*.06; M3=('wall','plaster','stone')
    for s in(-1,1):
        m,L=straight((-94,s*30),(-50,s*30)) if s<0 else straight((-50,30),(-94,30)); b.panel(m,0,L,-1.5,7.5,0,.8,[(L*(i+.5)/9,1.5,2,2.2,1) for i in range(9)],M3,glass=None); b.gable((-72,s*26.4,6.6),(46,9.4,2.6),'tile',0,.4,'wall')
        m,L=straight((-94,s*22.2),(-50,s*22.2)) if s<0 else straight((-50,22.2),(-94,22.2)); ops=[(L*(i+.5)/11,3.7,3.1,0,1) for i in range(11)]; b.panel(m,0,L,3.7,6.7,0,.8,ops,('plaster','white','stone'),glass=None,du=2); cornice2(b,[(x,s*22.2,0,-s) for x in(-94,-50)],6.2,.6)
        for o in ops: frame(b,m,o,.26,.05,'frieze')
        for i in range(12): x,y,_=m(L*i/11,0,.4); icol(b,x,y,-.45,4.15,.27,'greycol' if i%3 else 'column',False)
        for i in range(12): x,y,_=m(L*i/11,0,4.1); b.box((x,y,6.3),(.22,7.4,.28),'wood')
    m,L=straight((-95,30),(-95,-30)); b.panel(m,0,L,-1.5,8,0,1,[(L*(i+.5)/9,-.5,3,3.6,1) for i in range(9)],M3,glass=None); b.gable((-91.5,0,7),(60,8,2.8),'tile',pi/2,.4,'wall')
    m,L=straight((-88,22.2),(-88,-22.2)); ops=[(L*(i+.5)/9,3.9,3.9,0,1) for i in range(9)]; b.panel(m,0,L,3.9,7.2,0,.8,ops,('plaster','white','stone'),glass=None,du=2); cornice2(b,[(-88,y,1,0) for y in(-22.2,22.2)],6.7,.6)
    for o in ops: frame(b,m,o,.3,.05,'frieze')
    for i in range(10): x,y,_=m(L*i/9,0,.4); icol(b,x,y,-.45,4.35,.30,'greycol' if i%3 else 'porph',False)
    b.taf=lambda p:18.6; b.q([(-94.5,-29.5,-.45),(-49,-29.5,-.45),(-49,29.5,-.45),(-94.5,29.5,-.45)],[(0,0),(45,0),(45,59),(0,59)],'court')
    for i in range(3): b.box((-50.2-.42*i,0,-.45),(1.4,9.5-0*i,.45-.15*i),'white')
    F=(-70,0,-.45)     # basin with jets
    b.rev(F,[(4.9,0),(4.9,.14),(4.5,.14),(4.5,.28),(4.05,.28)],'white',8,smooth=False); b.rev(F,[(3.9,.28),(4.0,.42),(3.85,.5),(3.85,1.0),(4.05,1.1),(4.05,1.24),(3.6,1.24),(3.55,.5)],'white',8,smooth=False); b.rev(F,[(3.6,1.02),(.02,1.02)],'pond',40)
    for i in range(8): a=2*pi*(i+.5)/8; b.box((F[0]+3.62*math.cos(a),F[1]+3.62*math.sin(a),F[2]+.5),(.12,1.9,.5),'frieze',a)
    b.rev(F,[(.55,.3),(.32,.5),(.22,1.5),(.30,1.7),(1.25,1.95),(1.35,2.08),(1.22,2.08),(.2,1.95)],'white',28); b.rev(F,[(1.24,2.04),(.02,2.04)],'pond',24); b.rev(F,[(.06,2.0),(.22,2.15),(.24,2.4),(.10,2.7),(.01,2.8)],'bronze',14)
    for i in range(12):
        a=2*pi*i/12; pr=[(1.30+1.5*k,2.06+1.0*k*(1-k)*1.2-1.02*k*k) for k in np.linspace(0,1,9)]; c,s=math.cos(a),math.sin(a)
        for (r0,z0),(r1,z1) in zip(pr,pr[1:]):
            for e in((-s*.011,c*.011,0),(0,0,.011)): b.q([(F[0]+r0*c-e[0],r0*s-e[1],F[2]+z0-e[2]),(F[0]+r1*c-e[0],r1*s-e[1],F[2]+z1-e[2]),(F[0]+r1*c+e[0],r1*s+e[1],F[2]+z1+e[2]),(F[0]+r0*c+e[0],r0*s+e[1],F[2]+z0+e[2])],[(0,0),(.1,0),(.1,.1),(0,.1)],'jetw')
    for x,y in((-60,14),(-60,-14.5),(-80,14),(-79.5,-14.5),(-70,16.5)): b.rev((x,y,-.45),[(1.7,0),(1.7,.45),(1.4,.45),(1.35,.3)],'stone',8,smooth=False); b.rev((x,y,-.12),[(1.4,0),(.02,.12)],'soil',16)
    for x,y,rz in((-65,19.6,0),(-75,19.6,0),(-57,-19.8,0),(-72,-19.8,0),(-85.8,8,pi/2),(-85.8,-8,pi/2)): b.box((x,y,-.02),(2.6,.55,.12),'white',rz); b.box((x,y,-.45),(2.1,.4,.43),'stone',rz)
    b.obj('atrium')
def court(A):
    from city import scatter
    T=[(-60,14,0,.62),(-60,-14.5,1,.66),(-80,14,2,.70),(-79.5,-14.5,0,.58),(-70,16.5,3,.75)]
    for i,(x,y,k,s) in enumerate(T): scatter(f'courttree{i}',A['cyp'][0] if k==3 else A['tree'][k],[(x,y,-.4,i*1.9,s,s,s,19.5,56.4)])
def build_all(): lamps(); seraphim(); furniture(); shafts(); people()
