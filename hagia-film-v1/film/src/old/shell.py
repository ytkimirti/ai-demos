"""the outside of Hagia Sophia, measured from photos (tools/r4_solve.py). Metres, x east, y north, z above the nave floor.
Everything here is a skin around the interior, which keeps its own walls; frames inside swap back to the old shell (see hagia.inside)."""
from lib import *
pi=math.pi; R=random.Random(44); S=15.6
B0=20.8; ZC=41.6; TX0,TX1=11.3,18.8; TY=33.0; AY=36.4; EX=38.6; D=pi/180
NS=lambda s:(lambda u,z,d:(u,s*d,z)); EW=lambda s:(lambda u,z,d:(s*d,u,z))      # maps: along the wall, height, distance from the axis
def polar(cx,cy,a0,sy=1): return lambda u,z,d:(cx+d*math.cos(a0+u),cy+sy*d*math.sin(a0+u),z)
def split(b,pred):
    """take the faces that pred(material, centre) accepts out of a builder into a new one"""
    o=type(b)(); o.mats=list(b.mats); keep=[[],[],[]]; f2=[[],[],[]]; mp={}
    for f,mi,sm in zip(b.f,b.mi,b.sm):
        c=[sum(b.v[i][k] for i in f)/len(f) for k in range(3)]
        if pred(b.mats[mi],c):
            g=[]
            for i in f:
                if i not in mp: mp[i]=len(o.v); o.v.append(b.v[i]);o.uv.append(b.uv[i]);o.ta.append(b.ta[i]);o.tb.append(b.tb[i])
                g.append(mp[i])
            f2[0].append(tuple(g));f2[1].append(mi);f2[2].append(sm)
        else: keep[0].append(f);keep[1].append(mi);keep[2].append(sm)
    b.f,b.mi,b.sm=keep; o.f,o.mi,o.sm=f2; return o
def gw(b,m,u0,u1,z0,top,ops=(),D_=0,rv=.5,mt='wall',rm='stone',glass='glassx',du=2.5,dz=3.,k=1.,fr=.26,fm='stone',smooth=False,thick=0,proj=.10):
    """skin wall: top is a height or a function of u; ops=(centre,sill,width,straight height) with round heads. k: metres per unit of u"""
    T=top if callable(top) else (lambda u:top); bp=set(np.linspace(u0,u1,max(2,math.ceil((u1-u0)*k/du)+1 if not callable(top) else 25)).round(5))
    hd=lambda o,u:o[1]+o[3]+math.sqrt(max(0,(o[2]/2)**2-((u-o[0])*k)**2))
    for o in ops:
        n=30 if o[2]>9 else 12
        for i in range(n+1): bp.add(round(o[0]-o[2]/2/k*math.cos(pi*i/n),5))
    bp=sorted(x for x in bp if u0-1e-4<=x<=u1+1e-4); Q=lambda P,mt_,uv=None:b.q([m(*p) for p in P],uv or [(p[0]*k,p[1]) for p in P],mt_,smooth)
    for a,c in zip(bp,bp[1:]):
        if (c-a)*k<2e-3: continue
        mid=(a+c)/2; cur=(z0,z0); col=sorted([o for o in ops if abs(mid-o[0])*k<o[2]/2],key=lambda o:o[1]); seg=[]
        for o in col: seg.append((cur,(o[1],o[1]))); cur=(hd(o,a),hd(o,c)); o[1]>z0+.01 and Q([(a,o[1],D_),(c,o[1],D_),(c,o[1],D_-rv),(a,o[1],D_-rv)],rm,[(a*k,0),(c*k,0),(c*k,rv),(a*k,rv)]); Q([(a,cur[0],D_),(c,cur[1],D_),(c,cur[1],D_-rv),(a,cur[0],D_-rv)],rm if o[2]<9 else mt,[(a*k,0),(c*k,0),(c*k,rv),(a*k,rv)]); glass and Q([(a,o[1],D_-rv*.8),(c,o[1],D_-rv*.8),(c,cur[1],D_-rv*.8),(a,cur[0],D_-rv*.8)],glass,[((a-o[0])*k,0),((c-o[0])*k,0),((c-o[0])*k,cur[1]-o[1]),((a-o[0])*k,cur[0]-o[1])])
        seg.append((cur,(T(a),T(c))))
        for lo,hi in seg:
            H=max(hi[0]-lo[0],hi[1]-lo[1])
            if H<2e-3: continue
            n=max(1,math.ceil(H/dz))
            for i in range(n): f=lambda q,e:lerp(lo[e],hi[e],q/n); Q([(a,f(i,0),D_),(c,f(i,1),D_),(c,f(i+1,1),D_),(a,f(i+1,0),D_)],mt)
        if thick: Q([(a,T(a),D_),(c,T(c),D_),(c,T(c),D_-thick),(a,T(a),D_-thick)],'stone')
    for o in ops:
        for e in(-1,1): u=o[0]+e*o[2]/2/k; Q([(u,o[1],D_),(u,o[1],D_-rv),(u,o[1]+o[3],D_-rv),(u,o[1]+o[3],D_)],rm if o[2]<9 else mt,[(0,o[1]),(rv,o[1]),(rv,o[1]+o[3]),(0,o[1]+o[3])])
        if fr and o[2]<9: archi(b,m,o,D_,fr,proj,fm,k)
def archi(b,m,o,D_,w,p,mt,k=1.,foot=True):
    """projecting surround of a round headed opening"""
    r=o[2]/2; zs=o[1]+o[3]; P=[(-1,0,o[1],0)]*foot+[(-math.cos(pi*i/12),math.sin(pi*i/12),zs,1) for i in range(13)]+[(1,0,o[1],0)]*foot
    pt=lambda q,rr,d:m(o[0]+q[0]*rr/k,q[2]+q[1]*rr,D_+d); L=0
    for a,c in zip(P,P[1:]):
        l=math.hypot((c[0]-a[0])*r,c[2]+c[1]*r-a[2]-a[1]*r)
        for (r0,d0),(r1,d1) in(((r,0),(r,p)),((r,p),(r+w,p)),((r+w,p),(r+w,0))): b.q([pt(a,r0,d0),pt(c,r0,d0),pt(c,r1,d1),pt(a,r1,d1)],[(L,0),(L+l,0),(L+l,w),(L,w)],mt)
        L+=l
    if foot: h=.16; q=lambda u,z,d:m(o[0]+u/k,z,D_+d); W=r+w+.1; b.q([q(-W,o[1]-h,p*1.6),q(W,o[1]-h,p*1.6),q(W,o[1],p*1.6),q(-W,o[1],p*1.6)],[(0,0),(2*W,0),(2*W,h),(0,h)],mt); b.q([q(-W,o[1],0),q(W,o[1],0),q(W,o[1],p*1.6),q(-W,o[1],p*1.6)],[(0,0),(2*W,0),(2*W,.2),(0,.2)],mt)
def corn(b,m,u0,u1,z,d,p=.5,h=.6,mt='stone',k=1.,n=1,top='lead'):
    """three step cornice with a lead flashing"""
    U=np.linspace(u0,u1,n+1)
    for a,c in zip(U,U[1:]):
        prof=[(0,0),(p*.35,0),(p*.35,h*.3),(p*.65,h*.42),(p*.65,h*.62),(p,h*.75),(p,h)]
        for (d0,z0),(d1,z1) in zip(prof,prof[1:]): b.q([m(a,z+z0,d+d0),m(c,z+z0,d+d0),m(c,z+z1,d+d1),m(a,z+z1,d+d1)],[(a*k,z0),(c*k,z0),(c*k,z1+d1),(a*k,z1+d1)],mt)
        if top: b.q([m(a,z+h,d+p+.06),m(c,z+h,d+p+.06),m(c,z+h+.22,d-.4),m(a,z+h+.22,d-.4)],[(a*k,0),(c*k,0),(c*k,1),(a*k,1)],top); b.q([m(a,z+h,d+p+.06),m(c,z+h,d+p+.06),m(c,z+h-.1,d+p+.06),m(a,z+h-.1,d+p+.06)],[(a*k,0),(c*k,0),(c*k,.1),(a*k,.1)],top)
def shed(b,m,u0,u1,z0,d0,z1,d1,mt='lead',e=.16):
    """sloping lead roof patch with a visible edge, low side first"""
    n=max(1,int(abs(u1-u0)/6)); L=math.hypot(z1-z0,d1-d0); b.q([m(u0,z0,d0),m(u1,z0,d0),m(u1,z1,d1),m(u0,z1,d1)],[(u0,0),(u1,0),(u1,L),(u0,L)],mt); b.q([m(u0,z0,d0),m(u1,z0,d0),m(u1,z0-e,d0),m(u0,z0-e,d0)],[(u0,0),(u1,0),(u1,e),(u0,e)],mt)
    for u in(u0,u1): b.q([m(u,z0,d0),m(u,z1,d1),m(u,z1-e,d1),m(u,z0-e,d0)],[(0,0),(L,0),(L,e),(0,e)],mt)
def seg(w,rise): r=(w*w/4+rise*rise)/(2*rise); return lambda u:math.sqrt(max(0,r*r-u*u))-(r-rise)
def bvault(b,m,uc,w,zs,rise,d0,d1,ov=.35,mt='lead',ed=.28,mr='minbrick'):
    """segmental lead vault from d0 (front) back to d1, with a brick archivolt under its rim"""
    f=seg(w+2*ov,rise+ov); U=np.linspace(-w/2-ov,w/2+ov,19); q=lambda u,d,e=0:m(uc+u,zs+f(u)+e,d); L=0
    for a,c in zip(U,U[1:]):
        l=math.hypot(c-a,f(c)-f(a)); b.q([q(a,d0),q(c,d0),q(c,d1),q(a,d1)],[(d0,L),(d0,L+l),(d1,L+l),(d1,L)],mt,True); b.q([q(a,d0),q(c,d0),q(c,d0,-ed),q(a,d0,-ed)],[(L,0),(L+l,0),(L+l,ed),(L,ed)],mt)
        s=1 if d0>d1 else -1; g=seg(w,rise); r0=lambda u,k:m(uc+u*k,zs+g(u)*k-(1-k)*1.5,d0-s*.22); a_,c_=a*w/(w+2*ov),c*w/(w+2*ov); b.q([r0(a_,1.),r0(c_,1.),r0(c_,.90),r0(a_,.90)],[(L,0),(L+l,0),(L+l,.5),(L,.5)],mr); L+=l
    b.q([q(u,d1) for u in U]+[m(uc+w/2+ov,zs-1.5,d1),m(uc-w/2-ov,zs-1.5,d1)],[(u,f(u)) for u in U]+[(w/2,-1.5),(-w/2,-1.5)],'wall')     # closed at the back
def dome(b,x,y,z,r,h,mt='lead',n=40,a0=0,a1=2*pi,skirt=.35,prof=None):
    rr=(r*r+h*h)/(2*h); e=math.asin(min(1,r/rr)); p=prof or [(r+skirt,-.12),(r+skirt,.05)]+[(rr*math.sin(q),h-rr+rr*math.cos(q)) for q in np.linspace(e,.01,11)]; b.rev((x,y,z),p,mt,n,a0,a1)
def finial(b,x,y,z,k=1.): b.rev((x,y,z),[(p*k,q*k) for p,q in((.55,-.1),(.85,.25),(.95,.7),(.75,1.15),(.30,1.45),(.16,1.7),(.34,2.0),(.16,2.3),(.12,2.8),(.26,3.05),(.12,3.3),(.08,3.8),(.18,4.0),(.07,4.2),(.05,5.0),(.13,5.15),(.03,5.3),(.01,6.1))],'gold',18)
def block(b,east=True):
    """the square mass that carries the drum, with the deep outer arches"""
    for s in(-1,1):
        m=NS(s); gw(b,m,-B0,B0,21,39.75,[(0,20.5,2*11.3,5.1)],B0,3.55,rm='wall',glass=None,fr=0,dz=4); corn(b,m,-B0-.5,B0+.5,39.75,B0,.6,.95); archi(b,m,(0,25.6,22.6,0),B0,.55,.12,'wall',foot=False)
        # tympanum: seven windows below, five above, the middle one taller
        lo=[(i*3.25,26.6,1.35,1.5) for i in range(-3,4)]; hi=[(0,30.8,1.75,3.6),(-3.2,30.8,1.4,2.6),(3.2,30.8,1.4,2.6),(-6.5,30.5,1.25,1.6),(6.5,30.5,1.25,1.6)]
        gw(b,m,-11.4,11.4,21,37.2,lo+hi,17.35,.22,fr=.42,fm='tymst',proj=.06)
        for u in(-1.62,1.62): b.q([m(u-.55,30.9,17.40),m(u+.55,30.9,17.40),m(u+.55,33.7,17.40),m(u-.55,33.7,17.40)],[(0,0),(1.1,0),(1.1,2.8),(0,2.8)],'tymst')
        corn(b,m,-11.3,11.3,29.55,17.35,.16,.22,top=None)
    for s in(-1,1):
        if s>0 and not east: continue
        eastface(b,s)
def eastface(b,s):
    m=EW(s); gw(b,m,-B0,B0,21,39.75,[(0,20.5,29.5,4.9)],B0,.6,rm='wall',glass=None,fr=0)      # open to the half dome behind
    for e in(-1,1): U=[(-.8,0),(.8,0)]+[(.8*math.cos(pi*i/10),1.5+.8*math.sin(pi*i/10)) for i in range(11)]; b.q([m(e*16.9+u,34.0+z,B0+.03) for u,z in U],U,'slit'); archi(b,m,(e*16.9,34.0,1.6,1.5),B0,.22,.10,'stone'); corn(b,m,-B0-.5,B0+.5,39.75,B0,.6,.95)
    for e in(-1,1):
        for u in(16.6,17.6): b.box((s*(B0+.02),e*u,37.4),(.1,.32,1.2),'slit'); b.box((s*(B0+.05),e*u,38.6),(.12,.5,.14),'stone')
def drumroof(b,east=False):
    """roof of the block; the quarter on the east goes with the dome of 558 and is laid again"""
    for k in range(80):
        if (k<10 or k>=70)!=east: continue
        a,c=2*pi*k/80,2*pi*(k+1)/80; e=lambda a:(B0+.55)/max(abs(math.cos(a)),abs(math.sin(a))); P=lambda a,r,z:(r*math.cos(a),r*math.sin(a),z); b.q([P(a,17,41.95),P(c,17,41.95),P(c,e(c),40.8),P(a,e(a),40.8)],[(a*20,0),(c*20,0),(c*20,5),(a*20,5)],'lead')
    b.rev((0,0,41.15),[(20.4,-.35),(20.4,.1),(19.9,.4),(17,.75)],'leadd',80,*((-pi/4,pi/4) if east else (pi/4,7*pi/4)))
def tbox(b,x0,x1,m,d0,d1,z0,z1,mt='wall',lid='lead',slope=0.,ov=.18):
    """box in wall coordinates, u from x0..x1, distance d0..d1, lead lid that falls outward"""
    for u in(x0,x1): b.q([m(u,z0,d0),m(u,z0,d1),m(u,z1,d1),m(u,z1+slope,d0)],[(d0,z0),(d1,z0),(d1,z1),(d0,z1+slope)],mt)
    for d,z in((d0,z1+slope),(d1,z1)): b.q([m(x0,z0,d),m(x1,z0,d),m(x1,z,d),m(x0,z,d)],[(x0,z0),(x1,z0),(x1,z),(x0,z)],mt)
    if lid: shed(b,m,min(x0,x1)-ov,max(x0,x1)+ov,z1+.17,d1+ov,z1+slope+.17+ov*slope/max(.1,d1-d0),d0,lid)
def towers(b):
    """four buttress slabs: a front turret, then a wall that steps up to the block"""
    for s in(-1,1):
        m0=NS(s)
        for e in(-1,1):
            m=lambda u,z,d,e=e:m0(e*u,z,d); x0,x1=TX0,TX1; tx=(13.25,17.35)
            tbox(b,x0,x1,m,27.8,TY,8,35.3,lid='lead',slope=.35); tbox(b,x0,x1,m,26.5,27.9,8,35.3,slope=0.); tbox(b,x0+.95,x1,m,22.9,26.6,8,36.3,slope=.25); tbox(b,x0,x0+1,m,25.45,26.6,8,36.3,slope=.0); tbox(b,14.6,x1,m,20.5,23.0,8,38.1,slope=.3)
            tbox(b,x0+.95,14.7,m,20.5,25.5,30,39.7,slope=.4,ov=.3); shed(b,m,x0-.35,x0+1,39.87,25.8,40.3,20.6); corn(b,m,x0-.02,14.7,39.0,25.5,.22,.5,top=None)     # the wall beside the arch with its niche
            mi=lambda u,z,d,e=e:(e*(x0-(d-10)),s*u,z); gw(b,mi,20.8,25.5,22,39.72,[(23.05,24.0,3.7,11.5)],10.03,.9,rm='wall',glass='wall',fr=.0); corn(b,mi,20.8,25.8,39.05,10.03,.25,.55,top=None)
            # turret
            tbox(b,*tx,m,27.9,TY+.03,35,38.45,lid=None); mv=m; uc=sum(tx)/2; w=tx[1]-tx[0]; bvault(b,mv,uc,w,38.45,2.05,TY+.22,27.8,.16,ed=.2,mr='wall'); f=seg(w,2.05); U=np.linspace(-w/2,w/2,17)
            for d in(TY+.03,27.9): b.q([m(uc+u,38.45+f(u),d) for u in U],[(u,38.45+f(u)) for u in U],'wall')
            for (r0,r1,p) in((1.18,1.34,.10),(.0,.22,.08),(1.05,1.18,.04)):
                n=28
                for i in range(n):
                    a,c=2*pi*i/n,2*pi*(i+1)/n; q=lambda r,t,d:m(uc+r*math.cos(t),38.35+r*math.sin(t),TY+.03+d); b.q([q(r0,a,p),q(r1,a,p),q(r1,c,p),q(r0,c,p)],[(a,r0),(a,r1),(c,r1),(c,r0)],'stone'); b.q([q(r1,a,0),q(r1,a,p),q(r1,c,p),q(r1,c,0)],[(a,0),(a,.1),(c,.1),(c,0)],'stone')
            for i in range(8):    # rosette of eight petals
                a=2*pi*i/8; ca,sa=math.cos(a),math.sin(a); L=[(.30,0),(.62,.20),(.88,.17),(1.02,0),(.88,-.17),(.62,-.20)]; b.q([m(uc+r*ca-t*sa,38.35+r*sa+t*ca,TY+.10) for r,t in L],[(r,t) for r,t in L],'stone')
            for z,h in((36.35,1.0),(34.2,.75),(31.5,.6),(27.6,.5)): b.q([m(uc+u,z+v,TY+.045) for u,v in((-.13,0),(.13,0),(.13,h),(-.13,h))],[(0,0),(.2,0),(.2,h),(0,h)],'slit')
            for d,z in((30.6,31.0),(28.6,26.5),(25.0,30.5)):    # slits on the flank
                for u in(x0-.02,x1+.02): b.q([m(u,z,d-.14),m(u,z,d+.14),m(u,z+1,d+.14),m(u,z+1,d-.14)],[(0,0),(.2,0),(.2,1),(0,1)],'slit')
            corn(b,m,x0,x1,34.9,TY,.14,.35,top=None)
CAP=[(18.35,34.25),(17.9,34.55),(16.4,35.35),(14.2,36.65),(11.5,38.1),(8.5,39.45),(5.2,40.55),(2.5,41.2),(.05,41.5)]
RW=17.75
def ringbutt(k):
    """angles and steps of the buttresses round a semi dome"""
    return [(q,(20.9,30.6) if abs(q)<50 else (22.4,30.2),(19.6,33.2)) for q in(-78,-62,-39,-13,13,39,62,78)]
def semidome(b,sx,cap='lead'):
    a0=0 if sx>0 else pi; m=polar(sx*S,0,a0); H=pi/2
    gw(b,m,-H,H,20,34.3,[(g*D,30.9,1.75,1.35) for g in(-52,-26,0,26,52)],RW,.8,k=RW,du=1.4,dz=4); b.rev((sx*S,0,0),[(RW,33.7),(RW+.25,33.75),(RW+.25,34.0),(RW+.6,34.2),(RW+.6,34.3)],'stone',60,a0-H,a0+H,smooth=False)
    b.rev((sx*S,0,0),CAP,cap,72,a0-H,a0+H)
    for q,(ra,za),(rc,zc) in ringbutt(sx): (20<abs(q)<70) or radial(b,sx*S,0,a0+q*D,RW-.3,ra,20,za+.2,za-.25,2.0); radial(b,sx*S,0,a0+q*D,RW-.3,rc,za-1,zc+.25,zc-.15,1.7)
def radial(b,cx,cy,a,r0,r1,z0,zi,zo,w,mt='wall',lid='lead'):
    c,s=math.cos(a),math.sin(a); m=lambda u,z,d:(cx+d*c-u*s,cy+d*s+u*c,z); tbox(b,-w/2,w/2,m,r0,r1,z0,zo,mt,lid,zi-zo,.14)
def exedrae(b,sx):
    for e in(-1,1):
        cx,cy=sx*25.8,e*12.2; a0=(0 if sx>0 else pi)+sx*e*50*D; H=100*D; m=polar(cx,cy,a0); r=6.6
        gw(b,m,-H,H,17,28.7,[(g*D,25.6,1.15,1.15) for g in(-64,-32,0,32,64)],r,.6,k=r,du=.9); b.rev((cx,cy,0),[(r,28.3),(r+.4,28.6),(r+.4,28.75)],'stone',40,a0-H,a0+H,smooth=False); dome(b,cx,cy,28.8,r,2.9,n=40,a0=a0-H,a1=a0+H)
def apse(b):
    V=[(37,-8.7),(39.3,-8.7),(45.6,-4.45),(45.6,4.45),(39.3,8.7),(37,8.7)]
    for i,(p,q) in enumerate(zip(V,V[1:])):
        m_,L=straight(p,q); m=lambda u,z,d,f=m_:f(u,z,d); w=2.75 if i==2 else 2.3; ops=[(L/2,14.0,w,4.9),(L/2,6.4,w,4.5)] if 0<i<4 else []
        gw(b,m,0,L,-3,25.4,ops,0,.9,fr=.40,fm='apst'); corn(b,m,-.3,L+.3,25.3,0,.7,.9)
        if 0<i<4:
            for u in(0.65,L-.65): b.q([m(u-.65,-3,.22),m(u+.65,-3,.22),m(u+.65,25.3,.22),m(u-.65,25.3,.22)],[(0,0),(1.3,0),(1.3,28),(0,28)],'apst'); [b.q([m(u+g*.65,-3,0),m(u+g*.65,-3,.22),m(u+g*.65,25.3,.22),m(u+g*.65,25.3,0)],[(0,0),(.2,0),(.2,28),(0,28)],'apst') for g in(-1,1)]
        c=(36,0,28.2); r0=[m(0,26.1,.75),m(L,26.1,.75)]; b.q([r0[0],r0[1],(lerp(r0[1][0],36,.42),lerp(r0[1][1],0,.30),27.0),(lerp(r0[0][0],36,.42),lerp(r0[0][1],0,.30),27.0)],[(0,0),(L,0),(L,3),(0,3)],'lead')
    m=polar(35.6,0,0); H=pi/2; r=7.5; gw(b,m,-H,H,26,30.0,[(g*D,27.5,1.5,1.05) for g in(-66,-33,0,33,66)],r,.6,k=r,du=.9); b.rev((35.6,0,0),[(r,29.6),(r+.4,29.9),(r+.4,30.1)],'stone',40,-H,H,smooth=False); f=EW(1)
    pr=[(8.1,30.05),(8.0,30.3),(6.6,31.0),(4.4,31.75),(2.2,32.2),(.05,32.35)]; b.rev((35.6,0,0),pr,'lead',44,-H,H)
    for e in(-1,1):
        for (r0,z0),(r1,z1) in zip(pr,pr[1:]): b.q([(35.6,e*r0,z0),(31.5,e*r0,z0),(31.5,e*r1,z1),(35.6,e*r1,z1)],[(0,0),(4,0),(4,2),(0,2)],'lead',True)
        gw(b,lambda u,z,d,e=e:(u,e*d,z),31,35.6,24,30.0,(),r)
    for q in(-50,-17,17,50): radial(b,35.6,0,q*D,7.2,8.7,25.9,28.6,28.2,1.0)
def bay(b,m,uc,w,zs,rise,dep,kind=3,low=(),z0=-2,back=20.5,D_=AY,sm=.0):
    """a gallery bay with a lead vault, an arched gable and a group of windows, all the way to the ground"""
    f=seg(w,rise); ztop=lambda u:zs+f(u-uc)
    if kind==3: ops=[(uc,zs-2.5,w*.17,2.6+rise*.42-w*.085),(uc-w*.275,zs-2.0,w*.165,1.5+rise*.16),(uc+w*.275,zs-2.0,w*.165,1.5+rise*.16)]
    elif kind==2: ops=[(uc,zs-3.0,w*.30,3.0+rise*.35-w*.15),(uc-w*.33,zs-2.6,w*.17,1.9),(uc+w*.33,zs-2.6,w*.17,1.9)]
    else: ops=[(uc,zs-1.2,w*.24,1.5)]
    gw(b,m,uc-w/2,uc+w/2,z0,ztop,ops+list(low),D_,.55,fr=.30,fm='minbrick',proj=.07); bvault(b,m,uc,w,zs,rise,D_+.4,back)
def sides(b):
    for s in(-1,1):
        m=NS(s); g=lambda uc,w:[(uc+k*w*.28,11.9,1.5,2.0) for k in(-1,0,1)]+[(uc+k*w*.28,2.4,1.5,2.2) for k in(-1,0,1)]
        bay(b,m,-27.7,11.4,20.6,3.9,0,3,g(-27.7,11.4)); bay(b,m,27.7,11.0,20.6,3.7,0,3,g(27.7,11.0))
        for u,w in((-7.2,5.4),(.0,6.6),(7.2,5.4)): bay(b,m,u,w,20.6,2.4 if w>6 else 1.9,0,2,g(u,w*.9),back=27)
        for u0,u1 in((-38.6,-33.4),(-22.0,-9.9),(-4.5,-3.3),(3.3,4.5),(9.9,22.2),(33.2,38.6)): gw(b,m,u0,u1,-2,20.4,[((u0+u1)/2,12.2,1.3,1.8)] if u1-u0>3 else (),AY,.5); corn(b,m,u0,u1,20.2,AY,.35,.5)
        for x in(-33.4,-22,22.2,33.2,-9.9,9.9,-3.9,3.9): tbox(b,x-.6,x+.6,m,AY-.5,AY+.65,-2,19.6,slope=.7)     # pilaster strips
        # roofs: middle field up to the tympanum, two flanks up to the exedrae
        shed(b,m,-11.3,11.3,21.2,AY+.5,22.65,34.6,"leadp"); shed(b,m,-11.3,11.3,22.65,34.6,25.6,17.2,"leadp"); [(shed(b,m,x0,x1,20.95,AY+.5,22.6,34.6),shed(b,m,x0,x1,22.6,34.6,22.75,TY-.1)) for x0,x1 in((-19.2,-11),(11,19.2))]; [(shed(b,m,x0,x1,22.75,23.,22.8,20.2)) for x0,x1 in((-14.8,-11),(11,14.8))]; [shed(b,m,x0,x1,24.05,19.7,24.2,17.4) for x0,x1 in((-25.2,-20.4),(20.4,25.2))]; shed(b,m,-22.5,-18.8,20.95,AY+.5,24.6,20.5); shed(b,m,18.8,22.4,20.95,AY+.5,24.6,20.5); shed(b,m,-38.9,-33.2,20.95,AY+.5,23.3,20.); shed(b,m,33.0,38.9,20.95,AY+.5,23.3,20.); shed(b,m,-19.2,-11,20.95,AY+.5,21.9,TY); shed(b,m,11,19.2,20.95,AY+.5,21.9,TY)
        for u,d,r in((-6.4,24.8,2.5),(6.4,24.8,2.5),(0,22.6,2.1)): z=25.6-(d-17.2)*.17; b.rev((u,s*d,z-.6),[(r,-.3),(r,.95)],'wall',24); dome(b,u,s*d,z+.35,r,1.25,n=24,skirt=.2)
        # low flat dome over each corner bay crossing, behind the vault
        for u in(-27.7,27.7): b.rev((u,s*23.4,23.2),[(4.3,-1.5),(4.3,1.2),(4.6,1.35)],'wall',28); dome(b,u,s*23.4,24.55,4.4,1.9,n=32,skirt=.3)
        for u,d,w,l,h in((-21,29.5,2.6,3.6,2.2),(20.6,30.5,2.4,3.,1.9),(-36,28.5,3.2,5,1.6),(9.6,33.2,1.6,2.2,1.5),(-10,31.5,1.3,1.5,2.0)): tbox(b,u-w/2,u+w/2,m,d-l/2,d+l/2,19,22.2+h,slope=.35)
    for s in(-1,1):    # closed lead decks under the broken roofscape, so that no gap shows the inside
        m=NS(s)
        for x0,x1 in((18.7,38.5),(-38.3,-18.7)): shed(b,m,x0,x1,20.9,AY,22.6,34.6); shed(b,m,x0,x1,22.6,34.6,24.0,19.3); xa,xb=(33.,38.5) if x0>0 else (-38.3,-33.); b.q([(xa,s*8.3,24.4),(xb,s*8.3,24.4),(xb,s*19.6,24.2),(xa,s*19.6,24.2)],[(0,0),(5,0),(5,11),(0,11)],'lead')
        for y,xi in((8.2,33.),(19.45,26.5)): gw(b,lambda u,z,d,s=s:(u,s*d,z),xi,EX,20,lambda u:lerp(27.25,25.0,(u-26.5)/(EX-26.5)),(),y)
    # chimneys and vents
    for x,y in((-24,-30),(9,-30),(24.5,-33),(-12,29),(23,31),(33.8,-16.5)): b.box((x,y,21),(.7,.7,3.4),'minbrick'); b.box((x,y,24.4),(.95,.95,.18),'stone')
def ends(b,sx):
    """east and west walls of the gallery storey"""
    m=EW(sx); E=EX if sx>0 else 38.4
    for e in(-1,1):
        me=lambda u,z,d,e=e:m(e*u,z,d); uc=24.0; w=9.2
        if sx>0:
            bay(b,me,uc,w,20.9,3.7,0,2,[(uc+k*2.7,11.6,1.7,2.4) for k in(-1,0,1)]+[(uc+k*2.7,2.6,1.6,2.2) for k in(-1,1)],D_=E,back=31.5)
            gw(b,me,28.6,AY,-2,20.4,[(32.6,12.4,1.4,1.9),(32.6,3,1.4,1.9)],E,.5); corn(b,me,28.6,AY,20.2,E,.35,.5)
            gw(b,me,8.4,19.4,-2,24.4,[(14,17.6,1.5,2.0),(14,7,1.6,3.2)],E,.5); corn(b,me,8.4,19.4,24.2,E,.4,.55); shed(b,me,8.0,19.6,25.0,E+.45,27.4,26.5)
            shed(b,me,28.4,AY+.4,20.95,E+.5,22.6,30.5)
        else:
            gw(b,me,10.4,23,11,25.3,[(13.2,18.2,1.5,2.0),(16.4,18.2,1.9,2.2),(20,18.2,1.9,2.2)],E,.5); corn(b,me,10.4,23,25.1,E,.35,.5); shed(b,me,10.3,23.3,25.75,E+.42,27.8,28.); gw(b,lambda u,z,d,e=e:(sx*u,e*d,z),28,E,20,lambda u:lerp(27.7,25.6,(u-28)/(E-28)),[(34,22.0,1.2,1.2)],23,.4)
            for y0,y1,z0,h in((22.9,AY-.5,22.5,24.4),(19.7,23.2,22.5,27.75)): b.q([(sx*28.05,e*y0,z0),(sx*28.05,e*y1,z0 if y1<30 else 20.8),(sx*28.05,e*y1,h),(sx*28.05,e*y0,h)],[(y0,z0),(y1,z0),(y1,h),(y0,h)],'wall')     # close the open edges of the corner roofs
            b.q([(-44.3,e*31.75,19.8),(-38.4,e*31.75,19.8),(-38.4,e*31.75,24.1),(-44.3,e*31.75,22.3)],[(0,19.8),(5.9,19.8),(5.9,24.1),(0,22.3)],'wall')     # ends of the west gallery roof
            b.q([(sx*(E+.3),e*36.1,20.3),(sx*28.05,e*36.1,20.3),(sx*28.05,e*36.1,24.85),(sx*(E+.3),e*36.1,23.3)],[(0,20.3),(10.6,20.3),(10.6,24.85),(0,23.3)],'wall')
            gw(b,me,23,AY,11,22.9,[(26.5,17.0,2.0,2.0),(31.5,16.6,1.6,1.7)],E,.5); corn(b,me,23,AY,22.7,E,.3,.45); shed(b,me,22.9,AY+.4,23.3,E+.42,24.9,28.)
    if sx<0:
        # great west window, measured from the photo: arch 6.15 and 7.7 m about z 23.7, flat shoulders at 29.5, two stubby stair turrets behind them
        W=41.5; gw(b,m,-15,15,20,lambda u:max(29.45,23.7+math.sqrt(max(0,8.0**2-u*u))),[(0,21.5,12.3,2.2)],W,1.3,rm='minbrick',fr=0,glass=None); archi(b,m,(0,23.7,12.3,0),W,.8,.16,'minbrick',foot=False); archi(b,m,(0,23.7,13.9,0),W,.72,.34,'wall',foot=False); lunette(b,m,12.3,23.7,21.5,W-1.0)
        U=np.linspace(0,pi,25); r=8.15
        for q0,q1 in zip(U,U[1:]): b.q([m(r*math.cos(q0),23.7+r*math.sin(q0),W+.45),m(r*math.cos(q1),23.7+r*math.sin(q1),W+.45),m(r*math.cos(q1),23.7+r*math.sin(q1),30.5),m(r*math.cos(q0),23.7+r*math.sin(q0),30.5)],[(0,q0*r),(0,q1*r),(11,q1*r),(11,q0*r)],'lead',True); b.q([m(r*math.cos(q0),23.7+r*math.sin(q0),W+.45),m(r*math.cos(q1),23.7+r*math.sin(q1),W+.45),m((r-.25)*math.cos(q1),23.7+(r-.25)*math.sin(q1),W+.45),m((r-.25)*math.cos(q0),23.7+(r-.25)*math.sin(q0),W+.45)],[(q0,0),(q1,0),(q1,.2),(q0,.2)],'lead')
        for e in(-1,1):
            n=lambda u,z,d,e=e:m(e*u,z,d); f=lambda u,z,d,e=e:(-u,e*d,z)
            shed(b,n,5.2,15.35,29.62,W+.35,31.0,31.5); gw(b,f,30.5,W,20,lambda u:lerp(31.0,29.5,(u-31.5)/(W-31.5)),[(37.5,25.6,1.2,1.6)],15,.4); corn(b,n,8.0,15.1,29.1,W,.2,.4,top=None)
            x,y=-38.7,e*9.6; b.rev((x,y,0),[(1.85,28),(1.85,32.75),(2.12,32.95),(2.12,33.2)],'wall',20); dome(b,x,y,33.25,1.95,1.6,n=20,skirt=.25); b.rev((x,y,34.8),[(.25,0),(.16,.35),(.02,.8)],'leadd',8)
            for k in range(5): a=pi/2+k*pi/4; b.box((x+1.86*math.cos(a),y+1.86*math.sin(a),31.1),(.12,.42,1.15),'slit',a)
        a0=pi; mr=polar(-S,0,a0)     # scalloped hoods round the ring of the half dome
        for g in range(-65,66,13):
            if g%26: archi(b,mr,(g*D,31.0,1.5,1.3),RW,.2,.10,'minbrick',RW)
            U=np.linspace(0,pi,9)
            for q0,q1 in zip(U,U[1:]): h=lambda q,d,r=1.35:mr(g*D+r*math.cos(q)/RW,32.35+r*math.sin(q),d); b.q([h(q0,RW+.75),h(q1,RW+.75),h(q1,RW-1.5),h(q0,RW-1.5)],[(0,q0),(0,q1),(2.2,q1),(2.2,q0)],'lead',True); b.q([h(q0,RW+.75),h(q1,RW+.75),h(q1,RW+.75,1.12),h(q0,RW+.75,1.12)],[(q0,0),(q1,0),(q1,.2),(q0,.2)],'stone')
def lunette(b,m,w,zs,sill,d):
    """half round window with stone mullions and grilles"""
    r=w/2; U=np.linspace(-r,r,31); h=lambda u:zs+math.sqrt(max(0,r*r-u*u))
    for a,c in zip(U,U[1:]): b.q([m(a,sill,d),m(c,sill,d),m(c,h(c),d),m(a,h(a),d)],[(a,0),(c,0),(c,h(c)-sill),(a,h(a)-sill)],'glassx')
    P=lambda u0,u1,z0,z1:[b.q([m(x,z0,d+.3),m(y,z0,d+.3),m(y,z1,d+.3),m(x,z1,d+.3)],[(0,z0),(abs(y-x)+.1,z0),(abs(y-x)+.1,z1),(0,z1)],'stone') for x,y in((u0,u1),)]+[b.q([m(x,z0,d),m(x,z0,d+.3),m(x,z1,d+.3),m(x,z1,d)],[(0,z0),(.3,z0),(.3,z1),(0,z1)],'stone') for x in(u0,u1)]
    for u in(-2.3,2.3): P(u-.3,u+.3,sill,h(u)-.1)
    P(-r,r,zs+.9,zs+1.3)
def drum562(b):
    """forty piers that step outward, hooded windows between them, the wide low cap"""
    p=2*pi/40; dz=lambda z:float(np.interp(z,[42,44.6,46,48.1],[41.0,44.15,45.25,47.25]))
    for i in range(40):
        a=p*i; c,s=math.cos(a),math.sin(a); m=lambda u,z,d:(d*c-u*s,d*s+u*c,dz(z)); w=.72; W=[-w,-w*.55,0,w*.55,w]; hd=[0,.26,.36,.26,0]
        for g in(-1,1): u=g*w; b.q([m(u,42.1,17),m(u,42.1,19.9),m(u,46.0,19.05),m(u,46.9,17)],[(0,0),(3.3,0),(2,4),(0,4.8)],'leadd'); b.q([m(g*.6,46.3,17.4),m(g*.6,46.9,17.4),m(g*.6,47.85,16.75),m(g*.6,47.95,15.4),m(g*.6,46.3,15.4)],[(0,0),(0,.6),(.6,1.6),(2.,1.6),(2.,0)],'leadd')
        b.q([m(-w,42.1,19.9),m(w,42.1,19.9),m(w,46.0,19.05),m(0,46.38,18.95),m(-w,46.0,19.05)],[(-.45,0),(.45,0),(.45,4),(0,4.4),(-.45,4)],'leadd'); b.q([m(-w-.1,42.0,20.15),m(w+.1,42.0,20.15),m(w+.1,42.55,20.0),m(-w-.1,42.55,20.0)],[(0,0),(1,0),(1,.5),(0,.5)],'leadd')
        for (u0,h0),(u1,h1) in zip(zip(W,hd),list(zip(W,hd))[1:]): k=1.1; b.q([m(u0*k,46.05+h0,19.25),m(u1*k,46.05+h1,19.25),m(u1*k,46.95+h1,17),m(u0*k,46.95+h0,17)],[(u0,0),(u1,0),(u1,2.4),(u0,2.4)],'leadd',True); b.q([m(u0*k,46.05+h0,19.25),m(u1*k,46.05+h1,19.25),m(u1*k,45.93+h1,19.25),m(u0*k,45.93+h0,19.25)],[(u0,0),(u1,0),(u1,.1),(u0,.1)],'leadd')
        b.q([m(-.6,46.3,17.4),m(.6,46.3,17.4),m(.6,46.9,17.4),m(-.6,46.9,17.4)],[(-.4,0),(.4,0),(.4,1.2),(-.4,1.2)],'leadd'); b.q([m(-.68,46.85,17.55),m(.68,46.85,17.55),m(.68,47.92,16.75),m(-.68,47.92,16.75)],[(-.4,0),(.4,0),(.4,1.9),(-.4,1.9)],'lead'); b.q([m(-.68,47.92,16.75),m(.68,47.92,16.75),m(.68,48.1,15.4),m(-.68,48.1,15.4)],[(-.4,0),(.4,0),(.4,1.5),(-.4,1.5)],'lead')
        # hood over the window
        a=p*(i+.5); c,s=math.cos(a),math.sin(a); m=lambda u,z,d:(d*c-u*s,d*s+u*c,dz(z)); A=np.linspace(0,pi,11); r=.92; q=lambda t,d,rr:m(-rr*math.cos(t),44.55+rr*math.sin(t)*1.05,d)
        for t,v in zip(A,A[1:]): b.q([q(t,18.6,r),q(v,18.6,r),q(v,16.2,r+.55),q(t,16.2,r+.55)],[(0,t),(0,v),(2.4,v),(2.4,t)],'leadd',True); b.q([q(t,18.6,r),q(v,18.6,r),q(v,18.55,r-.20),q(t,18.55,r-.20)],[(t,0),(v,0),(v,.2),(t,.2)],'lead'); b.q([q(t,18.55,r-.2),q(v,18.55,r-.2),q(v,17.3,r-.2),q(t,17.3,r-.2)],[(0,t),(0,v),(1.2,v),(1.2,t)],'leadd')
        for g in(-1,1): b.q([m(g*.80,42.3,17.34),m(g*.80,44.6,17.34),m(g*1.45,44.6,17.34),m(g*1.45,42.3,17.34)],[(0,0),(0,2.3),(.6,2.3),(.6,0)],'leadd')
        b.q([m(-1.3,42.3,18.4),m(1.3,42.3,18.4),m(1.3,42.62,17.3),m(-1.3,42.62,17.3)],[(0,0),(2,0),(2,1),(0,1)],'leadd')
    b.rev((0,0,0),[(17.6,45.4),(17.1,46.1),(16.6,46.75)],'leadd',160); Rc=18.95; z0=56.85-Rc; q0=math.asin(16.55/Rc); prof=[(Rc*math.sin(q),z0+Rc*math.cos(q)) for q in np.linspace(q0,.004,24)]; b.rev((0,0,0),[(16.8,prof[0][1]-.4),(16.8,prof[0][1]-.08)]+prof,'leadp',160)
    for i in range(40):      # ribs, almost flush
        a=p*i; c,s=math.cos(a),math.sin(a); m=lambda u,z,d:(d*c-u*s,d*s+u*c,z); pr=prof[:-3:2]
        for (r0,h0),(r1,h1) in zip(pr,pr[1:]):
            f=lambda r:.10+.16*r/15; e=.06; b.q([m(-f(r0),h0+e,r0),m(f(r0),h0+e,r0),m(f(r1),h1+e,r1),m(-f(r1),h1+e,r1)],[(-.3,h0),(.3,h0),(.3,h1),(-.3,h1)],'leadp')
            for g in(-1,1): b.q([m(g*f(r0)*1.5,h0-.03,r0),m(g*f(r0),h0+e,r0),m(g*f(r1),h1+e,r1),m(g*f(r1)*1.5,h1-.03,r1)],[(0,h0),(.2,h0),(.2,h1),(0,h1)],'leadp')
def weed(b,m,u,z,d,s):
    for _ in range(12):
        a=Vector((R.gauss(0,1),R.gauss(0,1),abs(R.gauss(0,1))+.3)).normalized()*s*R.uniform(.5,1.); w=s*.16; q=Vector((R.gauss(0,1),R.gauss(0,1),0)).normalized()*w; P=lambda v:m(u+v.x,z+v.z,d+v.y); b.q([P(a*.25-q),P(a*.7-q*1.6),P(a),P(a*.7+q*1.6)],[(0,0),(1,0),(1,1),(0,1)],'weed')
def railing(b):
    """garden wall and iron railing of today"""
    y=-83.6; X=[(-58,-22),(-16,44)]
    for x0,x1 in X:
        L=x1-x0; b.box(((x0+x1)/2,y,-1.2),(L,.55,1.9),'stone'); b.box(((x0+x1)/2,y,.7),(L+.1,.75,.16),'marb'); n=int(L/6)
        for i in range(n+1): b.box((x0+L*i/n,y,-1.2),(.8,.8,3.9),'stone'); b.box((x0+L*i/n,y,2.7),(1.05,1.05,.22),'marb')
        for z in(1.05,2.25): b.box(((x0+x1)/2,y,z),(L,.05,.06),'slit')
        for i in range(int(L/.3)): b.box((x0+i*.3,y,.85),(.035,.035,1.65),'slit')
def slab(b,m,uc,w,d0,d1,z1,z0,bat=1.6,mt='minstone',lid='stone',foot=-3):
    """massive ashlar buttress: upright flanks, battered nose, coping or lead on the slope"""
    a,c=uc-w/2,uc+w/2; nz=8
    for u in(a,c): b.q([m(u,foot,d0),m(u,foot,d1+bat),m(u,z0,d1),m(u,z1,d0)],[(d0,foot),(d1+bat,foot),(d1,z0),(d0,z1)],mt)
    b.q([m(a,foot,d1+bat),m(c,foot,d1+bat),m(c,z0,d1),m(a,z0,d1)],[(a,foot),(c,foot),(c,z0),(a,z0)],mt)
    if z0>14:      # string course, a relieving arch and two slits on the nose; the face leans, so follow it
        dz_=lambda z:d1+bat*(z0-z)/(z0-foot); h=z0-4.2; corn(b,lambda u,z,d:m(u,z,d),a-.08,c+.08,h,dz_(h)-.02,.16,.3,top=None)
        if w>4.4:
            for u,z in((uc-w*.22,h+1.4),(uc+w*.22,h+1.4)): b.q([m(u-.16,z,dz_(z)+.03),m(u+.16,z,dz_(z)+.03),m(u+.16,z+1.1,dz_(z+1.1)+.03),m(u-.16,z+1.1,dz_(z+1.1)+.03)],[(0,0),(.2,0),(.2,1),(0,1)],'slit')
    for _ in range(int(w*1.6)):  # weeds in the joints
        q=R.random(); weed(b,m,uc+R.uniform(-.5,.5)*w,lerp(z1,z0,q)+.15,lerp(d0,d1,q),R.uniform(.25,.75))
    if lid=='lead': shed(b,m,a-.3,c+.3,z0+.15,d1+.35,z1+.15,d0); corn(b,m,a-.1,c+.1,z0-.45,d1,.25,.45,top=None)
    else:
        n=max(2,int((d1-d0)/1.15))
        for i in range(n):
            q0,q1=lerp(d0,d1+.25,i/n),lerp(d0,d1+.25,(i+1)/n)-.03; h=lerp(z1,z0,(i+.5)/n)+R.uniform(-.05,.05); o=.22+R.uniform(-.05,.05); tbox(b,a-o,c+o,m,q0,q1,h-.35,h+.12,'stone',None); b.q([m(a-o,h+.12,q0),m(c+o,h+.12,q0),m(c+o,h+.12,q1),m(a-o,h+.12,q1)],[(a,q0),(c,q0),(c,q1),(a,q1)],'stone')
def byzantine_buttresses(b):
    m=EW(1); slab(b,m,-7.9,4.6,38.3,47.4,20.9,20.1,2.2); slab(b,m,-18.2,3.6,38.3,47.2,20.4,19.6,2.4); slab(b,m,31.5,4.2,38.3,47,18.2,16,2)
    n=NS(1); [slab(b,n,x,6.4,AY-.2,AY+11,20.0,15.5,1.6) for x in(-27,-4,22)]
def ottoman_buttresses(b):
    m=EW(1); slab(b,m,13.6,15.4,38.3,46.8,22.3,21.5,2.6); slab(b,m,-29.5,5.4,38.3,46,19.8,18.6,2.2)
    n=NS(-1); slab(b,n,-15.1,9.6,AY-3.6,47.2,21.8,18.6,.6,'minstone','lead'); slab(b,n,15.4,9.2,AY-3.6,48.5,21.8,16.6,.7,'minstone','lead'); slab(b,n,25.6,7.4,AY-.4,49.5,19.6,13.8,.7,'minstone','lead'); slab(b,n,-3.8,3.4,AY-.3,43.6,18.6,16.2,1.0); slab(b,n,35.2,4.4,AY-.3,45,18.6,15.6,1.6); slab(b,n,-35.6,4.0,AY-.3,43,19.,17.2,1.0)
    for uc in(-15.1,15.4): gw(b,n,uc-3,uc+3,7,16.4,[(uc,8,2.8,5.)],47.36 if uc<0 else 48.95,.9,mt='minstone',glass='slit',fr=.35)
    k=NS(1); [slab(b,k,u,9,AY-3.6,47,21.8,17.5,.7,'minstone','lead') for u in(-15.1,15.1)]
def minaret(b,x,y,kind,ta,n=16):
    """heights solved from two photos: balcony 48.5, cone 56.3, tip about 69"""
    b.taf=ta; A0=pi/n
    if kind=='west':
        mt='minstone'; f0,f1,zf,z1=5.0,4.35,18.0,30.0; pr=[(2.72,30.0),(2.95,30.2),(2.95,30.7),(2.62,31.0),(2.45,45.0),(2.6,45.2),(2.6,45.5)]; bz,br,ru,zc=47.6,3.05,1.98,56.0
    elif kind=='brick':
        mt='minbrick'; f0,f1,zf,z1=3.5,3.1,11.0,15.5; pr=[(2.45,15.4),(2.45,16.0),(2.25,16.3),(2.10,44.2),(2.25,44.4),(2.25,44.7)]; bz,br,ru,zc=46.5,2.9,1.55,54.2
    else:
        mt='minstone'; f0,f1,zf,z1=3.9,3.3,13.0,22.0; pr=[(2.0,21.9),(2.0,22.5),(1.8,22.8),(1.62,45.6),(1.75,45.8),(1.75,46.1)]; bz,br,ru,zc=47.6,2.35,1.22,57.0
    ft='stone' if kind=='brick' else mt; sq=[(-1,-1),(1,-1),(1,1),(-1,1)]
    for z0,z2,a,c in((-3,1.6,f0*1.10,f0*1.10),(1.6,zf,f0,f1)):
        for (ax,ay),(bx,by) in zip(sq,sq[1:]+sq[:1]): b.q([(x+ax*a,y+ay*a,z0),(x+bx*a,y+by*a,z0),(x+bx*c,y+by*c,z2),(x+ax*c,y+ay*c,z2)],[(0,z0),(2*a,z0),(a+c,z2),(a-c,z2)],ft)
        b.box((x,y,z2-.05),(2*c+.35,2*c+.35,.4),'stone')
    r1=pr[0][0]/math.cos(pi/n)       # square foot turns into a many sided shaft
    for k in range(4):
        (ax,ay),(bx,by)=sq[k],sq[(k+1)%4]; a=-3*pi/4+k*pi/2; tp=[(x+r1*math.cos(a+pi/2*j/4),y+r1*math.sin(a+pi/2*j/4),z1) for j in range(5)]; nn=5
        for j in range(4):
            P0=[(x+lerp(ax,bx,j/4)*f1,y+lerp(ay,by,j/4)*f1,zf+.3),(x+lerp(ax,bx,(j+1)/4)*f1,y+lerp(ay,by,(j+1)/4)*f1,zf+.3)]
            for i in range(nn):
                g=lambda t:t**.62 if kind=='west' else t; h=lambda e,t:tuple(lerp(P0[e][c],tp[j+e][c],g(t) if c<2 else t) for c in range(3)); t0,t1=i/nn,(i+1)/nn; q=[h(0,t0),h(1,t0),h(1,t1),h(0,t1)]; b.q(q,[(j*2,q[0][2]),(j*2+2,q[1][2]),(j*2+1.8,q[2][2]),(j*2+.2,q[3][2])],ft)
    b.rev((x,y,0),pr,mt,n,ang=0,smooth=False)
    if kind!='brick':
        for i in range(n): a=2*pi*i/n; zz=pr[3][1] if kind=='slim' else 31.1; ztop=pr[-3][1]; r0,r2=(2.62,2.47) if kind=='west' else (1.8,1.64); c,s=math.cos(a),math.sin(a); u=lambda e,z,d:(x+d*c-e*s,y+d*s+e*c,z); w=.17; [b.q([u(-w,zz,r0+g0),u(w,zz,r0+g0),u(w,ztop,r2+g0),u(-w,ztop,r2+g0)],[(0,zz),(.35,zz),(.35,ztop),(0,ztop)],mt) for g0 in(.10,)]; [b.q([u(g*w,zz,r0-.1),u(g*w,zz,r0+.1),u(g*w,ztop,r2+.1),u(g*w,ztop,r2-.1)],[(0,zz),(.2,zz),(.2,ztop),(0,ztop)],mt) for g in(-1,1)]
    rs=pr[-1][0]; N=5       # stalactite corbels
    for j in range(N):
        t0,t1=j/N,(j+1)/N; r0,r2=lerp(rs,br-.15,t0**1.3),lerp(rs,br-.15,t1**1.3); z0,z2=lerp(pr[-1][1],bz-.35,t0),lerp(pr[-1][1],bz-.35,t1); m_=n*2
        for i in range(m_): a=2*pi*(i+(j%2)*.5)/m_; c,s=math.cos(a),math.sin(a); u=lambda e,z,d:(x+d*c-e*s,y+d*s+e*c,z); w=pi*r2/m_*.96; b.q([u(-w*.25,z0,r0),u(w*.25,z0,r0),u(w,z2,r2),u(-w,z2,r2)],[(0,z0),(w,z0),(2*w,z2),(-w,z2)],'stone'); [b.q([u(g*w*.25,z0,r0),u(g*w,z2,r2),u(g*w,z2,r0-.2)],[(0,0),(.3,.4),(0,.4)],'stone') for g in(-1,1)]
        b.rev((x,y,0),[(r0-.12,z0),(r2-.10,z2-.05),(r2,z2)],'stone',n,smooth=False)
    b.rev((x,y,0),[(br-.12,bz-.38),(br+.08,bz-.28),(br+.08,bz),(br,bz+.02),(br,bz+.14),(br-.05,bz+.16),(br-.05,bz+.98),(br+.06,bz+1.0),(br+.06,bz+1.15),(br-.2,bz+1.15),(br-.2,bz+.02),(ru,bz+.03)],'stone',n,smooth=False)
    for i in range(n): a=2*pi*(i+.5)/n; k=(br-.05)*math.cos(pi/n)+.02; c,s=math.cos(a),math.sin(a); u=lambda e,z:(x+k*c-e*s,y+k*s+e*c,z); w=br*pi/n*.72; b.q([u(-w,bz+.3),u(w,bz+.3),u(w,bz+.85),u(-w,bz+.85)],[(0,0),(1.1,0),(1.1,.7),(0,.7)],'lattice')
    b.rev((x,y,0),[(ru,bz),(ru*.96,zc-1.4),(ru*1.06,zc-1.3),(ru*1.06,zc-1.0),(ru*.98,zc-.95),(ru*.98,zc-.35),(ru*1.16,zc-.1),(ru*1.16,zc)],mt if kind!='brick' else mt,n,smooth=False)
    b.box((x,y+(-1 if y<0 else 1)*ru*.0,bz),(ru*2.02,.7,1.9),'slit',.4)
    tip=zc+(10.6 if kind!='slim' else 9.6); b.rev((x,y,0),[(ru*1.30,zc-.05),(ru*1.30,zc+.1),(ru*1.10,zc+.55),(ru*.62,lerp(zc,tip,.5)),(.10,tip)],'leadd',n); b.rev((x,y,tip-.15),[(.12,0),(.34,.35),(.10,.7),(.24,1.0),(.05,1.4),(.17,1.65),(.04,1.9),(.02,2.9)],'gold',8)
MIN=(('brick',45.2,-33.6),('slim',49.5,36.4),('west',-53.5,-32.6),('west',-53.5,32.6))
def tomb(b,x,y,r,zt,n=8,porch=0.):
    """imperial tomb: marble walls with two rows of windows, cornice, drum and ribbed lead dome, a porch with three arches"""
    zd=zt-r*.80; zw=zd-1.6; s=2*r*math.tan(pi/n)
    for k in range(n):
        a=2*pi*k/n+porch; ca,sa=math.cos(a),math.sin(a); m=lambda u,z,d:(x+d*ca-u*sa,y+d*sa+u*ca,z); gw(b,m,-s/2,s/2,-2,zw,[(e*s*.23,z,s*.20,h) for e in(-1,1) for z,h in((1.7,1.5),(zw*.60,1.7))],r,.4,'marb',rm='marb',fr=.22,fm='marb',proj=.07); corn(b,m,-s/2-.1,s/2+.1,zw-.1,r,.55,.75,'marb')
        for e in(-1,1): b.q([m(e*s/2-.0,-2,r+.12),m(e*(s/2-.35),-2,r+.12),m(e*(s/2-.35),zw,r+.12),m(e*s/2,zw,r+.12)],[(0,-2),(.35,-2),(.35,zw),(0,zw)],'marb')
        b.q([m(-s/2,-.2,r+.18),m(s/2,-.2,r+.18),m(s/2,.5,r+.18),m(-s/2,.5,r+.18)],[(0,0),(s,0),(s,.7),(0,.7)],'stone')
    rd=r*.95; gw(b,polar(x,y,0),0,2*pi,zw+.2,zd,[((i+.5)*2*pi/16,zw+.6,.75,.35) for i in range(16)],rd,.3,'marb',k=rd,du=.8,fr=.0); b.rev((x,y,0),[(r+.5,zw+.62),(rd,zw+1.0)],'lead',n*6); b.rev((x,y,0),[(rd,zd-.3),(rd+.35,zd-.05),(rd+.35,zd+.08)],'marb',48,smooth=False); dome(b,x,y,zd+.1,rd,r*.80,n=64,skirt=.3); finial(b,x,y,zt+.05,.55)
    for i in range(28): a=2*pi*i/28; ca,sa=math.cos(a),math.sin(a); rr=(rd*rd+(r*.8)**2)/(1.6*r); q0=math.asin(min(1,rd/rr)); Q=np.linspace(q0,.12,7); pr=[(rr*math.sin(q),zd+.12+r*.8-rr+rr*math.cos(q)) for q in Q]; m=lambda u,z,d:(x+d*ca-u*sa,y+d*sa+u*ca,z); [b.q([m(-.05,h0+.05,r0),m(.05,h0+.05,r0),m(.025,h1+.05,r1),m(-.025,h1+.05,r1)],[(-.2,h0),(.2,h0),(.2,h1),(-.2,h1)],'lead') for (r0,h0),(r1,h1) in zip(pr,pr[1:])]
    ca,sa=math.cos(porch),math.sin(porch); m=lambda u,z,d:(x+d*ca-u*sa,y+d*sa+u*ca,z); w=r*.72; gw(b,m,-w,w,-1,5.6,[(u*w*.64,.1,w*.5,2.9) for u in(-1,0,1)],r+3.6,.5,'marb',rm='marb',glass=None,fr=.15,fm='minbrick'); shed(b,m,-w-.4,w+.4,5.75,r+4.1,6.9,r-.1); corn(b,m,-w,w,5.0,r+3.6,.3,.6,'marb',top=None)
    for e in(-1,1): b.q([m(e*w,-1,r),m(e*w,-1,r+3.6),m(e*w,5.6,r+3.6),m(e*w,6.7,r)],[(0,-1),(3.6,-1),(3.6,5.6),(0,6.7)],'marb')
TOMBS=((-1.0,-75.5,8.6,19.4,50.9,pi),(18.0,-69.,7.8,19.4,52.3,pi/2),(35.,-63.,6.4,16.4,53.2,pi/2))
def annexes(b):
    """baptistery that became a tomb, the primary school, the timekeeper's room and the small fountain house"""
    for x,y,r,zt,t,po in TOMBS: b.taf=lambda p,t=t:t+max(0,p[2])/16*.9; tomb(b,x,y,r,zt,8,po)
    b.taf=lambda p:51.6+max(0,p[2])/14*.6; x,y,r=-27.8,-54.6,6.6
    for k in range(8): a=2*pi*k/8; ca,sa=math.cos(a),math.sin(a); s=2*r*math.tan(pi/8); m=lambda u,z,d:(x+d*ca-u*sa,y+d*sa+u*ca,z); gw(b,m,-s/2,s/2,-2,12.4,[(0,6.4,1.9,2.4)]+([(0,1.4,1.7,1.7)] if k%2 else []),r,.6,fr=.3,fm='minbrick'); corn(b,m,-s/2,s/2,12.1,r,.4,.6)
    dome(b,x,y,12.8,r+.2,3.5,n=48); finial(b,x,y,16.2,.35)
    b.taf=lambda p:55.0+max(0,p[2])/9*.4; x,y=-47.5,-64.5; m=NS(-1)       # school with its dome
    for e in(-1,1): gw(b,(lambda u,z,d,y0=y,q=e:(x+u,y0-q*d,z)),-5.2,5.2,-1,6.2,[(k*3.1,1.6,1.7,2.0) for k in(-1,0,1)],4.8,.4,'marb',rm='marb',fr=.2,fm='marb'); 
    for q in(-1,1): gw(b,lambda u,z,d,q=q:(x+q*d,y+u,z),-4.8,4.8,-1,6.2,[(k*2.9,1.6,1.7,2.0) for k in(-1,0,1)],5.2,.4,'marb',rm='marb',fr=.2,fm='marb')
    b.rev((x,y,0),[(7.9,6.1),(7.9,6.35),(3.2,7.6)],'lead',4,ang=pi/4,smooth=False); b.rev((x,y,0),[(3.3,7.0),(3.3,9.6),(3.6,9.75)],'minbrick',8,smooth=False); dome(b,x,y,9.75,3.4,2.1,n=32,skirt=.25); finial(b,x,y,11.8,.32)
def westfront(b):
    """two storey narthex with its lean-to roof, the outer narthex and the four flying buttresses"""
    m=EW(-1); ops=[(k*6.4,13.4,3.0,3.8) for k in range(-4,5)]
    for s in(-1,1):     # end walls with the slope of the lean-to roof, a blind arch and small square lights
        n=lambda u,z,d,s=s:(-u,s*d,z); top=lambda u:22.2-(u-38.4)*.30; e=lambda y,z,x,s=s:(-x,s*y,z)
        gw(b,n,38.4,49.2,-2,top,[(43.6,3.2,3.2,3.4),(41.3,11.6,1.6,1.4)],AY,.5,fr=.35,fm='minbrick'); archi(b,n,(41.6,15.6,4.6,2.6),AY,.4,.10,'minbrick',foot=False); gw(b,e,31,AY,-2,18.9,[(33.7,13.4,1.8,2.2)],49.2,.5)
        for u in(40.2,41.4,44.2,45.3,46.4): b.box((-u,s*(AY+.02),14.2),(.62,.10,.75),'slit'); b.box((-u,s*(AY+.06),14.0),(.95,.16,.18),'stone')
        b.q([n(38.2,22.42,AY+.4),n(49.6,19.0,AY+.4),n(49.6,19.0,30.5),n(38.2,22.42,30.5)],[(0,0),(0,12),(6,12),(6,0)],'lead'); b.q([n(38.2,22.42,AY+.4),n(49.6,19.0,AY+.4),n(49.6,18.75,AY+.4),n(38.2,22.17,AY+.4)],[(0,0),(12,0),(12,.2),(0,.2)],'lead'); corn(b,n,38.4,49.2,11.0,AY,.22,.4,top=None)
        tbox(b,38.0,38.9,n,AY-.2,AY+.7,-2,21.0,slope=.5); gw(b,n,49.2,55.4,-2,11.4,[(52.3,0,3.0,4.2)],AY-1.2,.8,fr=.4,fm='minbrick'); shed(b,n,49,55.8,11.6,AY-.8,13.0,30.5); gw(b,e,30.5,AY-1.2,-2,11.4,(),55.4)
    for d,z,k in((44.2,21.3,31.4),(49.2,11.0,31.4)): corn(b,m,-k,k,z,d,.6,.8)
    for o in ops: archi(b,m,o,44.2,.45,.12,'minbrick')
    for k in(-4,-3,-2,-1,1,2,3,4): archi(b,m,(k*6.6,0,2.8,4.0),49.2,.4,.12,'minbrick',foot=False)
    archi(b,m,(0,0,4.8,5.0),49.2,.55,.18,'stone',foot=False)
    shed(b,m,-32,32,11.95,49.9,13.2,44.1); shed(b,m,-32,32,22.2,44.9,24.6,37.4)
    for k in range(-4,4): tbox(b,k*6.4+2.85,k*6.4+3.55,m,44,44.75,12.5,20.6,slope=.5); tbox(b,k*6.6+2.95,k*6.6+3.65,m,49,49.8,-1,10.2,slope=.4) if k not in(-1,0) else None
    for y in(-11.2,-4.6,4.6,11.2):   # flying buttresses: pier, half arch, sloping back
        tbox(b,y-.85,y+.85,m,51.4,55.4,-1.5,10.2,'stone','stone',slope=1.6); A=[(51.4-4.2*(1-math.cos(q)) ,6.6+6.2*math.sin(q)) for q in np.linspace(0,pi/2,9)]; T=[lerp(11.6,17.2,i/8) for i in range(9)]
        A=[(lerp(51.4,44.2,i/8),6.6+6.8*math.sin(pi/2*i/8)) for i in range(9)]
        for i in range(8):
            (d0,a0),(d1,a1)=A[i],A[i+1]
            for e in(-.7,.7): b.q([m(y+e,a0,d0),m(y+e,a1,d1),m(y+e,T[i+1],d1),m(y+e,T[i],d0)],[(d0,a0),(d1,a1),(d1,T[i+1]),(d0,T[i])],'stone')
            b.q([m(y-.7,a0,d0),m(y+.7,a0,d0),m(y+.7,a1,d1),m(y-.7,a1,d1)],[(0,d0),(1.4,d0),(1.4,d1),(0,d1)],'stone'); b.q([m(y-.85,T[i]+.15,d0),m(y+.85,T[i]+.15,d0),m(y+.85,T[i+1]+.15,d1),m(y-.85,T[i+1]+.15,d1)],[(0,d0),(1.7,d0),(1.7,d1),(0,d1)],'lead')
        b.q([m(y-.7,6.6,51.4),m(y+.7,6.6,51.4),m(y+.7,11.6,51.4),m(y-.7,11.6,51.4)],[(0,6),(1.4,6),(1.4,11),(0,11)],'stone')
