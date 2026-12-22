from lib import *
from hagia import GN,GT,cornice
rg=np.random.default_rng(11); R=random.Random(5); pi=math.pi
def ll(lat,lon):
    N=(np.asarray(lat)-41.0086)*111190; E_=(np.asarray(lon)-28.98)*83900; return N*-.545+E_*.839, N*.839+E_*.545
PEN=[(41.030,28.945),(41.022,28.962),(41.0185,28.970),(41.0172,28.9745),(41.0168,28.979),(41.0175,28.983),(41.016,28.9868),(41.0125,28.987),(41.008,28.9862),(41.0045,28.985),(41.002,28.979),(41.0015,28.972),(41.0035,28.962),(41.003,28.95),(41,28.93),(40.985,28.90),(40.98,28.70),(41.06,28.70),(41.045,28.935)]
GAL=[(41.046,28.94),(41.033,28.952),(41.0255,28.965),(41.0225,28.973),(41.0228,28.979),(41.027,28.986),(41.035,28.996),(41.042,29.008),(41.048,29.025),(41.07,29.045),(41.10,29.06),(41.18,29.05),(41.18,28.80),(41.08,28.80)]
ASI=[(41.18,29.08),(41.10,29.075),(41.07,29.058),(41.045,29.04),(41.03,29.018),(41.024,29.008),(41.012,29.008),(41.002,29.015),(40.992,29.02),(40.98,29.025),(40.965,29.06),(40.90,29.12),(40.90,29.4),(41.18,29.4)]
POL=[np.array(ll(*np.array(p).T)).T for p in(PEN,GAL,ASI)]
def sd(x,y,P):
    """signed distance to a polygon, positive inside"""
    d=np.full(x.shape,1e9); ins=np.zeros(x.shape,bool)
    for a,b in zip(P,np.roll(P,-1,0)):
        e=b-a; t=np.clip(((x-a[0])*e[0]+(y-a[1])*e[1])/(e@e),0,1); d=np.minimum(d,np.hypot(x-a[0]-t*e[0],y-a[1]-t*e[1]))
        c=(a[1]>y)!=(b[1]>y); ins^=c&(x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1]+1e-9)+a[0])
    return np.where(ins,d,-d)
ss=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
def height(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float); D=[sd(x,y,P) for P in POL]; n=np.sin(x*.0021+1)*np.cos(y*.0017)+.5*np.sin(x*.0053+y*.0041)
    h=np.where(D[0]>0,-36.5+35.9*ss(D[0]/400),np.where(D[1]>0,-36+(62+14*n)*ss(D[1]/900),np.where(D[2]>0,-36+(70+30*n)*ss(D[2]/2200),-48)))
    r=np.hypot(x,y); G=lambda a,o,w,k:(lambda q:k*np.exp(-((x-q[0])**2+(y-q[1])**2)/(2*w*w)))(ll(a,o)); in0=ss(D[0]/420)      # valleys and hills of the old city, the heights of Asia
    h=h+np.where(D[0]>0,in0*ss((r-750)/900)*(G(41.0162,28.9640,420,17)+G(41.0193,28.9500,520,20)+G(41.0105,28.9600,380,14)-G(41.0140,28.9705,260,17)-G(41.0150,28.9560,300,14)-G(41.0040,28.955,420,14)),0)+np.where(D[2]>0,ss(D[2]/900)*(G(41.0277,29.0697,1100,150)+G(41.0350,29.0690,700,70)+G(41.07,29.09,1500,90)),0)+np.where(D[1]>0,ss(D[1]/900)*(G(41.075,29.012,1900,55)+G(41.040,28.985,700,18)),0)
    return h,D
def terrain():
    for nm,ext,st in(('near',2400,20),('mid',7680,60),('far',26000,260)):
        g=np.arange(-ext,ext+1,st); X,Y=np.meshgrid(g,g); H,_=height(X,Y); n=len(g)
        if nm!='near': q=2280 if nm=='mid' else 7400; H=np.where((abs(X)<q)&(abs(Y)<q),-60,H-(.5 if nm=='mid' else 3))
        V=np.c_[X.ravel(),Y.ravel(),H.ravel()]; i=np.arange(n*n).reshape(n,n); F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
        me=bpy.data.meshes.new(nm); me.from_pydata(V,[],F); me.materials.append(MATS['ground']); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); C.scene.collection.objects.link(bpy.data.objects.new('ground_'+nm,me))
    b=MB(); b.q([(-4e4,-4e4,-36.8),(4e4,-4e4,-36.8),(4e4,4e4,-36.8),(-4e4,4e4,-36.8)],[(0,0)]*4,'water'); b.obj('water')
AST=None
def asset(b,name):
    global AST
    if AST is None: AST=bpy.data.collections.new('assets')
    return b.obj(name,AST)
def scatter(name,ob,P,vel=None,grow=.7):
    """P rows: x y z rz sx sy sz t0 t1"""
    P=np.asarray(P,float).reshape(-1,9); 
    if not len(P): return
    me=bpy.data.meshes.new(name); me.from_pydata(P[:,:3],[],[]); at(me,'rot','FLOAT_VECTOR',np.c_[P[:,0]*0,P[:,0]*0,P[:,3]]); at(me,'scl','FLOAT_VECTOR',P[:,4:7]); at(me,'t0','FLOAT',P[:,7]); at(me,'t1','FLOAT',P[:,8]); at(me,'vel','FLOAT_VECTOR',vel if vel is not None else P[:,:3]*0)
    o=bpy.data.objects.new(name,me); C.scene.collection.objects.link(o); g=GN('sc_'+name); t=GT(g); T=t.add('GeometryNodeInputSceneTime').outputs['Seconds']
    sst=lambda a:(lambda q:t.M('MULTIPLY',t.M('MULTIPLY',q,q),t.M('SUBTRACT',3,t.M('MULTIPLY',q,2))))(t.M('DIVIDE',t.M('SUBTRACT',T,t.na(a)),grow,clamp=True))
    k=t.M('MAXIMUM',.0004,t.M('MULTIPLY',sst('t0'),t.M('SUBTRACT',1,sst('t1')))); a_,b_=float(P[:,7].min())-.15,float(P[:,8].max())+grow+.15;  # all points stay while any is alive: motion blur matches instances by index
    dl=t.add('GeometryNodeDeleteGeometry',domain='POINT'); t.put(dl.inputs[0],t.add('NodeGroupInput').outputs[0]); t.put(dl.inputs['Selection'],t.M('MAXIMUM',t.M('LESS_THAN',T,a_),t.M('GREATER_THAN',T,b_)))
    sp=t.add('GeometryNodeSetPosition'); t.put(sp.inputs['Geometry'],dl.outputs[0]); t.put(sp.inputs['Offset'],t.V('SCALE',t.na('vel',1),T))
    oi=t.add('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value=ob; oi.inputs['As Instance'].default_value=True
    ip=t.add('GeometryNodeInstanceOnPoints'); t.put(ip.inputs['Points'],sp.outputs[0]); t.put(ip.inputs['Instance'],oi.outputs['Geometry']); er=t.add('FunctionNodeEulerToRotation'); t.put(er.inputs[0],t.na('rot',1)); t.put(ip.inputs['Rotation'],er.outputs[0]); t.put(ip.inputs['Scale'],t.V('SCALE',t.na('scl',1),k))
    t.put(t.add('NodeGroupOutput').inputs[0],ip.outputs[0]); o.modifiers.new('scatter','NODES').node_group=g; return o
def assets():
    A={}; import istanbul as I
    for era,f,n in(('ott',I.ott_house,14),('byz',I.byz_house,12),('mod',I.mod_house,14)):
        for k in range(n): b,d=f(k); A.setdefault(era+'_h',[]).append(asset(b,f'{era}_h{k}')); A.setdefault(era+'_d',[]).append(d)
        for k in range(6): A.setdefault('cl_'+era,[]).append(asset(I.cluster(era,k),f'cl_{era}{k}'))
    A['tree']=[asset(I.tree(k),f'tree{i}') for i,k in enumerate(('plane','oak','gold','plane','plane','oak'))]; A['ctree']=[asset(I.tree('court'),f'ctree{k}') for k in range(6)]; A['cyp']=[asset(I.tree('cyp'),'cyp')]; A['grove']=[asset(I.grove(k),f'grove{k}') for k in range(4)]
    b=MB(); b.box((0,0,-2),(10,.4,4.0),'hmas'); b.box((0,0,2.0),(10.1,.75,.2),'tile'); A['gwall']=asset(b,'gwall')
    b=MB(); b.box((0,0,0),(.14,.14,7.2),'slit'); b.box((.7,0,7.1),(1.5,.09,.09),'slit'); b.box((1.35,0,6.86),(.55,.26,.2),'bulb'); A['slamp']=asset(b,'slamp')
    b=MB(); b.box((0,0,.25),(4.3,1.8,.75),'car'); b.box((-.2,0,1.),(2.3,1.6,.6),'slit',taper=.85); [b.box((2.16,e*.6,.6),(.05,.35,.2),'bulb') for e in(-1,1)]; [b.box((-2.16,e*.65,.65),(.05,.3,.18),'redl') for e in(-1,1)]; [b.box((x,e*.85,0),(.65,.2,.62),'slit') for e in(-1,1) for x in(-1.3,1.35)]; A['car']=asset(b,'car')
    b=MB(); [b.q([(-x0,e*w0*.5,.0),(-x1,e*w1*.5,.0),(-x1,e*(w1*.5+t1),.0),(-x0,e*(w0*.5+t0),.0)],[(u0,0),(u1,0),(u1,1),(u0,1)],'foam') for e in(-1,1) for x0,x1,w0,w1,t0,t1,u0,u1 in((-22,30,4,20,2,5,0,.25),(30,90,20,42,5,7,.25,.6),(90,170,42,70,7,10,.6,1.))]; b.q([(-20,-4,.02),(-150,-9,.02),(-150,9,.02),(-20,4,.02)],[(.05,0),(1,0),(1,1),(.05,1)],'foam'); A['wake']=asset(b,'wake')
    for q,(rig,cl) in enumerate(((1,'linen'),(2,'awning'),(3,'linen'))):
        b=MB(); L=(9,13,19)[q]; P=[(-L,0),(-L*.8,L*.24),(L*.5,L*.24),(L*1.1,0),(L*.5,-L*.24),(-L*.8,-L*.24)]
        for (x,y),(x2,y2) in zip(P,P[1:]+P[:1]): b.q([(x*.9,y*.6,0),(x2*.9,y2*.6,0),(x2,y2,2+q),(x,y,2+q)],[(0,0)]*4,'wood')
        b.q([(x,y,1.5+q) for x,y in P],[(0,0)]*6,'htrim'); q>1 and b.box((-L*.72,0,2),(L*.42,L*.42,4.5),'wood')
        for i in range(rig):
            x=(i-(rig-1)/2)*L*.62; h=L*1.25; b.box((x,0,1),(.3,.3,h),'wood')
            if q<2: b.q([(x-L*.55,0,2.4),(x+L*.5,L*.10,2.2),(x+L*.12,L*.2,h*1.05)],[(0,0),(4,0),(2,6)],cl)
            else: [b.q([(x+.5,-L*.27*(1-z*.3),2.5+h*z),(x+.5,L*.27*(1-z*.3),2.5+h*z),(x+1.7,L*.22*(1-z*.3),2.5+h*(z+.26)),(x+1.7,-L*.22*(1-z*.3),2.5+h*(z+.26))],[(0,0)]*4,cl) for z in(.12,.42,.70)]
        A.setdefault('ship',[]).append(asset(b,f'ship{q}'))
    A['mod_p']=[asset(I.visitor(k),f'vis{k}') for k in range(7)]
    A['mosq']=[asset(I.mosque(k),f'mosq{k}') for k in(0,1)]; A['bigm']=asset(I.mosque(5,True),'bigm'); A['han']=asset(I.han(),'han')
    import exterior
    for k in range(7): exterior.person(k,A,asset); exterior.person(k,A,asset,True)
    exterior.stall(A,asset); 
    b=MB(); P=[(-28,0),(-24,4.8),(14,5.6),(29,0),(14,-5.6),(-24,-4.8)]
    for (x,y),(x2,y2) in zip(P,P[1:]+P[:1]): b.q([(x*.95,y*.8,0),(x2*.95,y2*.8,0),(x2,y2,3.2),(x,y,3.2)],[(0,0)]*4,'slit'); b.q([(x,y,3.2),(x2,y2,3.2),(x2,y2,4),(x,y,4)],[(0,0)]*4,'hull')
    b.q([(x,y,4) for x,y in P],[(0,0)]*6,'hull')
    for x,l,w,z in((-3,40,9.4,4),(-4,33,8.4,6.8),(10,6,6.5,9.4)):
        b.box((x,0,z),(l,w,2.6),'hull'); b.box((x,0,z+2.5),(l+1.2,w+1,.18),'frame'); n=int(l/1.7)
        for i in range(n):
            for e in(-1,1): I.Wn.n+=1; i0=len(b.v); b.box((x-l/2+(i+.5)*l/n,e*w/2,z+.9),(1.1,.1,1.1),'panel_'); I.tag(b,i0,I.Wn.n)
    b.rev((-6,0,9.4),[(1.7,0),(1.6,3.2)],'tramr',12,sy=.7); b.rev((-6,0,12.6),[(1.65,0),(1.6,.9)],'slit',12,sy=.7); b.box((12,0,12),(.12,.12,5),'frame'); b.box((12,0,17),(.4,.4,.4),'bulb'); A['ferry']=asset(b,'ferry')
    for k,dh in enumerate((.35,.05,-.25)):
        b=MB(); b.rev((0,0,0),[(.01,-.3),(.07,-.15),(.08,.05),(.05,.22),(.01,.3)],'gull',8); o=len(b.v)
        for i in range(o): x,y,z=b.v[i]; b.v[i]=(z,y,x)
        for s in(-1,1): b.q([(.1,s*.05,0),(-.1,s*.05,0),(-.08,s*.36,dh*.7),(.13,s*.36,dh*.7)],[(0,0)]*4,'gull'); b.q([(.13,s*.36,dh*.7),(-.08,s*.36,dh*.7),(-.12,s*.78,dh*.9),(-.06,s*.80,dh*.9)],[(0,0)]*4,'gull')
        A.setdefault('gull',[]).append(asset(b,f'gull{k}'))
    b=MB(); b.box((0,0,0),(.12,.12,5),'wood'); b.rev((0,0,5),[(.02,0),(.22,.12),(.22,.4),(.02,.5)],'lamp',8); A['lamp']=asset(b,'lamp')
    return A
def layout(A,cam):
    bx=lambda x,y,b:(x>b[0])&(x<b[1])&(y>b[2])&(y<b[3]); import istanbul as I
    I.town(A,'byz',scatter,-50,46.2); st=I.town(A,'ott',scatter,45.4,59.9); I.town(A,'mod',scatter,59.9,999); I.far(A,'byz',scatter,-50,46.4); I.far(A,'ott',scatter,45.6,60.2); I.far(A,'mod',scatter,60.2,999)
    # trees: gardens of the palace point, the park, and woods on the far hills
    def trees(n,fx,fy,t0,t1,dn=None):
        x,y=fx(n),fy(n); h,D=height(x,y); k=(D[0]>12); k&=~bx(x,y,(-54,52,-54,58)); 
        if dn is not None: k&=dn(x,y)
        x,y,h=x[k],y[k],h[k]; m=len(x); s=rg.uniform(.6,1.2,m); return np.c_[x,y,h-.1,rg.uniform(0,6,m),s,s,s*rg.uniform(.9,1.2,m),np.full(m,t0)+rg.random(m)*(1.0 if t0>0 else 0),np.full(m,t1)]
    U=lambda a,b:(lambda n:rg.uniform(a,b,n)); pal=lambda x,y:~(bx(x,y,(-126,92,292,640))|bx(x,y,(-34,52,116,190))|bx(x,y,(66,150,66,160)))
    def park(x,y): r=np.hypot(x+12,y+205); return (r>44)&(abs(x+12)>19)&(abs(y+205)>7)&(rg.random(len(x))<np.where(abs(x+12)>46,1.,.66))&~bx(x,y,(12,46,-214,-120))
    T=np.concatenate([trees(4600,U(-330,520),U(66,900),46.5,999,lambda x,y:pal(x,y)&(x>-130-(y-58)*.25)),trees(260,U(-46,58),U(310,560),47.5,999,lambda x,y:(abs(x-6)>12)),trees(900,U(-60,520),U(70,800),-50,46,lambda x,y:~bx(x,y,(-34,52,116,190))),
        trees(640,U(-122,58),U(-350,-114),60.3,999,park),trees(900,U(-140,34),U(-524,-355),58.2,999,lambda x,y:~bx(x,y,(-121,15,-488,-383))&(y<-362)),trees(130,U(18,60),U(-500,-360),58.2,999),trees(26,U(-104,60),U(-93,-88),43,999),trees(16,U(-108,-88),U(-76,-42),43,999,lambda x,y:~bx(x,y,(-75,-50,-60,-36))),trees(60,U(-112,-56),U(34,64),43,999),trees(40,U(-114,-60),U(-56,56),57.2,999),
        trees(110,U(-128,66),U(-370,-90),44,60,lambda x,y:~bx(x,y,(12,46,-214,-120))),trees(60,U(64,128),U(-140,40),60.2,999,lambda x,y:~bx(x,y,(74,104,82,114)))])
    q=rg.integers(0,8,len(T))
    for k in range(6): scatter(f'tr{k}',A['tree'][k],T[q==k])
    scatter('trc',A['cyp'][0],T[q>=6])
    gr=[]
    for lo,hi,sp,sc in((0,3200,52,1.),(3200,9000,120,2.)):
        g=np.arange(-hi,hi,sp); x,y=[v.ravel()+rg.normal(0,sp*.3,len(g)**2) for v in np.meshgrid(g,g)]; h,D=height(x,y); r=np.hypot(x,y); shore=np.maximum(D[1],D[2]); w=.5+.5*np.sin(x*.0021+.7)*np.cos(y*.0026+1.)
        k=(r>lo)&(r<hi)&(((shore>60)&(rg.random(len(x))<.80))|((D[0]>30)&(D[0]<170)&(y>560)&(x>-150))|((D[0]>30)&(x<-2700)&(rg.random(len(x))<.25))); keepmod=(w>.48)|((D[0]>0)&(y>560)); x,y,h,km=x[k],y[k],h[k],keepmod[k]; s=sc*rg.uniform(.8,1.15,len(x)); gr.append(np.c_[x,y,h-.5,rg.uniform(0,6,len(x)),s,s,s**.6,np.full(len(x),-50),np.where(km,999,60.4+rg.random(len(x)))])
    gr=np.concatenate(gr); q=rg.integers(0,4,len(gr)); [scatter(f'grove_{k}',A['grove'][k],gr[q==k]) for k in range(4)]; print('GROVES',len(gr))
    # people, working yard then courtyards
    def men(n,x0,x1,y0,y1,t0,t1): 
        x,y=rg.uniform(x0,x1,n),rg.uniform(y0,y1,n); return np.c_[x,y,np.full(n,-.6),rg.uniform(0,6.28,n),np.ones((n,3))*rg.uniform(.95,1.12,(n,1)),t0+rg.random(n),t1+rg.random(n)]
    def crowd(nm,key,rows,sp):
        M=np.concatenate(rows); v=np.c_[rg.normal(0,sp,(len(M),2)),np.zeros(len(M))]; M[:,:2]-=v[:,:2]*((np.clip(M[:,7],0,66)+np.clip(M[:,8],0,66))/2)[:,None]; q=rg.integers(0,7,len(M)); M[:,3]=np.where(np.hypot(v[:,0],v[:,1])>.15,np.arctan2(v[:,1],v[:,0]),M[:,3])
        for k in range(7): scatter(f'{nm}{k}',A[key][k],M[q==k],v[q==k])
    crowd('fled','byzman',[men(110,-82,-18,-60,-34,-9,8.5),men(60,-74,-56,-34,20,-9,8.5)],.9)
    crowd('byz','byzman',[men(300,-66,66,-72,-42,9,18.6),men(90,42,70,-40,40,9,20),men(90,-92,-52,-20,20,17,30)],.5)
    import hagia,exterior; W=[]       # men on the scaffold decks, moving up with the walls
    for _ in range(330):
        lv=int(rg.integers(0,9)); z=1.25+2.6*lv; t=hagia.tz(z)-.7; e=rg.random()
        x,y=(rg.uniform(-37,35),-38.75) if e<.55 else (39.75,rg.uniform(-34,34)) if e<.8 else (rg.uniform(-37,35),38.75); W.append((x,y,z,rg.integers(0,4)*pi/2+rg.normal(0,.3),1,1,1,t,t+rg.uniform(2.2,4.2)))
    W=np.array(W); q=rg.integers(0,7,len(W)); v=np.c_[rg.normal(0,.35,len(W))*(abs(W[:,1])>38),np.zeros((len(W),2))]; W[:,0]-=v[:,0]*(W[:,7]+W[:,8])/2
    for k in range(7): scatter(f'mason{k}_',A['byzman'][k],W[q==k],v[q==k],.25)
    H=[]; hv=[]
    for x,y,h in exterior.HOIST:
        s=math.copysign(1,y) if abs(y)>40 else 0; hx,hy=(x,y-s*3) if s else (x-3,y)
        for c in range(3): t0=9.2+c*2.9+rg.uniform(0,1.2); sp=rg.uniform(4,6.5); H.append((hx,hy,1.-sp*t0,rg.uniform(0,3),1,1,1,t0,min(t0+(h-10)/sp,17.4))); hv.append((0,0,sp))
    scatter('hoisted',A['block'],H,np.array(hv),.15)
    crowd('men','man',[men(34,-92,-52,-20,20,38,56),men(14,-90,-54,-29,-23,38,56),men(420,-110,55,-350,-72,46,60),men(150,-98,30,-74,-44,44.3,999),men(200,-100,-52,-55,50,57,60.2)],.5)
    # boats
    def boats(n,t0,t1,s,sp=3.,x0=-900,x1=3200,y0=-2600,y1=3400):
        x,y=rg.uniform(x0,x1,n*14),rg.uniform(y0,y1,n*14); h,D=height(x,y); k=np.maximum(np.maximum(D[0],D[1]),D[2])<-70; x,y=x[k][:n],y[k][:n]; m=len(x); r=rg.normal(.95,.35,m)+rg.integers(0,2,m)*pi; u=sp*rg.uniform(.7,1.3,m); v=np.c_[np.cos(r)*u,np.sin(r)*u,r*0]; P=np.c_[x,y,np.full(m,-37.2),r,np.full((m,3),s),np.full(m,t0),np.full(m,t1)]; P[:,:2]-=v[:,:2]*((max(t0,0)+min(t1,66))/2); return P,v
    for k,(n,t0,t1,s) in enumerate(((60,-50,60,1.1),(40,-50,60,1.),(16,45,60,1.))): P,v=boats(n,t0,t1,s,2.2); scatter(f'sails{k}',A['ship'][k],P,v)
    P,v=boats(90,-50,46,1.,1.2,-3200,-200,500,2200); scatter('horn',A['ship'][0],P[::2],v[::2]); scatter('horn1',A['ship'][1],P[1::2],v[1::2])
    P,v=boats(34,60,999,1.35,7.); P[:,2]=-37.3; scatter('ferries',A['ferry'],P,v); P2=P.copy(); P2[:,2]=-36.72; scatter('wakes',A['wake'],P2,v)
    P,v=boats(12,60,999,1.2,6.,-1500,300,700,1500); scatter('ferries2',A['ferry'],P,v); P2=P.copy(); P2[:,2]=-36.72; scatter('wakes2',A['wake'],P2,v)
    n=1500; x,y=rg.uniform(-118,66,n),rg.uniform(-100,64,n); k=~bx(x,y,(-54,52,-52,54))&~bx(x,y,(-90,-48,-32,32)); x,y=x[k],y[k]; n=len(x); q=rg.uniform(.5,1.6,n); scatter('bushes',A['bush'],np.c_[x,y,np.full(n,-.7),rg.uniform(0,6,n),q,q,q*rg.uniform(.6,1.1,n),np.full(n,43.),np.full(n,999)])
    n=5200; x,y=rg.uniform(-260,230,n),rg.uniform(-240,240,n); k=~bx(x,y,(-112,74,-78,72))&(np.sin(x*.05+1)*np.sin(y*.043)+rg.normal(0,.5,n)>.05); x,y=x[k],y[k]; n=len(x); q=rg.uniform(.5,1.9,n); h,_=height(x,y); scatter('bushes0',A['bush'],np.c_[x,y,h-.1,rg.uniform(0,6,n),q,q,q*rg.uniform(.6,1.2,n),np.full(n,-50.),np.full(n,59.)])
    Tb=np.concatenate([trees(520,U(-260,230),U(-260,240),-50,45.5,lambda x,y:~bx(x,y,(-112,74,-80,66))),trees(46,U(62,112),U(-95,95),-50,45.5)]); q=rg.integers(0,4,len(Tb))
    for k in range(3): scatter(f'trb{k}',A['tree'][k],Tb[q==k])
    scatter('trbc',A['cyp'][0],Tb[q==3])
    n=70; x,y=rg.uniform(-100,40,n),rg.uniform(-112,-88,n); x[:22],y[:22]=rg.uniform(-128,-108,22),rg.uniform(-70,60,22); scatter('stalls',A['stall'],np.c_[x,y,np.full(n,-.6),rg.integers(0,4,n)*pi/2+rg.normal(0,.12,n),np.ones((n,3)),np.full(n,44.),np.full(n,59.8)])
    hx,hy,hd=I.HX,I.HY,I.HD; import ottoman,fx; ottoman.meydan(A,scatter,hx,hy,hd); st=np.array([q for q in st if math.hypot(q[0]+70,q[1]+260)<430]); h,_=height(st[:,0],st[:,1]); rows=[]
    for i in rg.choice(len(st),56,replace=False):
        x,y,top=st[i]; t=47.+rg.uniform(0,1)
        while t<58.8: rows.append((x,y,h[i]+top+.6,rg.uniform(1.,1.8),rg.uniform(.3,.8),0,.25,1.5,.4,rg.uniform(3.5,6.),t,rg.uniform(3.5,5.5),rg.random())); t+=.28
    fx.cards('chimneys','chimsmoke',rows,cam)
    # mosques, inns and the domes of the bazaar
    M=np.array([(*I.LL(a,o),.75 if s_!='yeni' else 1.2,s) for a,o,s,s_ in I.BIGM]); scatter('bigm',A['bigm'],I.pts(M,0,45.8)); q=np.array([(x,y,rg.normal(.6,.2),rg.uniform(.85,1.15)) for x,y in I.SMALLM]); scatter('mosq0',A['mosq'][0],I.pts(q[::2],0,45.8)); scatter('mosq1',A['mosq'][1],I.pts(q[1::2],0,45.8)); scatter('hans',A['han'],I.pts([(*p,1) for p in I.HANS],0,45.8))
    n=34; x,y=rg.uniform(600,5200,n*9),rg.uniform(300,5200,n*9); hh,D=height(x,y); k=np.maximum(D[1],D[2])>90; x,y=x[k][:n],y[k][:n]; scatter('mosqf',A['mosq'][1],I.pts(np.c_[x,y,x*0+.6,x*0+1.5],0,46)); c=I.LL(41.0343,29.0707); scatter('camlica',A['bigm'],I.pts([(*c,.6,2.0)],0,60.4)); print('MARKS')
    # hippodrome, seen until the Ottoman centuries: arcaded outside, tiers inside, a row of monuments on the spine
    b=MB(); b.tbf=lambda p:46.5+R.random(); cs,sn=math.cos(hd),math.sin(hd); P=lambda u,v:(hx+u*cs-v*sn,hy+u*sn+v*cs)
    for v0 in(-1,1):
        for k in range(9): [b.box((*P(u,v0*(33+k*2.5)),-2),(10.05,2.5,3.2+k*1.2),'white' if k<7 else 'stone',hd) for u in np.arange(-210,211,10)]
        p0,p1=P(-215,v0*56),P(215,v0*56); I.stoa(b,*((p1,p0) if v0<0 else (p0,p1)),4,5.4,'white','stone','tile',3.6); [b.box((*P(u,v0*56),-2),(3,2.2,13),'stone',hd) for u in np.arange(-210,211,8.4)]
    for i in range(16):
        a=pi/2+pi*(i+.5)/16
        for k in range(9): r=33+k*2.5; b.box((*P(-210+r*math.cos(a)*1.,r*math.sin(a)),-2),(2.5,r*pi/16+.4,3.2+k*1.2),'white' if k<7 else 'stone',hd+a)
    b.box((*P(0,0),-1),(190,6,2.0),'white',hd)
    for u,h_,m_ in((-78,7,'bronze'),(-58,9,'bronze'),(45,32,'hstone'),(20,6,'bronze'),(70,8,'bronze'),(88,6,'bronze')): b.box((*P(u,0),1),(2.4,2.4,2.2),'white',hd); b.box((*P(u,0),3.2),(2.6 if h_>20 else 1.1,)*2+(h_,),m_,hd,taper=.55)
    [b.box((*P(212,v),-2),(9,7,13),'stone',hd) for v in np.arange(-49,50,8.6)]; b.box((*P(212,0),9),(10,104,3),'stone',hd)
    b.obj('hippodrome')
    n=700; q=P(rg.uniform(-190,200,n),rg.choice((-1,1),n)*rg.uniform(33,50,n)); k=rg.integers(0,7,n); vv=abs(-(q[0]-hx)*sn+(q[1]-hy)*cs); zz=-2+3.2+np.floor((vv-31.75)/2.5)*1.2
    for i in range(7): scatter(f'crowdh{i}_',A['byzman'][i],np.c_[q[0],q[1],zz,rg.uniform(0,6,n),np.ones((n,3)),np.full(n,17.),np.full(n,46.)][k==i])
    I.byz_marks(); I.byz_far(A,scatter); I.always(A,scatter); I.galata(); I.topkapi(); I.ott_marks(); I.modern(A,scatter); return I.POL and len(gr)
def pencil(b,x,y,t0,H,nb,dur=1.7,mt='minstone'):
    """the slender fluted minarets of the Blue Mosque: square foot, shaft with nb stalactite balconies, long lead cone"""
    b.taf=lambda p:t0+(p[2]+2)/H*dur; r=1.72; b.box((x,y,-2),(5.2,5.2,17),mt); [b.box((x,y,z),(5.6,5.6,.35),'stone') for z in(5,14.6)]; b.rev((x,y,15),[(3.3,0),(r*1.12,4.2),(r*1.12,4.8),(r,5)],mt,16,smooth=False); zc=H*.745
    for i in range(16): a=2*pi*i/16; b.rev((x+r*.97*math.cos(a),y+r*.97*math.sin(a),20),[(.20,0),(.17,zc-20)],mt,5)
    b.rev((x,y,0),[(r,20),(r*.93,zc-1),(r*1.15,zc-.5),(r*1.2,zc)],mt,16,smooth=False)
    for k in range(nb):
        z=H*(.36+.165*k) if nb==3 else H*(.42+.17*k)
        b.rev((x,y,z),[v for i in range(5) for v in((r*(1.0+.15*i),-3+i*.6),(r*(1.13+.15*i),-2.9+i*.6))]+[(r*1.74,0),(r*1.74,.25),(r*1.68,.25),(r*1.68,1.35),(r*1.55,1.35),(r*1.55,.25),(r*.9,.25)],mt,16,smooth=False)
    b.rev((x,y,0),[(r*1.28,zc-.1),(r*1.24,zc+.3),(r*.60,zc+H*.12),(.10,H)],'leadd',16); b.rev((x,y,H-.2),[(.10,0),(.40,.5),(.1,.9),(.3,1.3),(.05,1.8),(.02,3)],'gold',8)
def landmarks():
    b=MB(); cx,cy=-27,-435; mt='minstone'
    def dome(x,y,z,r,sq=.8,m='lead'): b.rev((x,y,z),[(r*1.03,-.6),(r*1.03,.1)]+[(r*math.cos(q),.1+r*sq*math.sin(q)) for q in np.linspace(0,pi/2-.01,12)],m,36); b.rev((x,y,z+r*sq),[(.2,0),(.45,.5),(.12,1),(.02,2.6)],'gold',8)
    T0=56.5; b.taf=lambda p:T0+max(0,p[2])/45*1.7
    def wbox(x,y,z,dx,dy,h,rows):
        c=[(x-dx/2,y-dy/2),(x+dx/2,y-dy/2),(x+dx/2,y+dy/2),(x-dx/2,y+dy/2)]
        for p0,p1 in zip(c,c[1:]+c[:1]):
            m,L=straight(p0,p1); n=max(1,int(L/5.2)); b.panel(m,0,L,z,z+h,-.8,0,[(L*(i+.5)/n,z+q,1.7,2.4,1) for i in range(n) for q in rows],(mt,mt,mt),caps=False,du=8,dz=9); cornice(b,p0,p1,z+h-.2,.5)
        b.q([(p[0],p[1],z+h+.1) for p in c],[(0,0),(dx,0),(dx,dy),(0,dy)],'lead')
    wbox(cx,cy,-2,53,51,17,(5,10.5)); wbox(cx,cy,15,38,38,8,(2.5,)); 
    for a in range(4): q=a*pi/2; dome(cx+12*math.cos(q),cy+12*math.sin(q),22.5,11,.78)
    b.rev((cx,cy,0),[(12.8,24),(12.8,32),(13.3,32.2),(13.3,32.8)],mt,28,smooth=False); dome(cx,cy,32.6,12.2,.85)
    for sx in(-1,1):
        for sy in(-1,1): dome(cx+sx*19.5,cy+sy*19.5,15.4,5.2); b.box((cx+sx*13.6,cy+sy*13.6,15),(5,5,15.5),mt); dome(cx+sx*13.6,cy+sy*13.6,30.8,2.4)
    wbox(cx-57,cy,-2,60,51,9.5,(4.6,))
    for i in range(9):
        for y in(-22,22): dome(cx-84+i*6.6,cy+y,7.8,2.9)
    for i in range(1,6): [dome(cx+x_,cy-22+i*7.33,7.8,2.9) for x_ in(-84,-31.5)]
    for (x,y,h) in((25,24,64),(25,-24,64),(-27,24,64),(-27,-24,64),(-86,25,56),(-86,-25,56)): pencil(b,cx+x,cy+y,T0+.4,h,3 if h>60 else 2)
    import ottoman; ottoman.cascade(b,cx,cy,dome,T0)
    return b.obj('landmarks')
def build_all(cam):
    import istanbul; istanbul.mats(); terrain(); A=assets(); n=layout(A,cam); landmarks(); print('CITY',n); return A
