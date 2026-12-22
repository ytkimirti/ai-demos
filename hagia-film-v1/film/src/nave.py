"""Shot 2, 24 December 562: sunrise. The axis of the church points at the winter sunrise, so the light comes through the apse and down the nave."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *; import random
T=40.; N=140; F0=960; sc=build(T,dict(haze=0.,haze_e=0.,lights=0.,shaft=0.,clouds=0.,fire=0.)); rd=random.Random(8); rg=np.random.default_rng(8); D2=math.pi/180
dg=bpy.context.evaluated_depsgraph_get()
def far(o):
    if o.name.startswith(('laity','court','candle','shafts','gulls','pigeons','crows','storks','swallows','runners','carriers','seraphim','ground','water','cyp','emb','work','sc_')): return True
    if o.modifiers and o.modifiers[0].type=='NODES' and o.modifiers[0].name!='cull': return True
    if not len(o.data.vertices): return True
    bb=np.array([o.matrix_world@Vector(q) for q in o.bound_box]); return bb[:,0].min()>60 or bb[:,0].max()<-60 or abs(bb[:,1]).min()>60 or np.ptp(bb[:,0])>160
purge(lambda o:far(o) or o.name in('scaffolds','rafters','hoists','basilica')); print('LEFT',[(o.name,len(o.data.polygons)) for o in sc.collection.objects if o.type=='MESH'])
M=bpy.data.materials
def rebuild(n,fn):
    if n in M: m=M[n]; m.node_tree.nodes.clear(); t=film.NT(m.node_tree); t.put(t.add('ShaderNodeOutputMaterial').inputs[0],fn(t))
def pane(bu,bv,w):
    def f(t):
        s=t.add('ShaderNodeSeparateXYZ',{0:t.attr('uvm').outputs['Vector']}); g=lambda v,b:t.M('LESS_THAN',t.M('ABSOLUTE',t.M('SUBTRACT',t.M('FRACT',t.M('DIVIDE',v,b)),.5)),.5-w/b/2)
        op=t.M('MULTIPLY',g(s.outputs[0],bu),g(s.outputs[1],bv)); gl=t.add('ShaderNodeBsdfTransparent',{0:(.93,.88,.78,1)}); return t.add('ShaderNodeMixShader',{0:op,1:t.add('ShaderNodeBsdfDiffuse',{0:(.30,.27,.22,1)}),2:gl})
    return f
for n in('glass','glassx','lattice'): rebuild(n,pane(.42,.42,.075))
# ------------------------------------------------------------ light
SAZ,SEL=128.4,6.0; th=(123-SAZ)*D2; sd=Vector((math.cos(th)*math.cos(SEL*D2),math.sin(th)*math.cos(SEL*D2),math.sin(SEL*D2)))
L=bpy.data.lights.new('sun','SUN'); so=bpy.data.objects.new('sun',L); sc.collection.objects.link(so); so.rotation_euler=sd.to_track_quat('Z','Y').to_euler(); L.angle=.53*D2; L.color=(1,.72,.43)
for f,e in((F0,4.),(F0+10,5.),(F0+58,15.),(F0+N,18.)): L.energy=e; L.keyframe_insert('energy',frame=f)
t=film.NT(sc.world.node_tree); g=t.add('ShaderNodeTexCoord').outputs['Generated']; s=t.add('ShaderNodeSeparateXYZ',{0:g}); dt=t.add('ShaderNodeVectorMath',{0:g,1:tuple(sd)},operation='DOT_PRODUCT').outputs['Value']
sky=t.ramp(t.M('MAXIMUM',s.outputs[2],0),[(0,(.85,.50,.36)),(.07,(.55,.52,.62)),(.25,(.26,.40,.78)),(1,(.13,.26,.66))]).outputs[0]; k=t.M('ADD',.35,t.M('MULTIPLY',1.5,t.ss(dt,.2,1.))); pw=t.add('ShaderNodeValue'); 
for f,e in((F0,.62),(F0+56,1.05)): pw.outputs[0].default_value=e; pw.outputs[0].keyframe_insert('default_value',frame=f)
disc=t.M('MULTIPLY',t.M('GREATER_THAN',dt,math.cos(.30*D2)),t.M('MULTIPLY',60.,t.add('ShaderNodeLightPath').outputs['Is Camera Ray'])); t.put(t.add('ShaderNodeOutputWorld').inputs[0],t.add('ShaderNodeAddShader',{0:t.add('ShaderNodeBackground',{0:sky,1:t.M('MULTIPLY',k,pw.outputs[0])}),1:t.add('ShaderNodeBackground',{0:(1,.78,.5),1:t.M('MULTIPLY',disc,t.M('MULTIPLY',pw.outputs[0],.65))})}))
for i,(x,y,z,e) in enumerate([(9*math.cos(a),9*math.sin(a),9.4,60) for a in np.linspace(0,2*math.pi,6,endpoint=False)]+[(19.5,0,11.8,220),(-19.5,0,11.6,240)]+[(x,q*22,6,170) for q in(-1,1) for x in(-20,0,20)]+[(x,q*22,16,130) for q in(-1,1) for x in(-20,0,20)]+[(26,0,9,300)]):
    l=bpy.data.lights.new(f'oil{i}','POINT'); o=bpy.data.objects.new(f'oil{i}',l); sc.collection.objects.link(o); o.location=(x,y,z); l.energy=e*1.5; l.color=(1,.52,.20); l.shadow_soft_size=.4; o.visible_camera=False
# incense and dust
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,27)); vo=bpy.context.object; vo.name='air'; vo.scale=(74,36,53.6); m=bpy.data.materials.new('air'); m.use_nodes=True; t=film.NT(m.node_tree); m.node_tree.nodes.clear(); t.put(t.add('ShaderNodeOutputMaterial').inputs['Volume'],t.add('ShaderNodeVolumeScatter',{'Color':(1,.96,.90,1),'Density':.0038,'Anisotropy':.62})); vo.data.materials.append(m)
# ------------------------------------------------------------ people
with bpy.data.libraries.load(R+'/out/people.blend') as (a_,b_): b_.objects=[n for n in a_.objects if n.startswith(('body','cloth'))]
SRC={o.name:o for o in b_.objects}; CY=6.4; CX=-28.; V=[]
def lin_(d):
    for l_ in d.animation_data.action.layers:
        for s_ in l_.strips:
            for bg in s_.channelbags:
                for c_ in bg.fcurves:
                    for kp in c_.keyframe_points: kp.interpolation='LINEAR'
def variant(k,ph,sp=.95):
    cn=bpy.data.collections.new(f'V{k}_{ph}')
    for q in('body','cloth'):
        o=SRC[f'{q}{k}']; n=o.copy(); n.data=o.data.copy(); n.location=(0,0,0); cn.objects.link(n); K=n.data.shape_keys; f0,f1=K.key_blocks[0].frame,K.key_blocks[-1].frame
        for f in(F0-2,F0+N+2): K.eval_time=min(f1,f0+10*(ph+(f-F0+2)*sp)/o['step']); K.keyframe_insert('eval_time',frame=f)
        lin_(K)
    return cn
IDLE=(0,1,2,3,4,5,6,12); PP=[variant(k,ph,sp) for ph,sp in((0,.95),(14,.85),(40,.70)) for k in IDLE]
def put(x,y,k=None,a=None,s=None):
    n=bpy.data.objects.new('p',None); n.instance_type='COLLECTION'; n.instance_collection=PP[k if k is not None else rd.randrange(len(PP))]; sc.collection.objects.link(n); a=rd.gauss(0,.24) if a is None else a; s=s or rd.gauss(1.,.045); fl_=rd.choice((-1,1)); n.scale=(fl_*s*rd.uniform(.97,1.05),s*rd.uniform(.97,1.05),s); n.location=(x,y,.05); ph=rd.uniform(0,6); tu=bpy.data.objects.new('t',rd.choice(TU)); sc.collection.objects.link(tu); tu.parent=n; tu.scale=(.82,.82,.95)
    for f in range(F0-12,F0+N+13,12): q=(f-F0)/24; n.rotation_euler=(.006*math.sin(q*1.1+ph),.008*math.sin(q*.9+2*ph),math.pi/2+a+.06*math.sin(q*.55+3*ph)); n.keyframe_insert('rotation_euler',frame=f)
    return n
def walker(k,x,y,v,ph):
    n=bpy.data.objects.new('w',None); n.instance_type='COLLECTION'; n.instance_collection=variant(k,ph,1.); sc.collection.objects.link(n); n.rotation_euler=(0,0,math.pi/2-.0936)
    for f in(F0-2,F0+N+2): q=(f-F0)/24*v; n.location=(x+q,y-.0936*q,.05); n.keyframe_insert('location',frame=f)
    lin_(n)
P=[(-25.6,7.42),(-25.1,5.3),(-24.2,8.4),(-24.,4.2)]
# long linen tunics under the cloaks
TU=[]
for k_,colr in enumerate(((.20,.17,.13),(.09,.075,.06),(.14,.10,.07))):
    vv=[];ff=[]; A_=96; Zs=(.02,.08,.3,.6,.9,1.15)
    for j,z in enumerate(Zs):
        w=1-j/5; rx_,ry_=.20+.10*w,.17+.09*w
        for i in range(A_): a=2*math.pi*i/A_; q=1+.13*w*(math.sin(11*a+k_)+.5*math.sin(17*a+2*k_+z)); vv.append((rx_*q*math.cos(a),-.02+ry_*q*math.sin(a),z))
    for j in range(5):
        for i in range(A_): ff.append((j*A_+i,j*A_+(i+1)%A_,(j+1)*A_+(i+1)%A_,(j+1)*A_+i))
    me=bpy.data.meshes.new('tunic'); me.from_pydata(vv,[],ff); me.polygons.foreach_set('use_smooth',[True]*len(ff)); m=bpy.data.materials.new('linen'); m.use_nodes=True; pb=m.node_tree.nodes['Principled BSDF']; pb.inputs['Base Color'].default_value=(*colr,1); pb.inputs['Roughness'].default_value=.95; me.materials.append(m); TU.append(me)
for m in M:
    if m.name.startswith('cloth') and m.use_nodes:
        for nd in m.node_tree.nodes:
            if nd.type=='MIX' and nd.data_type=='RGBA':
                for i_ in(6,7): c_=nd.inputs[i_].default_value; b_=sum(c_[:3])/3; nd.inputs[i_].default_value=tuple((.65*c_[q]+.35*b_)*(.42 if i_==7 and tuple(round(z,2) for z in c_[:2])in((.42,.27),(.16,.03)) else .75) for q in range(3))+(1,)
put(-25.6,7.42,0,.05,1.); put(-25.1,5.3,1,-.1,1.02); put(-24.2,8.4,2); put(-24.0,4.2,3); put(-26.2,9.0,1); put(-26.0,3.5,0)
walker(11,-23.4,5.75,1.05,0); walker(10,-20.8,5.45,1.0,4)
n=0
while n<190:
    x=rd.uniform(-23.2,7); y=rd.uniform(-13.5,14); gap=.72+.012*(x+26)
    if abs(y-(6.35-(x+30)*.0936))<gap or ((x-9)/7.)**2+(y/4.5)**2<1 or any((x-p[0])**2+(y-p[1])**2<.62 for p in P): continue
    if x<-20 and abs(y-6.3)>6 and rd.random()<.4: continue
    P.append((x,y,None)); put(x,y); n+=1
# tapers in some hands
fl=bpy.data.materials.new('taper'); fl.use_nodes=True; pb=fl.node_tree.nodes['Principled BSDF']; pb.inputs['Emission Color'].default_value=(1,.50,.15,1); pb.inputs['Emission Strength'].default_value=26; pb.inputs['Base Color'].default_value=(0,0,0,1)
for i,p in enumerate(P[4:]):
    if rd.random()<.30: bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=8,radius=1,location=(p[0]+.33,p[1]+rd.uniform(-.25,.25),rd.uniform(1.15,1.5))); o=bpy.context.object; o.scale=(.013,.013,.036); o.data.materials.append(fl)
# motes in the beam near the lens
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1,location=(0,0,-60)); mo=bpy.context.object; mm=bpy.data.materials.new('mote'); mm.use_nodes=True; mm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.9,.85,.75,1); mm.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=0; mo.data.materials.append(mm)
for i in range(420):
    d=1.2+12*rd.random()**1.3; o=bpy.data.objects.new('m',mo.data); sc.collection.objects.link(o); p=Vector((CX+d,CY+rd.uniform(-.6,.6)*d,2.4+rd.uniform(-.25,.45)*d)); s_=rd.uniform(.0010,.0024); o.scale=(s_,)*3; o.visible_shadow=False; v=Vector((rd.gauss(0,.05),rd.gauss(0,.05),rd.gauss(-.01,.035)))
    for f in(F0-4,F0+N+4): o.location=p+v*(f-F0)/24; o.keyframe_insert('location',frame=f)
# ------------------------------------------------------------ camera: from behind the heads it rises into the light
c,cd=camera(sc); cd.lens=25; cd.dof.use_dof=True; cd.dof.aperture_fstop=2.0; ez=lambda a,b,x:(lambda u:u*u*u*(u*(6*u-15)+10))(max(0,min(1,(x-a)/(b-a))))
for f in range(F0-4,F0+N+5,4):
    q=(f-F0)/N; u=ez(-.15,1.12,q); c.location=(CX+3.0*u,CY-.28*u+.03*math.sin(q*5),1.62+1.15*u); look(c,(36,CY-66*.0936*(.93)-.4,9.0+3.2*u)); cd.dof.focus_distance=6+16*u
    for p_ in('location','rotation_euler'): c.keyframe_insert(p_,frame=f)
    cd.dof.keyframe_insert('focus_distance',frame=f)
for m in bpy.data.materials:
    if m.name not in('taper','oil'): m.cycles.emission_sampling='NONE'
r=sc.render; r.engine='CYCLES'; k=sc.cycles; k.max_bounces=7; k.diffuse_bounces=4; k.glossy_bounces=3; k.transparent_max_bounces=40; k.volume_bounces=0; k.sample_clamp_indirect=5; k.use_light_tree=True; r.use_motion_blur=True; r.motion_blur_shutter=.5; k.caustics_reflective=False; k.caustics_refractive=False
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - High Contrast'; sc.view_settings.exposure=.62; sc.frame_set(F0); save(sc,'nave',F0,F0+N-1)
