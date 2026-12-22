import bpy, math, random
import numpy as np
from mathutils import Vector
FPS=30; DUR=68.0
C=bpy.context
def lerp(a,b,t): return a+(b-a)*t
def sm(a,b,x):
    t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
BIG=999.0
class MB:
    """mesh builder: every vertex carries uv in metres plus appear/vanish times"""
    def __init__(s): s.v=[];s.f=[];s.mi=[];s.sm=[];s.uv=[];s.ta=[];s.tb=[];s.mats=[];s.taf=lambda p:-BIG;s.tbf=lambda p:BIG
    def m(s,name):
        if name not in s.mats: s.mats.append(name)
        return s.mats.index(name)
    def q(s,pts,uvs,mat,smooth=False):
        i=len(s.v); s.v+=[tuple(p) for p in pts]; s.uv+=[tuple(u) for u in uvs]
        for p in pts: s.ta.append(s.taf(p)); s.tb.append(s.tbf(p))
        s.f.append(tuple(range(i,i+len(pts)))); s.mi.append(s.m(mat)); s.sm.append(smooth)
    def box(s,c,d,mat,rz=0,top=None,taper=1.0):
        x,y,z=d[0]/2,d[1]/2,d[2]; cr,sr=math.cos(rz),math.sin(rz)
        def P(a,b,h):
            k=taper if h else 1; a*=x*k;b*=y*k
            return (c[0]+a*cr-b*sr,c[1]+a*sr+b*cr,c[2]+h*z)
        for (a,b),L,o in (((1,0),2*y,0),((-1,0),2*y,2*x+3),((0,1),2*x,7),((0,-1),2*x,11)):
            if a: p=[P(a,-1,0),P(a,1,0),P(a,1,1),P(a,-1,1)]
            else: p=[P(-1,b,0),P(1,b,0),P(1,b,1),P(-1,b,1)]
            s.q(p,[(o,c[2]),(o+L,c[2]),(o+L,c[2]+z),(o,c[2]+z)],mat)
        for h in (0,1): s.q([P(-1,-1,h),P(1,-1,h),P(1,1,h),P(-1,1,h)],[(0,0),(2*x,0),(2*x,2*y),(0,2*y)],(top or mat) if h else mat)
    def gable(s,c,d,mat,rz=0,ov=.4,end=None):
        x,y,z=d[0]/2+ov,d[1]/2+ov,d[2]; cr,sr=math.cos(rz),math.sin(rz)
        P=lambda a,b,h:(c[0]+a*cr-b*sr,c[1]+a*sr+b*cr,c[2]+h)
        L=math.hypot(y,z)
        for b in (-1,1): s.q([P(-x,b*y,0),P(x,b*y,0),P(x,0,z),P(-x,0,z)],[(0,0),(2*x,0),(2*x,L),(0,L)],mat)
        for a in (-1,1): s.q([P(a*(x-ov),-y+ov,0),P(a*(x-ov),y-ov,0),P(a*(x-ov),0,z)],[(0,0),(2*y,0),(y,z)],end or mat)
    def hip(s,c,d,mat,rz=0,ov=.5,ridge=.4):
        x,y,z=d[0]/2+ov,d[1]/2+ov,d[2]; cr,sr=math.cos(rz),math.sin(rz); r=x*ridge
        P=lambda a,b,h:(c[0]+a*cr-b*sr,c[1]+a*sr+b*cr,c[2]+h)
        for b in (-1,1): s.q([P(-x,b*y,0),P(x,b*y,0),P(r,0,z),P(-r,0,z)],[(0,0),(2*x,0),(x+r,y),(x-r,y)],mat)
        for a in (-1,1): s.q([P(a*x,-y,0),P(a*x,y,0),P(a*r,0,z)],[(0,0),(2*y,0),(y,x)],mat)
    def rev(s,c,prof,mat,n=48,a0=0,a1=2*math.pi,smooth=True,ang=0,sy=1):
        """surface of revolution, prof=[(r,z),..]; shared verts for smooth shading"""
        i0=len(s.v); mt=s.m(mat); acc=0; Rm=max(p[0] for p in prof)
        for j,(r,z) in enumerate(prof):
            if j: acc+=math.hypot(r-prof[j-1][0],z-prof[j-1][1])
            for k in range(n+1):
                a=a0+(a1-a0)*k/n+ang; p=(c[0]+r*math.cos(a),c[1]+sy*r*math.sin(a),c[2]+z)
                s.v.append(p);s.uv.append((a*Rm,acc));s.ta.append(s.taf(p));s.tb.append(s.tbf(p))
        for j in range(len(prof)-1):
            for k in range(n):
                a=i0+j*(n+1)+k; s.f.append((a,a+1,a+n+2,a+n+1)); s.mi.append(mt); s.sm.append(smooth)
    def panel(s,mp,u0,u1,z0,z1,d0,d1,ops=(),mats=('wall','inner','stone'),du=4,dz=3,glass='glass',caps=True,uo=0,smooth=False):
        """wall from u0..u1, z0..z1, depth d0 (inner) d1 (outer) with arched openings (uc,sill,w,hs,arch)"""
        bp=set(np.linspace(u0,u1,max(1,math.ceil((u1-u0)/du))+1).round(4))
        for uc,zb,w,hs,ar in ops:
            na=1 if not ar else 40 if w>12 else 14 if w>4 else 8
            for k in range(na+1): bp.add(round(uc-w/2*math.cos(math.pi*k/na),4))
        bp=sorted(b for b in bp if u0-1e-3<=b<=u1+1e-3)
        def top(o,u): uc,zb,w,hs,ar=o; return zb+hs+(math.sqrt(max(0,w*w/4-(u-uc)**2)) if ar else 0)
        Q=lambda pts,mat:s.q([mp(*p) for p in pts],[(p[0]+uo+(p[2]-d0 if abs(pts[0][0]-pts[1][0])+abs(pts[0][0]-pts[2][0])<1e-6 else 0),p[1]) for p in pts],mat,smooth)
        for a,b in zip(bp,bp[1:]):
            if b-a<1e-3: continue
            mid=(a+b)/2; col=sorted([o for o in ops if abs(mid-o[0])<o[2]/2],key=lambda o:o[1])
            cur=(z0,z0); segs=[]
            for o in col:
                segs.append((cur,(o[1],o[1]),True)); cur=(top(o,a),top(o,b))
                if o[1]>z0+.01: Q([(a,o[1],d0),(b,o[1],d0),(b,o[1],d1),(a,o[1],d1)],mats[2])
                Q([(a,cur[0],d0),(b,cur[1],d0),(b,cur[1],d1),(a,cur[0],d1)],mats[2])
                if glass: dm=d0+(d1-d0)*.3; s.q([mp(a,o[1],dm),mp(b,o[1],dm),mp(b,cur[1],dm),mp(a,cur[0],dm)],[(a-o[0],0),(b-o[0],0),(b-o[0],cur[1]-o[1]),(a-o[0],cur[0]-o[1])],glass)
            segs.append((cur,(z1,z1),False))
            for lo,hi,_ in segs:
                H=max(hi[0]-lo[0],hi[1]-lo[1])
                if H<1e-3: continue
                n=max(1,math.ceil(H/dz))
                for k in range(n):
                    la,lb=lerp(lo[0],hi[0],k/n),lerp(lo[1],hi[1],k/n); ha,hb=lerp(lo[0],hi[0],(k+1)/n),lerp(lo[1],hi[1],(k+1)/n)
                    Q([(a,la,d1),(b,lb,d1),(b,hb,d1),(a,ha,d1)],mats[0]); Q([(a,la,d0),(b,lb,d0),(b,hb,d0),(a,ha,d0)],mats[1])
                    if caps: Q([(a,ha,d0),(b,hb,d0),(b,hb,d1),(a,ha,d1)],mats[2])
        for o in ops:
            uc,zb,w,hs,ar=o
            for e in (uc-w/2,uc+w/2): Q([(e,zb,d0),(e,zb,d1),(e,zb+hs,d1),(e,zb+hs,d0)],mats[2])
        for e in (() if smooth else (u0,u1)): Q([(e,z0,d0),(e,z0,d1),(e,z1,d1),(e,z1,d0)],mats[2])
    def obj(s,name,col=None):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f)
        for m in s.mats: me.materials.append(MATS[m])
        me.polygons.foreach_set('material_index',s.mi); me.polygons.foreach_set('use_smooth',s.sm)
        at(me,'uvm','FLOAT_VECTOR',[(u[0],u[1],0) for u in s.uv]); at(me,'ta','FLOAT',s.ta); at(me,'tb','FLOAT',s.tb)
        me.update(); o=bpy.data.objects.new(name,me); (col or C.scene.collection).objects.link(o); return o
MATS={}
def at(me,n,t,data):
    a=me.attributes.new(n,t,'POINT'); a.data.foreach_set('vector' if 'VEC' in t else 'value',np.asarray(data,dtype=np.float32 if t!='INT' else np.int32).ravel())
def straight(p0,p1):
    """map for a straight wall; depth d goes to the right of p0->p1"""
    d=Vector((p1[0]-p0[0],p1[1]-p0[1])); L=d.length; d/=L; n=(d.y,-d.x)
    return (lambda u,z,k:(p0[0]+d.x*u+n[0]*k,p0[1]+d.y*u+n[1]*k,z)),L

# ---------- shader helpers ----------
class NT:
    def __init__(s,nt): s.nt=nt; s.n=nt.nodes; s.l=nt.links
    def add(s,t,ins={},**kw):
        n=s.n.new(t)
        for k,v in kw.items(): setattr(n,k,v)
        for k,v in ins.items(): s.put(n.inputs[k],v)
        return n
    def put(s,sock,v):
        if isinstance(v,bpy.types.Node): v=v.outputs[0]
        if isinstance(v,bpy.types.NodeSocket): s.l.new(v,sock)
        else:
            if hasattr(sock.default_value,'__len__') and len(sock.default_value)==4 and len(v)==3: v=(*v,1)
            sock.default_value=v
    def M(s,op,a,b=0,c=None,clamp=False):
        n=s.add('ShaderNodeMath',operation=op,use_clamp=clamp); s.put(n.inputs[0],a); s.put(n.inputs[1],b)
        if c is not None: s.put(n.inputs[2],c)
        return n.outputs[0]
    def mix(s,f,a,b,bt='MIX'):
        n=s.add('ShaderNodeMix',data_type='RGBA',blend_type=bt); s.put(n.inputs[0],f); s.put(n.inputs[6],a); s.put(n.inputs[7],b); return n.outputs[2]
    def attr(s,name,typ='GEOMETRY'): return s.add('ShaderNodeAttribute',attribute_name=name,attribute_type=typ)
    def scn(s,name): return s.attr(name,'VIEW_LAYER').outputs['Fac']
    def ss(s,x,a,b):
        n=s.add('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); s.put(n.inputs[0],x); s.put(n.inputs[1],a); s.put(n.inputs[2],b); return n.outputs[0]
    def noise(s,vec,sc,det=4,ro=.55,**k):
        n=s.add('ShaderNodeTexNoise',{'Scale':sc,'Detail':det,'Roughness':ro},**k)
        if vec is not None: s.put(n.inputs['Vector'],vec)
        return n.outputs[0]
    def vmul(s,v,k): return s.add('ShaderNodeVectorMath',{0:v,1:k},operation='MULTIPLY').outputs[0]
    def ramp(s,f,stops):
        n=s.add('ShaderNodeValToRGB',{0:f}); e=n.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for x,(p,c) in zip(e,stops): x.position=p; x.color=(*c,1) if len(c)==3 else c
        return n
def chrono_group(nm='Chrono',jt=.45):
    g=bpy.data.node_groups.new(nm,'ShaderNodeTree'); g.interface.new_socket('Alive',in_out='OUTPUT',socket_type='NodeSocketFloat')
    t=NT(g); T=t.scn('T'); uv=t.attr('uvm').outputs['Vector']
    sn=t.add('ShaderNodeVectorMath',{0:uv,1:(.9,.35,1)},operation='SNAP'); w=t.add('ShaderNodeTexWhiteNoise',{0:sn.outputs[0]},noise_dimensions='3D')
    ta_=t.attr('ta').outputs['Fac']; j=t.M('MULTIPLY',w,t.M('SUBTRACT',jt,t.M('MULTIPLY',t.M('GREATER_THAN',ta_,43.5),jt-.06))); a=t.M('GREATER_THAN',T,t.M('ADD',t.attr('ta').outputs['Fac'],j)); b=t.M('LESS_THAN',T,t.M('ADD',t.attr('tb').outputs['Fac'],j))
    t.put(t.add('NodeGroupOutput').inputs[0],t.M('MULTIPLY',a,b)); return g
def haze_group():
    g=bpy.data.node_groups.new('Haze','ShaderNodeTree'); g.interface.new_socket('S',in_out='INPUT',socket_type='NodeSocketShader'); g.interface.new_socket('S',in_out='OUTPUT',socket_type='NodeSocketShader')
    t=NT(g); i=t.add('NodeGroupInput'); d=t.add('ShaderNodeCameraData').outputs['View Distance']
    z=t.add('ShaderNodeSeparateXYZ',{0:t.add('ShaderNodeNewGeometry')}).outputs[2]
    hf=t.add('ShaderNodeMapRange',{0:z,1:-40,2:90,3:1.0,4:.55}).outputs[0]
    f=t.M('SUBTRACT',1,t.M('EXPONENT',t.M('MULTIPLY',t.M('MULTIPLY',d,t.scn('haze')),t.M('MULTIPLY',hf,-1))))
    f=t.M('MULTIPLY',f,t.add('ShaderNodeLightPath').outputs['Is Camera Ray'])
    e=t.add('ShaderNodeEmission',{0:t.attr('haze_col','VIEW_LAYER').outputs['Color'],1:t.scn('haze_e')})
    t.put(t.add('NodeGroupOutput').inputs[0],t.add('ShaderNodeMixShader',{0:f,1:i,2:e})); return g
def mat(name,fn,chrono=True,haze=True):
    m=bpy.data.materials.new(name); m.use_nodes=True; m.node_tree.nodes.clear(); t=NT(m.node_tree)
    s=fn(t); s=s.outputs[0] if isinstance(s,bpy.types.Node) else s
    if haze: s=t.add('ShaderNodeGroup',{},node_tree=bpy.data.node_groups['Haze']); t.put(s.inputs[0],fn.last if hasattr(fn,'last') else t.last); s=s.outputs[0]
    if chrono:
        g=t.add('ShaderNodeGroup',node_tree=bpy.data.node_groups['ChronoS' if name in('lead','leadd','leadp','mosaic','wood') else 'Chrono']); s=t.add('ShaderNodeMixShader',{0:g,1:t.add('ShaderNodeBsdfTransparent'),2:s}).outputs[0]
    t.put(t.add('ShaderNodeOutputMaterial').inputs[0],s); MATS[name]=m; return m
def bsdf(t,col,rough=.8,metal=0,h=None,bs=.5,bd=.05,em=None,ems=1,spec=.4,normal=None):
    d={'Base Color':col,'Roughness':rough,'Metallic':metal,'Specular IOR Level':spec}
    if em is not None: d['Emission Color']=em; d['Emission Strength']=ems
    if h is not None: d['Normal']=t.add('ShaderNodeBump',{'Strength':bs,'Distance':bd,'Height':h})
    if normal is not None: d['Normal']=normal
    t.last=t.add('ShaderNodeBsdfPrincipled',d); return t.last
def build_materials():
    chrono_group(); chrono_group('ChronoS',.07); haze_group()
    uv=lambda t:t.attr('uvm').outputs['Vector']; pos=lambda t:t.add('ShaderNodeNewGeometry').outputs[0]
    def brick(t,v,w,h,mort=.012,c1=(.36,.17,.10),c2=(.27,.12,.075),cm=(.48,.42,.34),off=.5):
        b=t.add('ShaderNodeTexBrick',{'Vector':v,'Color1':c1,'Color2':c2,'Mortar':cm,'Scale':1.0,'Mortar Size':mort,'Brick Width':w,'Row Height':h,'Bias':0.0},offset=off); return b
    def streaks(t,v): return t.noise(t.vmul(v,(.9,.09,1)),1.0,5,.6)
    def wall(t):
        v=uv(t); T=t.scn('T'); p=pos(t)
        b=brick(t,v,.75,.14,.02); big=t.noise(p,.12,6,.62); fine=t.noise(p,2.2,6,.65); st=streaks(t,v)
        band=brick(t,v,1.6,.5,.012,(.50,.44,.35),(.42,.36,.28))
        y=t.add('ShaderNodeSeparateXYZ',{0:v}).outputs[1]
        course=t.M('GREATER_THAN',t.M('FRACT',t.M('DIVIDE',y,2.3)),.72); raw=t.mix(course,b.outputs[0],band.outputs[0])
        stripe=t.M('GREATER_THAN',t.M('FRACT',t.M('DIVIDE',y,1.5)),.5)
        pale=(.47,.40,.315); lime=(.44,.39,.32); red=(.50,.215,.135); rose=(.56,.29,.20); yel=(.62,.47,.27)
        c=t.mix(t.ss(T,46,49),pale,lime); c=t.mix(t.ss(T,55,56),c,t.mix(stripe,yel,red)); c=t.mix(t.ss(T,58,60),c,t.mix(t.ss(big,.35,.65),red,rose))
        cover=t.ss(t.M('ADD',t.M('MULTIPLY',big,.7),t.M('MULTIPLY',fine,.3)),.36,.46); age=t.ss(T,20,22.5)
        c=t.mix(t.M('MULTIPLY',cover,age),raw,c)
        c=t.mix(t.M('MULTIPLY',t.ss(st,.5,.78),.55),c,(.16,.13,.10)); c=t.mix(t.M('MULTIPLY',fine,.35),c,(.7,.62,.5),'SOFT_LIGHT')
        return bsdf(t,c,.88,h=t.M('ADD',t.M('MULTIPLY',t.M('SUBTRACT',1,b.outputs[1]),t.M('SUBTRACT',1,t.M('MULTIPLY',cover,t.M('MULTIPLY',age,.75)))),t.M('MULTIPLY',fine,.8)),bs=.7,bd=.05)
    mat('wall',wall)
    def stone(c1,c2,w,h,dark=.5):
        def f(t):
            v=uv(t); p=pos(t); b=brick(t,v,w,h,.014,c1,c2,tuple(x*.55 for x in c2)); fi=t.noise(p,3,6,.65); st=streaks(t,v)
            c=t.mix(t.M('MULTIPLY',t.ss(st,.5,.8),dark),b.outputs[0],(.13,.12,.10)); c=t.mix(.5,c,t.ramp(fi,[(0,(.3,.3,.3)),(1,(.75,.75,.75))]),'SOFT_LIGHT')
            return bsdf(t,c,.8,h=t.M('ADD',t.M('SUBTRACT',1,b.outputs[1]),t.M('MULTIPLY',fi,.7)),bs=.7,bd=.04)
        return f
    mat('stone',stone((.54,.48,.39),(.42,.37,.30),1.3,.55)); mat('minstone',stone((.60,.55,.46),(.50,.45,.37),.9,.42,.4))
    mat('minbrick',stone((.44,.20,.12),(.35,.15,.09),.4,.12,.35)); mat('paving',stone((.40,.37,.32),(.31,.28,.24),1.4,.9,.3))
    def lead(t):
        v=uv(t); p=pos(t); x=t.add('ShaderNodeSeparateXYZ',{0:v}).outputs[0]; seam=t.ss(t.M('ABSOLUTE',t.M('SUBTRACT',t.M('FRACT',t.M('DIVIDE',x,.95)),.5)),.40,.47)
        n=t.noise(p,.5,6,.65); st=streaks(t,v); c=t.ramp(n,[(.25,(.15,.15,.145)),(.55,(.27,.268,.255)),(.8,(.41,.40,.375))])
        c=t.mix(t.M('MULTIPLY',t.ss(st,.45,.75),.5),c,(.46,.46,.42)); c=t.mix(t.M('MULTIPLY',seam,.45),c,(.09,.10,.11))
        return bsdf(t,c,.52,.25,h=t.M('ADD',seam,t.M('MULTIPLY',n,.5)),bs=.6,bd=.06)
    mat('lead',lead)
    def tile(t):
        v=uv(t); s=t.add('ShaderNodeSeparateXYZ',{0:v}); w=t.M('SINE',t.M('MULTIPLY',s.outputs[0],22)); n=t.noise(pos(t),.35,5,.7); r=t.add('ShaderNodeObjectInfo').outputs['Random']
        c=t.ramp(t.M('ADD',t.M('MULTIPLY',n,.6),t.M('MULTIPLY',r,.4)),[(.2,(.13,.055,.032)),(.5,(.26,.105,.055)),(.8,(.36,.19,.11))])
        return bsdf(t,t.mix(t.M('MULTIPLY',t.ss(w,-1,0),.6),(.10,.05,.035),c),.85,h=w,bs=.4,bd=.06)
    mat('tile',tile)
    def house(cols,ww,fh,lit):
        def f(t):
            v=uv(t); s=t.add('ShaderNodeSeparateXYZ',{0:v}); r=t.add('ShaderNodeObjectInfo').outputs['Random']
            fx=t.M('FRACT',t.M('DIVIDE',s.outputs[0],ww)); fy=t.M('FRACT',t.M('DIVIDE',s.outputs[1],fh))
            win=t.M('MULTIPLY',t.M('MULTIPLY',t.M('GREATER_THAN',fx,.32),t.M('LESS_THAN',fx,.68)),t.M('MULTIPLY',t.M('GREATER_THAN',fy,.32),t.M('LESS_THAN',fy,.78)))
            cell=t.add('ShaderNodeCombineXYZ',{0:t.M('FLOOR',t.M('DIVIDE',s.outputs[0],ww)),1:t.M('FLOOR',t.M('DIVIDE',s.outputs[1],fh)),2:t.M('MULTIPLY',r,99)})
            wn=t.add('ShaderNodeTexWhiteNoise',{0:cell},noise_dimensions='3D'); on=t.M('MULTIPLY',t.M('GREATER_THAN',wn.outputs[0],1-lit),t.M('MULTIPLY',win,t.scn('lights')))
            rp=t.ramp(r,[(i/(len(cols)-1),c) for i,c in enumerate(cols)]); n=t.noise(pos(t),.8,5,.7); c=t.mix(t.M('MULTIPLY',t.ss(n,.45,.75),.5),rp,(.17,.14,.11)); c=t.mix(win,c,(.035,.035,.04))
            return bsdf(t,c,t.M('SUBTRACT',.85,t.M('MULTIPLY',win,.6)),em=t.mix(wn.outputs[0],(1,.42,.12),(1,.70,.38)),ems=t.M('MULTIPLY',on,t.M('MULTIPLY',t.M('SUBTRACT',1.9,t.M('MULTIPLY',1.45,t.ss(t.add('ShaderNodeCameraData').outputs['View Distance'],500,2200))),t.M('ADD',.25,wn.outputs[0]))))
        return f
    mat('hbyz',house([(.31,.23,.155),(.38,.31,.225),(.24,.145,.095),(.42,.36,.28)],2.6,3.1,.25),chrono=False)
    mat('hott',house([(.15,.085,.05),(.29,.195,.115),(.36,.29,.20),(.23,.10,.06),(.38,.33,.26)],1.9,3.0,.25),chrono=False)
    mat('hmod',house([(.43,.37,.30),(.44,.28,.18),(.35,.32,.29),(.46,.41,.33),(.35,.22,.17)],2.4,3.1,.15),chrono=False)
    mat('wood',lambda t:bsdf(t,t.ramp(t.noise(t.vmul(uv(t),(1.5,9,1)),1.5,4),[(.2,(.13,.075,.04)),(.8,(.36,.23,.13))]),.8))
    mat('char',lambda t:bsdf(t,(.02,.015,.012),.9,em=(1,.17,.02),ems=t.M('MULTIPLY',t.ss(t.noise(pos(t),1.4,5,.7),.53,.68),t.M('MULTIPLY',t.scn('fire'),9))))
    mat('gold',lambda t:bsdf(t,(.85,.55,.18),.25,1))
    def mosaic(t,plain=False):
        v=uv(t); vo=t.add('ShaderNodeTexVoronoi',{'Vector':v,'Scale':11.0}); y=t.add('ShaderNodeSeparateXYZ',{0:v}); n=t.noise(pos(t),.35,4)
        c=t.mix(t.M('MULTIPLY',vo.outputs[1],.6),(.88,.62,.26),(1.0,.80,.44)); bandv=t.M('FRACT',t.M('DIVIDE',y.outputs[1],6.2)); bnd=0.0 if plain else t.M('LESS_THAN',bandv,.10)
        chk=t.add('ShaderNodeTexChecker',{'Vector':v,'Scale':2.2,'Color1':(.03,.07,.17,1),'Color2':(.62,.55,.40,1)})
        c=t.mix(bnd,c,chk.outputs[0]); c=t.mix(t.M('MULTIPLY',t.ss(n,.40,.80),.45),c,(.30,.17,.07))
        nn=t.add('ShaderNodeVectorMath',{0:t.add('ShaderNodeNewGeometry').outputs['Normal'],1:t.vmul(t.add('ShaderNodeVectorMath',{0:vo.outputs[1],1:(.5,.5,.5)},operation='SUBTRACT').outputs[0],(.55,.55,.55))},operation='ADD')
        nn=t.add('ShaderNodeVectorMath',{0:nn.outputs[0]},operation='NORMALIZE')
        return bsdf(t,c,.30,t.M('SUBTRACT',.85,t.M('MULTIPLY',bnd,.8)),normal=nn.outputs[0])
    mat('mosaic',mosaic); mat('mosaicp',lambda t:mosaic(t,True))
    def marble(scale,cs,panel=None,rough=.25):
        def f(t):
            v=uv(t) if panel else pos(t); p=v
            if panel:
                s=t.add('ShaderNodeSeparateXYZ',{0:v}); px=t.M('PINGPONG',s.outputs[0],panel); p=t.add('ShaderNodeCombineXYZ',{0:px,1:s.outputs[1],2:t.M('FLOOR',t.M('DIVIDE',s.outputs[0],panel*2))})
            n=t.noise(p,scale,8,.6,noise_dimensions='3D'); vein=t.ss(t.M('ABSOLUTE',t.M('SUBTRACT',n,.5)),0,.10); c=t.mix(vein,cs[0],t.mix(t.noise(p,scale*.4,4),cs[1],cs[2]))
            if panel:
                e=t.M('MINIMUM',t.ss(t.M('PINGPONG',s.outputs[0],panel),.0,.07),t.ss(t.M('PINGPONG',s.outputs[1],2.6),0,.07)); c=t.mix(e,(.12,.09,.06),c)
            return bsdf(t,c,rough)
        return f
    mat('inner',marble(1.1,[(.20,.15,.12),(.46,.40,.34),(.56,.44,.36)],1.4)); mat('column',marble(1.6,[(.05,.10,.075),(.10,.18,.13),(.17,.25,.19)]))
    mat('floor',marble(.35,[(.30,.30,.30),(.52,.51,.49),(.62,.60,.56)],None,.16)); mat('white',marble(2.,[(.42,.38,.32),(.60,.56,.49),(.68,.64,.57)],None,.45))
    def glass(t):
        s=t.add('ShaderNodeSeparateXYZ',{0:uv(t)}); a=t.M('LESS_THAN',t.M('ABSOLUTE',t.M('SUBTRACT',t.M('FRACT',t.M('ADD',t.M('DIVIDE',s.outputs[0],.55),.5)),.5)),.09); b=t.M('LESS_THAN',t.M('ABSOLUTE',t.M('SUBTRACT',t.M('FRACT',t.M('DIVIDE',s.outputs[1],.7)),.5)),.08)
        g=t.add('ShaderNodeMixShader',{0:.22,1:t.add('ShaderNodeBsdfTransparent',{0:(.86,.84,.76)}),2:t.add('ShaderNodeBsdfGlossy',{0:(.6,.65,.7),1:.12})})
        w=t.add('ShaderNodeEmission',{0:(1,.55,.2),1:t.M('ADD',t.M('MULTIPLY',t.scn('lights'),1.6),t.M('MULTIPLY',t.scn('shaft'),14))}); g=t.add('ShaderNodeAddShader',{0:g,1:w})
        t.last=t.add('ShaderNodeMixShader',{0:t.M('MAXIMUM',a,b),1:g,2:t.add('ShaderNodeBsdfDiffuse',{0:(.28,.25,.21)})}); return t.last
    mat('glass',glass)
    def ground(t):
        p=pos(t); n=t.noise(p,.012,8,.6); f=t.noise(p,.35,7,.7); T=t.scn('T'); green=t.mix(f,(.07,.085,.03),(.19,.17,.08)); dirt=t.mix(f,(.115,.085,.055),(.235,.185,.13))
        k=t.ss(n,t.M('SUBTRACT',.62,t.M('MULTIPLY',t.ss(T,44,58),.12)),.66); s=t.add('ShaderNodeSeparateXYZ',{0:p}); X,Y=s.outputs[0],s.outputs[1]; now=t.ss(T,55,57.5)
        inb=lambda v,a,b:t.M('MULTIPLY',t.ss(v,a-14,a+14),t.M('SUBTRACT',1,t.ss(v,b-14,b+14))); park=t.M('MULTIPLY',inb(X,-112,54),inb(Y,-352,-74)); path=t.ss(t.M('ABSOLUTE',t.M('SUBTRACT',t.noise(p,.018,2,.4),.5)),.012,.03)
        north=t.M('MULTIPLY',t.ss(Y,66,95),t.M('MULTIPLY',t.ss(X,-190,-120),t.M('SUBTRACT',1,t.ss(Y,860,960)))); dirt=t.mix(now,dirt,t.mix(f,(.13,.125,.12),(.24,.23,.21))); c=t.mix(k,dirt,green)
        c=t.mix(t.M('MULTIPLY',t.ss(T,46,48),north),c,t.mix(f,(.05,.07,.02),(.12,.13,.05))); c=t.mix(t.M('MULTIPLY',now,park),c,t.mix(path,(.42,.38,.32),t.mix(f,(.045,.085,.02),(.12,.16,.05))))
        return bsdf(t,c,.95,h=f,bs=.6,bd=.3)
    mat('ground',ground,chrono=False)
    def water(t):
        p=pos(t); T=t.scn('T'); h=t.M('ADD',t.noise(p,.035,6,.62,noise_dimensions='3D'),t.M('MULTIPLY',t.noise(p,.25,4,.6),.25))
        return bsdf(t,(.012,.045,.06),.12,h=h,bs=.55,bd=2.2,spec=.6)
    mat('water',water,chrono=False)
    mat('leaf',lambda t:bsdf(t,t.mix(t.M('FRACT',t.M('MULTIPLY',t.add('ShaderNodeObjectInfo').outputs['Random'],7)),(.045,.075,.018),(.12,.14,.035)),.7),chrono=False)
    mat('cloth',lambda t:bsdf(t,t.ramp(t.add('ShaderNodeObjectInfo').outputs['Random'],[(0,(.5,.42,.3)),(.3,(.30,.10,.07)),(.6,(.12,.14,.22)),(.8,(.55,.5,.42)),(1,(.10,.09,.08))]),.9),chrono=False)
    mat('oil',lambda t:t.add('ShaderNodeEmission',{0:(1,.58,.22),1:14.0}),haze=False)
    mat('hull',lambda t:bsdf(t,(.75,.74,.70),.4,em=(1,.75,.4),ems=t.M('MULTIPLY',t.scn('lights'),.8)),chrono=False)
    mat('hmodc',house([(.38,.42,.46),(.50,.50,.50),(.30,.34,.40)],3.2,3.8,.12)); mat('hullc',lambda t:bsdf(t,(.62,.62,.60),.5))
    mat('slit',lambda t:bsdf(t,(.012,.011,.010),.9)); mat('gull',lambda t:bsdf(t,(.8,.8,.8),.6,em=(1,.62,.34),ems=t.M('MULTIPLY',t.scn('lights'),.10)),chrono=False)
    mat('lamp',lambda t:t.add('ShaderNodeEmission',{0:(1,.62,.28),1:t.M('MULTIPLY',t.scn('lights'),34)}),chrono=False,haze=False)
    import interior_mats; interior_mats.build()
    import exterior_mats; exterior_mats.build()
