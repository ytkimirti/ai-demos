from lib import *
S=15.6; R=random.Random(7); pi=math.pi
tz=lambda z:9.0+max(0,z)/41*5.6
def cyl(c,Rf,a0,sgn=1):
    """map: u = metres along arc radius Rref, z, depth outward. Rf(z)->inner radius"""
    ref=Rf(None)
    return lambda u,z,d:(c[0]+(Rf(z)+d)*math.cos(a0+u/ref),c[1]+(Rf(z)+d)*math.sin(a0+u/ref),z)
def cr(r): return lambda z:r
def sph(r,zc): return lambda z:r if z is None else math.sqrt(max(1e-4,r*r-max(0,z-zc)**2))
class Chunks(MB):
    def __init__(s): super().__init__(); s.cen=[];s.tf=[];s.vel=[];s.spin=[];s.th=[];s.off=[];s.tc=[]
    def close(s,n0,cen,tf,vel,spin,th,off=(0,0,0),tc=999.):
        k=len(s.v)-n0; s.cen+=[cen]*k; s.tf+=[tf]*k; s.vel+=[tuple(vel)]*k; s.spin+=[tuple(spin)]*k; s.th+=[th]*k; s.off+=[tuple(off)]*k; s.tc+=[tc]*k
    def chunk(s,P8,mats,tf,vel=(0,0,0),spin=None,floor=1.0,uvo=(0,0)):
        """P8: 4 inner then 4 outer corners; mats (inner,outer,side)"""
        c=[sum(p[k] for p in P8)/8 for k in range(3)]; n0=len(s.v)
        def uv4(ix): 
            a,b,d=[Vector(P8[i]) for i in (ix[0],ix[1],ix[3])]; w=(b-a).length;h=(d-a).length
            return [(uvo[0],uvo[1]),(uvo[0]+w,uvo[1]),(uvo[0]+w,uvo[1]+h),(uvo[0],uvo[1]+h)]
        for ix,m in (((0,1,2,3),mats[0]),((4,5,6,7),mats[1]),((0,1,5,4),mats[2]),((1,2,6,5),mats[2]),((2,3,7,6),mats[2]),((3,0,4,7),mats[2])): s.q([P8[i] for i in ix],uv4(ix),m)
        tacen=s.taf(c); tbcen=s.tbf(c)
        for i in range(n0,len(s.v)): s.ta[i]=tacen; s.tb[i]=tbcen
        fl=floor+R.uniform(0,2.2); h=max(.1,c[2]-fl); th=(vel[2]+math.sqrt(vel[2]**2+2*9.8*h))/9.8
        sp=spin or tuple(R.uniform(-2.2,2.2) for _ in range(3)); k=len(s.v)-n0
        s.cen+=[c]*k; s.tf+=[tf]*k; s.vel+=[vel]*k; s.spin+=[sp]*k; s.th+=[th]*k; s.off+=[(0,0,0)]*k; s.tc+=[999.]*k
    def obj(s,name,col=None):
        o=super().obj(name,col); me=o.data
        at(me,'cen','FLOAT_VECTOR',s.cen);at(me,'vel','FLOAT_VECTOR',s.vel);at(me,'spin','FLOAT_VECTOR',s.spin);at(me,'tf','FLOAT',s.tf);at(me,'th','FLOAT',s.th);at(me,'off','FLOAT_VECTOR',s.off);at(me,'tc','FLOAT',s.tc)
        o.modifiers.new('fall','NODES').node_group=fall_group(); return o
def GN(name):
    g=bpy.data.node_groups.new(name,'GeometryNodeTree'); g.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry'); g.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry'); return g
class GT(NT):
    def na(s,n,vec=False):
        x=s.add('GeometryNodeInputNamedAttribute',data_type='FLOAT_VECTOR' if vec else 'FLOAT'); x.inputs[0].default_value=n; return x.outputs[0]
    def V(s,op,a,b=(0,0,0)):
        n=s.add('ShaderNodeVectorMath',operation=op); s.put(n.inputs[0],a)
        if op=='SCALE': s.put(n.inputs['Scale'],b)
        else: s.put(n.inputs[1],b)
        return n.outputs['Value'] if op in('LENGTH','DOT_PRODUCT','DISTANCE') else n.outputs[0]
def fall_group():
    if 'Fall' in bpy.data.node_groups: return bpy.data.node_groups['Fall']
    g=GN('Fall'); t=GT(g); T=t.add('GeometryNodeInputSceneTime').outputs['Seconds']
    tt=t.M('MINIMUM',t.M('MAXIMUM',t.M('SUBTRACT',T,t.na('tf')),0),t.na('th')); cen=t.na('cen',1); sp=t.na('spin',1)
    x=t.M('MULTIPLY',t.M('MAXIMUM',0,t.M('SUBTRACT',T,t.na('tc'))),.36); ck=t.M('MINIMUM',1,t.M('MULTIPLY',x,x))   # cracks open, then the piece sags
    loc=t.V('SCALE',t.V('SUBTRACT',t.add('GeometryNodeInputPosition').outputs[0],cen),t.M('SUBTRACT',1,t.M('MULTIPLY',ck,.016)))
    ro=t.add('ShaderNodeVectorRotate',rotation_type='AXIS_ANGLE'); t.put(ro.inputs['Vector'],loc); t.put(ro.inputs['Axis'],t.V('ADD',sp,(.001,0,0))); t.put(ro.inputs['Angle'],t.M('ADD',t.M('MULTIPLY',ck,.035),t.M('MULTIPLY',tt,t.V('LENGTH',sp))))
    zz=t.add('ShaderNodeCombineXYZ',{2:t.M('MULTIPLY',t.M('MULTIPLY',tt,tt),-4.9)}).outputs[0]
    p=t.V('ADD',t.V('ADD',t.V('ADD',cen,t.V('SCALE',t.na('off',1),ck)),ro.outputs[0]),t.V('ADD',t.V('SCALE',t.na('vel',1),tt),zz))
    sp_=t.add('GeometryNodeSetPosition'); t.put(sp_.inputs['Geometry'],t.add('NodeGroupInput').outputs[0]); t.put(sp_.inputs['Position'],p); t.put(t.add('NodeGroupOutput').inputs[0],sp_.outputs[0]); return g
def column(b,x,y,z,h,r,mat='column'):
    b.rev((x,y,z),[(r*1.35,0),(r*1.35,.25),(r*1.1,.45),(r,.6),(r*.88,h-1.0)],mat,12)
    b.box((x,y,z+h-1.0),(r*1.9,r*1.9,.75),'white',taper=1.35); b.box((x,y,z+h-.25),(r*3,r*3,.25),'white')
def cornice(b,p0,p1,z,d,h=.5,mat='stone'):
    m,L=straight(p0,p1)
    for k,(dd,hh) in enumerate(((d*.45,h*.5),(d,h*.5))):
        z0=z+k*h*.5; P=lambda u,e,zz:m(u,zz,e); 
        for q,uvh in (([P(-dd,0,z0),P(L+dd,0,z0),P(L+dd,dd,z0),P(-dd,dd,z0)],dd),([P(-dd,dd,z0),P(L+dd,dd,z0),P(L+dd,dd,z0+hh),P(-dd,dd,z0+hh)],hh),([P(-dd,-.1,z0+hh),P(L+dd,-.1,z0+hh),P(L+dd,dd,z0+hh),P(-dd,dd,z0+hh)],dd)):
            b.q(q,[(0,0),(L,0),(L,uvh),(0,uvh)],mat)
def lquad(b,x0,x1,y0,y1,z00,z01,mat='lead',n=1):
    """roof patch: z00 at y0, z01 at y1"""
    b.q([(x0,y0,z00),(x1,y0,z00),(x1,y1,z01),(x0,y1,z01)],[(x0,0),(x1,0),(x1,abs(y1-y0)),(x0,abs(y1-y0))],mat)
def wedge(b,x,y,rz,w,L,h0,h1,mat='wall',cap='stone'):
    """sloping buttress: tall end h1 at origin, low end h0 at distance L along rz"""
    c,s=math.cos(rz),math.sin(rz); P=lambda a,e,z:(x+a*c-e*s,y+a*s+e*c,z); w/=2
    for e in(-w,w): b.q([P(0,e,-2),P(L,e,-2),P(L,e,h0),P(0,e,h1)],[(0,-2),(L,-2),(L,h0),(0,h1)],mat)
    b.q([P(L,-w,-2),P(L,w,-2),P(L,w,h0),P(L,-w,h0)],[(0,-2),(2*w,-2),(2*w,h0),(0,h0)],mat)
    b.q([P(-.1,-w-.2,h1+.1),P(-.1,w+.2,h1+.1),P(L+.2,w+.2,h0+.1),P(L+.2,-w-.2,h0+.1)],[(0,0),(2*w,0),(2*w,L),(0,L)],cap)
def scaffold(b,p0,p1,off,z1,ta,tb):
    m,L=straight(p0,p1); b.taf=ta; b.tbf=tb; n=max(1,round(L/3)); a=math.atan2(p1[1]-p0[1],p1[0]-p0[0])
    for lay in (off,off+1.5):
        for i in range(n+1):
            z=-1.5
            while z<z1+1.2:
                h=2.6; x,y,_=m(L*i/n+R.uniform(-.1,.1),0,lay); b.box((x,y,z),(.16,.16,h+.25),'wood'); z+=h
        z=1.1
        while z<z1+1:
            for i in range(n):
                if R.random()<.30: continue
                x,y,_=m(L*(i+.5)/n,0,lay); b.box((x,y,z+R.uniform(-.05,.05)),(L/n+.5,.11,.13),'wood',a)
                if lay==off and R.random()<.5:
                    x,y,_=m(L*(i+.5)/n,0,off+.75); b.box((x,y,z+.13),(L/n+.2,1.3,.07),'wood',a+R.uniform(-.02,.02))
                if lay!=off and R.random()<.13:
                    u0,u1=L*i/n,L*(i+1)/n; q=[m(u0,z,lay+.1),m(u0,z+.14,lay+.1),m(u1,z+2.74,lay+.1),m(u1,z+2.6,lay+.1)]; b.q(q,[(0,0),(0,.1),(3,.1),(3,0)],'wood')
            z+=2.6
INSIDE=(1016,1322)     # frames in which the camera is under the vaults: the old walls and window light stay as they were
LIGHT=(882,1420)       # from the dust of 558 until the turn in the courtyard the old walls also carry the window light, so nothing jumps at the swap
def inside(o,on,l0=LIGHT[0]):
    def key(k,L):
        for f,h in L: setattr(o,k,h); o.keyframe_insert(k,frame=f)
    if on: key('hide_render',((0,True),(l0,False),(LIGHT[1],True))); key('visible_camera',((0,False),(INSIDE[0],True),(INSIDE[1],False)))
    else:
        key('hide_render',((0,False),(INSIDE[0],True),(INSIDE[1],False)))
        for k in('visible_shadow','visible_diffuse','visible_glossy'): key(k,((0,True),(l0,False),(LIGHT[1],True)))
    return o
def body():
    import interior,shell
    b=MB(); b.taf=lambda p:9.4; b.q([(-48,-35,.05),(36,-35,.05),(36,35,.05),(-48,35,.05)],[(0,0),(84,0),(84,70),(0,70)],'floor'); b.taf=lambda p:tz(p[2])
    b0=MB(); b0.taf=b.taf      # old outer walls and roofs, only for the inside
    for p0,p1 in (((-38,-35),(36,-35)),((36,35),(-38,35))):
        m,L=straight(p0,p1); ops=[]
        for i in range(9):
            c=L*(i+.5)/9
            for k in(-1,0,1): ops+=[(c+k*2.1,3.2,1.6,3.9,1),(c+k*2.1,13.6,1.6,3.6,1)]
        b0.panel(m,0,L,-2,20.3,0,1.3,ops)
    for ys in(-1,1):
        p0,p1=((36,-35),(36,-7.2)) if ys<0 else ((36,7.2),(36,35)); m,L=straight(p0,p1); b0.panel(m,0,L,-2,20.3,0,1.3,[(L*(i+.5)/4,z,2.2,4,1) for i in range(4) for z in(3,13.4)])
    m,L=straight((-38,35),(-38,-35)); b.panel(m,0,L,0,22,0,1.2,[(35,0,4.6,5.2,1)]+[(35+k,0,3,4,1) for k in(-20,-13,-6.8,6.8,13,20)]+[(35+k,13,3.2,5,1) for k in(-28,-21,-14,-7,0,7,14,21,28)],('inner','inner','white'),glass=None)
    for s in(-1,1):
        b.q([(-38,s*16.6,11.3),(36,s*16.6,11.3),(36,s*35,11.3),(-38,s*35,11.3)],[(0,0),(74,0),(74,19),(0,19)],'white')
        b0.q([(-38,s*S,23),(36,s*S,23),(36,s*36.3,20.3),(-38,s*36.3,20.3)],[(0,0),(74,0),(74,20),(0,20)],'lead')
    interior.nave(b)   # arcades, tympana, exedrae, apse, pendentives: src/interior.py
    ap=shell.split(b,lambda mt,c:(c[0]>36.3 and mt in('wall','lead','stone')) or (mt=='lead' and c[2]>25) or (mt=='mosaicp' and abs(c[1])>S+2.4 and c[2]>19.4) or (mt=='stone' and c[2]>25 and abs(c[1])>S+4) or (mt=='mosaicp' and c[0]<-16.5 and c[2]>41.2) or (mt=='wall' and c[2]>23 and (c[2]>26 or abs(c[1])>S+1.4)))      # what the new outside replaces
    b0.taf=b.taf
    rim=shell.split(b,lambda mt,c:c[0]>10.8 and c[2]>38.6 and math.hypot(c[0],c[1])<17.8 and abs(math.atan2(c[1],c[0]))<.80)     # the cornice that hangs over the east arch falls with it
    F=Chunks(); F.mats=rim.mats
    for k in range(9):
        a0=-.80+1.6*k/9; i0=len(F.v); mp={}
        for f,mi,sm_ in zip(rim.f,rim.mi,rim.sm):
            q=[sum(rim.v[i][j] for i in f)/len(f) for j in range(3)]
            if not a0<=math.atan2(q[1],q[0])<a0+1.6/9: continue
            for i in f:
                if i not in mp: mp[i]=len(F.v); F.v.append(rim.v[i]);F.uv.append(rim.uv[i]);F.ta.append(rim.ta[i]);F.tb.append(28.5)
            F.f.append(tuple(mp[i] for i in f)); F.mi.append(mi); F.sm.append(sm_)
        if len(F.v)>i0: c=(15.8*math.cos(a0+.09),15.8*math.sin(a0+.09),40.6); F.close(i0,c,24.72+abs(a0+.09)*.35+R.uniform(0,.1),(R.uniform(.2,1.2),-c[1]*.03,0),(R.uniform(-.3,.3),R.uniform(.2,.7),R.uniform(-.3,.3)),2.7)
    if F.v: F.obj('rimfall')
    rim.ta=[30.2]*len(rim.v); rim.obj('rim')
    # narthexes and west front
    m,L=straight((-43,31),(-43,-31)); b.panel(m,0,L,0,21.5,0,1.2,[(31,0,4.6,5.2,1)]+[(31+k*6.6,0,2.8,4.2,1) for k in(-4,-3,-2,-1,1,2,3,4)]+[(31+k*6.4,13.4,3.0,3.8,1) for k in range(-4,5)],glass=None)
    m,L=straight((-48,31),(-48,-31)); b.panel(m,0,L,-1,11.2,0,1.2,[(31,0,4.8,5.0,1)]+[(31+k*6.6,0,2.8,4.0,1) for k in(-4,-3,-2,-1,1,2,3,4)],glass=None)
    for s in(-1,1):
        for p0,p1,h in((((-48,-31*s),(-43,-31*s),12)),(((-43,-31*s),(-38,-31*s),22))):
            m,L=straight(p0,p1); b.panel(m,0,L,-1,h,0,-1.2*s if s<0 else 1.2,())
    b.obj('body'); inside(b0.obj('oldshell'),True); shell.split(ap,lambda mt,c:c[2]>38.4); inside(ap.obj('oldshell2'),True)
    n=MB(); n.taf=lambda p:tz(p[2])
    shell.block(n,False); shell.towers(n); shell.semidome(n,-1); [shell.exedrae(n,k) for k in(-1,1)]; shell.apse(n); shell.sides(n); [shell.ends(n,k) for k in(-1,1)]; shell.drumroof(n); shell.westfront(n)
    # lead goes on last, laid from west to east
    lead=[i for f,mi in zip(n.f,n.mi) if n.mats[mi] in('lead','leadd','leadp') for i in f]
    for i in lead: x,y,z=n.v[i]; n.ta[i]=max(tz(z)+.5,tz(24)+.45+(x+38)/74*1.0)
    return inside(n.obj('shell'),False)
def later_parts():
    import shell; b=MB(); b.taf=lambda p:44.0; shell.byzantine_buttresses(b)      # 1317, east and north
    b.taf=lambda p:48.9+(p[2]+2)/22*1.4+(p[0]+50)*.008; shell.ottoman_buttresses(b); shell.annexes(b)
    b.taf=lambda p:60.8; shell.railing(b); b.taf=lambda p:46.6; shell.finial(b,0,0,56.75); inside(b.obj('later'),False)
def minarets():
    import shell; b=MB(); T=dict(brick=(48.3,1.5),slim=(49.2,1.5)); TW=(49.6,50.0)
    for i,(k,x,y) in enumerate(shell.MIN): t0,d=T.get(k,(TW[i%2],1.8)); shell.minaret(b,x,y,k,lambda p,t0=t0,d=d:t0+(p[2]+3)/68*d)
    return inside(b.obj('minarets'),False)
def dome2():
    b=MB(); t=lambda z:30.9+(z-40)/16.6*2.7; b.taf=lambda p:t(p[2]); H=14.6
    ri=lambda z:S if z is None else S*math.sqrt(max(1e-4,1-(max(0,z-41)/H)**2)); C2=2*pi*S; w=C2/40
    b.panel(lambda u,z,d:((ri(z)+d*.5 if d<.6 else 17.3)*math.cos(u/S),(ri(z)+d*.5 if d<.6 else 17.3)*math.sin(u/S),z),0,C2,41,46,0,1.7,[(w*(i+.5),41.45,1.55,2.75,1) for i in range(40)],('wall','mosaic','mosaicp'),du=w/4,dz=.5,smooth=False)
    import interior; interior.dome_lining(b)
    o=MB(); o.taf=b.taf; N=b; b=o
    zc=46.0; pr=[(18.6,-.5),(18.6,-.1)]+[(17.5*math.cos(q),10.4*math.sin(q)) for q in np.linspace(.02,pi/2-.004,26)]; b.rev((0,0,zc),pr,'lead',160)
    for i in range(40):
        a=2*pi*i/40; c,s=math.cos(a),math.sin(a); b.box((18.1*c,18.1*s,41.6),(2.0,.95,3.7),'leadd',a); b.gable((18.2*c,18.2*s,45.3),(2.1,1.15,.55),'leadd',a,.15)
        for prof,mt,e,wd in(([(17.5*math.cos(q),zc+10.4*math.sin(q)) for q in np.linspace(.05,1.42,14)],'lead',.22,.32),):
            for (r0,z0),(r1,z1) in zip(prof,prof[1:]):
                P=lambda r,z,o,k:((r+o)*c-k*s,(r+o)*s+k*c,z+abs(o)*(.5 if o>0 else -.5)); f=lambda r:wd*(.35+.65*r/S); 
                b.q([P(r0,z0,e,-f(r0)),P(r0,z0,e,f(r0)),P(r1,z1,e,f(r1)),P(r1,z1,e,-f(r1))],[(-.3,z0),(.3,z0),(.3,z1),(-.3,z1)],mt)
                for g in(-1,1): b.q([P(r0,z0,0,g*f(r0)*1.1),P(r0,z0,e,g*f(r0)),P(r1,z1,e,g*f(r1)),P(r1,z1,0,g*f(r1)*1.1)],[(0,z0),(.2,z0),(.2,z1),(0,z1)],mt)
    old=b; b=N     # east side rebuilt
    b.taf=lambda p:29.3+max(0,p[2]-23)/18*1.7
    m,L=straight((S,-20),(S,20)); b.panel(m,0,L,23,41.0,0,5.0,[(L/2,23,31,2.4,1)],('wall','mosaicp','mosaicp'),glass=None)
    U=pi/2*S; b.panel(cyl((S,0),sph(S,25.4),0),-U,U,25.4,40.9,0,.9,[(g*pi/180*S,27,1.9,2.6,1) for g in(-52,-26,0,26,52)],('lead','mosaic','white'),du=1.6,dz=1.0,smooth=True)
    interior.semidome_orn(b,1)
    import shell; ex=shell.split(b,lambda mt,c:mt=='lead'); shell.split(ex,lambda mt,c:c[2]>38.4); inside(ex.obj('dome2old2'),True); inside(old.obj('dome2old'),True,992); b.obj('dome2')
    n=MB(); n.taf=lambda p:t(p[2])+.12; shell.drum562(n); n.taf=lambda p:29.3+max(0,p[2]-23)/18*1.7; shell.semidome(n,1); shell.eastface(n,1); shell.drumroof(n,True); return inside(n.obj('dome2x'),False,992)
def works():
    b=MB(); up=lambda p:tz(p[2])-1.0; dn=lambda p:17.5+(42-p[2])/42*1.5
    for p0,p1,o,z in(((-38,-35),(36,-35),3,24),((37,-35),(37,35),3.4,25),((36,35),(-38,35),3,23),((-49,31),(-49,-31),3,14),((-11,-20.8),(11,-20.8),1.4,42),((20.8,-20),(20.8,20),1.4,42),((-20,-33),(-10.5,-33),1.4,39),((10.5,-33),(20,-33),1.4,39)):
        scaffold(b,p0,p1,o,z,up,dn)
    for ph,(ta,tb,z1) in enumerate(((lambda p:14.4+(p[2]-41)/6,lambda p:17.8+(48-p[2])/8,46),(lambda p:29.3+(p[2]-41)/9,lambda p:34.2+(54-p[2])/9,51))):
        for i in range(24):
            a,c=2*pi*i/24,2*pi*(i+1)/24; q=b
            m,L=straight((20*math.cos(a),20*math.sin(a)),(20*math.cos(c),20*math.sin(c))); b.taf=ta;b.tbf=tb; z=41.8
            for lay in(0,1.4):
                z=41.8
                while z<z1: x,y,_=m(0,0,lay); b.box((x,y,z),(.15,.15,2.5),'wood'); x,y,_=m(L/2,0,lay); b.box((x,y,z+2.2),(L,.1,.12),'wood',(a+c)/2+pi/2); z+=2.4
            for z in np.arange(44,z1+1,2.4): x,y,_=m(L/2,0,.7); b.box((x,y,z+.15),(L,1.3,.07),'wood',(a+c)/2+pi/2)
    # timber centering under the first dome
    b.taf=lambda p:14.0+math.hypot(p[0],p[1])*-.05+.8; b.tbf=lambda p:17.6
    for i in range(32):
        a=2*pi*i/32; c,s=math.cos(a),math.sin(a); pr=[(r,48.2-(r/15.4)**2*7.4) for r in np.linspace(15.2,1.2,9)]
        for (r0,z0),(r1,z1) in zip(pr,pr[1:]):
            for e in(-.12,.12): b.q([(r0*c-e*s,r0*s+e*c,z0),(r1*c-e*s,r1*s+e*c,z1),(r1*c-e*s,r1*s+e*c,z1-.4),(r0*c-e*s,r0*s+e*c,z0-.4)],[(0,0),(2,0),(2,.4),(0,.4)],'wood')
        b.box((14.6*c,14.6*s,30),(.3,.3,11.5),'wood',a)
    for i in range(8):
        a=2*pi*i/8; b.box((7*math.cos(a),7*math.sin(a),0),(.45,.45,46),'wood',a)
    for z in np.arange(4,46,6): 
        for i in range(8): a=2*pi*(i+.5)/8; b.box((6.5*math.cos(a),6.5*math.sin(a),z),(.2,5.6,.25),'wood',a)
    # material yard: stacks of brick, blocks and timber
    b.taf=lambda p:9.0; b.tbf=lambda p:18.4
    for _ in range(170):
        e=R.random(); x,y=(R.uniform(-70,60),R.uniform(-66,-44)) if e<.6 else (R.uniform(44,70),R.uniform(-45,40)); k=R.random(); rz=R.uniform(0,3)
        if k<.45: b.box((x,y,-.5),(R.uniform(1.5,3),R.uniform(1,2),R.uniform(1.2,2.4)),'minbrick',rz)
        elif k<.75: b.box((x,y,-.5),(R.uniform(1,2.4),R.uniform(.8,1.4),R.uniform(1,1.9)),'stone',rz)
        else:
            for q in range(5): b.box((x+q*.35,y,-.4+(q%2)*.3),(.28,R.uniform(5,8),.28),'wood',rz)
    return b.obj('works')
def build_all(): body(); import exterior; exterior.dome1(); exterior.quake_dust(); exterior.scaffolds(); exterior.rafters(); exterior.hoists(); exterior.precinct(); dome2(); later_parts(); minarets(); works(); import basilica; basilica.build(); import interior; interior.atrium(); interior.build_all()
