"""Shots that play on the old film's timeline (out/old.blend, 30 native frames per second of old time). setup(name) lights and stages; returns (count, native frame for picture i)."""
import bpy,math,random,os
import numpy as np
from mathutils import Vector,noise
sc=bpy.context.scene; rd=random.Random(11)
def smooth(a,b,x): u=max(0,min(1,(x-a)/(b-a))); return u*u*u*(u*(6*u-15)+10)
def norm(v): return Vector(v).normalized()
def sundir(x,y,el): a=math.hypot(x,y); return Vector((x/a*math.cos(math.radians(el)),y/a*math.cos(math.radians(el)),math.sin(math.radians(el))))
def freeze(**kw):
    """keep only the clock of the old scene; everything else is set by the shot"""
    ad=sc.animation_data
    for d in list(sc.view_settings.id_data.animation_data.drivers): sc.driver_remove(d.data_path)
    sc.frame_set(sc.frame_current)
    for l in ad.action.layers:
        for s in l.strips:
            for bg in s.channelbags:
                for c in list(bg.fcurves):
                    if c.data_path!='["T"]': bg.fcurves.remove(c)
    base=dict(haze=.0005,haze_e=.3,fire=0.,lights=0.,shaft=0.,clouds=0.); base.update(kw); sc['haze_col']=tuple(base.pop('haze_col',(1.,1.,1.)))
    for k,v in base.items(): sc[k]=float(v)
def lights_off(keep=()):
    for o in list(bpy.data.objects):
        if o.type=='LIGHT' and not o.name.startswith(keep or '#'): bpy.data.objects.remove(o,do_unlink=True)
def hide(*n):
    for o in list(sc.collection.objects):
        if o.name.startswith(n): bpy.data.objects.remove(o,do_unlink=True)
def force(o): o.animation_data_clear(); o.hide_render=False
def sun(d,e,col,ang=.6): l=bpy.data.lights.new('S','SUN'); o=bpy.data.objects.new('S',l); sc.collection.objects.link(o); l.energy=e; l.color=col; l.angle=math.radians(ang); o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); return o
def area(p,t,size,e,col,cam=False): l=bpy.data.lights.new('A','AREA'); o=bpy.data.objects.new('A',l); sc.collection.objects.link(o); l.energy=e; l.size=size; l.color=col; o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=cam; o.visible_glossy=True; return o
def world(d,zen,hor,glow,gp=6.,gs=1.,cl=.5,clc=(1,.7,.5),st=1.,cs=1.6,disc=0):
    w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; t=w.node_tree; t.nodes.clear()
    def A(k,*i,**kw):
        n=t.nodes.new(k); [setattr(n,a,b) for a,b in kw.items()]
        for j,x in enumerate(i):
            if x is None: continue
            t.links.new(x,n.inputs[j]) if hasattr(x,'is_output') else setattr(n.inputs[j],'default_value',x)
        return n.outputs[0]
    M=lambda op,*i,**k:A('ShaderNodeMath',*i,operation=op,**k); g=t.nodes.new('ShaderNodeTexCoord').outputs['Generated']; s=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(g,s.inputs[0]); z=M('MAXIMUM',s.outputs[2],0.)
    def mix(f,a,b): n=t.nodes.new('ShaderNodeMix'); n.data_type='RGBA'; [t.links.new(x,n.inputs[j]) if hasattr(x,'is_output') else setattr(n.inputs[j],'default_value',(*x,1) if j>1 else x) for j,x in((0,f),(6,a),(7,b))]; return n.outputs[2]
    vd=t.nodes.new('ShaderNodeVectorMath'); vd.operation='DOT_PRODUCT'; t.links.new(g,vd.inputs[0]); vd.inputs[1].default_value=d; dt=M('MAXIMUM',vd.outputs['Value'],0.); gl=M('MULTIPLY',M('POWER',dt,gp),gs,use_clamp=True)
    c=mix(M('POWER',z,.45),hor,zen); c=mix(gl,c,glow)
    k=M('DIVIDE',1.,M('ADD',z,.09)); xy=A('ShaderNodeCombineXYZ',M('MULTIPLY',s.outputs[0],k),M('MULTIPLY',M('MULTIPLY',s.outputs[1],k),1.7),0.); n=t.nodes.new('ShaderNodeTexNoise'); t.links.new(xy,n.inputs['Vector']); n.inputs['Scale'].default_value=cs; n.inputs['Detail'].default_value=9; n.inputs['Roughness'].default_value=.56; n.inputs['Distortion'].default_value=.4
    r=t.nodes.new('ShaderNodeMapRange'); t.links.new(n.outputs[0],r.inputs[0]); r.inputs[1].default_value=.50; r.inputs[2].default_value=.72; cf=M('MULTIPLY',M('MULTIPLY',r.outputs[0],cl),M('MINIMUM',M('MULTIPLY',z,9.),1.)); lit=mix(M('MULTIPLY',M('POWER',dt,2.5),1.,use_clamp=True),tuple(.55*x+.45*y for x,y in zip(zen,hor)),clc); c=mix(cf,c,lit)
    if disc: c=mix(M('GREATER_THAN',dt,math.cos(math.radians(disc))),c,tuple(8*x for x in glow))
    b=t.nodes.new('ShaderNodeBackground'); t.links.new(c,b.inputs[0]); b.inputs[1].default_value=st; o=t.nodes.new('ShaderNodeOutputWorld'); t.links.new(b.outputs[0],o.inputs[0])
def fog(lo,hi,dens,col=(1,.93,.82),an=.55,noise_=0.,sc_=.08,step=1.5):
    bpy.ops.mesh.primitive_cube_add(size=1,location=[(a+b)/2 for a,b in zip(lo,hi)]); o=bpy.context.object; o.scale=[b-a for a,b in zip(lo,hi)]; m=bpy.data.materials.new('fog'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); v=t.nodes.new('ShaderNodeVolumePrincipled'); v.inputs['Color'].default_value=(*col,1); v.inputs['Density'].default_value=dens; v.inputs['Anisotropy'].default_value=an
    if noise_:
        g=t.nodes.new('ShaderNodeNewGeometry'); mp=t.nodes.new('ShaderNodeMapping'); n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc_; n.inputs['Detail'].default_value=3; r=t.nodes.new('ShaderNodeMapRange'); t.links.new(g.outputs[0],mp.inputs[0]); t.links.new(mp.outputs[0],n.inputs['Vector']); t.links.new(n.outputs[0],r.inputs[0]); r.inputs[1].default_value=.38; r.inputs[2].default_value=.66; r.inputs[3].default_value=dens*(1-noise_); r.inputs[4].default_value=dens*(1+2*noise_); t.links.new(r.outputs[0],v.inputs['Density']); o['map']=mp.name
        mp.inputs['Location'].default_value=(0,0,0); mp.inputs['Location'].keyframe_insert('default_value',frame=NF(0)); mp.inputs['Location'].default_value=(.5,.3,-1.6); mp.inputs['Location'].keyframe_insert('default_value',frame=NF(CNT))
    ou=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(v.outputs[0],ou.inputs['Volume']); o.data.materials.append(m); o.name='fog'; o.visible_shadow=True; m.cycles.volume_sampling='EQUIANGULAR' if hasattr(m.cycles,'volume_sampling') else None; return v
def cam(fn,lens,fst=None,shake=0.):
    """fn(u, i) -> position, target[, focus distance[, lens]]"""
    cd=bpy.data.cameras.new('C'); c=bpy.data.objects.new('C',cd); sc.collection.objects.link(c); sc.camera=c; cd.sensor_width=36; cd.clip_end=6e4; cd.clip_start=.05; cd.lens=lens; cd.dof.use_dof=fst is not None; cd.dof.aperture_fstop=fst or 8; prev=None
    for i in range(-1,CNT+2):
        q=fn(i/CNT,i); p=Vector(q[0]); t=Vector(q[1]); e=(t-p).to_track_quat('-Z','Y').to_euler()
        sk=shake(i/CNT) if callable(shake) else shake; h=lambda s:min(sk,.5)*1.2*(noise.noise(Vector((i*.035,s,0)))+.4*noise.noise(Vector((i*.10,s,3))))+max(0,sk-.3)*(noise.noise(Vector((i*.23,s,0)))+.22*noise.noise(Vector((i*.61,s,3))))
        e.x+=.02*h(1); e.z+=.02*h(5); e.y+=.012*h(9)
        if prev: e.make_compatible(prev)
        prev=e.copy(); c.location=p; c.rotation_euler=e; f=NF(i); c.keyframe_insert('location',frame=f); c.keyframe_insert('rotation_euler',frame=f)
        if len(q)>2 and q[2]: cd.dof.focus_distance=q[2]; cd.dof.keyframe_insert('focus_distance',frame=f)
        if len(q)>3: cd.lens=q[3]; cd.keyframe_insert('lens',frame=f)
    return c
_P={}
def person(k,p,face,v=0.,ph=0,s=1.,sp=1.):
    """k: which person; p: feet; face: direction in degrees (0=+X); v: metres per second"""
    if not _P:
        with bpy.data.libraries.load(os.environ['PEOPLE']) as (a,b): b.objects=[n for n in a.objects if n.startswith(('body','cloth'))]
        for o in b.objects: _P[o.name]=o
    a=math.radians(face); d=Vector((math.cos(a),math.sin(a),0)); L=[]
    for q in('body','cloth'):
        o=_P[f'{q}{k}']; me=o.data.copy(); K=me.shape_keys; n=o.copy(); n.data=me; sc.collection.objects.link(n); st=o['step']; f0=K.key_blocks[0].frame; mx=K.key_blocks[-1].frame
        for i in(-2,CNT+2): K.eval_time=min(mx,f0+10*max(0,(ph+2+i*sp))/st); K.keyframe_insert('eval_time',frame=NF(i)); n.location=Vector(p)+d*(v*i/24); n.keyframe_insert('location',frame=NF(i))
        for dd in(K,n):
            for l in dd.animation_data.action.layers:
                for st_ in l.strips:
                    for bg in st_.channelbags:
                        for c in bg.fcurves:
                            for kp in c.keyframe_points: kp.interpolation='LINEAR'
        n.rotation_euler=(0,0,a+FACE); n.scale=(s,)*3; L.append(n)
    return L
FACE=math.pi/2
def look(name,ev,tr='AgX',lk='AgX - High Contrast'): sc.view_settings.view_transform=tr; sc.view_settings.look=lk if tr=='AgX' else 'None'; sc.view_settings.exposure=ev
SH={}
def shot(n,a,step):
    def w(f): SH[f.__name__]=(n,a,step,f); return f
    return w
def gulls(n,P,T,seed=5,s=1.25):
    """a flock that crosses the picture: P camera, T target; each bird flaps through eight modelled wing positions, three beats a second"""
    R_=random.Random(seed); P=Vector(P); f=(Vector(T)-P).normalized(); r=f.cross(Vector((0,0,1))).normalized(); up=r.cross(f); hw=18/84; hh=hw*9/16
    G_=[[bpy.data.objects[f'gull_{a+j:03d}'].data for j in range(8)] for a in(24,32)]
    for k in range(n):
        d=R_.uniform(16,58); st=R_.uniform(-26,30); du=R_.uniform(34,52); y0,y1=R_.uniform(-1.3,.1),R_.uniform(.0,1.5); x0,x1=-1.25,1.25; sw=R_.uniform(.02,.07); ph=R_.uniform(0,6); g=R_.choice(G_); j0=R_.randrange(8); w=[]
        for m in g: o=bpy.data.objects.new('fg',m); sc.collection.objects.link(o); o.scale=(s,)*3; o.rotation_mode='QUATERNION'; w.append(o)
        def pos(i): u=(i-st)/du; return P+f*(d+4*u)+r*(d*hw*(x0+(x1-x0)*u))+up*(d*hh*(y0+(y1-y0)*u+sw*math.sin(u*5+ph)))
        for i in range(-1,CNT+2):
            p=pos(i); v=(pos(i+1)-pos(i-1)).normalized(); bk=.35*math.sin(i*.11+ph); q=v.to_track_quat('X','Z'); from mathutils import Quaternion; q=q@Quaternion((1,0,0),bk); a=(i+j0)%8; glide=(i//24+k)%4==0
            for j,o in enumerate(w):
                on=j==(0 if glide else a)
                if abs(j-a)<=1 or on or i<1 or abs(j-a)==7: o.location=p; o.rotation_quaternion=q; o.keyframe_insert('location',frame=NF(i)); o.keyframe_insert('rotation_quaternion',frame=NF(i))
                o.hide_render=not on; o.keyframe_insert('hide_render',frame=NF(i)-.3*(NF(1)-NF(0)))
# ---------------------------------------------------------------- 532: the old church burns
@shot(112,46,1.)
def fireA():
    sc['ev']=-.25; W=os.environ.get('PEOPLE')
    if W:
        for k,x,y,f,v,ph in((7,-73.6,-43.5,150,4.2,0),(8,-60,-41.5,168,4.0,7),(9,-55,-37.5,172,3.6,3),(12,-74.4,-46.4,60,0,10),(6,-71.2,-45.7,62,0,30),(1,-73.2,-41.9,40,0,0),(11,-64,-44.5,176,1.9,0),(3,-68.5,-40.6,45,0,20)): person(k,(x,y,0),f,v,ph)
    cam(lambda u,i:((-76.2+1.6*u,-49.3+1.3*u,1.55+.12*u),(-34+2*u,-15,15.5+1.2*u),5+30*smooth(.05,.5,u)),24,2.0,.25)
@shot(84,92,1.)
def fireB():
    sc['ev']=-.2; W=os.environ.get('PEOPLE')
    if W:
        for k,x,y,f,v,ph in((8,-29.5,-39.6,4,3.9,4),(7,-37,-38.2,2,4.3,0),(9,-9,-36.2,183,3.6,6),(11,-14,-38.6,178,1.9,3)): person(k,(x,y,0),f,v,ph)
    cam(lambda u,i:((-31+2.*u,-45.2,1.45),(-10+3*u,-22,10.6+1.*u),14),21,2.8,.5)
# ---------------------------------------------------------------- 532 to 537: the works
@shot(96,440,.55)
def build():
    d=sundir(-1.,.10,10); freeze(haze=.0003,haze_e=.6,haze_col=(1.,.68,.45)); lights_off(); world(d,(.04,.19,.42),(.70,.54,.38),(2.6,1.2,.45),7,1.,.8,(1.3,.72,.42),.8); sun(d,11.,(1,.58,.28)); look(0,.0)
    cam(lambda u,i:((-118+9*u,-150+2*u,33+3.5*u),(0+3*u,-4,40.5)),92,None,.06)
# ---------------------------------------------------------------- 7 May 558
@shot(88,664,.6)
def quake():
    interior(); o=bpy.data.objects['oil_lamps']; force(o); o.modifiers.clear(); q_=o.modifiers.new('s','SUBSURF'); q_.levels=0; q_.render_levels=2; [at.data.foreach_set('value',[0.]*len(at.data)) for at in o.data.attributes if at.name in('ta','fa')]; P=Vector((-19.5,0,38))      # the lamp rings swing on their long chains
    for i in range(-1,CNT+2):
        g=smooth(.08,.40,i/CNT)*math.radians(2.6); e=Vector((g*math.sin(i*.20)*.7,g*math.sin(i*.235+.8),0)).to_tuple(); from mathutils import Euler; m=Euler(e).to_matrix(); o.rotation_euler=e; o.location=P-m@P
        for q in('location','rotation_euler'): o.keyframe_insert(q,frame=NF(i))
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.update()
    for m in o.data.materials:
        n_=m.name.split('.')[0]
        if n_ in('bowl','oil'):
            m.use_nodes=True; t=m.node_tree; t.nodes.clear(); ou=t.nodes.new('ShaderNodeOutputMaterial')
            if n_=='bowl':
                p=t.nodes.new('ShaderNodeBsdfPrincipled'); p.inputs['Base Color'].default_value=(.20,.26,.17,1); p.inputs['Roughness'].default_value=.12; p.inputs['Transmission Weight'].default_value=.75; p.inputs['Emission Color'].default_value=(1,.42,.10,1); p.inputs['Emission Strength'].default_value=.10; t.links.new(p.outputs[0],ou.inputs[0])
            else:
                e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(1,.45,.10,1); e.inputs[1].default_value=14; t.links.new(e.outputs[0],ou.inputs[0])
    chips((-25.5,-17,-4,4.5,16),340,10,86,(.02,.05))
    lt=bpy.data.lights.new('oilglow','POINT'); lo=bpy.data.objects.new('oilglow',lt); sc.collection.objects.link(lo); lo.location=(-19.5,0,12.9); lt.energy=45; lt.color=(1,.5,.2); lt.shadow_soft_size=2.; lo.visible_camera=False
    cam(lambda u,i:((-26.6+.5*u,-1.9,11.45),(-14,.9,17.6),2.9+30*smooth(.42,.68,u)),30,1.4,lambda u:.12+1.15*smooth(.08,.24,u)*(1-.5*smooth(.6,1,u))); look(0,.55)
def chips(box,n,i0,i1,size=(.012,.05),g=5.,seed=3):
    """plaster and glass that rains from above, straight down, keyed once per picture"""
    R_=random.Random(seed); M_=[bpy.data.objects['works'].data.materials[0]] if 0 else []; m=bpy.data.materials.new('chip'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(.42,.34,.24,1); p.inputs['Roughness'].default_value=.8; ms=[]
    for k in range(6):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1,location=(0,0,-90)); o=bpy.context.object; o.scale=(1,.8,.35)
        for v in o.data.vertices: v.co*=R_.uniform(.6,1.25)
        o.data.materials.append(m); ms.append(o.data); sc.collection.objects.unlink(o) if o.name in sc.collection.objects else None
    for k in range(n):
        o=bpy.data.objects.new('chip',R_.choice(ms)); sc.collection.objects.link(o); s=R_.uniform(*size)*R_.random()**.6+.004; o.scale=(s,s*R_.uniform(.6,1),s*.4); t0=R_.uniform(i0,i1); x,y=R_.uniform(box[0],box[1]),R_.uniform(box[2],box[3]); z0=box[4]+R_.uniform(0,6); vx,vy=R_.gauss(0,.35),R_.gauss(0,.35); sp=Vector((R_.gauss(0,5),R_.gauss(0,5),R_.gauss(0,5)))
        for i in range(-1,CNT+2,1):
            t=max(0,(i-t0)/24); z=z0-3.*t-.5*g*t*t
            if z<-1: break
            o.location=(x+vx*t,y+vy*t,z); o.rotation_euler=sp*t; o.keyframe_insert('location',frame=NF(i)); o.keyframe_insert('rotation_euler',frame=NF(i))
def interior(e=1.):
    d=sundir(.62,-.78,44); freeze(haze=0,haze_e=0); lights_off(); world(d,(.35,.55,.95),(.9,.9,.9),(3,2.4,1.7),10,1,.4,(1.2,1.1,1),1.7*e); sun(d,34.*e,(1,.82,.58),.55); hide('dustvol')
    fog((-37,-16,0),(37,16,56),.0075,noise_=.5); area((-6,0,2.5),(0,0,40),26,5200*e,(1,.70,.42)); area((-30,0,14),(4,0,40),14,2600*e,(1,.72,.45)); look(0,.35); sc.cycles.volume_bounces=0
@shot(108,728,.68)
def fallIn():
    interior(); chips((-15,-5,-3,8,18),300,14,96,(.03,.12)); cam(lambda u,i:((-15.5+1.2*u,2.2,1.6),(6.5+1.*u,0,40-3*smooth(.55,1,u))),19,None,lambda u:.35+1.5*smooth(.28,.5,u))
@shot(120,735,.76)
def fallOut():
    d=sundir(1.,.22,14); freeze(haze=.00035,haze_e=.5,haze_col=(.95,.74,.56)); lights_off(); world(d,(.05,.17,.34),(.56,.45,.35),(2.6,1.25,.5),6,1.,.9,(1.1,.55,.3),.7); sun(d,12.,(1,.60,.30)); look(0,.0)
    cam(lambda u,i:((150-4*u,-165+3*u,58),(6,0,38.5+1.5*smooth(.4,.9,u))),78,None,lambda u:.10+.32*smooth(.3,.5,u))
@shot(108,900,.06)
def after():
    d=sundir(.55,-.83,47); freeze(haze=0,haze_e=0); lights_off(); world(d,(.30,.50,.88),(.8,.85,.95),(2.6,2.2,1.7),10,1,.5,(1.2,1.1,1),.75); sun(d,42.,(1,.86,.66),.5); hide('dustvol'); fog((-37,-16,0),(37,16,60),.0045,noise_=.6); area((-10,0,2.5),(0,0,40),24,1500,(1,.72,.48)); look(0,-.35)
    if os.environ.get('PEOPLE'): person(3,(-15.2,-1.6,.05),12,0,10)
    cam(lambda u,i:((-30+1.7*u,-2.6,1.25+.25*u),(8,.2,14.2+1.6*u)),21,None,.04)
# ---------------------------------------------------------------- after 1453
@shot(110,1702,.5)
def ott():
    d=sundir(-1.,-.42,8); freeze(haze=.0002,haze_e=.5,haze_col=(1.,.64,.42)); lights_off(); world(d,(.05,.19,.40),(.74,.52,.34),(2.2,1.2,.55),5,1.,1.,(1.25,.80,.55),.75); sun(d,11.,(1,.60,.31)); look(0,.0)
    cam(lambda u,i:((-95+16*u,-405,38),(-2+1.*u,0,43)),128,None,.03)
@shot(74,1712,.6)
def dome():
    d=sundir(-1.,-.35,7); freeze(haze=.0003,haze_e=.5,haze_col=(1.,.64,.42)); lights_off(); world(d,(.05,.19,.40),(.74,.52,.34),(2.2,1.2,.55),5,1.,1.,(1.25,.80,.55),.75); sun(d,11.,(1,.58,.29)); look(0,.0)
    cam(lambda u,i:((-52+4*u,-58,42+2.5*u),(-3+1.5*u,0,52.6)),84,None,.04); gulls(30,(-50,-58,43),(-2,0,52.6))
# ---------------------------------------------------------------- 1930s, on out/eye.blend (24 native frames per second, 1 unit = 10 cm)
def hand():
    from mathutils import Matrix
    ch=bpy.data.objects['chisel']; ch.animation_data_clear(); d=Vector((.84,-.44,-.31)).normalized(); ch.rotation_mode='QUATERNION'; ch.rotation_quaternion=d.to_track_quat('Z','Y')
    HIT=[(9,(.95,-.62)),(21,(1.25,-.35)),(33,(1.1,-.55))]
    def key(f,h,back): ch.location=Vector((h[0],-.13,h[1]))+d*back; ch.keyframe_insert('location',frame=f)
    key(-5,HIT[0][1],.10)
    for f,h in HIT: key(f-4,h,.16); key(f-1,h,.13); key(f,h,-.03); key(f+2,h,.05); key(f+5,h,.07)
    key(40,HIT[2][1],.35); key(52,(1.7,-1.2),2.2); key(60,(2.2,-2.2),7)
    with bpy.data.libraries.load(os.environ['PEOPLE']) as (a,b): b.objects=['hand']
    h=b.objects[0]; sc.collection.objects.link(h); arm=Vector((.62,-.35,-.75)); Y=-(arm-d*arm.dot(d)).normalized(); Z=d.cross(Y); m=Matrix((d,Y,Z)).transposed().to_4x4(); w=Matrix.Translation(d*1.02)@m@Matrix.Scale(10,4)
    R=ch.rotation_quaternion.to_matrix().to_4x4(); h.parent=ch; h.matrix_parent_inverse=Matrix(); h.matrix_local=R.inverted()@w
    for m in h.data.materials: p=m.node_tree.nodes['Principled BSDF']; p.inputs['Roughness'].default_value=.62; p.inputs['Subsurface Radius'].default_value=(.1,.04,.02)
def noscene():
    c=sc.camera; sc.camera=None; bpy.data.objects.remove(c,do_unlink=True)
@shot(56,-1,1.)
def eyeA():
    noscene(); hand(); cam(lambda u,i:((-.55+.35*u,-7.6+.7*u,-.75+.1*u),(.62,0,-.18),7.55-.7*u),64,.55,.02)
@shot(108,57,.57)
def eyeB():
    noscene(); hand(); cam(lambda u,i:((4.4-2.9*u,-16.6+3.*smooth(-.4,1.1,u),-6.4+4.6*u),(.85-.05*u,0,-.75+.35*u),17.6-3.6*smooth(-.4,1.1,u)),62,1.1,.01); sc.view_settings.exposure-=.35
@shot(140,960,1.)
def nave(): pass
@shot(226,1584,.775)
def sunset(): o=bpy.data.objects['boat.001']; o.delta_location=(-.919*17,.394*17,0)
CNT=1; NF=None
def setup(name):
    global CNT,NF
    n,a,step,f=SH[name]; CNT=n; NF=lambda i:a+i*step; sc.frame_set(int(a)); f(); r=sc.render; k=sc.cycles; r.use_motion_blur=True; r.motion_blur_shutter=.5*step; r.motion_blur_position='CENTER'; k.sample_clamp_indirect=5; k.max_bounces=min(7,k.max_bounces); k.caustics_reflective=False; k.caustics_refractive=False; return n,NF
