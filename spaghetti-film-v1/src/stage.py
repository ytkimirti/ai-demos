"""Set, puppet, materials, and apply(state): puts every piece where the animator left it for one exposure. 1 unit = 10 cm."""
import bpy,math,os,sys,glob,numpy as np
from mathutils import Matrix,Vector,Euler
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+'/'
if not os.path.isdir(R+'lib'): R='/film/'
F=np.float32; rnd=np.random.default_rng(8)
# ------------------------------------------------------------ helpers
def mesh(name,v,f,uv=None,attrs=None,smooth=True):
    m=bpy.data.meshes.new(name); v=np.asarray(v,F); f=np.asarray(f,np.int32); k=f.shape[1]; m.vertices.add(len(v)); m.vertices.foreach_set('co',v.ravel()); m.loops.add(f.size); m.loops.foreach_set('vertex_index',f.ravel()); m.polygons.add(len(f)); m.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype=np.int32))
    m.update(calc_edges=True); 
    if smooth: m.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    if uv is not None: m.uv_layers.new(name='UVMap').data.foreach_set('uv',np.asarray(uv,F)[f.ravel()].ravel())
    for n,a in(attrs or {}).items(): c=np.ones((len(v),4),F); a=np.asarray(a,F); c[:,:a.shape[1]]=a; m.attributes.new(n,'FLOAT_COLOR','POINT').data.foreach_set('color',c.ravel())
    return m
def obj(name,m,mt=None,par=None,loc=None,rot=None,scale=None):
    o=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(o)
    if mt and hasattr(m,'materials') and not len(m.materials): m.materials.append(mt)
    if par: o.parent=par
    if loc is not None: o.location=loc
    if rot is not None: o.rotation_euler=rot
    if scale is not None: o.scale=(scale,)*3 if np.isscalar(scale) else scale
    return o
def empty(n,par=None,loc=(0,0,0)): return obj(n,None,par=par,loc=loc)
def grid(nu,nv,wrap=False):
    i,j=np.meshgrid(np.arange(nu if wrap else nu-1),np.arange(nv-1),indexing='ij'); a=i*nv+j; b=((i+1)%nu)*nv+j; return np.stack([a,b,b+1,a+1],-1).reshape(-1,4)
def lathe(prof,n=96,sy=1.):
    p=np.asarray(prof,F); t=np.arange(n)/n*2*np.pi; v=np.stack([p[None,:,0]*np.cos(t)[:,None],p[None,:,0]*np.sin(t)[:,None]*sy,np.broadcast_to(p[None,:,1],(n,len(p)))],-1).reshape(-1,3); return v,grid(n,len(p),True)
def smoothprof(p,n=6):
    p=np.asarray(p,float); 
    for _ in range(n//2): q=np.empty((len(p)*2-2+2,2)); a,b=p[:-1],p[1:]; q=np.stack([a*.75+b*.25,a*.25+b*.75],1).reshape(-1,2); p=np.r_[p[:1],q,p[-1:]]
    return p
def box(sx,sy,sz,bev=.02,seg=2):
    import bmesh; b=bmesh.new(); bmesh.ops.create_cube(b,size=1); bmesh.ops.scale(b,vec=(sx,sy,sz),verts=b.verts); bmesh.ops.bevel(b,geom=b.edges[:],offset=bev,segments=seg,affect='EDGES',profile=.6); m=bpy.data.meshes.new('box'); b.to_mesh(m); b.free(); m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool)); return m
def frames(P):
    T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; u=np.cross(T[0],[0,0,1.]); u=np.cross(T[0],[1.,0,0]) if np.linalg.norm(u)<.1 else u; U=[u/np.linalg.norm(u)]
    for t in T[1:]: u=U[-1]-t*(U[-1]@t); U.append(u/(np.linalg.norm(u)+1e-9))
    U=np.array(U); return T,U,np.cross(T,U)
def tube(P,r,n=8,cap=True):
    P=np.asarray(P,float); T,U,V=frames(P); a=np.arange(n)/n*2*np.pi; r=np.broadcast_to(r,len(P)); v=P[None]+r[None,:,None]*(np.cos(a)[:,None,None]*U[None]+np.sin(a)[:,None,None]*V[None]); return v.reshape(-1,3).astype(F),grid(n,len(P),True)
def join(L):
    V,Q,o=[],[],0
    for v,f in L: V.append(v); Q.append(f+o); o+=len(v)
    return np.concatenate(V),np.concatenate(Q)
def noise3(P,wl,s=0):
    q=np.random.default_rng(s); o=np.zeros(len(P))
    for _ in range(9): k=q.standard_normal(3); k*=2*np.pi/wl/np.linalg.norm(k)*q.uniform(.6,1.5); o+=np.sin(P@k+q.uniform(0,6.28))
    return o/3
# ------------------------------------------------------------ materials
IM={}
def img(n,cs='Non-Color'):
    if n not in IM: IM[n]=bpy.data.images.load(R+'assets/tex/'+n); IM[n].colorspace_settings.name=cs
    return IM[n]
class N:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.p=s.t.nodes['Principled BSDF']; s.L=s.t.links
    def n(s,ty,**k):
        x=s.t.nodes.new('ShaderNode'+ty); ins=k.pop('i',{})
        for a,b in k.items(): setattr(x,a,b)
        for a,b in ins.items(): s.set(x.inputs[a],b)
        return x
    def set(s,sock,v):
        if hasattr(v,'is_output') or isinstance(v,bpy.types.NodeSocket): s.L.new(v,sock)
        else: sock.default_value=v
    def P(s,**k):
        for a,b in k.items(): s.set(s.p.inputs[a.replace('_',' ')],b)
        return s
    def math(s,op,a,b=0.,c=0.): x=s.n('Math',operation=op); s.set(x.inputs[0],a); s.set(x.inputs[1],b); s.set(x.inputs[2],c); return x.outputs[0]
    def mix(s,f,a,b,bt='MIX'): x=s.n('Mix',data_type='RGBA',blend_type=bt); s.set(x.inputs[0],f); s.set(x.inputs[6],a); s.set(x.inputs[7],b); return x.outputs[2]
    def ns(s,sc,co=None,det=3.,out=0,rough=.5): x=s.n('TexNoise',i={'Scale':sc,'Detail':det,'Roughness':rough}); co and s.set(x.inputs['Vector'],co); return x.outputs[out]
    def ramp(s,f,a,b,c0=0.,c1=1.): x=s.n('MapRange',i={0:f,1:a,2:b,3:c0,4:c1}); return x.outputs[0]
    def co(s,o='Object'): return s.n('TexCoord').outputs[o]
    def map(s,co,sc=(1,1,1),loc=(0,0,0),rot=(0,0,0)): sc=(sc,)*3 if np.isscalar(sc) else sc; x=s.n('Mapping',i={'Scale':sc,'Location':loc,'Rotation':rot}); s.L.new(co,x.inputs['Vector']); s.lastmap=x; return x.outputs[0]
    def tex(s,n,co,box=0,cs='Non-Color'): x=s.n('TexImage',image=img(n,cs)); s.L.new(co,x.inputs[0]); 
    def tx(s,n,co,box=0,cs='Non-Color'):
        x=s.n('TexImage',image=img(n,cs)); s.L.new(co,x.inputs[0]); x.interpolation='Cubic'
        if box: x.projection='BOX'; x.projection_blend=box
        return x.outputs[0]
    def bump(s,h,d=.01,st=1.,nrm=None): x=s.n('Bump',i={'Height':h,'Distance':d,'Strength':st}); nrm and s.set(x.inputs['Normal'],nrm); s.L.new(x.outputs[0],s.p.inputs['Normal']); return x.outputs[0]
MT={}; BOIL=[]
def c4(c): return (*c,1.)
def clay(name,col,lip=None,ss=.18,pr=1.,sc=.5,rough=.52,stip=0,coat=.12):
    k=N(name); o=k.co(); base=k.n('RGB').outputs[0]; base.default_value=c4(col); at=k.n('Attribute',attribute_name='col'); sp=k.n('SeparateColor'); k.L.new(at.outputs[0],sp.inputs[0]); C=base
    if lip: C=k.mix(sp.outputs[0],C,c4(lip)); C=k.mix(sp.outputs[2],C,(.52,.10,.10,1)); C=k.mix(sp.outputs[1],C,(.045,.008,.008,1))
    m=k.ns(5.,o,4); C=k.mix(k.ramp(m,.35,.65,0,.30),C,k.mix(1.,C,(.72,.70,.68,1),'MULTIPLY')); C=k.mix(k.ramp(k.ns(1.6,o,2),.4,.7,0,.18),C,k.mix(1.,C,(1.25,1.18,1.1,1),'MULTIPLY'))
    a=k.tx('prints.png',k.map(o,sc),.25); b=k.tx('prints.png',k.map(o,sc*.97,(.37,.21,.53)),.25); BOIL.append(k.lastmap); f=k.math('MULTIPLY',at.outputs['Alpha'],1. if lip else 0.); h=k.n('Mix',data_type='FLOAT'); k.set(h.inputs[0],f); k.set(h.inputs[2],a); k.set(h.inputs[3],b); h=h.outputs[0]
    g_=k.ns(70.,o,3,rough=.65); H=k.math('ADD',k.math('MULTIPLY',k.math('MULTIPLY',h,k.ramp(k.ns(3.1,o,1),.52,.66,0,1)),pr*.16),k.math('MULTIPLY',g_,.22)); 
    if stip: vv=k.n('TexVoronoi',i={'Scale':stip}); k.L.new(o,vv.inputs[0]); H=k.math('ADD',H,k.math('MULTIPLY',k.ramp(vv.outputs[0],0,.55),2.2))
    k.bump(H,.0085); k.P(Base_Color=C,Roughness=k.ramp(h,.3,.8,rough+.12,rough-.10),Subsurface_Weight=ss,Subsurface_Radius=(1,.45,.25),Subsurface_Scale=.035,Coat_Weight=coat,Coat_Roughness=.38,Specular_IOR_Level=.45); MT[name]=k.m; k.base=base; return k
def paint(name,col,rough=.5,bs=.4,wood=None,wear=.0,sc=1.,**kw):
    k=N(name); o=k.co(); C=c4(col)
    if wood is not None: w=k.tx('wood.png',k.map(o,(sc,sc,sc*.25) if wood=='z' else (sc*.25,sc,sc),rot=(0,0,0) if wood=='z' else (0,math.pi/2,0)),.2); C=k.mix(k.ramp(w,.25,.7),c4([q*.42 for q in col]),c4([q*1.35 for q in col])); h=w
    else: h=k.ns(22.,o,5); C=k.mix(k.ramp(h,.35,.7,0,.3),C,c4([q*.7 for q in col]))
    k.bump(h,.012,bs); k.P(Base_Color=C,Roughness=rough,**kw); MT[name]=k.m; return k
def materials():
    clay('skin',(.335,.150,.072),lip=(.275,.108,.062)); clay('handc',(.335,.150,.072),pr=1.1); clay('hairc',(.040,.026,.019),ss=.02,stip=26,rough=.78,coat=0,pr=.4); MT['hairc'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.22; clay('browc',(.030,.020,.015),ss=.02,rough=.75,coat=0,pr=.8); MT['browc'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.25; clay('teeth',(.84,.80,.70),ss=.25,pr=.25,rough=.36,coat=.35)
    clay('red',(.55,.035,.022),rough=.45); clay('green',(.10,.24,.045)); clay('cream',(.80,.70,.50)); clay('grey',(.18,.19,.20))
    k=N('eye'); o=k.co(); s=k.n('SeparateXYZ'); k.L.new(o,s.inputs[0]); r=k.math('SQRT',k.math('ADD',k.math('MULTIPLY',s.outputs[0],s.outputs[0]),k.math('MULTIPLY',s.outputs[2],s.outputs[2]))); fr=k.math('LESS_THAN',s.outputs[1],0.); ir=k.math('MULTIPLY',k.ramp(r,.0670,.0705,1,0),fr); pu=k.math('MULTIPLY',k.ramp(r,.0385,.0415,1,0),fr); C=k.mix(k.ramp(k.ns(6.,o),.45,.7,0,.35),(.86,.83,.77,1),(.80,.70,.62,1)); C=k.mix(ir,C,k.mix(k.ramp(r,.045,.07),(.13,.048,.016,1),(.045,.016,.007,1))); C=k.mix(pu,C,(.004,.004,.004,1)); k.P(Base_Color=C,Roughness=.16,Coat_Weight=.8,Coat_Roughness=.04,Subsurface_Weight=.12,Subsurface_Radius=(1,.6,.5),Subsurface_Scale=.03); k.bump(k.ns(30.,o),.0015); MT['eye']=k.m
    k=N('knit'); at=k.n('Attribute',attribute_name='col').outputs[0]; u=k.co('UV'); h=k.tx('knit.png',k.map(u,.125)); C=k.mix(k.ramp(h,.1,.85),k.mix(1.,at,(.28,.28,.32,1),'MULTIPLY'),at); C=k.mix(k.ramp(k.ns(90.,u,2),.3,.7,0,.22),C,k.mix(1.,C,(1.5,1.45,1.4,1),'MULTIPLY')); k.bump(k.math('ADD',h,k.math('MULTIPLY',k.ns(140.,k.co(),2),.35)),.016); k.P(Base_Color=C,Roughness=.92,Sheen_Weight=.35,Sheen_Roughness=.4,Specular_IOR_Level=.2); MT['knit']=k.m
    k=N('fuzz'); at=k.n('Attribute',attribute_name='col').outputs[0]; k.P(Base_Color=at,Roughness=.9,Sheen_Weight=.3); MT['fuzz']=k.m
    k=N('gingham'); u=k.co('UV'); m=k.map(u,1/.34); C=k.tx('gingham.png',m,cs='sRGB'); h=k.tx('weave.png',m); C=k.mix(k.ramp(k.ns(1.3,u,4),.45,.75,0,.16),C,(.45,.32,.2,1)); k.bump(h,.006); k.P(Base_Color=C,Roughness=.88,Sheen_Weight=.25,Specular_IOR_Level=.25); MT['gingham']=k.m
    k=N('napkin'); u=k.co('UV'); h=k.tx('weave.png',k.map(u,3.2)); st=k.n('TexImage',image=img('stain0.png')); k.L.new(u,st.inputs[0]); st.name='stain'; C=k.mix(k.ramp(h,.2,.9),(.62,.58,.50,1),(.88,.86,.80,1)); C=k.mix(st.outputs[0],C,(.52,.050,.010,1)); k.bump(h,.006); k.P(Base_Color=C,Roughness=k.ramp(st.outputs[0],0,1,.9,.28),Sheen_Weight=.2,Subsurface_Weight=.1,Subsurface_Scale=.02); MT['napkin']=k.m
    k=N('pasta'); at=k.n('Attribute',attribute_name='col'); s=k.n('SeparateColor'); k.L.new(at.outputs[0],s.inputs[0]); o=k.co(); sa=k.ramp(k.math('ADD',s.outputs[0],k.math('MULTIPLY',k.math('SUBTRACT',k.ns(9.,o,4),.5),.9)),.40,.64); C=k.mix(s.outputs[1],(.88,.56,.225,1),(.93,.68,.34,1)); C=k.mix(k.math('MULTIPLY',sa,.92),C,(.56,.052,.007,1)); C=k.mix(k.math('MULTIPLY',k.ramp(s.outputs[0],.02,.45),.5),C,(.82,.25,.04,1)); k.bump(k.ns(45.,o,3),.004,.6); k.P(Base_Color=C,Roughness=k.ramp(k.ns(14.,o),.3,.7,.20,.38),Subsurface_Weight=.35,Subsurface_Radius=(1,.55,.2),Subsurface_Scale=.03,Coat_Weight=.45,Coat_Roughness=.12); MT['pasta']=k.m
    k=N('sauce'); o=k.co(); n1=k.ns(7.,o,5); v=k.n('TexVoronoi',i={'Scale':17.}); k.L.new(o,v.inputs[0]); C=k.mix(k.ramp(n1,.35,.65),(.42,.022,.004,1),(.66,.085,.012,1)); C=k.mix(k.ramp(v.outputs[0],.05,.13,.65,0),C,(.10,.17,.03,1)); k.bump(k.math('ADD',k.ns(12.,o,3),k.math('MULTIPLY',v.outputs[0],.35)),.03,.6); k.P(Base_Color=C,Roughness=.17,Subsurface_Weight=.25,Subsurface_Radius=(1,.2,.08),Subsurface_Scale=.04,Coat_Weight=.6,Coat_Roughness=.07); MT['sauce']=k.m
    k=N('meat'); o=k.co(); n1=k.ns(11.,o,6,rough=.7); C=k.mix(k.ramp(n1,.35,.65),(.13,.050,.020,1),(.37,.175,.078,1)); C=k.mix(k.ramp(k.ns(5.,o,3),.40,.62),C,(.50,.075,.012,1)); k.bump(k.ns(30.,o,5,rough=.7),.03); k.P(Base_Color=C,Roughness=.5,Coat_Weight=.12,Coat_Roughness=.2,Subsurface_Weight=.1,Subsurface_Scale=.03); MT['meat']=k.m
    k=N('leaf'); o=k.co('UV'); w=k.n('TexWave',i={'Scale':3.,'Distortion':1.}); k.L.new(o,w.inputs[0]); k.bump(w.outputs[1],.008,.5); k.P(Base_Color=k.mix(w.outputs[1],(.035,.13,.012,1),(.075,.22,.025,1)),Roughness=.35,Subsurface_Weight=.2,Subsurface_Scale=.03,Coat_Weight=.2); MT['leaf']=k.m
    k=N('china'); at=k.n('Attribute',attribute_name='col').outputs[0]; k.bump(k.ns(3.,k.co(),2),.012,.5); k.P(Base_Color=at,Roughness=.14,Coat_Weight=.6,Coat_Roughness=.05,Subsurface_Weight=.05); MT['china']=k.m
    k=N('steel'); k.bump(k.ns(60.,k.map(k.co(),(1,.06,1)),3),.0015,.5); k.P(Base_Color=(.74,.72,.69,1),Metallic=1.,Roughness=k.ramp(k.ns(5.,k.co(),4),.3,.7,.13,.28)); MT['steel']=k.m
    k=N('plaster'); o=k.co(); h=k.tx('plaster.png',k.map(o,.55),.2); C=k.mix(k.ramp(k.ns(1.1,o,5),.35,.7),(.56,.325,.135,1),(.44,.235,.090,1)); C=k.mix(k.ramp(h,.55,.85,0,.4),C,(.66,.43,.21,1)); C=k.mix(k.ramp(k.ns(2.4,k.map(o,1.,(5,3,1)),6,rough=.7),.60,.68,0,.7),C,(.63,.50,.34,1)); k.bump(h,.020); k.P(Base_Color=C,Roughness=.9); MT['plaster']=k.m
    paint('woodd',(.115,.047,.020),.42,.5,wood='z',Coat_Weight=.2); paint('woodx',(.13,.055,.024),.42,.5,wood='x',Coat_Weight=.2); paint('ply',(.50,.33,.18),.7,.4,wood='z',sc=.7); paint('plyx',(.42,.27,.15),.7,.4,wood='x',sc=.7); paint('dark',(.022,.023,.027),.7); paint('wax',(.80,.72,.55),.38,.3,Subsurface_Weight=.5,Subsurface_Scale=.08); paint('straw',(.52,.34,.13),.75,1.,wood='x',sc=6.); paint('bread',(.48,.22,.065),.75,1.); paint('black',(.01,.01,.011),.35); paint('enamel',(.36,.030,.022),.25,.1,Coat_Weight=.6); paint('white',(.75,.72,.66),.7); paint('curtain',(.34,.030,.028),.9,.6,Sheen_Weight=.5); paint('cotton',(.82,.80,.77),1.,.2); paint('puff',(.50,.36,.21),1.,1.,Subsurface_Weight=.6,Subsurface_Scale=.10,Sheen_Weight=.6)
    for n,c,r in(('gbottle',(.10,.22,.07),.06),('gclear',(.93,.96,.96),.03)): k=N(n); k.P(Base_Color=c4(c),Roughness=r,Transmission_Weight=1.,IOR=1.45); MT[n]=k.m
    for n,c,e in(('flame',(1.,.42,.07),7.),('bulb',(1.,.62,.28),16.),('lampin',(1.,.68,.36),7.)): k=N(n); k.P(Base_Color=(0,0,0,1),Emission_Color=c4(c),Emission_Strength=e); MT[n]=k.m
    lw=k.n('LayerWeight',i={'Blend':.4}); k=N('flame2'); lw=k.n('LayerWeight',i={'Blend':.35}); C=k.mix(lw.outputs[1],(1.,.62,.16,1),(1.,.16,.015,1)); k.P(Base_Color=(.8,.3,.05,1),Emission_Color=C,Emission_Strength=5.,Roughness=.5); MT['flame2']=k.m
    for a in 'ab': k=N('slate_'+a); u=k.co('UV'); C=k.tx(f'slate_{a}.png',u,cs='sRGB'); k.bump(k.ns(40.,u),.004,.4); k.P(Base_Color=C,Roughness=.62); MT['slate_'+a]=k.m
    for i in range(12): k=N(f'label{i}'); k.P(Base_Color=k.tx(f'label{i}.png',k.co('UV'),cs='sRGB'),Roughness=.8); MT[f'label{i}']=k.m
# ------------------------------------------------------------ puppet
LIB={}
def lib(n):
    if n not in LIB: LIB[n]=np.load(R+f'lib/{n}.npz')
    return LIB[n]
def libmesh(n,mt,k='',col=False):
    key=f'{n}{k}'
    if key not in bpy.data.meshes: z=lib(n); m=mesh(key,z[k+'v'],z[k+'f'],attrs={'col':z['col'] if 'col' in z else np.zeros((len(z[k+'v']),4),F)} if not k else {'col':np.zeros((len(z[k+'v']),4),F)}); m.materials.append(MT[mt])
    return bpy.data.meshes[key]
EY=np.array([.195,-.41,.13]); ER=.138
def browmesh(n,i): z=lib('brow0'); f=z['f']; m=mesh(f'{n}brow{i}',z['v'],f if i else f[:,::-1],attrs={'col':np.zeros((len(z['v']),4),F)}); m.materials.append(MT['browc']); return m
def laybrow(me,sg,up,roll):
    "press the brow onto the forehead: every point keeps its thickness, the bar follows the skin"
    v=lib('brow0')['v'].astype(float); q=lib('front'); t=math.radians(5+roll); x=sg*(.217+.95*(v[:,0]*math.cos(t)+v[:,2]*math.sin(t))); z=.368+.062*up-v[:,0]*math.sin(t)+v[:,2]*math.cos(t); hx=q['x'][1]-q['x'][0]; a=np.clip((x-q['x'][0])/hx,0,len(q['x'])-2); b=np.clip((z-q['z'][0])/hx,0,len(q['z'])-2); i,j=a.astype(int),b.astype(int); a,b=a-i,b-j; Y=q['y']; y=(Y[i,j]*(1-a)+Y[i+1,j]*a)*(1-b)+(Y[i,j+1]*(1-a)+Y[i+1,j+1]*a)*b; me.vertices.foreach_set('co',np.stack([x,y-.016+v[:,1],z],-1).astype(F).ravel()); me.update()
class Head:
    def __init__(s,name,par=None,loc=(0,0,0),scale=1.):
        s.hide=False; s.e=empty(name,par,loc); s.e.scale=(scale,)*3; e=s.e; s.skin=obj(name+'skin',libmesh('head_rest_0','skin'),par=e); s.teeth=obj(name+'teeth',libmesh('head_grin_0','teeth','t'),par=e); s.beard=obj(name+'beard',libmesh('head_rest_0','hairc','b'),par=e); obj(name+'hair',libmesh('hair','hairc'),par=e); s.eyes=[];s.lids=[];s.brows=[]
        if 'eyeball' not in bpy.data.meshes: import bmesh; b=bmesh.new(); bmesh.ops.create_uvsphere(b,u_segments=48,v_segments=32,radius=ER); m=bpy.data.meshes.new('eyeball'); b.to_mesh(m); m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool)); m.materials.append(MT['eye'])
        for i,x in enumerate((-1,1)): p=EY*[x,1,1]; s.eyes.append(obj(name+f'eye{i}',bpy.data.meshes['eyeball'],par=e,loc=p)); s.lids.append(obj(name+f'lid{i}',libmesh('lid','skin'),par=e,loc=p)); s.brows.append(obj(name+f'brow{i}',browmesh(name,i),par=e))
    def set(s,mouth='rest',boil=0,eyes=(0,0),lid=(34,34),brow=(0,0,0,0),cross=0):
        z=lib(f'head_{mouth}_{boil}'); s.mouth=z['mouth']; s.skin.data=libmesh(f'head_{mouth}_{boil}','skin'); s.beard.data=libmesh(f'head_{mouth}_{boil}','hairc','b'); s.teeth.hide_render=s.hide or 'tv' not in z
        if 'tv' in z: s.teeth.data=libmesh(f'head_{mouth}_{boil}','teeth','t')
        for i in(0,1):
            sg=(-1,1)[i]; s.eyes[i].rotation_euler=(math.radians(eyes[1]),0,math.radians(eyes[0]-sg*(1.5+cross))); s.lids[i].rotation_euler=(math.radians(-(lid[i] if lid[i]<20 else 20+(lid[i]-20)*.42)),math.radians(sg*7),math.radians(-sg*2)); laybrow(s.brows[i].data,sg,brow[i],brow[2+i])
STW=.074; STH=.060
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
def stitch(u,v):
    fu,fv=u%1,v%1; h=np.zeros(u.shape)
    for s,cx in((1,.26),(-1,.74)):
        for k in(-1,0,1): dx=fu-cx; dy=fv-.5-k; c,q=math.cos(s*.5),math.sin(s*.5); a=dx*c+dy*q*.8; b=-dx*q+dy*c; h=np.maximum(h,np.sqrt(np.clip(1-(a/.245)**2-(b/.80)**2,0,1)))
    return h
BLUE=np.array([.020,.075,.33]); CREAM=np.array([.72,.60,.42]); CORAL=np.array([.70,.115,.055])
def stripes(z): c=np.tile(BLUE,(len(z),1)); c[(z>.62)&(z<.92)]=CREAM; c[(z>.68)&(z<.86)]=CORAL; return c
def torso():
    zz=np.linspace(-.7,1.17,330); prof=np.array([[-.7,.50,.40],[-.2,.55,.44],[.3,.575,.45],[.7,.575,.42],[.92,.535,.375],[1.04,.44,.32],[1.12,.32,.27],[1.17,.235,.225]]); rx=np.interp(zz,prof[:,0],prof[:,1]); ry=np.interp(zz,prof[:,0],prof[:,2]); from scipy_free import smooth; rx,ry=smooth(rx,14),smooth(ry,14)
    n=520; t=np.arange(n)/n*2*np.pi; ns=44; s=np.cumsum(np.r_[0,np.hypot(np.diff(zz),np.diff(rx))]); U,V=np.meshgrid(np.arange(n)/n*ns,s/STH,indexing='ij'); h=stitch(U,V); fold=.018*np.sin(3*t[:,None]+zz[None]*5)*np.exp(-((zz[None]-.25)/.3)**2); off=(h-.5)*.030+fold; P=np.stack([(rx[None]+off)*np.cos(t)[:,None],(ry[None]+off)*np.sin(t)[:,None],np.broadcast_to(zz,(n,len(zz)))+off*.0],-1).reshape(-1,3); f=grid(n,len(zz),True)
    row=np.floor(s/STH)*STH; c=stripes(np.interp(row,s,zz)); C=np.broadcast_to(c[None],(n,len(zz),3)).reshape(-1,3); m=mesh('torso',P,f,uv=np.stack([U,V],-1).reshape(-1,2),attrs={'col':C}); return m,P,C
def collar():
    t=np.linspace(0,2*np.pi,241)[:-1]; a=np.linspace(0,2*np.pi,17)[:-1]; T,A=np.meshgrid(t,a,indexing='ij'); rib=1+.22*np.abs(np.sin(T*30)); r=.050*rib; P=np.stack([(.235+r*np.cos(A))*np.cos(T),(.222+r*np.cos(A))*np.sin(T),1.175+r*1.25*np.sin(A)],-1).reshape(-1,3); i,j=np.meshgrid(np.arange(240),np.arange(16),indexing='ij'); f=np.stack([i*16+j,((i+1)%240)*16+j,((i+1)%240)*16+(j+1)%16,i*16+(j+1)%16],-1).reshape(-1,4); return mesh('collar',P,f,uv=np.stack([T*7,A],-1).reshape(-1,2),attrs={'col':np.tile(CREAM,(len(P),1))})
def fuzzy(name,P,Nn,C,n,ln,rad=.0016,seed=1):
    q=np.random.default_rng(seed); i=q.integers(0,len(P),n); a=P[i]; d=Nn[i]*q.uniform(.3,1,(n,1))+q.standard_normal((n,3))*.75; d/=np.linalg.norm(d,axis=1)[:,None]; l=ln*q.uniform(.4,1.3,(n,1)); b=a+d*l*.5+q.standard_normal((n,3))*ln*.12; c=a+d*l+q.standard_normal((n,3))*ln*.3; hc=bpy.data.hair_curves.new(name); hc.add_curves([3]*n); hc.points.foreach_set('position',np.stack([a,b,c],1).astype(F).ravel()); hc.points.foreach_set('radius',np.tile([rad,rad*.8,rad*.3],n).astype(F)); at=hc.attributes.new('col','FLOAT_COLOR','CURVE'); at.data.foreach_set('color',np.c_[C[i]*1.25,np.ones(n)].astype(F).ravel()); hc.materials.append(MT['fuzz']); return hc
def normals(P,f): 
    q=P[f]; n=np.cross(q[:,2]-q[:,0],q[:,3]-q[:,1]); o=np.zeros_like(P); [np.add.at(o,f[:,k],n) for k in range(4)]; return o/(np.linalg.norm(o,axis=1)[:,None]+1e-9)
import anim
from anim import armpath
def sleeve(P,seed=0):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; m=190; ss=np.linspace(0,s[-1],m); C=np.stack([np.interp(ss,s,P[:,i]) for i in range(3)],-1); T,U,V=frames(C); n=126; ns=14; a=np.arange(n)/n*2*np.pi; q=ss/s[-1]; r=.185-.055*np.clip(q*1.15,0,1)+.010*np.sin(ss*17+seed)*np.exp(-((q-.5)/.16)**2); r=r*np.sqrt(np.clip(1-(1-np.clip(ss/.17,0,1))**2,.0004,1)); e=(s[-1]-ss); cf=e<.17; r=np.where(cf,.128,r)+np.where(np.abs(e-.17)<.035,.012,0); UU,VV=np.meshgrid(np.arange(n)/n*ns,ss/STH,indexing='ij'); h=stitch(UU,VV); rib=.5+.5*np.sin(a*26)[:,None]; off=np.where(cf[None],(rib-.5)*.026,(h-.5)*.030); r2=r[None]+off; P3=C[None]+r2[...,None]*(np.cos(a)[:,None,None]*U[None]+np.sin(a)[:,None,None]*V[None]); c=np.where(cf[:,None],CREAM,BLUE); band=(q>.30)&(q<.42); c=np.where(band[:,None],CORAL,c); return P3.reshape(-1,3),grid(n,m,True),np.stack([UU,VV],-1).reshape(-1,2),np.broadcast_to(c[None],(n,m,3)).reshape(-1,3)
def bib():
    nu,nv=90,110; u,v=np.meshgrid(np.linspace(-1,1,nu),np.linspace(0,1,nv),indexing='ij'); wd=.13+.36*np.clip(v*1.5,0,1)**.7; x=u*wd; z=1.20-v*1.02; ry=np.interp(z,[-.2,.3,.7,.92,1.04,1.12,1.2],[.47,.485,.455,.41,.35,.30,.275]); rx=.60; y=-ry*np.sqrt(np.clip(1-(x/rx)**2,.05,1))-.028-.020*np.sin(u*8.5+v*2)*np.clip(v*2.2,0,1)-.012*np.sin(u*19+1)*np.exp(-v*4)-.012*np.sin(v*9+u*3); y=np.where(v<.05,y+(.05-v)*1.6,y); return mesh('bib',np.stack([x,y,z],-1).reshape(-1,3),grid(nu,nv),uv=np.stack([.5+u*.5,1-v],-1).reshape(-1,2))
def fork():
    out=[]; y=np.linspace(-.52,.52,60); w=np.interp(y,[-.52,-.44,-.1,.25,.42,.52],[.040,.047,.026,.019,.022,.045]); th=np.interp(y,[-.52,-.2,.4,.52],[.011,.013,.013,.010]); z=.05*np.sin((y+.5)*2.2)-.02; a=np.arange(16)/16*2*np.pi
    def sweep(X,Y,Z,W,H): v=np.stack([X[None]+W[None]*np.sign(np.cos(a))[:,None]*np.abs(np.cos(a))[:,None]**.7,np.broadcast_to(Y,(16,len(Y))),Z[None]+H[None]*np.sign(np.sin(a))[:,None]*np.abs(np.sin(a))[:,None]**.8],-1).reshape(-1,3); return v,grid(16,len(Y),True)
    out.append(sweep(y*0,y,z,w,th)); y2=np.linspace(.50,.70,24); w2=np.interp(y2,[.5,.56,.62,.70],[.04,.085,.103,.105]); z0=.05*math.sin(1.02*2.2)-.02; bz=lambda q:z0-.055*np.sin((q-.5)/.5*np.pi)*1.0; out.append(sweep(y2*0,y2,bz(y2),w2,y2*0+.011))
    for k in(-1.5,-.5,.5,1.5): y3=np.linspace(.68,1.0,26); out.append(sweep(np.full(26,k*.0565),y3,bz(y3),np.interp(y3,[.68,.95,1.],[.0185,.014,.005]),np.interp(y3,[.68,.95,1.],[.011,.010,.004])))
    v,f=join(out); return mesh('fork',v,f)
# ------------------------------------------------------------ set
PL=anim.PL      # plate centre
def plate_z(r): return np.interp(r,[0,.40,.50,.60,.72,.86,.90],[.030,.030,.040,.085,.145,.170,.168])
def tablecloth():
    nu,nv=420,420; xs=np.linspace(-2.7,2.7,nu); s=np.linspace(-1.05,1.90,nv) # s runs from the front hem to the back
    X,S=np.meshgrid(xs,s,indexing='ij'); fold=.10; y0=-1.12; hang=S<0; Y=np.where(hang,y0-.02,y0+S); Z=np.where(hang,S,0.); k=np.clip(1-np.abs(S)/fold,0,1)**2; Z=Z-np.where(~hang,k*.045,0); Y=Y+np.where(hang,k*.035,0)
    hw=np.clip(-S/.7,0,1); Y=Y-hw*(.05*np.sin(X*7.3)+.035*np.sin(X*3.1+1)); rp=np.hypot(X,Y-PL[1]); fl=np.clip((rp-.75)/.6,0,1)*(~hang); Z=Z+fl*(.010*np.sin(X*2.1+Y*3.3)*np.sin(Y*2.2-X)+.012*np.exp(-((X*.6+Y-1.0)/.05)**2)+.011*np.exp(-((X-1.35-.2*Y)/.045)**2)+.011*np.exp(-((X+1.35+.1*Y)/.045)**2)); return mesh('cloth',np.stack([X,Y,Z],-1).reshape(-1,3),grid(nu,nv),uv=np.stack([X,S],-1).reshape(-1,2))
WALL_Y=anim.WALL_Y; HATCH=anim.HATCH; SEAM=anim.SEAM
CURT=[]
def wall(PR):
    hx,hz,hw,hh=HATCH; W=6.6; z0,z1=-1.6,5.2; side=lambda x:PR[int(x>SEAM)]
    def b(x0,x1,a,c,m,y=0,d=.10,bv=.006):
        for p,l,r in((PR[0],x0,min(x1,SEAM-.003)),(PR[1],max(x0,SEAM+.003),x1)):
            if r-l>.02: obj('w',box(r-l,d,c-a,bv),MT[m],p,((l+r)/2-SEAM,y,(a+c)/2+1.62))
    par=empty('wallin',PR[0],(-SEAM,0,1.62))   # everything that is not cut by the seam hangs on the left flat
    b(-4.6,hx-hw,z0,z1,'plaster'); b(hx+hw,W,z0,z1,'plaster'); b(hx-hw,hx+hw,hz+hh,z1,'plaster'); b(hx-hw,hx+hw,z0,hz-hh,'plaster')
    for i in range(53):   # wainscot planks, each one slightly off
        x=-4.6+.21*i; b(x+.004,x+.204,z0,.86+rnd.uniform(-.006,.006),'woodd',-.075-rnd.uniform(0,.012),.05,.014)
    b(-4.6,W,.84,.93,'woodx',-.12,.10,.02); b(-4.6,W,.76,.80,'woodx',-.11,.05,.012)
    for x0,x1,a,c in((hx-hw-.09,hx-hw+.01,hz-hh-.09,hz+hh+.09),(hx+hw-.01,hx+hw+.09,hz-hh-.09,hz+hh+.09)): b(x0,x1,a,c,'woodd',-.08,.10,.018)
    for a,c in((hz-hh-.11,hz-hh),(hz+hh,hz+hh+.11)): b(hx-hw-.13,hx+hw+.13,a,c,'woodx',-.09,.14,.02)
    for k,sd in enumerate((-1,1)):
        u,v=np.meshgrid(np.linspace(0,1,70),np.linspace(0,1,70),indexing='ij'); P=np.stack(np.broadcast_arrays(*anim.curtain(sd,u,v)),-1).reshape(-1,3); top=hz+hh+1.62; o=obj('curtain',mesh('curtain',P-np.array([0,0,top]),grid(70,70)),MT['curtain'],PR[k],(0,0,top)); o.modifiers.new('s','SOLIDIFY').thickness=.010; CURT.append(o)
        v,f=tube([(hx+sd*hw-SEAM,0,top-.04),(hx+sd*.10-SEAM,0,top-.043)],.016,10); obj('rod',mesh('rod',v,f),MT['steel'],PR[k])
        q=np.linspace(0,1,16); v,f=tube(np.c_[hx+sd*(hw-.005-.165*q)-SEAM,.03-.055*np.sin(q*np.pi)**.5,np.full(16,hz+hh-.58*2*hh*.97+1.62)-.03*q],.014,8); obj('tie',mesh('tie',v,f),MT['straw'],PR[k])
    # shelf with jars, left
    b(-2.75,-1.05,1.90,1.97,'woodx',-.28,.50,.015)
    for x in(-2.5,-1.3): b(x-.03,x+.03,1.62,1.90,'woodd',-.18,.26,.012)
    J=[(-2.55,.17,.42,'red'),(-2.16,.13,.62,'gbottle'),(-1.84,.15,.36,'cream'),(-1.50,.125,.50,'green'),(-1.20,.10,.30,'red')]
    for x,r,h,m in J:
        if m=='gbottle': p=smoothprof([(0,0),(r,0),(r,h*.6),(r*.35,h*.78),(r*.3,h*1.05),(r*.36,h*1.06),(0,h*1.06)]); mm='gbottle'
        else:
            p=smoothprof([(0,0),(r,0),(r*1.02,h*.8),(r*.8,h*.92),(r*.8,h),(0,h)]); mm='gclear'; v,f=lathe(smoothprof([(0,.015),(r*.92,.015),(r*.93,h*.70),(0,h*.72)]),40); obj('fill',mesh('fill',v,f),MT[m],par,(x,-.29,1.97)); v,f=lathe(smoothprof([(0,h),(r*.86,h),(r*.86,h+.07),(0,h+.07)],2),40); obj('jl',mesh('jl',v,f),MT['enamel' if m!='red' else 'steel'],par,(x,-.29,1.97))
        v,f=lathe(p,48); obj('jar',mesh('jar',v,f),MT[mm],par,(x,-.29,1.97))
    # framed clay reliefs
    for (x,z,w,h) in((-.62,2.62,.62,.78),(.52,3.02,.72,.56)):
        for dx,dz,sx,sz in((0,h/2,w+.1,.08),(0,-h/2,w+.1,.08),(-w/2,0,.08,h),(w/2,0,.08,h)): obj('fr',box(sx,.09,sz,.018),MT['woodx' if sx>sz else 'woodd'],par,(x+dx,-.09,z+dz))
        obj('mat',box(w,.02,h,.004),MT['cream'],par,(x,-.06,z)); 
    import bmesh
    def blob(x,z,sx,sz,m,y=-.10,sy=.05,seed=1): bb=bmesh.new(); bmesh.ops.create_icosphere(bb,subdivisions=4,radius=1); me=bpy.data.meshes.new('bl'); bb.to_mesh(me); P=np.empty(len(me.vertices)*3,F); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); P*=(1+.05*noise3(P,1.2,seed))[:,None]; me.vertices.foreach_set('co',P.ravel()); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); return obj('bl',me,MT[m],par,(x,y,z),scale=(sx,sy,sz))
    blob(-.62,2.56,.20,.18,'red'); [blob(-.62+.09*math.cos(a),2.74+.03*math.sin(a),.075,.022,'green',-.14,.02).__setattr__('rotation_euler',(0,-a,0)) for a in(.2,1.2,2.1,3.0)]; blob(.42,3.02,.10,.15,'cream'); blob(.62,2.98,.09,.13,'cream',seed=4); blob(.52,2.93,.09,.12,'cream',-.13,seed=6)
    for k in range(7): blob(-3.15+.07*(k%2),2.9-.17*k,.10,.095,'cream',-.16,.09,seed=k)
    v,f=tube([(-3.12,-.14,3.5),(-3.1,-.14,3.0),(-3.12,-.12,1.8)],.018,8); obj('string',mesh('string',v,f),MT['straw'],par)
    # string of warm bulbs
    t=np.linspace(0,1,120); X=-4.5+11*t; Z=4.05-.42*np.abs(np.sin(t*np.pi*3))**.9; v,f=tube(np.c_[X,np.full(120,-.22),Z],.013,8); obj('cable',mesh('cable',v,f),MT['black'],par) if 0 else [obj('cable',mesh('cable',*tube(np.c_[X-SEAM,np.full(120,-.22),Z+1.62][q],.013,8)),MT['black'],PR[k]) for k,q in enumerate((X<SEAM,X>=SEAM))]
    bb=bmesh.new(); bmesh.ops.create_uvsphere(bb,u_segments=20,v_segments=14,radius=.055); bm_=bpy.data.meshes.new('bulb'); bb.to_mesh(bm_)
    for k in range(3,117,8): obj('bulb',bm_,MT['bulb'],side(X[k]),(X[k]-SEAM,-.22,Z[k]-.075+1.62),scale=(1,1,1.25))
    for x in(-3.2,-1.1,.9,2.2,3.6): b(x-.06,x+.06,-1.5,5.1,'ply',.13,.14,.01)
    for z in(-1,.7,3.6): b(-4.4,4.4,z-.06,z+.06,'plyx',.14,.14,.01)
RACK_Y=anim.RACK_Y; RP=anim.RACKM
def rack():
    sc=bpy.context.scene; H=[]; e=empty('rack')
    for r,z in enumerate(anim.RZ):
        obj('sh',box(9.7,.95,.10,.012),MT['plyx'],e,(.5,RACK_Y+.05,z-.06))
        for c in range(6):
            i=r*6+c; x=anim.RX[c]; v,f=lathe(smoothprof([(0,0),(.2,0),(.2,.03),(.055,.05),(.055,.42),(0,.42)]),24); obj('peg',mesh('peg',v,f),MT['ply'],e,(x,RACK_Y,z)); h=Head(f'R{i}',e,(x,RACK_Y,z+.95),1.); h.i=i; h.set(RP[i],0,(0,0),(30+4*(i%3),30+4*(i%3)),(.1*(i%3),.1*(i%2),0,0)); h.e.rotation_euler=(0,0,math.radians(anim.RYAW[i])); H.append(h)
            m=mesh('lab',[(-.2,0,-.0875),(.2,0,-.0875),(.2,0,.0875),(-.2,0,.0875)],[(0,1,2,3)],uv=[(0,0),(1,0),(1,1),(0,1)],smooth=False); obj('lab',m,MT[f'label{i}'],e,(x+.02*(i%3),RACK_Y-.432,z-.105),rot=(0,math.radians([2,-3,1,0,-2,3][c]),0))
    for x in(-4.3,5.3): obj('post',box(.12,1.0,14,.012),MT['ply'],e,(x,RACK_Y+.05,1.6))
    obj('back',box(24,.08,22,.01),MT['dark'],e,(0,RACK_Y+.9,0.))
    obj('floor',box(30,16,.1,.01),MT['dark'],None,(0,4,-8.6)); return H
def candle(e):
    v,f=lathe(smoothprof([(0,0),(.20,0),(.215,.10),(.205,.30),(.12,.46),(.062,.58),(.058,.74),(.072,.745),(.072,.78),(.045,.78),(0,.78)]),64); obj('bot',mesh('bot',v,f),MT['gbottle'],e); v,f=lathe(smoothprof([(0,.003),(.214,.003),(.230,.10),(.220,.28),(.17,.37)]),200); P=v.copy(); a=np.arctan2(P[:,1],P[:,0]); rr=1+.045*np.abs(np.sin(a*21+np.floor(P[:,2]/.035)%2*np.pi/2)); P[:,:2]*=rr[:,None]; obj('straw',mesh('straw',P,f),MT['straw'],e); v,f=lathe(smoothprof([(0,.76),(.05,.76),(.05,1.18),(.046,1.215),(.030,1.20),(0,1.195)]),40); v=v+(.006*noise3(v,.15,3))[:,None]*np.array([1,1,0]); obj('can',mesh('can',v,f),MT['wax'],e)
    for k in range(9): a=k*.75; l=rnd.uniform(.12,.52); q=np.linspace(0,1,14); rad=np.interp(1.2-q*l,[.4,.5,.58,.74,.78,1.2],[.17,.10,.068,.066,.075,.053]); v,f=tube(np.c_[np.cos(a)*rad,np.sin(a)*rad,1.2-q*l],.013+.009*q**3,8); obj('drip',mesh('drip',v,f),MT['wax'],e)
    v,f=tube([(0,0,1.18),(0.003,0,1.25),(.012,0,1.27)],.006,6); obj('wick',mesh('wick',v,f),MT['black'],e); return obj('flame',libmesh('flame0','flame2'),par=e,loc=(.008,0,1.285))
def props():
    e=empty('candle',loc=(-1.82,.42,0)); fl=candle(e)
    s=empty('shaker',loc=(2.16,.40,0)); v,f=lathe(smoothprof([(0,.02),(.16,.0),(.17,.05),(.135,.40),(.14,.42),(.125,.42),(.12,.06),(0,.05)]),48); obj('sg',mesh('sg',v,f),MT['gclear'],s); v,f=lathe(smoothprof([(0,.06),(.115,.06),(.118,.24),(.06,.27),(0,.28)]),40); v[:,2]+=.01*noise3(v,.1); obj('sf',mesh('sf',v,f),MT['cream'],s); v,f=lathe(smoothprof([(.145,.40),(.147,.47),(.12,.54),(.03,.575),(0,.577)]),48); obj('sl',mesh('sl',v,f),MT['steel'],s)
    g=empty('glass',loc=(-1.80,-.22,0)); v,f=lathe(smoothprof([(0,.03),(.13,.0),(.135,.03),(.165,.46),(.155,.46),(.128,.06),(0,.055)]),56); obj('gg',mesh('gg',v,f),MT['gclear'],g); v,f=lathe(smoothprof([(0,.058),(.124,.062),(.1385,.27),(0,.27)],4),56); k=N('water'); k.P(Base_Color=(.35,.02,.03,1),Transmission_Weight=.9,Roughness=.03,IOR=1.34); MT['water']=k.m; obj('gw',mesh('gw',v,f),MT['water'],g)
    b=empty('bread',loc=(2.22,-.50,0)); b.rotation_euler=(0,0,math.radians(62))
    for i in range(4): t=np.linspace(0,1,40); L=1.05-.1*i; P=np.c_[(t-.5)*L*math.cos(.3+i*.16),(t-.5)*L*math.sin(.9+i*.13)+.06*i,.05+.075*(i>1)+.012*np.sin(t*9+i)]; v,f=tube(P,(.045+.007*np.sin(t*21+i))*np.sqrt(np.clip(1-(2*t-1)**10,.02,1)),14); v=v+(.006*noise3(v,.08,i))[:,None]; obj('gr',mesh('gr',v,f),MT['bread'],b)
    return fl
def plate():
    r=np.r_[np.linspace(0,.9,70)]; z=plate_z(r); from scipy_free import smooth; z=smooth(z,5); P=np.r_[np.c_[r,z],np.c_[r[::-1]*np.r_[np.full(5,1.),np.full(65,.985)],np.maximum(z[::-1]-.035,0)]]; v,f=lathe(P,160); rr=np.hypot(v[:,0],v[:,1]); w=np.array([.83,.80,.73]); b=np.array([.03,.10,.28]); wob=.004*np.sin(np.arctan2(v[:,1],v[:,0])*5); m=((rr+wob>.80)&(rr+wob<.835))|((rr+wob>.70)&(rr+wob<.712)); return mesh('plate',v,f,attrs={'col':np.where(m[:,None],b,w)})
def slate():
    e=empty('slate'); W,H=1.46,1.0; m=box(W,.05,H,.015); obj('sb',m,MT['woodx'],e); q=.03; obj('sf',mesh('sf',[(-W/2+q,-.027,-H/2+q),(W/2-q,-.027,-H/2+q),(W/2-q,-.027,H/2-q),(-W/2+q,-.027,H/2-q)],[(0,1,2,3)],uv=[(0,0),(1,0),(1,1),(0,1)],smooth=False),MT['slate_a'],e)
    def stick(p,loc,flip): 
        obj('st',box(W+.04,.06,.13,.012),MT['white'],p,loc)
        for k in range(6): x=-W/2+.13+k*.25; s=.06*flip; obj('sp',mesh('sp',[(x-.06-s+loc[0],-.0325,loc[2]-.062),(x+.06-s+loc[0],-.0325,loc[2]-.062),(x+.06+s+loc[0],-.0325,loc[2]+.062),(x-.06+s+loc[0],-.0325,loc[2]+.062)],[(0,1,2,3)],smooth=False),MT['black'],p)
    stick(e,(0,0,H/2+.07),1); h=empty('hinge',e,(-W/2,0,H/2+.14)); stick(h,(W/2,0,.07),-1); v,f=tube([(0,.03,-.3),(0,.04,-1.),(0,.04,-3.)],.035,10); obj('rodd',mesh('rodd',v,f),MT['steel'],e); v,f=lathe([(0,-.045),(.035,-.045),(.035,.0),(0,.0)],20); [obj('bolt',mesh('bolt',v,f),MT['steel'],e,(-W/2+.05,-.0,H/2+z),rot=(math.pi/2,0,0)) for z in(.07,.2)]; return e,h
def area(n,loc,tgt,size,power,col,par=None): l=bpy.data.lights.new(n,'AREA'); l.shape='DISK'; l.size=size; l.energy=power; l.color=col; o=obj(n,l,par=par,loc=loc); o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def build():
    sc=bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; materials(); S={}
    S['body']=empty('body',loc=(0,anim.BY,0)); m,P,C=torso(); T=obj('torso',m,MT['knit'],S['body']); nn=P*[1,1.5,0]; nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9; obj('fuzzT',fuzzy('fuzzT',P,nn,C,26000,.040),None,S['body']); cm=collar(); obj('collar',cm,MT['knit'],S['body']); S['bib']=obj('bib',bib(),MT['napkin'],S['body']); sm=S['bib'].modifiers.new('s','SOLIDIFY'); sm.thickness=.012
    v,f=lathe(smoothprof([(.21,1.05),(.195,1.2),(.19,1.42),(.23,1.55)]),64); v=v+(.006*noise3(v,.2,2))[:,None]; obj('neck',mesh('neck',v,f,attrs={'col':np.zeros((len(v),3))}),MT['handc'],S['body']); S['neck']=empty('neckp',S['body'],(0,-.03,1.26)); S['head']=Head('H',S['neck'],(0,-.05,.76))
    S['hand']=[obj(f'hand{i}',libmesh('hand_flat_0','handc')) for i in(0,1)]; S['arm']=[obj(f'arm{i}',mesh(f'arm{i}',np.zeros((3,3)),[(0,1,2)])) for i in(0,1)]; S['afz']=[obj(f'afz{i}',bpy.data.hair_curves.new(f'afz{i}')) for i in(0,1)]; S['fork']=obj('fork',fork(),MT['steel'])
    S['cloth']=obj('cloth',tablecloth(),MT['gingham']); obj('tab',box(5.3,1.80,.10,.02),MT['woodx'],None,(0,-.13,-.065)); S['plate']=obj('plate',plate(),MT['china'],loc=PL); S['wall']=[empty('wallL'),empty('wallR')]; wall(S['wall']); S['dust']=obj('dust',mesh('dust',np.zeros((3,3)),[(0,1,2)])); S['flame']=props(); S['rack']=rack(); S['slate'],S['hinge']=slate(); S['slface']=[o for o in S['slate'].children if o.name.startswith('sf')][0]
    S['nood']=obj('nood',mesh('nood',np.zeros((3,3)),[(0,1,2)])); S['nmesh']=None; S['sauce']=obj('sauce',mesh('sauce',np.zeros((3,3)),[(0,1,2)])); S['balls']=[obj(f'mb{i}',libmesh(f'ball{i}','meat')) for i in range(3)]; S['drops']=obj('drops',mesh('drops',np.zeros((3,3)),[(0,1,2)])); S['leaf']=[]
    for i in range(3): u,v=np.meshgrid(np.linspace(-1,1,20),np.linspace(0,1,26),indexing='ij'); wd=.105*np.sin(np.pi*v**.75)**.8; P=np.stack([u*wd,(v-.5)*.27,.035*u**2-.09*(v-.5)**2+.004*np.sin(v*9)*np.abs(u)],-1).reshape(-1,3); S['leaf'].append(obj(f'leaf{i}',mesh(f'leaf{i}',P,grid(20,26),uv=np.stack([u,v],-1).reshape(-1,2)),MT['leaf']))
    # pendant lamp
    p=empty('pend',loc=(-.02,.55,4.02)); v,f=lathe(smoothprof([(.05,.34),(.09,.30),(.16,.20),(.50,-.06),(.53,-.09),(.51,-.09),(.15,.17),(.03,.24)]),80); obj('shade',mesh('shade',v,f),MT['enamel'],p); v,f=tube([(0,0,.3),(0,0,2.),(0,0,6)],.016,8); obj('cord',mesh('cord',v,f),MT['black'],p); v,f=lathe(smoothprof([(0,-.13),(.07,-.11),(.10,-.02),(.05,.10),(0,.12)]),30); obj('plb',mesh('plb',v,f),MT['lampin'],p); S['pend']=p
    W=(1.,.72,.45); S['lights']=dict(pend=area('Lpend',(-.02,.45,3.86),(0,.1,0),.55,34,W),key=area('Lkey',(-3.3,-3.6,4.3),(0,.4,1.4),1.7,235,(1.,.86,.70)),fill=area('Lfill',(4.2,-3.8,2.2),(0,.4,1.2),3.0,46,(.72,.84,1.)),rim=area('Lrim',(2.7,2.05,3.9),(0,.7,1.9),.7,140,(1.,.80,.58)),rim2=area('Lrim2',(-2.6,2.0,3.3),(0,.7,1.8),.6,60,(.62,.78,1.)),wall=area('Lwall',(-.2,.9,4.8),(0,2.35,2.3),.8,42,W),rack=area('Lrack',(-2.6,2.2,5.6),(.3,4.9,1.8),.9,0,(1.,.83,.62)),rackb=area('Lrackb',(5.2,3.0,3.2),(1.,4.9,1.6),1.2,0,(.55,.72,1.)))
    c=bpy.data.lights.new('Lcan','POINT'); c.energy=2.6; c.color=(1.,.46,.13); c.shadow_soft_size=.05; S['can']=obj('Lcan',c,loc=(-1.81,.42,1.42)); S['steam']=[obj(f'steam{i}',bpy.data.hair_curves.new(f'steam{i}')) for i in range(2)]
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.45,.62,1); w.node_tree.nodes['Background'].inputs[1].default_value=.035
    cd=bpy.data.cameras.new('cam'); S['cam']=obj('cam',cd); sc.camera=S['cam']; cd.sensor_width=36; cd.dof.use_dof=True; cd.dof.aperture_blades=8; cd.clip_start=.05
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.32; c=sc.cycles; sc.render.engine='CYCLES'; c.max_bounces=7; c.diffuse_bounces=3; c.glossy_bounces=3; c.transmission_bounces=6; c.transparent_max_bounces=6; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4.; c.blur_glossy=.5; c.use_light_tree=True; return S
def replace(o,m,mt):
    old=o.data; m.materials.append(MT[mt]) if not len(m.materials) else 0; o.data=m
    if old and old.users==0: (bpy.data.hair_curves if isinstance(old,bpy.types.Curves) else bpy.data.meshes).remove(old)
def basis(d,b): x=np.array(d,float); x/=np.linalg.norm(x); z=np.array(b,float); z-=x*(z@x); z/=np.linalg.norm(z); return np.stack([x,np.cross(z,x),z],1)
def apply(S,s):
    "s: one pose, see anim.py"
    rad=math.radians; B=S['body']; ln,ro,tw=s.get('body',(0,0,0)); B.location=(0,anim.BY,s.get('bz',0)); B.rotation_euler=(rad(-0+ln),rad(ro),rad(tw)); n=S['neck']; y,p,r=s.get('head',(0,0,0)); n.rotation_euler=Euler((rad(p),rad(r),rad(y)),'XYZ'); n.location=(0,-.03-s.get('hf',0),1.26+s.get('hz',0)); S['head'].set(s.get('mouth','rest'),s.get('boil',0),s.get('eyes',(0,0)),s.get('lid',(34,34)),s.get('brow',(0,0,0,0)),s.get('cross',0))
    for k in BOIL: k.inputs['Location'].default_value=(.37+.31*s.get('boil',0),.21+.17*s.get('boil',0),.53)
    bpy.context.view_layer.update(); Mb=np.array(B.matrix_world)
    for i,sd in enumerate((-1,1)):
        h=s['hands'][i]; pose,pos,d,b=h[:4]; pole=h[4] if len(h)>4 else None; Rm=basis(d,b); pos=np.array(pos,float); M=np.eye(4); M[:3,:3]=Rm@np.diag([1,1 if i==0 else -1,1]); M[:3,3]=pos; S['hand'][i].data=libmesh(f'hand_{pose}_{s.get("boil",0)%2}','handc'); S['hand'][i].matrix_world=Matrix(M); Sh=(Mb@np.array([sd*.44,-.02,.90,1]))[:3]; P,f,uv,C=sleeve(armpath(Sh,pos-Rm[:,0]*.02,sd,pole),i); m=mesh('arm',P,f,uv=uv,attrs={'col':C}); replace(S['arm'][i],m,'knit'); old=S['afz'][i].data; S['afz'][i].data=fuzzy('afz',P,normals(P.astype(float),f)*-1,C,7000,.036,seed=i+3); bpy.data.hair_curves.remove(old)
        if i==0: Mh=M
    fk=s.get('fork'); S['fork'].hide_render=fk is None
    if fk is not None:
        if isinstance(fk,(str,tuple)): tw_=0 if isinstance(fk,str) else fk[1]; L=np.eye(4); L[:3,3]=(.315,0,-.085); a=rad(tw_); L[:3,:3]=[[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]; S['fork'].matrix_world=Matrix(Mh@L)
        else: S['fork'].matrix_world=Matrix(np.array(fk))
    S['cloth'].hide_render=False
    for o in S['slate'].children_recursive: o.hide_render='slate' not in s
    if 'slate' in s: L,rt,ang,tk,sz=s['slate']; S['slate'].scale=(sz,)*3; S['slate'].location=L; S['slate'].rotation_euler=[rad(q) for q in rt]; S['hinge'].rotation_euler=(0,rad(-ang),0); S['slface'].data.materials[0]=MT['slate_'+tk]
    for w,(Rw,ow) in zip(S['wall'],anim.flats(s)): M=np.eye(4); M[:3,:3]=Rw; M[:3,3]=ow; w.matrix_world=Matrix(M); [setattr(o,'hide_render',bool(ow[2]<-15)) for o in w.children_recursive]
    for k,o in enumerate(CURT): o.rotation_euler=(rad(-abs(s.get('flut',0))*.9),rad(s.get('flut',0)*.35),0)
    S['bib'].data.materials[0].node_tree.nodes['stain'].image=img(f'stain{s.get("stain",0)}.png')
    fl=s.get('i',0)*7%4; S['flame'].data=libmesh(f'flame{fl}','flame2'); q=np.random.default_rng(s.get('i',0)); S['flame'].rotation_euler=(q.uniform(-.1,.1),q.uniform(-.12,.12)+s.get('draft',0),q.uniform(0,6)); S['can'].data.energy=2.6*q.uniform(.85,1.12); li=S['lights']; fk_=1+.012*q.standard_normal(); rk=s.get('rack',0); li['key'].data.energy=235*fk_*s.get('key',1); li['rack'].data.energy=165*rk; li['rackb'].data.energy=50*rk; li['wall'].data.energy=42*(1-min(rk*1.2,1)); S['pend'].rotation_euler=(rad(s.get('pend',0)*.4),rad(s.get('pend',0)),0)
    rh=not rk   # hide the rack first, then swap faces: teeth are decided last, by this pose alone
    for o in S['rack'][0].e.parent.children_recursive: o.hide_render=rh
    kws=dict(s['rackset'])
    for h,H in enumerate(S['rack']): H.hide=rh or h==9; H.set(**kws[h])
    for o in S['rack'][9].e.children_recursive: o.hide_render=True
    S['rack'][10].e.rotation_euler.x=rad(-s.get('yank',0))
    # food
    N_=s.get('nood')
    if N_ is not None:
        L=[];C=[]
        for (P,c) in N_:
            if len(P)<2: continue
            d0,d1=P[0]-P[1],P[-1]-P[-2]; d0=d0/(np.linalg.norm(d0)+1e-9); d1=d1/(np.linalg.norm(d1)+1e-9); P=np.r_[P[:1]+d0*.010,P[:1]+d0*.008,P,P[-1:]+d1*.008,P[-1:]+d1*.010]; r_=np.full(len(P),.0208); r_[[0,-1]]=.0004; r_[[1,-2]]=.014; v,f=tube(P,r_,10); L.append((v,f)); q=np.zeros((len(P),3)); q[:,0]=c[0] if np.isscalar(c[0]) else np.r_[c[0][:1],c[0][:1],c[0],c[0][-1:],c[0][-1:]]; q[:,1]=c[1]; C.append(np.tile(q,(10,1)))
        S['nood'].hide_render=not L
        if L: v,f=join(L); replace(S['nood'],mesh('nood',v,f,attrs={'col':np.concatenate(C)}),'pasta')
    else: S['nood'].hide_render=True
    sa=s.get('sauce'); S['sauce'].hide_render=sa is None
    if sa is not None: v,f=sa; replace(S['sauce'],mesh('sauce',v,f),'sauce')
    dr=s.get('drops',[]); S['drops'].hide_render=not len(dr)
    if len(dr):
        t,ff=lathe(np.c_[np.sin(np.linspace(0,np.pi,8)),-np.cos(np.linspace(0,np.pi,8))],10); replace(S['drops'],mesh('drops',*join([(t*np.array([r_*.9,r_*.9,r_*1.15])+np.array([x_,y_,z_]),ff) for x_,y_,z_,r_ in dr])),'sauce')
    for i,o in enumerate(S['balls']):
        b=s.get('balls'); o.hide_render=b is None or i>=len(b) or b[i] is None
        if not o.hide_render: o.location=b[i][:3]; o.rotation_euler=b[i][3:6] if len(b[i])>3 else (i,i*2,i*3)
    for i,o in enumerate(S['leaf']):
        b=s.get('leaves'); o.hide_render=b is None or i>=len(b) or b[i] is None
        if not o.hide_render: o.location=b[i][:3]; o.rotation_euler=b[i][3:6]
    du=s.get('dust',[]); S['dust'].hide_render=not len(du)
    if len(du):
        P0=[]
        for k in range(4): v,f=lathe(np.c_[np.sin(np.linspace(0,np.pi,14)),-np.cos(np.linspace(0,np.pi,14))],20); P0.append((v*(1+.14*noise3(v,1.1,k)+.12*noise3(v,.45,k+9)+.06*noise3(v,.2,k+5))[:,None],f))
        replace(S['dust'],mesh('dust',*join([(P0[n%4][0]@anim.rot('z',n*77)@anim.rot('x',n*41)*r_+np.array([x_,y_,z_]),P0[n%4][1]) for n,(x_,y_,z_,r_) in enumerate(du)])),'puff')
    st=s.get('steam',0)
    for i,o in enumerate(S['steam']):
        o.hide_render=not st
        if st:
            q=np.random.default_rng(40+i); nh=int(420*st); ph=s.get('i',0)*.32+i*2; t0=q.uniform(0,.75,nh); ln=q.uniform(.15,.35,nh); T=t0[:,None]+ln[:,None]*np.linspace(0,1,7)[None]; r=(.015+.085*np.sin(np.pi*np.clip(T,0,1)))*q.uniform(.1,1,nh)[:,None]; an=q.uniform(0,6.28,nh)[:,None]+T*q.choice([-5,7],nh)[:,None]; X=(-.18+.36*i)+.11*np.sin(T*5.2-ph)*T+r*np.cos(an); Y=.02+r*np.sin(an)+.05*np.cos(T*4-ph); Z=.62+T*1.05; hc=bpy.data.hair_curves.new('steam'); hc.add_curves([7]*nh); hc.points.foreach_set('position',np.stack([X,Y,Z],-1).astype(F).ravel()); hc.points.foreach_set('radius',np.tile([.0006,.0013,.0016,.0016,.0016,.0013,.0005],nh).astype(F)); old=o.data; hc.materials.append(MT['cotton']); o.data=hc; bpy.data.hair_curves.remove(old)
    c=S['cam']; L,t,lens,foc,fs=s['cam']; c.location=L; c.rotation_euler=(Vector(t)-Vector(L)).to_track_quat('-Z','Y').to_euler(); c.data.lens=lens; c.data.dof.focus_distance=(Vector(foc)-Vector(L)).length if not np.isscalar(foc) else foc; c.data.dof.aperture_fstop=fs/10
