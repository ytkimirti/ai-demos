"""outside geometry of round 2: the fractured dome, turrets, minarets, scaffolds, precinct, people, dust"""
from lib import *
pi=math.pi; R=random.Random(21); S=15.6
def spread(P,n,rg,cand=40):
    """well separated seeds from a point sampler"""
    S_=[P()]
    while len(S_)<n: c=[P() for _ in range(cand)]; S_.append(max(c,key=lambda p:min(sum((a-b)**2 for a,b in zip(p,q)) for q in S_)))
    return S_
def fracture(b,P,nu,nv,seeds,mats,timing,hole=None,seed=1,warp=1.3,bricks=None,peel=0,gd=.45):
    """cut a curved shell P(i,j,d) (0<=i<=nu, 0<=j<=nv, d thickness 0..1) into a few big pieces.
    Warped Voronoi cells on a fine grid; the cut lines are then relaxed into curves and roughened, inner and outer line apart, so the brick core shows."""
    rg=np.random.default_rng(seed); c=np.array([[P(i+.5,j+.5,.5) for j in range(nv)] for i in range(nu)])
    w=c+warp*np.stack([np.sin(c[...,(k+1)%3]*.55+k+seed)+.45*np.sin(c[...,(k+2)%3]*1.35+2*k)+.22*np.sin(c[...,(k+1)%3]*2.9+k*3) for k in range(3)],-1)
    sd=np.array(seeds); lab=np.argmin(((w[:,:,None,:]-sd[None,None])**2).sum(-1),-1)
    if hole is not None:
        for i in range(nu):
            for j in range(nv):
                if hole(i,j): lab[i,j]=-1
    at_=lambda i,j:lab[i,j] if 0<=i<nu and 0<=j<nv else -2
    pin=np.zeros((nu+1,nv+1),bool); pin[[0,-1]]=1; pin[:,[0,-1]]=1; nb={}
    for i in range(nu+1):
        for j in range(nv+1):
            four=[at_(i-1,j-1),at_(i,j-1),at_(i,j),at_(i-1,j)]
            if -1 in four: pin[i,j]=1
            n=[]
            if four[0]!=four[1]: n.append((i,j-1))
            if four[2]!=four[3]: n.append((i,j+1))
            if four[0]!=four[3]: n.append((i-1,j))
            if four[1]!=four[2]: n.append((i+1,j))
            if n and not pin[i,j]: nb[(i,j)]=n
    Q=np.stack(np.meshgrid(np.arange(nu+1.),np.arange(nv+1.),indexing='ij'),-1)
    for it in range(9):
        N=Q.copy(); N[1:-1,1:-1]=.6*Q[1:-1,1:-1]+.1*(Q[2:,1:-1]+Q[:-2,1:-1]+Q[1:-1,2:]+Q[1:-1,:-2])
        for (i,j),n in nb.items(): N[i,j]=.35*Q[i,j]+.65*np.mean([Q[a] for a in n],0)
        N[pin]=Q[pin]; Q=N
    U=[Q.copy(),Q.copy(),Q.copy()]
    for (i,j) in nb:
        U[2][i,j]+=rg.uniform(-.10,.10,2); a=np.array([math.sin(i*.9+j*.7),math.cos(i*.6-j*1.1)]); U[0][i,j]+=.42*a+rg.uniform(-.16,.16,2); U[1][i,j]+=.24*a+rg.uniform(-.30,.30,2)
    V=[{} for _ in range(3)]
    def vv(d,i,j):
        if (i,j) not in V[d]: V[d][(i,j)]=Vector(P(U[d][i,j][0],U[d][i,j][1],d*.5))
        return V[d][(i,j)]
    uv=lambda d,i,j:b.uvf(U[d][i,j][0],U[d][i,j][1])
    if hole is not None:     # leaded glass in the openings, gone at the first shock
        n0=len(b.v)
        for i in range(nu):
            for j in range(nv):
                if hole(i,j): q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; b.q([P(x,y,gd) for x,y in q],[b.uvf(x,y) for x,y in q],'glassx')
        b.close(n0,(0,0,40),500.,(0,0,0),(0,0,.01),1.); b.tb[n0:]=[23.4]*(len(b.v)-n0)
    for f in range(len(sd)):
        cells=[(int(i),int(j)) for i,j in np.argwhere(lab==f)]
        if not cells: continue
        n0=len(b.v); cen=c[lab==f].mean(0); area=len(cells); tf,vel,spin,off,tc=timing(cen,area); torn={}
        if peel and tf<100:   # lead sheets that tear away from the brick
            inn=[(i,j) for i,j in cells if all(at_(i+a,j+e)==f for a in range(3) for e in range(4))]; R.shuffle(inn)
            for i,j in inn:
                if len(set(torn.values()))>=peel*area/20: break
                blk=[(i+a,j+e) for a in range(2+(i%2)) for e in range(3+(j%2)) if at_(i+a,j+e)==f]
                if not any(q in torn for q in blk): torn.update({q:(i,j) for q in blk})
        for i,j in cells:
            q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; b.q([vv(0,*p) for p in q],[uv(0,*p) for p in q],mats[0]); b.q([vv(2,*p) for p in q],[uv(2,*p) for p in q],'minbrick' if (i,j) in torn else (mats[1](i,j) if callable(mats[1]) else mats[1]))
            for k,(di,dj) in enumerate(((0,-1),(1,0),(0,1),(-1,0))):
                if at_(i+di,j+dj)!=f:
                    p0,p1=q[k],q[(k+1)%4]; e=i*.49+j*.53
                    for d in(0,1): A,B,C_,D=vv(d,*p0),vv(d,*p1),vv(d+1,*p1),vv(d+1,*p0); b.q([A,B,C_,D],[(e,d*.5),(e+(B-A).length,d*.5),(e+(B-A).length,d*.5+.5),(e,d*.5+.5)],mats[2])
        fl=R.uniform(.5,3.5); h=max(.1,cen[2]-fl); th=(vel[2]+math.sqrt(vel[2]**2+19.6*h))/9.8; b.close(n0,tuple(cen),tf,vel,spin,th,off,tc); b.tb[n0:]=[b.tbf(cen)]*(len(b.v)-n0)
        for g in set(torn.values()):
            n0=len(b.v); cs=[q for q,v in torn.items() if v==g]; P2=lambda i,j:P(U[2][i,j][0],U[2][i,j][1],1.05); cc=np.mean([P2(*q) for q in cs],0)
            for i,j in cs: q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; b.q([P2(*p) for p in q],[uv(2,*p) for p in q],mats[1](i,j) if callable(mats[1]) else mats[1])
            t0=tf-R.uniform(-.25,.7) if tc<100 else tf; b.close(n0,tuple(cc),t0,(vel[0]+R.uniform(-.5,3),vel[1]+R.gauss(0,1.5),R.uniform(-.5,1.2)),(R.uniform(-3,3),R.uniform(-3,3),R.uniform(-1,1)),2.4,off,tc); b.tb[n0:]=[b.tbf(cen)]*(len(b.v)-n0)
        if bricks and tf<100:     # bricks shaken out of the broken edges
            edge=[q for q in cells if any(at_(q[0]+a,q[1]+e)!=f for a,e in((0,1),(1,0),(0,-1),(-1,0)))]
            for _ in range(int(min(110,4+area*bricks))):
                i,j=edge[R.randrange(len(edge))]; p=c[i,j]; s=R.uniform(.07,.09+.13*R.random()**2); ax=(R.uniform(1.,1.8),R.uniform(.7,1.1),R.uniform(.35,.6)); a=R.uniform(0,6.3); ca,sa=math.cos(a),math.sin(a)
                P8=[(p[0]+(x*ax[0]*ca-y*ax[1]*sa)*s,p[1]+(x*ax[0]*sa+y*ax[1]*ca)*s,p[2]+z*ax[2]*s) for z in(-1,1) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
                t0=tf+min(1.2,R.expovariate(4)); sv=b.taf; b.taf=lambda q,t0=t0:t0-.47; b.chunk(P8,('minbrick','minbrick','stone' if R.random()<.25 else 'minbrick'),t0,(vel[0]+R.gauss(0,1.6),vel[1]+R.gauss(0,1.6),vel[2]+R.uniform(-1.5,1.5))); b.taf=sv
def shellr(e):
    """outer face of the semi dome along a ray from its centre: upright ring wall, then the low lead cap"""
    import shell; pr=[(shell.RW,0.)]+[(r,z-25.4) for r,z in shell.CAP]; t=math.tan(min(e,1.5706)); best=16.6
    for (r0,z0),(r1,z1) in zip(pr,pr[1:]):
        a,b=z0-t*r0,z1-t*r1
        if a<=0<=b: q=a/(a-b) if a!=b else 0; best=math.hypot(lerp(r0,r1,q),lerp(z0,z1,q))
    return best
def dome1():
    import hagia; b=hagia.Chunks(); Rs=(S*S+64)/16; zc=49-Rs; e0=math.acos(min(1,S/Rs)); rg=np.random.default_rng(5)
    nu,nv=200,32; e1=pi/2-.05; el=lambda j:e0+(e1-e0)*j/nv; b.uvf=lambda i,j:((i/nu*2*pi)*S,j*(e1-e0)/nv*Rs)
    P=lambda i,j,d:((Rs+1.1*d)*math.cos(el(j))*math.cos(i/nu*2*pi-pi),(Rs+1.1*d)*math.cos(el(j))*math.sin(i/nu*2*pi-pi),zc+(Rs+1.1*d)*math.sin(el(j)))
    def pt(): a=rg.uniform(-pi,pi); r=S*math.sqrt(rg.random()); return (r*math.cos(a),r*math.sin(a),zc+math.sqrt(max(0,(Rs+.5)**2-r*r)))
    sd=spread(pt,34,rg)
    def tm(c,area):
        if c[0]<-3.2+2.2*math.sin(c[1]*.4): return 500.,(0,0,0),(0,0,.01),(0,0,0),999.
        k=max(0,(S-c[0])/21); y=c[1]/S
        return 24.35+k*1.35+abs(y)*.25+R.uniform(0,.10),(R.uniform(.2,1.),-y*.5+R.uniform(-.2,.2),0.),(R.uniform(-.16,.16)-y*.15,R.uniform(.22,.52),R.uniform(-.12,.12)),(.05*(1-k)+R.uniform(-.04,.04),R.uniform(-.07,.07),-(.62*(1-k)**1.5+R.uniform(.04,.16))),21.2+k*.9+R.uniform(0,.3)
    b.taf=lambda p:14.9+(p[2]-41)/8.5*2.2; b.tbf=lambda c:29.3+(49.5-c[2])/8.5*.8; fracture(b,P,nu,nv,sd,('mosaic','lead','minbrick'),tm,lambda i,j:j in(2,3,4) and i%5 in(1,2),bricks=.16,seed=2,peel=.13)
    # east semi dome
    nu2,nv2=96,44; E1=pi/2-.03; ea=lambda j:E1*j/nv2; az=lambda i:-pi/2+pi*i/nu2; b.uvf=lambda i,j:(az(i)*S,ea(j)*S)
    ro=np.array([shellr(e) for e in np.linspace(0,pi/2,200)])
    def Q(i,j,d): e=ea(j); r=S+(np.interp(e,np.linspace(0,pi/2,200),ro)-S)*d; return (S+r*math.cos(e)*math.cos(az(i)),r*math.cos(e)*math.sin(az(i)),25.4+r*math.sin(e))
    def pt2(): a=rg.uniform(-pi/2,pi/2); e=math.asin(rg.uniform(.02,1)); return (S+16*math.cos(e)*math.cos(a),16*math.cos(e)*math.sin(a),25.4+16*math.sin(e))
    s2=spread(pt2,24,rg)
    def tm2(c,area):
        k=(41.5-c[2])/16; o=Vector((c[0]-S,c[1],0)); o=o.normalized() if o.length>.1 else o
        return 23.95+(1-k)*.12+R.uniform(0,.38),(o.x*R.uniform(-.4,1.1),o.y*R.uniform(-.3,.8),R.uniform(-.8,0)),(-o.y*R.uniform(-.2,.5),o.x*R.uniform(-.2,.5),R.uniform(-.15,.15)),(o.x*R.uniform(-.04,.12),o.y*R.uniform(-.04,.12),-(.50*(1-k)**1.3+R.uniform(.02,.12))),21.0+k*.8+R.uniform(0,.35)
    hs=[int((g+90)/180*nu2) for g in(-52,-26,0,26,52)]; b.taf=lambda p:hagia.tz(p[2]); b.tbf=lambda c:28.9+R.uniform(0,.5); fracture(b,Q,nu2,nv2,s2,('mosaic',lambda i,j:'lead' if j>12 else 'wall','minbrick'),tm2,lambda i,j:5<=j<=11 and any(abs(i-h)<=2-(j==11)-(j>11) for h in hs),bricks=.16,seed=3,peel=.15,gd=.93)
    # east arch, a deep ring of brick, in a few long pieces
    na,nl=88,12; b.uvf=lambda i,j:(i*.56,j*.45)
    def A(i,l,d):
        a=min(max(pi*i/na,.0005),pi-.0005); y,z=S*math.cos(a),25.4+S*math.sin(a); f=min(20.8/max(1e-3,abs(math.cos(a))),(40.7-25.4)/max(1e-3,math.sin(a)))/S; g=lerp(1,f,l/nl); return (S+5.2*d,y*g,25.4+(z-25.4)*g)
    s3=[A(i+R.uniform(-2,2),R.uniform(2,10),R.uniform(.3,.7)) for i in np.linspace(3,na-3,12)]
    def tm3(c,area): k=1-(c[2]-25.4)/16.4; return 23.8+k*.8+R.uniform(0,.15),(R.uniform(.2,1.2),-c[1]*.04,0.),(R.uniform(-.2,.2),R.uniform(.1,.4),R.uniform(-.12,.12)),(R.uniform(.05,.2),-c[1]*.006,-(.45*(1-k)+.05)),21.0+k*.6
    fracture(b,A,na,nl,s3,('mosaic','wall','minbrick'),tm3,bricks=.3,seed=4)
    # buttresses of the first dome and of the east semi dome, they go with the vault behind them
    import shell; sv=b.taf; b.tbf=lambda c:29.3+(49.5-c[2])/8.5*.8 if c[2]>41 else 28.9
    def pier(cx,a,r0,r1,w,z0,z1,z2,tm_,mt,lid):
        c,s=math.cos(a),math.sin(a); m=lambda u,z,d:(cx+d*c-u*s,d*s+u*c,z); cc=m(0,(z0+z1)/2,(r0+r1)/2); q=tm_(cc,1); b.chunk([m(-w,z0,r0),m(w,z0,r0),m(w,z1,r0),m(-w,z1,r0),m(-w,z0,r1),m(w,z0,r1),m(w,z2,r1),m(-w,z2,r1)],(mt,mt,lid),q[0]+.02,(q[1][0]+c*.6,q[1][1]+s*.6,q[1][2]),q[2] if q[0]<100 else (0,0,.01))
    b.taf=lambda p:15.6
    for i in range(40): pier(0,2*pi*(i+.5)/40,16.2,19.6,.62,41.0,44.9,43.9,tm,'leadd','leadd')
    e_=lambda a:21.35/max(abs(math.cos(a)),abs(math.sin(a)))
    for k in range(10):     # the east quarter of the roof and its cornice
        a,c=[(-pi/4+pi/2*(k+q)/10) for q in(0,1)]; P_=lambda a,r,z:(r*math.cos(a),r*math.sin(a),z); cc=P_((a+c)/2,19.5,42); q=tm(cc,1); v=q[1]; b.chunk([P_(a,15.9,41.1),P_(c,15.9,41.1),P_(c,e_(c),40.3),P_(a,e_(a),40.3),P_(a,15.9,41.95),P_(c,15.9,41.95),P_(c,e_(c),40.8),P_(a,e_(a),40.8)],('minbrick','lead','stone'),q[0]-.25,v,q[2])
        y0,y1=[-20.8+41.6*(k+q)/10 for q in(0,1)]; q=tm3((20.9,(y0+y1)/2,41.2),1); b.chunk([(20.3,y0,39.7),(20.3,y1,39.7),(20.3,y1,40.65),(20.3,y0,40.65),(20.95,y0,39.7),(20.95,y1,39.7),(21.45,y1,40.65),(21.45,y0,40.65)],('stone','stone','stone'),q[0],q[1],q[2])
    b.taf=lambda p:hagia.tz(p[2])
    for q_,(ra,za),(rc,zc_) in shell.ringbutt(1):
        if abs(q_)<20: pier(S,q_*pi/180,shell.RW-.2,ra,1.0,24,za+.25,za-.2,tm2,'wall','lead')
        if abs(q_)<70: pier(S,q_*pi/180,shell.RW-.2,rc,.85,za-.5,zc_+.25,zc_-.2,tm2,'wall','lead')
    b.taf=sv; return b.obj('dome1')
def outward(o):
    import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.01); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o   # a volume needs a closed skin that faces out
def quake_dust():
    b=MB(); b.box((22,0,-2),(170,130,112),'dustvol'); o=outward(b.obj('dustvol'))
    for f,h in((0,True),(int(24.0*FPS),False),(int(31.2*FPS),True)): o.hide_render=h; o.keyframe_insert('hide_render',frame=f)
    b=MB(); b.box((6,6,11),(116,72,66),'firevol'); o=outward(b.obj('firevol'))
    for f,h in((0,False),(int(9.5*FPS),True)): o.hide_render=h; o.keyframe_insert('hide_render',frame=f)
    c=C.scene.cycles; c.volume_bounces=2; c.volume_biased=True; c.volume_step_rate=1.; c.volume_max_steps=160
    m=MATS['dustvol']
    for k in('volume_step_rate',):
        try: setattr(m.cycles,k,1.)
        except Exception: pass
    try: o.cycles.volume_step_size=2.2
    except Exception: pass
def ringscaf(b,x,y,r,z0,z1,n,ta,tb,a0=0):
    b.taf=ta; b.tbf=tb
    for lay in(r,r+1.3):
        c=[(x+lay*math.cos(a0+2*pi*k/n),y+lay*math.sin(a0+2*pi*k/n)) for k in range(n)]
        for (px,py),(qx,qy) in zip(c,c[1:]+c[:1]):
            z=z0; a=math.atan2(qy-py,qx-px); L=math.hypot(qx-px,qy-py)
            while z<z1:
                b.box((px,py,z),(.17,.17,2.75),'wood'); b.box(((px+qx)/2,(py+qy)/2,z+2.4),(L+.5,.12,.14),'wood',a)
                if lay==r and R.random()<.75: b.box(((px+qx)/2+(px+qx-2*x)/2*.65/r,(py+qy)/2+(py+qy-2*y)/2*.65/r,z+2.5),(L+.6,1.2,.07),'wood',a)
                z+=2.6
    b.taf=lambda p:-BIG; b.tbf=lambda p:BIG
def scaffolds():
    import hagia; b=MB()
    for x in(-15.1,15.4,25.6): t=48.6+(x+50)*.008; hagia.scaffold(b,(x-3.6,-48),(x+3.6,-48),.6,11,lambda p,t=t:t+(p[2]+2)/22*1.2,lambda p,t=t:t+2.9-(p[2])/22*.6); hagia.scaffold(b,(x-3.6,-36),(x-3.6,-47.4),-1.6,16,lambda p,t=t:t+(p[2]+2)/22*1.2,lambda p,t=t:t+2.9-(p[2])/22*.6)
    for y,t0,d in((-32.6,49.6,1.8),(32.6,50.0,1.8)):
        ta=lambda p,t0=t0,d=d:t0-.35+(p[2]+2)/62*d; tb=lambda p,t0=t0,d=d:t0+d+.35+(62-p[2])/62*1.1; ringscaf(b,-53.5,y,8.9,-1,14,4,ta,tb,pi/4); ringscaf(b,-53.5,y,6.6,14,30,8,ta,tb); ringscaf(b,-53.5,y,4.4,30,57,8,ta,tb)
    ringscaf(b,45.2,-34.2,5.4,-1,16,8,lambda p:47.6+(p[2]+2)/60*1.5,lambda p:49.6+(60-p[2])/60*.9); ringscaf(b,45.2,-34.2,3.7,16,55,8,lambda p:47.6+(p[2]+2)/60*1.5,lambda p:49.6+(60-p[2])/60*.9); return b.obj('scaffolds')
def rafters():
    """timber of the aisle roofs, seen before the lead goes on, and the ropes of the hoists"""
    import hagia; b=MB(); b.tbf=lambda p:17.6
    for s in(-1,1):
        for x in np.arange(-37,36,1.85):
            t=hagia.tz(22.5)-.35+(x+38)/74*.9; b.taf=lambda p,t=t:t; y0=17.4 if abs(x)<11 else 24
            for y,z0,z1 in((None,25.3 if abs(x)<11 else 23.6,20.9),): b.q([(x-.12,s*y0,z0),(x+.12,s*y0,z0),(x+.12,s*36.4,z1),(x-.12,s*36.4,z1)],[(0,0),(.3,0),(.3,19),(0,19)],'wood'); b.q([(x-.12,s*y0,z0-.4),(x-.12,s*y0,z0),(x-.12,s*36.4,z1),(x-.12,s*36.4,z1-.4)],[(0,0),(.3,0),(.3,19),(0,19)],'wood'); b.q([(x+.12,s*y0,z0-.4),(x+.12,s*y0,z0),(x+.12,s*36.4,z1),(x+.12,s*36.4,z1-.4)],[(0,0),(.3,0),(.3,19),(0,19)],'wood')
    return b.obj('rafters')
HOIST=((30,-49,50),(-36,-49,44),(32,49,48),(-8,-49,46),(12,-48,52),(49,-10,48),(49,14,46))
def hoists():
    b=MB(); b.taf=lambda p:9.0; b.tbf=lambda p:18.0
    for x,y,h in HOIST:     # shear legs on the ground, a rope from the head
        s=math.copysign(1,y) if abs(y)>40 else 0; q=(0 if s else 1); 
        for e in(-1,1):
            p0=Vector((x+(e*3 if s else 7),y+(s*7 if s else e*3),-1)); p1=Vector((x,y-s*3 if s else y,h)) if s else Vector((x-3,y,h)); d=(p1-p0); a=Vector((0,0,1)).cross(d).normalized()*.22; c=a.cross(d).normalized()*.22
            for u,v in((a,c),(c,-a),(-a,-c),(-c,a)): b.q([p0+u+v,p0+u-v if 0 else p0-v+u,p1-v*.6+u*.6,p1+u*.6+v*.6],[(0,0),(.4,0),(.4,40),(0,40)],'wood')
        hx,hy=(x,y-s*3) if s else (x-3,y)
        for k in(-.05,.05): b.q([(hx+k,hy,0),(hx+k+.06,hy,0),(hx+k+.06,hy,h),(hx+k,hy,h)],[(0,0),(.1,0),(.1,20),(0,20)],'wood')
    return b.obj('hoists')
def precinct():
    """walls, garden and stalls around the mosque"""
    b=MB(); b.taf=lambda p:43.; b.tbf=lambda p:60.2+R.random()*.3
    def w(x0,y0,x1,y1,h=3.2):
        L=math.hypot(x1-x0,y1-y0); a=math.atan2(y1-y0,x1-x0); n=max(1,int(L/9))
        for i in range(n): u=(i+.5)/n; b.box((lerp(x0,x1,u),lerp(y0,y1,u),-2),(L/n,.8,2+h),'stone',a); b.box((lerp(x0,x1,u),lerp(y0,y1,u),h),(L/n,1.2,.35),'minbrick',a); b.box((lerp(x0,x1,i/n),lerp(y0,y1,i/n),-2),(1.3,1.3,h+2.7),'stone',a)
    w(-100,-52,-100,-80); w(-100,-80,-46,-82); w(-36,-82,58,-80); w(58,-80,60,-46); w(-104,52,-100,30.5); b.obj('precinct')
    b=MB(); b.taf=lambda p:61.0; x,y=-12,-205   # the round pool of the park
    b.rev((x,y,-.6),[(14.2,0),(14.2,1.0),(13.4,1.0),(13.4,.6)],'white',72); b.rev((x,y,.05),[(13.5,0),(.02,0)],'water',72)
    for i in range(12): a=2*pi*i/12; b.rev((x+8*math.cos(a),y+8*math.sin(a),0),[(.08,0),(.16,2.6),(.34,3.0),(.55,1.2),(.7,0)],'jet',10)
    b.rev((x,y,0),[(.25,0),(.4,7),(.8,8.6),(1.5,5),(2.2,0)],'jet',14); b.obj('pool')
def person(k,A,asset,byz=False):
    b=MB(); L=R.uniform(.92,1.05); b.rev((0,0,0),[(.20,.02),(.27,.06),(.24,.5),(.20,.92),(.21,1.12),(.235,1.34),(.17,1.45),(.07,1.50)],'cloth',12,sy=.70)
    b.rev((0,0,0),[(.31,.16 if k<4 else .55),(.275,.6),(.235,.95),(.25,1.18),(.265,1.36),(.19,1.475)],'cloth2',14,a0=.42,a1=2*pi-.42,sy=.74); b.rev((0,0,.93),[(.245,0),(.255,.05),(.245,.11)],'linen',12,sy=.76)
    for s in(-1,1):   # arms with a little swing
        q=.10*s*(1 if k%2 else -1); p=[(0,s*.235,1.40),(q*.6,s*.315,1.12),(q+.10,s*.29,.86)]
        for (x0,y0,z0),(x1,y1,z1),r0,r1 in((*p[:2],.075,.075),(*p[1:],.08,.10)):
            c=[(math.cos(a),math.sin(a)) for a in np.linspace(0,2*pi,7)]
            for (u,v),(u2,v2) in zip(c,c[1:]): b.q([(x0+u*r0,y0+v*r0*.8,z0),(x0+u2*r0,y0+v2*r0*.8,z0),(x1+u2*r1,y1+v2*r1*.8,z1),(x1+u*r1,y1+v*r1*.8,z1)],[(0,0)]*4,'cloth2',True)
        b.rev((q+.12,s*.285,.78),[(.01,0),(.045,.04),(.035,.10)],'skin',6)
        b.box((.09*(1 if s*(k%2-.5)>0 else -1),s*.09,0),(.26,.10,.09),'cloth2')
    b.rev((.01,0,1.47),[(.055,0),(.06,.06),(.085,.10),(.10,.17),(.10,.23),(.07,.29),(.01,.31)],'skin',10)
    if byz: b.rev((-.012,0,1.60),[(.085,0),(.115,.05),(.118,.11),(.09,.17),(.04,.205),(.0,.21)],'hair',10)
    elif k%6!=5: b.rev((0,0,1.67),[(.09,0),(.155,.03),(.175,.08),(.15,.14),(.09,.16),(.05,.21),(.01,.22)],'linen',12)
    else: b.rev((0,0,1.69),[(.11,0),(.10,.10),(.03,.17),(.0,.18)],'cloth',10)
    A.setdefault('byzman' if byz else 'man',[]).append(asset(b,f'{"byz" if byz else ""}man{k}'))
def stall(A,asset):
    b=MB()
    for x in(-1.4,1.4):
        for y in(-1.1,1.1): b.box((x,y,0),(.09,.09,2.3+(y<0)*.4),'wood')
    b.q([(-1.8,-1.5,2.8),(1.8,-1.5,2.8),(1.8,1.6,2.15),(-1.8,1.6,2.15)],[(0,0),(3.6,0),(3.6,3),(0,3)],'awning'); b.box((0,.8,0),(2.6,.8,.95),'wood')
    for _ in range(9): b.box((R.uniform(-1.1,1.1),.8+R.uniform(-.25,.25),.95),(.3,.3,R.uniform(.1,.35)),R.choice(('cloth','linen','cloth2')),R.random())
    A['stall']=asset(b,'stall'); b=MB(); b.box((0,0,0),(1.9,1.2,1.2),'hstone'); b.box((0,0,1.2),(2.1,.12,.08),'wood'); [b.q([(e*.95,-.03,1.2),(e*.95,.03,1.2),(0,.03,3.2),(0,-.03,3.2)],[(0,0)]*4,'wood') for e in(-1,1)]; A['block']=asset(b,'block'); b=MB()
    for _ in range(260):
        v=Vector([R.gauss(0,1) for _ in range(3)]).normalized()*(R.random()**.3); p=Vector((v.x*.9,v.y*.9,.55+v.z*.55)); a=Vector([R.gauss(0,1) for _ in range(3)]).normalized()*R.uniform(.10,.2); c=a.orthogonal().normalized()*a.length; b.q([p-a,p-c,p+a,p+c],[(0,0)]*4,'leaf')
    A['bush']=asset(b,'bush')
