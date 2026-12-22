"""Everything that moves on its own legs or wings: gulls, pigeons, crows, storks, swallows and running people.
Every creature is a set of modelled poses; the path, the bank angle and the pose are pure functions of time, so any frame renders alone."""
from lib import *
from hagia import GN,GT
R=random.Random(11); pi=math.pi; PH=12; LV=4      # wing phases, strength of the beat
def grid(b,P,mt,smooth=True):
    """shared vertices; P[i][j] points, mt(i,j) material"""
    i0=len(b.v); n=len(P[0])
    for r in P:
        for p in r: b.v.append(tuple(p)); b.uv.append((p[0],p[1])); b.ta.append(-BIG); b.tb.append(BIG)
    for i in range(len(P)-1):
        for j in range(n-1): a=i0+i*n+j; b.f.append((a,a+1,a+n+1,a+n)); b.mi.append(b.m(mt(i,j))); b.sm.append(smooth)
def tube(b,p0,p1,r0,r1,mt,n=6):
    p0,p1=Vector(p0),Vector(p1); d=(p1-p0).normalized(); u=d.orthogonal().normalized(); v=d.cross(u); grid(b,[[p+r*(math.cos(a)*u+math.sin(a)*v) for a in np.linspace(0,2*pi,n+1)] for p,r in((p0,r0),(p1,r1))],lambda i,j:mt)
# body rings (x, half width, z) for a length of 1; wing stations: share of the half span, chord, leading edge (both by span)
GBODY=[(-.34,.012,.012),(-.24,.045,.008),(-.12,.078,0),(.02,.096,-.004),(.14,.092,0),(.24,.066,.014),(.30,.053,.024),(.35,.056,.031),(.40,.049,.031),(.435,.028,.026),(.46,.016,.021),(.50,.012,.016),(.525,.003,.008)]
SP=dict(
 gull=dict(L=.62,span=1.42,body=GBODY,st=(0,.12,.28,.44,.58,.72,.85,.94,1),ch=(.135,.142,.135,.125,.108,.085,.058,.034,.006),le=(.015,.04,.07,.092,.068,.025,-.025,-.066,-.10),c=dict(b='bwhite',k='bgrey',u='bgrey',l='bwhite',t='bblack',tip=.80,bill='bbeak',tail='bwhite'),fr=2.7,tail=(.15,.085)),
 pigeon=dict(L=.34,span=.68,body=GBODY,st=(0,.12,.28,.42,.58,.74,.88,1),ch=(.19,.20,.19,.175,.15,.12,.08,.01),le=(.02,.05,.08,.095,.06,.0,-.07,-.13),c=dict(b='bdark',k='bdark',u='bslate',l='bslate',t='bblack',tip=.80,bill='bblack',tail='bblack'),fr=5.6,tail=(.17,.10)),
 crow=dict(L=.48,span=.98,body=GBODY,st=(0,.12,.28,.42,.56,.70,.80),ch=(.18,.19,.185,.18,.17,.15,.12),le=(.02,.04,.06,.075,.055,.02,-.005),c=dict(b='bblack',k='bblack',u='bblack',l='bblack',t='bblack',tip=2,bill='bblack',tail='bblack'),fr=3.4,tail=(.20,.10),fing=5),
 stork=dict(L=1.05,span=2.05,body=[(-.30,.012,.01),(-.20,.05,.005),(-.08,.082,0),(.06,.08,0),(.14,.045,.01),(.22,.026,.012),(.30,.022,.008),(.33,.03,.008),(.365,.024,.006),(.39,.012,.002),(.46,.008,-.004),(.52,.002,-.01)],st=(0,.12,.28,.44,.58,.72,.80),ch=(.135,.145,.145,.14,.135,.125,.105),le=(.01,.02,.035,.045,.035,.01,-.005),c=dict(b='bwhite',k='bwhite',u='bwhite',l='bwhite',t='bblack',tip=.62,bill='bbeakr',tail='bwhite',rear='bblack'),fr=1.9,tail=(.12,.07),fing=6,legs=1),
 swallow=dict(L=.20,span=.46,body=GBODY,st=(0,.12,.28,.42,.6,.78,.92,1),ch=(.14,.14,.13,.115,.09,.06,.032,.004),le=(.02,.05,.075,.075,.01,-.09,-.19,-.26),c=dict(b='bdark',k='bblack',u='bblack',l='bdark',t='bblack',tip=2,bill='bblack',tail='bblack'),fr=5.,tail=(.24,.07)))
def bird(sp,lv,ph,sit=False):
    d=SP[sp]; L,h,S,c=d['L'],d['span']/2,d['span'],d['c']; b=MB(); n=8; up=.13*L if sit else 0; tl=lambda x,z:(x*math.cos(.32)-z*math.sin(.32),x*math.sin(.32)+z*math.cos(.32)) if sit else (x,z)
    rings=[]
    for x,r,z in d['body']: rings.append([(lambda q:(q[0]*L,r*.92*math.cos(a)*L,q[1]*L+up))(tl(x,z+r*math.sin(a))) for a in np.linspace(0,2*pi,n+1)])
    nb=len(rings); xs=[q[0] for q in d['body']]; bx=.43 if sp!='stork' else .38
    grid(b,rings,lambda i,j:c['bill'] if xs[i]>=bx else c['k'] if j<n//2 and xs[i]<.12 and c['k']!=c['b'] and (i<3 or sit) else c['b'])
    t0,t1=d['tail']; T=[(-.24,-.03),(-.24,.03),(-.33-t0,t1),(-.355-t0,t1*.4),(-.345-t0,0),(-.355-t0,-t1*.4),(-.33-t0,-t1)]
    if sp=='swallow': T[4]=(-.36,0)
    b.q([(lambda q:(q[0]*L,y*L,q[1]*L+up))(tl(x,.006)) for x,y in T],[(0,0)]*7,c['tail'])
    for s in(-1,1):
        if sit:
            grid(b,[[(lambda q:(q[0]*L,s*y*L,q[1]*L+up))(tl(x,z+dz*w)) for dz,y in((.055,.055),(.02,.088),(-.035,.078))] for x,z,w,y in((.16,.02,.4,0),(.06,.03,1,0),(-.12,.03,1,0),(-.30,.02,.7,0),(-.48,.015,.12,0))],lambda i,j:c['t'] if i>2 else c['u']); tube(b,(.0,s*.03*L,0),(.0,s*.035*L,up+.01),.007*L*1.6,.007*L*1.6,'bbeak' if sp=='gull' else 'bbeakr',4); continue
        if d.get('legs'): tube(b,(-.22*L,s*.012*L,0),(-.66*L,s*.012*L,-.012*L),.008,.006,'bbeakr',4)
        am=(0.0,.30,.55,.80)[lv]; w=2*pi*ph/PH; a=.13+am*(.12+.8*math.sin(w)); fold=max(0,math.cos(w))*am; be=-.20+am*(.95*math.sin(w-1.15)-.25); W=.44 if .44 in d['st'] else .42
        def pt(q,x,z):
            qi=min(q,W); y=qi*h*math.cos(a); zz=qi*h*math.sin(a)
            if q>W: k=(q-W)*h*(1-.38*fold); y+=k*math.cos(a+be); zz+=k*math.sin(a+be); x-=k*fold*.75
            return (x+.06*L,s*(y+.045*L),zz+z+.035*L)
        P=[]
        for q,ch,le in zip(d['st'],d['ch'],d['le']): C_,E=ch*S,le*S; th=.017*S*(1-q)+.0025; tw=-.10*q*C_*math.cos(w)*am; P.append([pt(q,E,0),pt(q,E-C_*.28,th),pt(q,E-C_*.70,th*.55+tw*.5),pt(q,E-C_,tw),pt(q,E-C_*.55,-th*.25+tw*.4),pt(q,E-C_*.25,-th*.35),pt(q,E,0)])
        tp=c['tip']; rear=c.get('rear'); grid(b,P,lambda i,j:c['t'] if d['st'][i]>=tp-.12 and (d['st'][i]>=tp or j in(2,3)) else rear if rear and j in(2,3) else 'bwhite' if j==2 and sp=='gull' else c['u'] if j<3 else c['l'])
        if d.get('fing'):    # spread flight feathers
            nf=d['fing']; q0,ch,le=d['st'][-1],d['ch'][-1]*S,d['le'][-1]*S
            for k in range(nf):
                x0=le-ch*k/nf; x1=x0-ch/nf*1.02; ln=(1-q0)*h*(1.0-.35*abs(k-1.2)/nf); sw=.05*S*(k-1)/nf; r=q0+ln/h; b.q([pt(q0-.02,x0,0),pt(r,x0-.02*S-sw,.012),pt(r-.02,x0-.035*S-sw,.012),pt(q0-.02,x1,0)],[(0,0)]*4,c['t'])
    return b
def runner(ph,bucket,NP=8):
    b=MB(); w=2*pi*ph/NP; hip=(0,0,.90+.05*abs(math.cos(w))); sh=(.16,0,1.42+.05*abs(math.cos(w))); cl='cloth'
    for s in(-1,1):
        q=w+(0 if s>0 else pi); th=.75*math.sin(q)+.12; kn=max(0,math.cos(q))*1.25+.18; H=(hip[0],s*.10,hip[2]); K=(H[0]+.46*math.sin(th),s*.10,H[2]-.46*math.cos(th)); A=(K[0]+.44*math.sin(th-kn),s*.09,K[2]-.44*math.cos(th-kn)); tube(b,H,K,.10,.065,cl); tube(b,K,A,.06,.04,'skin'); tube(b,A,(A[0]+.18*math.cos(th-kn),s*.09,A[2]+.18*math.sin(th-kn)-.03),.045,.03,'cloth2')
        an=-.8*math.sin(q) if not(bucket and s<0) else .1; S_=(sh[0],s*.21,sh[2]); E=(S_[0]+.29*math.sin(an),s*.27,S_[2]-.29*math.cos(an)); eb=1.2 if not(bucket and s<0) else 0; Hn=(E[0]+.27*math.sin(an+eb),s*.25,E[2]-.27*math.cos(an+eb)); tube(b,S_,E,.065,.05,cl); tube(b,E,Hn,.045,.035,'skin')
        if bucket and s<0: b.rev((Hn[0],Hn[1],Hn[2]-.42),[(.0,0),(.12,0),(.16,.27),(.14,.27),(.14,.22),(0,.22)],'wood',10); tube(b,(Hn[0],Hn[1]-.14,Hn[2]-.16),Hn,.008,.008,'cloth2',4); tube(b,(Hn[0],Hn[1]+.14,Hn[2]-.16),Hn,.008,.008,'cloth2',4)
    grid(b,[[(x+rx*math.cos(a),ry*math.sin(a),z+hip[2]-.9) for a in np.linspace(0,2*pi,11)] for x,z,rx,ry in((-.03,.52,.27,.23),(-.0,.70,.20,.20),(0,.92,.15,.18),(.06,1.10,.14,.19),(.13,1.32,.14,.21),(.16,1.45,.08,.13),(.18,1.50,.05,.06))],lambda i,j:cl); hx,hz=sh[0]+.08,sh[2]+.20
    grid(b,[[(hx+r*math.cos(a),r*.9*math.sin(a),hz+z) for a in np.linspace(0,2*pi,9)] for z,r in((-.13,.05),(-.08,.085),(0,.105),(.07,.095),(.12,.05),(.135,.0))],lambda i,j:'hair' if i>1 else 'skin'); return b
def mats():
    def f(c,gl=.0,ro=.65):
        def g(t):     # under the floodlights of 2024 the lower side glows warm
            n=t.add('ShaderNodeSeparateXYZ',{0:t.add('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2]; return bsdf(t,c,ro,em=(1,.60,.30),ems=t.M('MULTIPLY',t.M('MULTIPLY',t.scn('lights'),gl),t.M('ADD',.35,t.M('MULTIPLY',t.ss(n,.3,-.6),.65))),spec=.2)
        return g
    for n,c,gl in(('bwhite',(.78,.78,.76),.42),('bgrey',(.27,.29,.32),.12),('bpale',(.42,.44,.47),.12),('bslate',(.115,.12,.135),.05),('bdark',(.055,.058,.066),.03),('bblack',(.016,.016,.019),.01),('bbeak',(.72,.42,.05),.1),('bbeakr',(.55,.09,.03),.1)): mat(n,f(c,gl),chrono=False)
SETS={}
def poses(sp):
    if sp not in SETS:
        co=bpy.data.collections.new('set_'+sp); SETS[sp]=co
        if sp in SP:
            for l in range(LV):
                for p in range(PH): bird(sp,l,p).obj(f'{sp}_{l*PH+p:03d}',co)
            bird(sp,0,0,True).obj(f'{sp}_{LV*PH:03d}',co)
        else:
            for p in range(8): runner(p,sp=='carrier').obj(f'{sp}_{p:03d}',co)
    return SETS[sp]
KEYS=('tc','r1','w1','p1','r2','w2','p2','hz','w3','p3','fr','fp','gl','tk','sit','yaw','s','ta','tb')
def row(c,v=(0,0,0),**k):
    d=dict(tc=0,r1=0,w1=1,p1=0,r2=0,w2=1,p2=0,hz=0,w3=1,p3=0,fr=None,fp=R.random(),gl=.45,tk=.01,sit=0,yaw=R.uniform(-pi,pi),s=R.uniform(.92,1.12),ta=-9,tb=99); d.update(k); return (c,v,d)
def flock(name,sp,rows):
    """tc: time at point c (or the moment of take off when sit=1); r1,w1,p1 and r2,w2,p2: circles; hz: rise and fall; gl: share of gliding"""
    if not rows: return
    man=sp not in SP; f0=2.6 if man else SP[sp]['fr']
    for c,v,d in rows:
        if d['fr'] is None: d['fr']=f0*R.uniform(.88,1.14)
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,c)) for c,v,d in rows],[],[]); at(me,'vel','FLOAT_VECTOR',[v for c,v,d in rows])
    for k in KEYS: at(me,k,'FLOAT',[d[k] for c,v,d in rows])
    o=bpy.data.objects.new(name,me); C.scene.collection.objects.link(o); g=GN(name); t=GT(g); T=t.add('GeometryNodeInputSceneTime').outputs['Seconds']; Tq=t.M('DIVIDE',t.M('FLOOR',t.M('ADD',t.M('MULTIPLY',T,FPS),.5)),FPS); A={k:t.na(k) for k in KEYS}; V=t.na('vel',1); P0=t.add('GeometryNodeInputPosition').outputs[0]; H=.10; M=t.M
    xyz=lambda x,y,z:t.add('ShaderNodeCombineXYZ',{0:x,1:y,2:z}).outputs[0]
    def pos(T):
        a=M('SUBTRACT',T,A['tc']); a=M('MULTIPLY_ADD',M('SUBTRACT',M('MAXIMUM',a,0),a),A['sit'],a); e=M('SUBTRACT',1,M('EXPONENT',M('MULTIPLY',M('DIVIDE',a,M('MAXIMUM',A['tk'],.01)),-1))); e=M('MULTIPLY',e,A['sit']); D=M('SUBTRACT',a,M('MULTIPLY',e,A['tk'])); k=M('ADD',M('SUBTRACT',1,A['sit']),e)
        an=lambda w,p:M('ADD',M('MULTIPLY',T,A[w]),A[p]); q1,q2=an('w1','p1'),an('w2','p2'); cs=lambda fn,r,q:M('MULTIPLY',A[r],M(fn,q))
        return t.V('ADD',t.V('ADD',P0,t.V('SCALE',V,D)),t.V('SCALE',xyz(M('ADD',cs('COSINE','r1',q1),cs('COSINE','r2',q2)),M('ADD',cs('SINE','r1',q1),cs('SINE','r2',q2)),M('MULTIPLY',A['hz'],M('SINE',an('w3','p3')))),k))
    p,pa,pb=pos(T),pos(M('ADD',T,H)),pos(M('SUBTRACT',T,H)); vel=t.V('SCALE',t.V('SUBTRACT',pa,pb),.5/H); sit=xyz(M('MULTIPLY',.02,M('COSINE',A['yaw'])),M('MULTIPLY',.02,M('SINE',A['yaw'])),0); fw=t.V('ADD',vel,sit); fw=t.V('MULTIPLY',fw,(1,1,0 if man else .7))
    acc=t.V('SCALE',t.V('SUBTRACT',t.V('ADD',pa,pb),t.V('SCALE',p,2.)),1/H/H); upv=t.V('ADD',(0,0,9.8),t.V('MULTIPLY',acc,(0,0,0) if man else (1.1,1.1,0))); ax=t.add('FunctionNodeAxesToRotation',primary_axis='X',secondary_axis='Z'); t.put(ax.inputs[0],fw); t.put(ax.inputs[1],upv)
    ph=M('FRACT',M('ADD',M('MULTIPLY',Tq,A['fr']),A['fp']))
    if man: idx=M('FLOOR',M('MULTIPLY',ph,7.999))
    else:
        ta=M('SUBTRACT',Tq,A['tc']); w=M('ADD',M('MULTIPLY',M('SINE',M('ADD',M('MULTIPLY',Tq,1.3),M('MULTIPLY',A['fp'],40))),.5),.5); lv=M('MULTIPLY',M('SUBTRACT',w,A['gl']),5.,clamp=True); start=M('MULTIPLY',A['sit'],M('LESS_THAN',ta,2.2)); lv=M('MAXIMUM',lv,start); idx=M('ADD',M('MULTIPLY',M('ROUND',M('MULTIPLY',lv,LV-1)),PH),M('FLOOR',M('MULTIPLY',ph,PH-.001))); rest=M('MULTIPLY',A['sit'],M('LESS_THAN',ta,0)); idx=M('ADD',M('MULTIPLY',idx,M('SUBTRACT',1,rest)),M('MULTIPLY',rest,LV*PH))
    a_,b_=min(d['ta'] for c,v,d in rows),max(d['tb'] for c,v,d in rows); dl=t.add('GeometryNodeDeleteGeometry',domain='POINT'); t.put(dl.inputs[0],t.add('NodeGroupInput').outputs[0]); t.put(dl.inputs['Selection'],M('MAXIMUM',M('LESS_THAN',T,a_-.1),M('GREATER_THAN',T,b_+.1)))
    st=t.add('GeometryNodeSetPosition'); t.put(st.inputs['Geometry'],dl.outputs[0]); t.put(st.inputs['Position'],p); ci=t.add('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value=poses(sp); ci.inputs['Separate Children'].default_value=True; ci.inputs['Reset Children'].default_value=True
    # rotation and pose are read before the points move
    ca=lambda typ,v:(lambda n:(t.put(n.inputs[0],last[0]),t.put(n.inputs['Value'],v),last.__setitem__(0,n.outputs[0]),n))(t.add('GeometryNodeStoreNamedAttribute',data_type=typ,domain='POINT'))
    last=[dl.outputs[0]]
    for nm,typ,v in(('_r','QUATERNION',ax.outputs[0]),('_i','FLOAT',idx),('_s','FLOAT',M('MULTIPLY',A['s'],M('MAXIMUM',.0001,M('MULTIPLY',M('GREATER_THAN',Tq,A['ta']),M('LESS_THAN',Tq,A['tb'])))))): ca(typ,v)[3].inputs['Name'].default_value=nm
    t.put(st.inputs['Geometry'],last[0]); rq=t.add('GeometryNodeInputNamedAttribute',data_type='QUATERNION'); rq.inputs[0].default_value='_r'
    ip=t.add('GeometryNodeInstanceOnPoints'); t.put(ip.inputs['Points'],st.outputs[0]); t.put(ip.inputs['Instance'],ci.outputs[0]); ip.inputs['Pick Instance'].default_value=True; t.put(ip.inputs['Instance Index'],t.na('_i')); t.put(ip.inputs['Rotation'],rq.outputs[0]); t.put(ip.inputs['Scale'],t.na('_s'))
    t.put(t.add('NodeGroupOutput').inputs[0],ip.outputs[0]); o.modifiers.new('flock','NODES').node_group=g; return o
def wheel(n,c,r,z,ta,tb,sp=9.,gl=.62,flat=1.,drift=(0,0,0),tc=0):
    """birds that circle a point, each on its own wobbling ring"""
    out=[]
    for _ in range(n):
        q=R.uniform(*r); w=R.choice((1,1,1,-1))*sp*R.uniform(.8,1.2)/q; r2=q*R.uniform(.12,.42); out.append(row((c[0]+R.gauss(0,q*.18),c[1]+R.gauss(0,q*.18),R.uniform(*z)),drift,tc=tc,r1=q,w1=w,p1=R.uniform(0,6.3),r2=r2,w2=w*R.uniform(-2.2,2.6),p2=R.uniform(0,6.3),hz=R.uniform(1,5),w3=R.uniform(.25,.7),p3=R.uniform(0,6.3),gl=gl+R.uniform(-.15,.15),ta=ta,tb=tb))
    return out
def lens(Pc,Yc,tc,n,d,side,sp=7.,x=(-.5,.5),y=(-.25,.4),gl=.4,out=2.4,rise=.3):
    """a few that pass close to the camera: d = distance range, side = +1 flies to the right of the picture"""
    f=int(tc*FPS); p=Pc[f]; v=(Pc[min(f+3,len(Pc)-1)]-Pc[max(f-3,0)])/(6/FPS); a,e=np.radians(Yc[f]); F=np.array((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e))); X=np.array((math.sin(a),-math.cos(a),0)); U=np.cross(X,F); rows=[]
    for _ in range(n):
        q=R.uniform(*d); u,w=R.uniform(*x)*q,R.uniform(*y)*q*.6; vv=v*.92+X*side*sp*R.uniform(.75,1.2)+F*R.uniform(-1.5,3)+U*R.uniform(-.2,1)*rise*sp; rows.append(row(p+F*q+X*u+U*w,vv,tc=tc+R.uniform(-.25,.25),r2=R.uniform(.2,.7),w2=R.uniform(.8,1.6),p2=R.uniform(0,6),hz=R.uniform(.2,.8),w3=R.uniform(1,2),p3=R.uniform(0,6),gl=gl+R.uniform(-.25,.2),ta=tc-out,tb=tc+out))
    return rows
def roost():
    """points on the first dome, taken from its real mesh"""
    from mathutils.bvhtree import BVHTree
    o=bpy.data.objects.get('dome1'); pts=[]
    if o is None: return pts
    me=o.data; tr=BVHTree.FromPolygons([v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons])
    for _ in range(2100):
        r=25*math.sqrt(R.random()); a=R.uniform(-pi,pi); h=tr.ray_cast(Vector((7+r*math.cos(a),r*math.sin(a),80)),Vector((0,0,-1)))
        if h[0] is not None and h[0].z>38: pts.append(h[0])
    return pts
def build_all(Pc,Yc,height=lambda x,y:0.):
    G=[];W=[];K=[];S=[];Sw=[];N=[];B=[]; g=lambda x,y:float(np.ravel(height(np.array([x]),np.array([y]))[0])[0]) if height else 0.
    # 532: crows driven out of the burning church, people who run with water or for their lives
    K+=wheel(46,(-14,-6),(16,46),(24,46),-9,9.4,9.5,.25)+wheel(26,(10,20),(30,80),(30,66),-9,9.4,10,.3); K+=lens(Pc,Yc,.35,5,(11,20),1,8,(-.45,.25),(.05,.45),.1)+lens(Pc,Yc,3.1,5,(9,18),1,8,(-.4,.2),(.1,.5),.1)+lens(Pc,Yc,6.2,4,(12,24),-1,8,(0,.4),(.1,.5),.2)
    def run(L,n,x,y,dirs,ta=-2,tb=9.):
        for _ in range(n):
            px,py=R.uniform(*x),R.uniform(*y); a=math.radians(R.uniform(*dirs)); sp=R.uniform(2.6,4.4); L.append(row((px,py,g(px,py)+.02),(sp*math.cos(a),sp*math.sin(a),0),tc=R.uniform(0,6),r2=.25,w2=R.uniform(.6,1.4),p2=R.uniform(0,6),fr=sp*.40,s=R.uniform(.94,1.08),ta=ta,tb=tb))
    run(N,46,(-66,20),(-66,-33),(170,300)); run(N,30,(-84,-56),(-46,20),(150,260)); run(B,34,(-80,14),(-62,-32),(20,95)); run(B,14,(-84,-58),(-30,16),(-25,40))
    # frame 0: people run past the lens toward the fire, black against it
    c=Pc[0]; ya=math.radians(Yc[0][0])
    for i,(q,u,dr,sp) in enumerate(((8.5,-.42,-.75,3.6),(10,.30,1.0,3.8),(12,.05,.25,4.0),(13.5,-.20,.5,3.4),(15,.48,1.3,4.2),(17,.20,.1,3.8),(18.5,-.50,-.3,3.5),(20,-.05,.8,3.9),(22,.38,-.2,3.6),(25,.12,.4,4.0),(27,-.32,.2,3.8))):
        aa=ya-u; x,y=c[0]+q*math.cos(aa),c[1]+q*math.sin(aa); a=ya-dr; (B if i%2==0 else N).append(row((x,y,g(x,y)+.02),(sp*math.cos(a),sp*math.sin(a),0),tc=.1,r2=.1,w2=1.,fr=sp*.40,fp=(i*.37)%1,s=R.uniform(.96,1.06),ta=-2,tb=8.5))
    # 533 to 558: gulls over the building site and the finished church
    G+=wheel(60,(0,0),(24,85),(44,84),9.6,24.4,9,.62)+wheel(40,(30,-150),(40,130),(26,60),9.6,30,9,.6)
    for tc,n,sd in((10.6,4,1),(12.6,5,-1),(14.8,6,1),(16.9,6,-1),(18.8,6,1),(20.2,4,-1)): G+=lens(Pc,Yc,tc,n,(9,26),sd,7.5,(-.55,.55),(-.2,.5),.45)
    # frame 630: the first crack throws the pigeons off the dome
    for p in roost():
        to=R.random()<.38; a=math.atan2(-10-p.y,86-p.x)+R.gauss(0,.30) if to else math.atan2(p.y,p.x)+R.gauss(0,.5); sp=R.uniform(10,17) if to else R.uniform(8,14)
        W.append(row((p.x,p.y,p.z+.02),(math.cos(a)*sp,math.sin(a)*sp,R.uniform(2.5,5.5) if to else R.uniform(3.5,10)),tc=21.0+R.random()**1.4*.55+.006*abs(p.y),tk=R.uniform(.2,.5),sit=1,r1=R.uniform(1.5,6),w1=R.choice((-1,1))*R.uniform(.7,1.5),p1=R.uniform(0,6),hz=R.uniform(.3,1.6),w3=R.uniform(1,2),gl=.1,s=R.uniform(1.6,2.1),ta=17.6+R.uniform(0,1.8),tb=26.5))
    G+=wheel(90,(4,0),(24,70),(58,92),23.2,34.2,10.5,.35); G+=lens(Pc,Yc,22.0,7,(10,24),1,9,(-.5,.2),(-.1,.5),.1)+lens(Pc,Yc,24.6,6,(9,22),-1,9,(-.2,.5),(0,.5),.1)+lens(Pc,Yc,30.4,7,(9,24),1,8,(-.5,.5),(-.5,.5),.4,1.4)
    # the courtyard: pigeons on the paving, up as the camera leaves the door
    for f,n in((1340,110),(1356,190),(1368,120)):      # placed where the lens looks, then up in a wave as it comes near
        c=Pc[f]; ya=math.radians(Yc[f][0]); k=0; tries=0
        while k<n and tries<4000:
            tries+=1; q=6+24*R.random()**.8; aa=ya+R.uniform(-.75,.75); x,y=c[0]+q*math.cos(aa),c[1]+q*math.sin(aa)
            if not(-86<x<-52.5 and abs(y)<20.5) or (x+70)**2+y*y<36: continue
            k+=1; a=aa+R.gauss(0,.8); sp=R.uniform(3.5,7.5); W.append(row((x,y,-.44),(math.cos(a)*sp,math.sin(a)*sp,R.uniform(4.2,7.8)),tc=f/FPS-.62+q*.022+R.random()*.35,tk=R.uniform(.2,.45),sit=1,r1=R.uniform(.6,3),w1=R.choice((-1,1))*R.uniform(.6,1.4),p1=R.uniform(0,6),hz=.5,w3=1.5,gl=.1,s=R.uniform(1.3,1.65),ta=40.5,tb=52))
    # Ottoman city: storks on the thermals, swallows between the roofs, gulls from the harbour
    G+=wheel(70,(-10,0),(28,95),(44,86),45.4,55,9,.6)+wheel(70,(-60,-260),(40,150),(34,76),50,61.5,9.5,.55)
    S+=wheel(16,(-40,-60),(18,46),(62,92),46.5,55.5,8.5,.93)+wheel(14,(-20,-330),(20,50),(60,92),53,61.5,8.5,.93)+lens(Pc,Yc,50.6,3,(16,30),1,7,(-.4,.2),(.05,.4),.8,3)+lens(Pc,Yc,58.9,3,(16,30),-1,7,(-.1,.4),(.1,.45),.85,2)
    for tc,n,sd in((47.3,5,1),(48.9,6,-1),(52.2,6,1),(54.4,5,-1),(56.4,6,1),(60.6,7,1),(62.4,6,-1),(64.2,7,1),(66.2,6,-1)): G+=lens(Pc,Yc,tc,n,(9,28),sd,7.5,(-.55,.55),(-.15,.5),.5)
    for tc,n,sd in((49.8,16,1),(51.4,16,-1),(53.3,18,1),(55.4,18,-1),(57.6,20,1),(59.4,18,-1)): Sw+=lens(Pc,Yc,tc,n,(15,55),sd,13,(-.7,.7),(-.5,.4),.35,1.6)
    # flocks at middle distance in every daylight shot, dark ones too, so that some birds always stand out against stone and some against sky
    for tc,n,sd,sp in((11.4,26,1,'k'),(13.6,24,-1,'g'),(15.8,28,1,'p'),(18.2,26,-1,'p'),(19.8,18,1,'g'),(23.0,26,1,'k'),(25.6,24,-1,'p'),(29.9,34,1,'g'),(47.0,26,1,'p'),(48.4,30,-1,'g'),(49.6,26,1,'k'),(51.2,32,-1,'g'),(52.8,34,1,'p'),(54.6,30,-1,'g'),(56.2,34,1,'p'),(57.8,34,-1,'g'),(59.2,34,1,'p'),(60.8,30,-1,'g'),(62.2,30,1,'k')):
        cx,cy=R.uniform(-.25,.25),R.uniform(-.05,.32); d0=R.uniform(26,40); (G if sp=='g' else K if sp=='k' else W).extend(lens(Pc,Yc,tc,n,(d0,d0*1.7),sd,9,(cx-.3,cx+.3),(cy-.22,cy+.22),.3 if sp=='g' else .1,1.9))
    # 2024: hundreds of gulls wheel round the dome in the floodlight
    G+=wheel(360,(-2,-2),(17,62),(47,96),60.5,99,9.5,.66)+wheel(70,(-10,-120),(30,120),(26,70),60.5,99,9,.6)
    for n,sp,r in(('gulls','gull',G),('pigeons','pigeon',W),('crows','crow',K),('storks','stork',S),('swallows','swallow',Sw),('runners','runner',N),('carriers','carrier',B)): flock(n,sp,r)
    print('BIRDS',len(G),'gulls',len(W),'pigeons',len(K),'crows',len(S),'storks',len(Sw),'swallows',len(N)+len(B),'people')
